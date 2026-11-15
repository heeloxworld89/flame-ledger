"""M-B2-PARSE. PSI-25 CSV -> RawRow + tokenised FlowSteps. Deterministic, no LLM.

Source: config.SOURCES["psi25_csv"], UTF-8 with BOM (decode 'utf-8-sig'). Header names are used EXACTLY as printed,
including 'Calibrated  initial O2 % by vol ' (two inner spaces, one trailing). 129 data rows; psi_row_id is the
1-based data-row index (header = 0), e.g. O8b = 57.

CONTRACT
- read_csv(path=None) -> list[RawRow]: 129 rows, cells verbatim (never edited), order preserved.
- prenormalise(text) -> (normalised, rewrites): named rewrites only (07 §1.4): p.36->0.36, ..305->0.305, .36->0.36,
  '0.45. 4.0'->'0.45 4.0', '0.3ext'->'0.3 ext', 'pt'->'pot', ';' splits sequences (M7, M9, M11). Raw cell untouched.
- tokenise(text) -> list[str]: numbers, parentheticals, qualitative tokens ('down to ext', 'low', '<1', 'max', ...).
- assign_unit_roles(fan_cell, air_cell, tm_observation=None) -> list[FlowStep]: rules R1-R10, first match wins,
  each step records its rule id. Never force-aligns Fan and Air sequences of unequal length (46 rows) [PP].
- parse_material(material_raw) -> dict: material enum, pmma_color, rod_diameter_mm, thickness_mm, width_cm, sides.
- parse_date(date_raw, gmt_raw) -> (iso_date, gmt_day, list[reason_code]): year rule 2014 except O20-O22 = 2016;
  2018 artefacts -> DATE_YEAR_ARTIFACT; date/GMT conflict (O10: 213 -> 203) -> GMT_DATE_CONFLICT.
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path

from pipeline.config import ROOT, SOURCES

from pipeline.models import FlowStep

CSV_HEADERS: tuple[str, ...] = (
    "PI", "Test #", "Date", "GMT", "Sample #", "Fuel Sample Material", "Flow restrictor", "Fan display",
    "Air display", "Radiometer gain   (1000   250   50   10)", "Total Frames Shot",
    "Calibrated  initial O2 % by vol ", "Calibrated final O2 % by vol", "Initial CO2 % by vol",
    "Final CO2 % by vol", "Initial CO (ppm)", "Final CO (ppm)",
)
RUN_ID_PATTERN = r"^[BFMOPT]\d{1,2}[ab]?$"
# Named pre-normalisation rewrites (07 §1.4). Order matters.
REWRITES: tuple[tuple[str, str, str], ...] = (
    ("p_dot_decimal", r"\bp\.(\d)", r"0.\1"),             # p.36 -> 0.36
    ("double_dot_decimal", r"(?<![\d])\.\.(\d)", r"0.\1"),  # ..305 -> 0.305
    ("bare_decimal", r"(?<![\d.])\.(\d)", r"0.\1"),          # .36 -> 0.36
    ("stray_period", r"(\d)\.\s+(?=\d)", r"\1 "),             # '0.45. 4.0' -> '0.45 4.0'
    ("glued_ext", r"(\d)(ext)\b", r"\1 \2"),                # 0.3ext -> 0.3 ext
    ("pt_is_pot", r"\bpt\b", "pot"),                         # pt -> pot
    ("semicolon_split", r";", " ; "),                      # two sequences in one cell (M7, M9, M11)
)
EXPECTED_ROWS = 129


@dataclass(frozen=True)
class RawRow:
    psi_row_id: int
    run_id: str
    cells: dict[str, str]

    def locator(self, col: str) -> str:
        return f"csv:row={self.psi_row_id};col={col}"


def read_csv(path: Path | None = None) -> list[RawRow]:
    """Read rows verbatim (utf-8-sig); headers must equal CSV_HEADERS; run ids unique and well-formed.
    The real file (path=None) must have exactly EXPECTED_ROWS rows."""
    real = path is None
    path = ROOT / SOURCES["psi25_csv"][0] if real else Path(path)
    with open(path, encoding="utf-8-sig", newline="") as fh:
        reader = csv.reader(fh)
        header = tuple(next(reader))
        if header != CSV_HEADERS:
            raise ValueError(f"unexpected PSI-25 headers in {path}: {header}")
        rows: list[RawRow] = []
        for i, cells in enumerate(reader, start=1):
            if not any(c.strip() for c in cells):
                raise ValueError(f"blank data row {i} in {path}")      # never skip silently
            d = dict(zip(CSV_HEADERS, cells))
            rid = d["Test #"].strip()
            if not re.match(RUN_ID_PATTERN, rid):
                raise ValueError(f"row {i}: malformed run id {rid!r}")
            rows.append(RawRow(psi_row_id=i, run_id=rid, cells=d))
    ids = [r.run_id for r in rows]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate run ids in PSI-25 CSV")
    if real and len(rows) != EXPECTED_ROWS:
        raise ValueError(f"expected {EXPECTED_ROWS} rows, got {len(rows)}")
    return rows


def prenormalise(text: str) -> tuple[str, list[str]]:
    """Named rewrites on a copy (07 §1.4); the raw cell is never changed. Returns (normalised, rewrites applied)."""
    applied: list[str] = []
    t = text
    for name, pat, rep in REWRITES:
        new = re.sub(pat, rep, t)
        if new != t:
            applied.append(name)
            t = new
    t = re.sub(r"\s+", " ", t).strip()
    return t, applied


def tokenise(text: str) -> list[str]:
    """Split a normalised cell into tokens: '(...)' groups kept whole, numbers, words. Commas and '?' kept as words."""
    return re.findall(r"\([^)]*\)|<\d+(?:\.\d+)?|\d+(?:\.\d+)?|[A-Za-z?~>]+", text)


def numbers(text: str) -> list[tuple[str, bool]]:
    """(verbatim numeric token, inside_parentheses) in order, from the RAW cell (so tokens stay as written)."""
    out: list[tuple[str, bool]] = []
    depth = 0
    for m in re.finditer(r"\(|\)|(?<![\w.])(?:\d+(?:\.\d+)?|\.\.?\d+|p\.\d+)", text):
        tok = m.group(0)
        if tok == "(":
            depth += 1
        elif tok == ")":
            depth = max(0, depth - 1)
        else:
            out.append((tok, depth > 0))
    return out


def as_float(token: str) -> float | None:
    """'.36' / 'p.36' / '..305' / '0.36' -> float, via the named rewrites only."""
    t, _ = prenormalise(token)
    try:
        return float(t)
    except ValueError:
        return None


def assign_unit_roles(fan_cell: str, air_cell: str, tm_observation: str | None = None) -> list[FlowStep]:
    """TODO(M-B2-PARSE): rules R1-R10 (07 §1.4). Example: O4 fan '5   0.7   0.5   0.4   0.36 ext' -> first token
    rule R2 cms_explicit (5 cm/s ignition flow), rest R6 pot."""
    raise NotImplementedError("TODO(M-B2-PARSE): assign_unit_roles")


def parse_material(material_raw: str) -> dict:
    """TODO(M-B2-PARSE): '3/8"clear rod' -> {material: 'PMMA', pmma_color: 'clear', rod_diameter_mm: 9.525, ...}."""
    raise NotImplementedError("TODO(M-B2-PARSE): parse_material")


def parse_date(date_raw: str, gmt_raw: str, run_id: str) -> tuple[str, int, list[str]]:
    """TODO(M-B2-PARSE): ISO date + GMT day + anomaly reason codes."""
    raise NotImplementedError("TODO(M-B2-PARSE): parse_date")
