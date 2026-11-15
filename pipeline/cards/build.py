"""M-CARDS. Cached PSI JSON + experimental-table CSVs -> 24 Card objects (schema: schemas/card.schema.json).

    python3 -m pipeline.cards.build     # writes data/clean/investigations.json (CardsFile, schema-validated)

CONTRACT (07_data_plan §7.2)
- build_cards() -> list[Card]: exactly 24, sorted by psi_id numeric; the 4 without a table (PSI-60, -62, -115, -117)
  get conditions with null_reason 'no PSI experimental table'.
- conditions_from_table(csv_path) -> Conditions: O2 / pressure / airflow ranges with row locators; units kept as printed
  in `raw` and normalised (vol%/mol%, kPa, cm/s). BASS-II airflow uses the calibrated range from the adapter.
- variables_varied / held_constant: per column, > 1 distinct value = varied, = 1 = held.
- fuel_phase and fire_safety_role are curated WITH a citation; key_result only from an opened source, else null.
- summary: AI-drafted sentences, each cited, passed through pipeline.llm.critic; uncited sentences dropped.

WHAT THIS BUILD DOES (deterministic; no network, no LLM)
- Reads only data/raw/psi_api/ (sanitised by fetch_psi) and data/raw/psi_experimental_tables/; every input file's
  SHA-256 is recomputed and must match its MANIFEST.csv row, else the build refuses to run.
- Text fields (objectives, hypothesis, approach, impacts) are verbatim PSI excerpts (<= 60 words, <= 400 chars,
  whitespace collapsed, contiguous sentences) with locator api:PSI-x#<field>;chars=a-b into the raw field.
  Sentences that trip the published-JSON phrase screen (pipeline/tests/test_guardrails.py) are skipped, never edited.
- Fields that need synthesis stay empty and say so in `flags` as "null:<field>: pending LLM-1"
  (summary, decision_relevance) or name what is missing (key_result, sensors).
- Card fields that have no provenance slot in the schema (fuel_phase, fire_safety_role, challenge_named) carry
  their basis in `flags` as "basis:<field>=<value>: <locator> \"<verbatim quote>\"".
- Ranges: lo/hi are min/max of the parsed numbers after a plausibility screen (O2 in (0, 100] %, pressure > 0,
  airflow >= 0). Every excluded cell is named in `flags` with its locator. Values are never interpolated.
- n_tests = rows with >= k non-empty cells (k = 3 unless the table spec says otherwise) and only for tables whose
  rows are tests/samples; test-day, session and matrix-envelope tables give null with the reason in `flags`.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

from pipeline.config import CLEAN_DIR, PIPELINE_VERSION, RAW_DIR, ROOT, SCHEMA_VERSION
from pipeline.models import Card, CardsFile, Conditions, Excerpt, MechanismLink, Meta, Person, Provenance, Publication, RangeValue
from pipeline.provenance.chain import file_sha256

EXPECTED_CARDS = 24
NO_TABLE = ("PSI-60", "PSI-62", "PSI-115", "PSI-117")
NO_TABLE_REASON = "no PSI experimental table"
PENDING_LLM = "pending LLM-1"

TABLE_DIR = RAW_DIR / "psi_experimental_tables"
API_DIR = RAW_DIR / "psi_api"
CHALLENGE = ROOT / "docs" / "CHALLENGE.md"
PSI_PAGE = "https://psi.nasa.gov/physci/repo/data/investigations/{acc}"

EXCERPT_WORDS = 60
EXCERPT_CHARS = 400
QUOTE_WORDS = 25

# Mirrors pipeline/tests/test_guardrails.BANNED (the published-JSON screen). Verbatim sentences that hit these are
# skipped when choosing an excerpt. "margin_of_safety" is allowed inside attributed text (Excerpt.text / quote).
_SCREEN = {name: re.compile(rx, re.I) for name, rx in {
    "test1_or_moc_next_to_1g_limit": r"(\btest\s*1\b|\bmoc\b).{0,40}\b(16|15\.4)\s*%|\b(16|15\.4)\s*%.{0,40}(\btest\s*1\b|\bmoc\b)",
    "validates_compensation": r"validat(es|ed) .*compensation",
    "agrees_with": r"agrees? with",
    "margin_of_safety": r"margin of safety",
    "certif": r"certif",
    "lunar_prediction": r"predict(ion|s)? .*(moon|lunar)",
    "nasa_logo": r"nasa logo",
    "bare_zero_g": r"(?<![\d.])0\s*g\b",
}.items()}


def screen_hits(text: str, attributed: bool = False) -> list[str]:
    return [n for n, rx in _SCREEN.items() if rx.search(text) and not (attributed and n == "margin_of_safety")]


def _ws(s: str) -> str:
    return " ".join(str(s).split())


def _words(s: str, n: int = QUOTE_WORDS) -> str:
    return " ".join(_ws(s).split(" ")[:n])


# --------------------------------------------------------------------------------------------- hashes / provenance

@lru_cache(maxsize=None)
def _manifest() -> dict[str, str]:
    from pipeline.sources import load_manifests
    return load_manifests()


@lru_cache(maxsize=None)
def _verified_sha(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    want = _manifest().get(rel)
    if want is None:
        raise RuntimeError(f"{rel}: no MANIFEST.csv row; refusing to build cards")
    got = file_sha256(path)
    if got != want:
        raise RuntimeError(f"{rel}: sha256 {got} != manifest {want}; refusing to build cards")
    return got


@lru_cache(maxsize=None)
def _challenge_sha() -> str:
    return file_sha256(CHALLENGE)          # docs/CHALLENGE.md is in-repo ground truth, not a raw download


def _prov(source_id: str, path: Path, locator: str, quote: str) -> Provenance:
    sha = _challenge_sha() if path == CHALLENGE else _verified_sha(path)
    return Provenance(source_id=source_id, source_file=path.relative_to(ROOT).as_posix(), sha256=sha,
                      locator=locator, quote=_ws(quote)[:400])


def _acc_num(acc: str) -> int:
    return int(acc.split("-")[1])


def _api_path(acc: str) -> Path:
    return API_DIR / "investigations" / f"{acc}.json"


def _api_sid(acc: str) -> str:
    return f"psi{_acc_num(acc)}_api"


def _api_prov(acc: str, fld: str, quote: str, chars: tuple[int, int] | None = None) -> Provenance:
    loc = f"api:{acc}#{fld}" + (f";chars={chars[0]}-{chars[1]}" if chars else "")
    return _prov(_api_sid(acc), _api_path(acc), loc, quote)


def _challenge_prov(quote: str) -> Provenance:
    lines = CHALLENGE.read_text(encoding="utf-8").splitlines()
    n = next((i for i, line in enumerate(lines, 1) if _ws(quote) in _ws(line)), None)
    if n is None:
        raise RuntimeError(f"quote not found verbatim on one line of docs/CHALLENGE.md: {quote!r}")
    return _prov("challenge_md", CHALLENGE, f"md:docs/CHALLENGE.md;line={n}", quote)


# --------------------------------------------------------------------------------------------- table specs

@dataclass(frozen=True)
class Col:
    """One condition column. `header` matches the CSV header after whitespace collapsing."""
    header: str
    unit_in: str                       # as printed: vol% | % | mole fraction | atm | bar | mmHg | cm/s
    pattern: str | None = None         # regex with one group when the default number parser would misread the cell


@dataclass(frozen=True)
class TableSpec:
    source_id: str
    o2: tuple[Col, ...] = ()
    pressure: tuple[Col, ...] = ()
    airflow: tuple[Col, ...] = ()
    fuel_cols: tuple[str, ...] = ()
    outcome_cols: tuple[str, ...] = ()
    rows_are: str = "tests"            # tests | samples | test days | sessions | matrix envelope | dataset map
    min_cells: int = 3
    notes: dict[str, str] = field(default_factory=dict)          # kind -> note appended to RangeValue.raw
    null_reasons: dict[str, str] = field(default_factory=dict)   # kind -> reason when no column
    cite: dict[str, tuple[str, str]] = field(default_factory=dict)  # kind -> (header, substring) cell to cite
    airflow_from_adapter: bool = False


O2_P = "O2"
PRESSURE_REASON = "no pressure column in PSI experimental table"
O2_REASON = "no O2 column in PSI experimental table"
FLOW_REASON = "no airflow-velocity column in PSI experimental table"

TABLE_SPECS: dict[str, TableSpec] = {
    "PSI-10_Experimental table_Flame Design_Normal Flame.csv": TableSpec(
        "psi10_csv_normal", o2=(Col("XO2 (init)", "mole fraction"), Col("XO2 (final)", "mole fraction")),
        pressure=(Col("pinit (atm)", "atm"), Col("pfinal (atm)", "atm")), fuel_cols=("Fuel",)),
    "PSI-10_Experimental table_Flame Design_Inverse Flame.csv": TableSpec(
        "psi10_csv_inverse", o2=(Col("XO2", "mole fraction"),),
        pressure=(Col("pinit (atm)", "atm"), Col("pfinal (atm)", "atm")),
        notes={"o2": "inverse flames: XO2 is the oxidizer issuing from the burner"}),
    "PSI-20_Experimental table_ACME BRE.csv": TableSpec(
        "psi20_csv", o2=(Col("Oxygen Conc (percent)", "vol%"),), fuel_cols=("Fuel Bottle",),
        outcome_cols=("Flames Ignited",), rows_are="test days",
        cite={"o2": ("Notes", "as diluted with nitrogen on a volume basis"),
              "pressure": ("Notes", "The chamber pressures were also varied but are not identified in this summary table")},
        null_reasons={"pressure": "pressures varied but not identified in the PSI experimental table (Notes cell)"}),
    "PSI-21_Experimental table_CLD Flame.csv": TableSpec(
        "psi21_csv", fuel_cols=("Fuel Bottle",), outcome_cols=("Flames ignited",), rows_are="test days"),
    "PSI-22_Experimental table_ACME E-FIELD Flames.csv": TableSpec(
        "psi22_csv", fuel_cols=("Fuel Bottle",), outcome_cols=("Flames Ignited",), rows_are="test days"),
    "PSI-23_Experimental table_ACME s-Flame.csv": TableSpec(
        "psi23_csv", o2=(Col("Atmosphere*", "%", r"(\d+(?:\.\d+)?)\s*%\s*(?:and\b|O2)"),), fuel_cols=("Fuel Bottle",),
        outcome_cols=("Flames Ignited*",), rows_are="test days",
        notes={"o2": "approximate values printed with '~'; O2% drops with vitiation (Notes cell)"},
        cite={"pressure": ("Notes", "Atmosphere is ~1 atm but pressure increases and O2% drops with vitiation")},
        null_reasons={"pressure": "only '~1 atm' rising with vitiation is stated (Notes cell); no range given"}),
    "PSI-25_Experimental table_BASS-II.csv": TableSpec(
        "psi25_csv", o2=(Col("Calibrated initial O2 % by vol", "vol%"),), fuel_cols=("Fuel Sample Material",),
        notes={"o2": "initial-O2 column only: the final-O2 column holds known corrupt cells"},
        null_reasons={"pressure": "not in PSI experimental table (the test report states pressure per section only)"},
        airflow_from_adapter=True),
    "PSI-26_Experimental table_BASS.csv": TableSpec(
        "psi26_csv", fuel_cols=("Fuel Sample Material",)),
    "PSI-39_Experimental table_CFI.csv": TableSpec(
        "psi39_csv", o2=(Col("Oxygen", "mole fraction"),), pressure=(Col("Pressure", "atm"),), fuel_cols=("Fuel",)),
    "PSI-47_Experimental table_DAFT.csv": TableSpec(
        "psi47_csv", fuel_cols=("Sample Material",), rows_are="sessions"),
    "PSI-68_Experimental table_Flex2.csv": TableSpec(
        "psi68_csv", o2=(Col("Oxygen Mole Fraction", "mole fraction"),), pressure=(Col("Ambient Pressure (atm)", "atm"),),
        airflow=(Col("Flow Velocity (cm/s)", "cm/s"),), fuel_cols=("Sample (Fuel Type)",), rows_are="matrix envelope",
        notes={k: "test-matrix envelope (one row per fuel), not per-test values" for k in ("o2", "pressure", "airflow")}),
    "PSI-69_Experimental table_FLEX.csv": TableSpec(
        "psi69_csv", o2=(Col("O initial ambient composition; mole fraction", "mole fraction"),),
        pressure=(Col("Ambient pressure; mmHg", "mmHg"),), fuel_cols=("Fuel",),
        outcome_cols=("Visible flame extinction diameter; mm", "Burning rate; mm", "Burn time; s", "Test end")),
    "PSI-98_Experimental table_SAFFIRE-1.csv": TableSpec(
        "psi98_csv", o2=(Col("Percent O2", "%"),), airflow=(Col("Air Flow (cm/s)", "cm/s"),), fuel_cols=("Material",),
        outcome_cols=("Burn Time (s)",), rows_are="samples"),
    "PSI-99_Experimental table_SAFFIRE-2.csv": TableSpec(
        "psi99_csv", o2=(Col("Percent O2 (Note 1)", "%"),), airflow=(Col("Air Flow (cm/s)", "cm/s"),),
        fuel_cols=("Material",), rows_are="samples",
        outcome_cols=("Burn Time (s)", "?-g Burn Length", "?-g Spread Length", "1-g Burn Length", "1-g Spread Rate"),
        notes={"o2": "Note 1: derived from measured CO2 production"},
        cite={"o2": ("Sample Number", "Note 1 Derived from measured CO2 production")}),
    "PSI-100_Experimental table_SAFFIRE-3.csv": TableSpec(
        "psi100_csv", airflow=(Col("Air Flow", "cm/s"),), fuel_cols=("Material",), rows_are="samples"),
    "PSI-101_Experimental table_SAME-R.csv": TableSpec(
        "psi101_csv", airflow=(Col("Inlet velocity (cm/s)", "cm/s"),), fuel_cols=("Sample Type",),
        notes={"airflow": "column header is 'Inlet velocity (cm/s)'"}),
    "PSI-102_Experimental table_SAME.csv": TableSpec(
        "psi102_csv", airflow=(Col("Air Flow (cm/s)", "cm/s"),), fuel_cols=("Sample Material",),
        outcome_cols=("Weight loss rate (mg/min)",), rows_are="samples", min_cells=2),
    "PSI-106_Experimental table_Slice.csv": TableSpec(
        "psi106_csv", fuel_cols=("Fuel Type",), rows_are="test days", min_cells=2),
    "PSI-107_Experimental table_Spice.csv": TableSpec(
        "psi107_csv", airflow=(Col("Air Rate (cm/s)", "cm/s"),), fuel_cols=("Fuel",)),
    "PSI-142_Experimental table_Data Summary Table.csv": TableSpec(
        "psi142_csv", rows_are="dataset map",
        null_reasons={k: "PSI experimental table maps datasets to paper figures; no condition columns"
                      for k in ("o2", "pressure", "airflow")}),
    "PSI-159_Experimental table_CFI-G_Normal Flames.csv": TableSpec(
        "psi159_csv_normal", o2=(Col("XO2 before test", "mole fraction"), Col("XO2 after test", "mole fraction")),
        pressure=(Col("approx p (bar)", "bar"),), fuel_cols=("Fuel",),
        outcome_cols=("Cool flame?", "Hot ignition", "burn time (sec)", "Self-ext or flow term", "Peak burner T (C )",
                      "Comments"),
        notes={"pressure": "header says 'approx p (bar)'"}),
    "PSI-159_Experimental table_CFI-G_Inverse Flames.csv": TableSpec(
        "psi159_csv_inverse", o2=(Col("XO2", "mole fraction"),), pressure=(Col("approx p (bar)", "bar"),),
        fuel_cols=("Fuel",),
        outcome_cols=("Hot ignition", "burn time (sec)", "Self -ext or flow term", "Peak burner Temp (C)",
                      "Peak burner temp (K)", "Color", "Comments"),
        notes={"o2": "inverse flames: XO2 is the oxidizer issuing from the burner",
               "pressure": "header says 'approx p (bar)'"}),
}

TO_PCT = {"vol%": (1.0, "vol%"), "%": (1.0, "%"), "mole fraction": (100.0, "mol%")}
TO_KPA = {"atm": 101.325, "bar": 100.0, "mmHg": 0.13332237, "kPa": 1.0}
PLAUSIBLE = {"o2": lambda v: 0 < v <= 100, "pressure": lambda v: v > 0, "airflow": lambda v: v >= 0}
PLAUSIBLE_TEXT = {"o2": "O2 outside (0, 100] %", "pressure": "pressure <= 0 is physically impossible for a burning test",
                  "airflow": "negative velocity (likely offset/artefact)"}

NUM = re.compile(r"(?<![A-Za-z0-9.])-?(?:\d+\.\d+|\d+|\.\d+)(?![A-Za-z0-9])")
NON_CONDITION = re.compile(
    r"test\s*#|^test$|date|gmt|time|camera|frames|sample\s*(#|number)|^day$|test day|identifier|^notes?\*?$|comments|"
    r"^cir$|flex number|session|^year$|^month$|^pi$|as run|^data id$|^data description$|reference|figure id|"
    r"flames ignited", re.I)


@dataclass
class Table:
    path: Path
    spec: TableSpec
    headers: list[str]                  # whitespace-collapsed
    rows: list[list[str]]               # data rows, 1-based in locators

    def col(self, header: str) -> int:
        h = _ws(header)
        if h not in self.headers:
            raise KeyError(f"{self.path.name}: no column {header!r}; have {self.headers}")
        return self.headers.index(h)

    def populated(self) -> list[tuple[int, list[str]]]:
        return [(i, r) for i, r in enumerate(self.rows, 1) if sum(1 for c in r if c.strip()) >= self.spec.min_cells]

    def loc(self, row: int, header: str) -> str:
        return f"csv:row={row};col={_ws(header)}"

    def prov(self, row: int, header: str, quote: str) -> Provenance:
        return _prov(self.spec.source_id, self.path, self.loc(row, header), quote)


def read_table(csv_path: Path) -> Table:
    csv_path = Path(csv_path)
    spec = TABLE_SPECS.get(csv_path.name)
    if spec is None:
        raise KeyError(f"no TableSpec for {csv_path.name}")
    _verified_sha(csv_path)
    raw = csv_path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252")            # FLEX table (config.SOURCES: psi69_csv is cp1252)
    rows = list(csv.reader(io.StringIO(text)))
    headers = [_ws(h) for h in rows[0]]
    width = len(headers)
    body = [(r + [""] * width)[:width] for r in rows[1:]]
    return Table(csv_path, spec, headers, body)


def _numbers(cell: str, pattern: str | None) -> list[float]:
    if pattern:
        return [float(m.group(1)) for m in re.finditer(pattern, cell)]
    return [float(m.group(0)) for m in NUM.finditer(cell)]


def _cite_cell(t: Table, header: str, substring: str) -> Provenance:
    j = t.col(header)
    for i, r in enumerate(t.rows, 1):
        cell = _ws(r[j])
        k = cell.find(_ws(substring))
        if k >= 0:
            sent = next((s for s in re.split(r"(?<=\.)\s+", cell) if _ws(substring) in s), cell)
            return t.prov(i, header, sent if len(sent.split()) <= QUOTE_WORDS else _ws(substring))
    raise RuntimeError(f"{t.path.name}: cite text {substring!r} not found in column {header!r}")


def _range(t: Table, kind: str, cols: tuple[Col, ...], flags: list[str]) -> RangeValue | None:
    """min/max over every parsed number in the given columns; None if the columns hold no usable number."""
    vals: list[tuple[float, int, str, str]] = []        # (normalised, row, header, cell)
    excluded: dict[str, list[tuple[int, str]]] = {}     # header -> [(row, cell)]
    unit = None
    printed_units = []
    for c in cols:
        j = t.col(c.header)
        if kind == "o2":
            factor, u = TO_PCT[c.unit_in]
        elif kind == "pressure":
            factor, u = TO_KPA[c.unit_in], "kPa"
        else:
            factor, u = 1.0, "cm/s"
        if unit and u != unit:
            raise ValueError(f"{t.path.name}: mixed units {unit} / {u} for {kind}")
        unit = u
        printed_units.append(c.unit_in)
        for i, r in enumerate(t.rows, 1):
            cell = r[j]
            if not cell.strip():
                continue
            for v in _numbers(cell, c.pattern):
                nv = round(v * factor, 4)
                if not PLAUSIBLE[kind](nv):
                    excluded.setdefault(c.header, []).append((i, _ws(cell)))
                    continue
                vals.append((nv, i, c.header, cell))
    for h, cells in excluded.items():
        shown = "; ".join(f"row {i} {v!r}" for i, v in cells[:6]) + (f"; +{len(cells) - 6} more" if len(cells) > 6 else "")
        why = PLAUSIBLE_TEXT[kind]
        if kind == "o2" and all(v.endswith("00%") for _i, v in cells):
            why += "; looks like a spreadsheet percent-format artefact"
        flags.append(f"excluded:{kind}: {t.path.name} csv:col={_ws(h)}: {shown} ({why}); kept out of the range, "
                     f"never corrected")
    if not vals:
        return None
    lo = min(vals, key=lambda x: x[0])
    hi = max(vals, key=lambda x: x[0])
    prov = [t.prov(lo[1], lo[2], lo[3])]
    if (hi[1], hi[2]) != (lo[1], lo[2]):
        prov.append(t.prov(hi[1], hi[2], hi[3]))
    if kind in t.spec.cite:
        prov.append(_cite_cell(t, *t.spec.cite[kind]))
    conv = {"atm": " x101.325", "bar": " x100", "mmHg": " x0.13332237", "mole fraction": " x100"}
    unit_txt = "/".join(dict.fromkeys(printed_units))
    raw = (f"{_ws(lo[3])!r} (row {lo[1]}) .. {_ws(hi[3])!r} (row {hi[1]}); printed unit: {unit_txt}"
           f"{conv.get(printed_units[0], '')} -> {unit}; n={len(vals)} values from {', '.join(_ws(c.header) for c in cols)!r}")
    if kind in t.spec.notes:
        raw += f"; {t.spec.notes[kind]}"
    return RangeValue(lo=lo[0], hi=hi[0], unit=unit, raw=raw, prov=prov)


def _null(reason: str, prov: list[Provenance] | None = None) -> RangeValue:
    return RangeValue(lo=None, hi=None, unit=None, raw=None, prov=prov or [], null_reason=reason)


GRAVITY_PENDING = "not in PSI experimental table (set from the PSI record by build_cards)"


def _bass2_airflow() -> RangeValue:
    """Envelope of the calibrated flow-step intervals from the BASS-II adapter (07_data_plan §1). Fails soft."""
    try:
        from pipeline.adapters import get_adapter
        from pipeline.config import DEFAULT
        recs = get_adapter("bass2", DEFAULT).records()
        steps = [(r.run_id, s.u_cm_s) for r in recs for s in r.flow_steps if s.u_cm_s is not None]
        los = [(iv.lo, rid, iv) for rid, iv in steps if iv.lo is not None]
        his = [(iv.hi, rid, iv) for rid, iv in steps if iv.hi is not None]
        if not los or not his:
            return _null("BASS-II calibrated flow intervals not yet available from the adapter")
        lo, hi = min(los, key=lambda x: x[0]), max(his, key=lambda x: x[0])
        prov = list(lo[2].prov[:2]) + list(hi[2].prov[:2])
        raw = (f"envelope of {len(steps)} calibrated flow-step intervals (pipeline BASS-II adapter, 'Fan display'/"
               f"'Air display' + fan calibration); lo {lo[0]} cm/s from run {lo[1]} [{lo[2].method}], "
               f"hi {hi[0]} cm/s from run {hi[1]} [{hi[2].method}]; {lo[2].transform or ''}")
        return RangeValue(lo=round(lo[0], 4), hi=round(hi[0], 4), unit="cm/s", raw=raw[:600], prov=prov)
    except Exception as exc:  # noqa: BLE001  (adapter is built in parallel; the card must not fail with it)
        return _null(f"BASS-II calibrated flow pending (adapter unavailable: {type(exc).__name__})")


def conditions_from_table(csv_path: Path, flags: list[str] | None = None) -> Conditions:
    """O2 / pressure / airflow ranges with row locators for one PSI experimental table."""
    flags = flags if flags is not None else []
    t = read_table(csv_path)
    s = t.spec
    out = {}
    for kind, cols, default in (("o2", s.o2, O2_REASON), ("pressure", s.pressure, PRESSURE_REASON),
                                ("airflow", s.airflow, FLOW_REASON)):
        if kind == "airflow" and s.airflow_from_adapter:
            out[kind] = _bass2_airflow()
            continue
        rv = _range(t, kind, cols, flags) if cols else None
        if rv is None:
            cite = [_cite_cell(t, *s.cite[kind])] if kind in s.cite else []
            rv = _null(s.null_reasons.get(kind, default if not cols else f"no parseable value in {cols[0].header!r}"),
                       cite)
        out[kind] = rv
    out["gravity"] = _null(GRAVITY_PENDING)
    return Conditions(**out)


def _merge(a: RangeValue, b: RangeValue) -> RangeValue:
    if a.lo is None and a.hi is None:
        return b if (b.lo is not None or b.hi is not None) else a
    if b.lo is None and b.hi is None:
        return a
    if a.unit != b.unit:
        raise ValueError(f"cannot merge ranges in {a.unit} and {b.unit}")
    lo = min(x for x in (a.lo, b.lo) if x is not None)
    hi = max(x for x in (a.hi, b.hi) if x is not None)
    return RangeValue(lo=lo, hi=hi, unit=a.unit, raw=f"{a.raw} | {b.raw}", prov=a.prov + b.prov)


# --------------------------------------------------------------------------------------------- curated, cited

# fuel_phase: gaseous-fuel flames are "gas" (enum value added Sat 14 Nov after the cards build exposed the gap); BRE
# alone is "gas_emulator" (per CHALLENGE.md). "unknown" stays only where the quoted basis does not state the phase.
UNKNOWN_FLAG = "fuel_phase: the quoted PSI text does not state the fuel phase, so 'unknown' is used"
PHASE: dict[str, tuple[str, str, str]] = {          # acc -> (phase, field, verbatim basis)
    "PSI-10": ("gas", "challenge", "The six experiments in the ACME project featured flames of gaseous fuels"),
    "PSI-20": ("gas_emulator", "challenge", "the Burning Rate Emulator (BRE) experiment"),
    "PSI-21": ("gas", "challenge", "The six experiments in the ACME project featured flames of gaseous fuels"),
    "PSI-22": ("gas", "challenge", "The six experiments in the ACME project featured flames of gaseous fuels"),
    "PSI-23": ("gas", "challenge", "The six experiments in the ACME project featured flames of gaseous fuels"),
    "PSI-25": ("solid", "title", "Burning and Suppression of Solids - II"),
    "PSI-26": ("solid", "title", "Burning and Suppression of Solids"),
    "PSI-39": ("droplet", "challenge", "FLEX, FLEX-2, and the Cool Flames Investigation (CFI) each featured burning droplets of liquid fuel"),
    "PSI-47": ("aerosol", "table", "Arizona Road Dust (ARD Fine) in combination with ISS GN2 to create an aerosol for measurement purposes."),
    "PSI-60": ("gas", "subResearchArea", "Gaseous"),
    "PSI-62": ("solid", "objective", "near the solid-vapor interface"),
    "PSI-68": ("droplet", "challenge", "FLEX, FLEX-2, and the Cool Flames Investigation (CFI) each featured burning droplets of liquid fuel"),
    "PSI-69": ("droplet", "challenge", "FLEX, FLEX-2, and the Cool Flames Investigation (CFI) each featured burning droplets of liquid fuel"),
    "PSI-98": ("solid", "table", "SIBAL Fabric"),
    "PSI-99": ("solid", "table", "Cotton-Fiberglass (SIBAL)"),
    "PSI-100": ("solid", "table", "SIBAL Fabric"),
    "PSI-101": ("aerosol", "title", "Smoke Aerosol Measurement Experiment-Reflight"),
    "PSI-102": ("aerosol", "title", "Smoke and Aerosol Measurement Experiment"),
    "PSI-106": ("gas", "table", "100% CH4"),
    "PSI-107": ("gas", "table", "Ethylene"),
    "PSI-115": ("aerosol", "subResearchArea", "Smoke Aerosol, Combustion Simulation"),
    "PSI-117": ("droplet", "subResearchArea", "Droplet"),
    "PSI-142": ("unknown", "title", "Counterflow Flames"),
    "PSI-159": ("gas", "challenge", "The six experiments in the ACME project featured flames of gaseous fuels"),
}

# Roles stated by the challenge text itself (precedence). Others: a fire-specific keyword in the PSI text, quoted.
CHALLENGE_ROLE: dict[str, tuple[tuple[str, str], ...]] = {
    "PSI-25": (("prevention", "Flammability studies focus on solid materials such as fabrics and plastics, as studied in the Burning and Suppression of Solids (BASS and BASS-II)"),),
    "PSI-26": (("prevention", "Flammability studies focus on solid materials such as fabrics and plastics, as studied in the Burning and Suppression of Solids (BASS and BASS-II)"),),
    "PSI-98": (("prevention", "Spacecraft Fire Safety Demonstration (Saffire-I, -II, and -III) investigations"),),
    "PSI-99": (("prevention", "Spacecraft Fire Safety Demonstration (Saffire-I, -II, and -III) investigations"),),
    "PSI-100": (("prevention", "Spacecraft Fire Safety Demonstration (Saffire-I, -II, and -III) investigations"),),
    "PSI-101": (("detection", "Fire detection was tested in microgravity through the Smoke and Aerosol Measurement Experiment studies (SAME and SAME-R)"),),
    "PSI-102": (("detection", "Fire detection was tested in microgravity through the Smoke and Aerosol Measurement Experiment studies (SAME and SAME-R)"),),
    "PSI-69": (("suppression", "Suppression was studied in the Flame Extinguishment Experiment (FLEX)"),),
    "PSI-47": (("detection", "One of the instruments used for smoke detection in the SAME and SAME-R studies was instead used to detect dust"),),
    "PSI-20": (("prevention", "a study of materials flammability in still atmospheres as a function of material properties"),),
}
ROLE_KEYWORDS = {
    "prevention": re.compile(r"\bflammability\b|fire prevention|material(s)? selection", re.I),
    "detection": re.compile(r"\b(smoke|fire) detect\w*", re.I),
    "suppression": re.compile(r"\bfire suppress\w*|suppressant|fire extinguish\w*|extinguishing agent", re.I),
}
ROLE_FIELDS = ("objective", "hypothesis", "approach", "researchImpacts")

# Named verbatim in docs/CHALLENGE.md (each quote is re-checked against the file at build time).
CHALLENGE_NAMED: dict[str, str] = {
    "PSI-25": "Burning and Suppression of Solids (BASS and BASS-II)",
    "PSI-26": "Burning and Suppression of Solids (BASS and BASS-II)",
    "PSI-98": "Spacecraft Fire Safety Demonstration (Saffire-I, -II, and -III)",
    "PSI-99": "Spacecraft Fire Safety Demonstration (Saffire-I, -II, and -III)",
    "PSI-100": "Spacecraft Fire Safety Demonstration (Saffire-I, -II, and -III)",
    "PSI-101": "Smoke and Aerosol Measurement Experiment studies (SAME and SAME-R)",
    "PSI-102": "Smoke and Aerosol Measurement Experiment studies (SAME and SAME-R)",
    "PSI-69": "Flame Extinguishment Experiment (FLEX)",
    "PSI-68": "FLEX, FLEX-2, and the Cool Flames Investigation (CFI)",
    "PSI-39": "FLEX, FLEX-2, and the Cool Flames Investigation (CFI)",
    "PSI-47": "Dust and Aerosol Measurement Feasibility Test (DAFT and DAFT-2)",
    "PSI-20": "Burning Rate Emulator (BRE) experiment of the Advanced Combustion via Microgravity Experiments (ACME)",
    "PSI-159": "ACME's Cool Flames Investigation with Gases (CFI-G)",
    "PSI-22": "ACME's Electric-Field Effects on Laminar Diffusion Flames (E-FIELD Flames)",
    "PSI-107": "Smoke Point In Co-flow Experiment (SPICE)",
    "PSI-106": "Structure & Liftoff In Combustion Experiment (SLICE)",
}

# Conflicts and caveats to keep visible (02_data_inventory §2c and checks in this module). Both values stay.
EXTRA_FLAGS: dict[str, tuple[str, ...]] = {
    "PSI-98": ("conflict: SIBAL thickness printed '0.37' under '(cm)' here, '037 mm' in PSI-99, '.33 cm' in PSI-100; "
               "unit not resolved (02_data_inventory §2c)",
               "conflict: Length 40.6 / Width 94 cm here vs Length 94 / Width 40.6 cm in PSI-100 (02_data_inventory §2c)"),
    "PSI-99": ("conflict: SIBAL thickness printed '037 mm' here vs '0.37' (cm) in PSI-98 and '.33 cm' in PSI-100 "
               "(02_data_inventory §2c)",
               "header: two outcome columns are printed as '?-g Burn Length' / '?-g Spread Length' (a character was "
               "lost in the PSI CSV); kept as printed"),
    "PSI-100": ("conflict: SIBAL thickness printed '.33 cm' here vs '0.37' (cm) in PSI-98 and '037 mm' in PSI-99 "
                "(02_data_inventory §2c)",
                "conflict: Length 94 / Width 40.6 cm here vs Length 40.6 / Width 94 cm in PSI-98 (02_data_inventory §2c)"),
    "PSI-25": ("people: the PSI record lists all five contacts as Co-I and no PI role; the experimental table has a "
               "per-test 'PI' column instead (02_data_inventory §2c)",
               "people: a contact surname is spelled differently in the PSI record and in the table's 'PI' column; "
               "both kept as printed",
               "outcomes: there is no outcome column; outcome words appear as free text inside 'Fan display'/"
               "'Air display' cells (parsed by the BASS-II adapter, not here)"),
    "PSI-39": ("people: the ISS Space Station Research Explorer lists a different PI than the PSI record; the PSI "
               "record is used (02_data_inventory §2c)",),
    "PSI-69": ("[U] column 'CO initial ambient composition; mole fraction' reaches 0.7; it may be CO2 (02_data_inventory §2c)",
               "[U] 'Burning rate; mm' unit as printed (likely mm^2/s; not verified)"),
    "PSI-21": ("artefact: 'Fuel Bottle' labels CH5...CH14 look like spreadsheet auto-increment of 'CH4' "
               "(02_data_inventory §2a); kept as printed",),
    "PSI-23": ("artefact: 'with N3', 'with N4' ... in 'Atmosphere*'/'Fuel Bottle' look like spreadsheet auto-increment "
               "of 'N2'; kept as printed",),
    "PSI-22": ("no voltage or field-strength column in the PSI experimental table",
               "gravity: partial gravity was mimicked with an electric field (CHALLENGE.md); this is a mimic, not partial-g data"),
    "PSI-68": ("table: one row per fuel giving the test-matrix envelope; per-test data are in the raw archives",),
    "PSI-142": ("table: the experimental table maps 8 datasets to figures in published papers (DOIs)",),
}


# --------------------------------------------------------------------------------------------- PSI record helpers

def _load_api(acc: str) -> dict:
    p = _api_path(acc)
    _verified_sha(p)
    return json.loads(p.read_text(encoding="utf-8"))


def _search_accessions() -> list[str]:
    p = API_DIR / "search_combustion.json"
    _verified_sha(p)
    hits = json.loads(p.read_text(encoding="utf-8"))["hits"]
    return sorted((h["Accession"] for h in hits), key=_acc_num)


def _segments(text: str) -> list[tuple[int, int]]:
    """Sentence-ish spans [start, end) of the raw text: split after [.!?] + whitespace, or at newlines."""
    cuts = [0] + [m.end() for m in re.finditer(r"[.!?]+(?=\s)|\n", text)] + [len(text)]
    spans = []
    for a, b in zip(cuts, cuts[1:]):
        seg = text[a:b]
        if seg.strip():
            lead = len(seg) - len(seg.lstrip())
            spans.append((a + lead, a + len(seg.rstrip())))
    return spans


def excerpt(acc: str, fld: str, text: str) -> Excerpt | None:
    """First run of contiguous sentences (<= 60 words, <= 400 chars) that passes the phrase screen. Verbatim."""
    if not text or not text.strip():
        return None
    segs = _segments(text)
    for i in range(len(segs)):
        start, end = segs[i][0], None
        for j in range(i, len(segs)):
            cand = _ws(text[start:segs[j][1]])
            if screen_hits(cand, attributed=True):
                break
            if len(cand.split()) > EXCERPT_WORDS or len(cand) > EXCERPT_CHARS:
                break
            end = segs[j][1]
        if end is None and not screen_hits(_ws(text[segs[i][0]:segs[i][1]]), attributed=True):
            # first sentence alone is too long: cut it at a word boundary inside the limits (still a substring)
            words = list(re.finditer(r"\S+", text[segs[i][0]:segs[i][1]]))
            keep = 0
            for k, w in enumerate(words[:EXCERPT_WORDS], 1):
                if len(_ws(text[start:start + w.end()])) <= EXCERPT_CHARS:
                    keep = k
            if keep:
                end = start + words[keep - 1].end()
        if end is not None:
            body = _ws(text[start:end])
            return Excerpt(text=body, prov=[_api_prov(acc, fld, body, (start, end))])
    return None


# Gate 2: mechanisms named in PSI's own words. A keyword match; the shown sentence is the evidence, so a reader can
# reject a weak match. Order is the display order.
MECHANISMS: tuple[tuple[str, str], ...] = (
    ("radiative_loss", r"\bradiat"),
    ("buoyancy", r"\bbuoyan"),
    ("low_velocity_flow", r"\blow[- ]velocity|\bforced[- ](?:air)?flow|\bconcurrent[- ]flow|\bopposed[- ]flow"),
    ("extinction", r"\bextinction|\bextinguish(?!ment\b)"),   # "Flame Extinguishment (FLEX)" is a name, not a finding
    ("soot", r"\bsoot"),
    ("cool_flames", r"\bcool[- ]flame"),
    ("strain_residence", r"\bresidence time|\bstrain rate|\bstretch rate|\bDamk"),
)
_REFERENCE = re.compile(r"\b[A-Z]\.(?:[A-Z]\.)?,|\bet al\b")   # a citation line names a mechanism, it does not study it
MECH_FIELDS = ("objective", "hypothesis", "approach", "researchImpacts")


def mechanisms(acc: str, inv: dict) -> list[MechanismLink]:
    """First sentence (<= 25 words around the match) per mechanism, searched field by field in MECH_FIELDS order."""
    out: list[MechanismLink] = []
    for name, rx in MECHANISMS:
        for fld in MECH_FIELDS:
            text = inv.get(fld) or ""
            m = next((m for m in re.finditer(rx, text, re.I)
                      if not screen_hits(_quote_around(text, m), attributed=True)
                      and not _REFERENCE.search(_quote_around(text, m))), None)
            if m:
                q = _quote_around(text, m)
                out.append(MechanismLink(mechanism=name, field=fld, quote=Excerpt(text=q, prov=[_api_prov(acc, fld, q)])))
                break
    return out


def _iso(d: str) -> str | None:
    d = (d or "").strip()
    for fmt in ("%m-%d-%Y", "%d-%b-%Y"):
        try:
            return datetime.strptime(d, fmt).date().isoformat()
        except ValueError:
            pass
    return None


def _quote_around(text: str, m: re.Match) -> str:
    """The <= 25-word sentence span around a regex match (verbatim, whitespace collapsed)."""
    for a, b in _segments(text):
        if a <= m.start() < b:
            sent = _ws(text[a:b])
            if len(sent.split()) <= QUOTE_WORDS:
                return sent
            words = list(re.finditer(r"\S+", text[a:b]))
            hit = next(k for k, w in enumerate(words) if a + w.end() > m.start())
            lo = max(0, min(hit - QUOTE_WORDS // 2, len(words) - QUOTE_WORDS))
            return _ws(" ".join(w.group(0) for w in words[lo:lo + QUOTE_WORDS]))
    return _ws(m.group(0))


def _basis(fld: str, value, prov: Provenance) -> str:
    return f"basis:{fld}={value}: {prov.locator} \"{_words(prov.quote)}\""


# --------------------------------------------------------------------------------------------- build

def _tables_for(acc: str, inv: dict) -> list[Path]:
    names = [t.get("file_name") for t in inv.get("experimentalTable") or [] if t.get("file_name")]
    paths = []
    for n in names:
        p = TABLE_DIR / n
        if not p.exists():
            raise RuntimeError(f"{acc}: experimental table {n!r} listed by PSI but not cached in {TABLE_DIR}")
        paths.append(p)
    return paths


def _table_tag(path: Path, n_tables: int) -> str:
    return path.stem.rsplit("_", 1)[-1] + ": " if n_tables > 1 else ""


def _card(acc: str) -> Card:
    inv = _load_api(acc)
    flags: list[str] = []
    tables = _tables_for(acc, inv)

    # conditions ------------------------------------------------------------------------------------------------
    if tables:
        conds = [conditions_from_table(p, flags) for p in tables]
        c = conds[0]
        for other in conds[1:]:
            c = Conditions(o2=_merge(c.o2, other.o2), pressure=_merge(c.pressure, other.pressure),
                           airflow=_merge(c.airflow, other.airflow), gravity=c.gravity)
    else:
        if acc not in NO_TABLE:
            raise RuntimeError(f"{acc}: no experimental table but not in NO_TABLE")
        c = Conditions(o2=_null(NO_TABLE_REASON), pressure=_null(NO_TABLE_REASON), airflow=_null(NO_TABLE_REASON),
                       gravity=_null(GRAVITY_PENDING))
    if acc == "PSI-20":       # psi-harmonize rule: BRE airflow is "still atmosphere" (CHALLENGE.md says so)
        p = _challenge_prov("a study of materials flammability in still atmospheres as a function of material properties")
        c = c.model_copy(update={"airflow": RangeValue(lo=0.0, hi=0.0, unit="cm/s", raw="still atmosphere", prov=[p])})
    ptype = (inv.get("projectType") or "").strip()
    if ptype == "Microgravity Investigation":
        grav = RangeValue(lo=0.0, hi=0.0, unit="g", raw="Microgravity Investigation (µg normalised to 0)",
                          prov=[_api_prov(acc, "projectType", ptype)])
    else:
        grav = _null(f"no flight gravity level: PSI projectType is {ptype!r}" if ptype else "projectType not stated",
                     [_api_prov(acc, "projectType", ptype)] if ptype else None)
    c = c.model_copy(update={"gravity": grav})

    # table-derived fields ----------------------------------------------------------------------------------------
    fuels: list[str] = []
    varied: list[str] = []
    held: list[str] = []
    n_tests: int | None = 0 if tables else None
    outcome_present: bool | None = None if not tables else False
    outcome_names: list[str] = []
    for p in tables:
        t = read_table(p)
        tag = _table_tag(p, len(tables))
        pop = t.populated()
        for fc in t.spec.fuel_cols:
            j = t.col(fc)
            for _i, r in pop:
                v = _ws(r[j])
                if v and v not in fuels:
                    fuels.append(v)
        skip = {_ws(h) for h in t.spec.outcome_cols}
        for j, h in enumerate(t.headers):
            if not h or h in skip or NON_CONDITION.search(h):
                continue
            distinct = {_ws(r[j]) for _i, r in pop if _ws(r[j])}
            if len(distinct) > 1:
                varied.append(f"{tag}{h}")
            elif len(distinct) == 1:
                held.append(f"{tag}{h}")
        if t.spec.rows_are in ("tests", "samples"):
            if n_tests is not None:
                n_tests += len(pop)
            flags.append(f"n_tests: {tag or ''}{len(pop)} rows with >= {t.spec.min_cells} non-empty cells in {p.name}")
        else:
            n_tests = None
            flags.append(f"null:n_tests: rows of {p.name} are {t.spec.rows_are}, not individual tests")
        if t.spec.outcome_cols:
            outcome_present = True
            outcome_names += [f"{tag}{_ws(h)}" for h in t.spec.outcome_cols]
    if outcome_names:
        flags.append("outcome columns: " + "; ".join(outcome_names))

    # people / publications -------------------------------------------------------------------------------------
    people = [Person(name=_ws(" ".join(x for x in (ct.get("firstName"), ct.get("midInitials"), ct.get("lastName")) if x)),
                     roles=list(ct.get("roles") or []), affiliation=(ct.get("affiliation") or "").strip() or None)
              for ct in inv.get("contacts") or []]
    if inv.get("contacts_removed"):
        flags.append(f"people: {inv['contacts_removed']} point-of-contact entr{'y' if inv['contacts_removed'] == 1 else 'ies'} "
                     "omitted at fetch time (contacts are not investigators)")
    pubs, dropped = [], 0
    for pb in inv.get("publications") or []:
        title, authors = _ws(pb.get("title") or ""), _ws(pb.get("authorList") or "")
        if not title:
            continue
        if screen_hits(title) or screen_hits(authors):
            dropped += 1
            continue
        pubs.append(Publication(title=title, authors=authors, doi=(pb.get("doi") or "").strip() or None))
    if dropped:
        flags.append(f"publications: {dropped} title(s) withheld from the card by the published-JSON phrase screen; "
                     f"see data/raw/psi_api/investigations/{acc}.json")

    # curated, cited -----------------------------------------------------------------------------------------------
    phase, where, basis = PHASE[acc]
    if where == "challenge":
        bprov = _challenge_prov(basis)
    elif where == "table":
        hit = None
        for p in tables:
            t = read_table(p)
            for fc in t.spec.fuel_cols:
                j = t.col(fc)
                hit = next(((i, fc) for i, r in enumerate(t.rows, 1) if _ws(basis) in _ws(r[j])), None)
                if hit:
                    bprov = t.prov(hit[0], hit[1], basis)
                    break
            if hit:
                break
        if not hit:
            raise RuntimeError(f"{acc}: fuel_phase basis {basis!r} not found in table fuel columns")
    else:
        src = inv.get(where) or ""
        if _ws(basis) not in _ws(src):
            raise RuntimeError(f"{acc}: fuel_phase basis {basis!r} not in api field {where}")
        bprov = _api_prov(acc, where, basis)
    flags.append(_basis("fuel_phase", phase, bprov))
    if phase == "unknown":
        flags.append(UNKNOWN_FLAG)

    roles: list[str] = []
    if acc in CHALLENGE_ROLE:
        for role, q in CHALLENGE_ROLE[acc]:
            roles.append(role)
            flags.append(_basis("fire_safety_role", role, _challenge_prov(q)))
    else:
        for role, rx in ROLE_KEYWORDS.items():
            for fld in ROLE_FIELDS:
                text = inv.get(fld) or ""
                m = rx.search(text)
                if m:
                    roles.append(role)
                    flags.append(_basis("fire_safety_role", role, _api_prov(acc, fld, _quote_around(text, m))) +
                                 " (keyword rule)")
                    break
    if not roles:
        flags.append("null:fire_safety_role: not stated in the challenge text and no fire-specific keyword in the PSI text")

    named = acc in CHALLENGE_NAMED
    if named:
        flags.append(_basis("challenge_named", True, _challenge_prov(CHALLENGE_NAMED[acc])))

    flags += list(EXTRA_FLAGS.get(acc, ()))
    lic = (inv.get("licenseIdentifier") or "").strip() or None
    if lic is None:
        flags.append("null:license: licence field is blank in the PSI record")
    added = inv.get("added_summary") or {}
    data_volume: dict[str, int] = {}
    if inv.get("totalFileSize") not in (None, ""):
        data_volume["total_bytes"] = int(float(inv["totalFileSize"]))
    if added.get("n_files"):
        data_volume["n_files_listed"] = int(added["n_files"])
        data_volume.update({f"ext_{k}": int(v) for k, v in added.get("by_extension", {}).items()})
    else:
        flags.append("data_volume: the PSI record's current file list is empty; only totalFileSize is available")
    flags += [
        f"null:summary: {PENDING_LLM}",
        f"null:decision_relevance: {PENDING_LLM}",
        "null:key_result: no opened NTRS/paper quote attached in M-CARDS (never written from memory)",
        "null:sensors: not curated yet (needs a cited source)",
    ]

    def opt(k: str) -> str | None:
        v = (inv.get(k) or "").strip()
        return v or None

    return Card(
        id=acc, psi_id=acc, name=_ws(inv.get("title") or acc), acronym=opt("investigationAcronym"),
        source_url=PSI_PAGE.format(acc=acc), hardware=opt("experimentHardware"), platform=opt("flightProgram"),
        research_area=opt("researchArea"), sub_area=opt("subResearchArea"),
        objectives=excerpt(acc, "objective", inv.get("objective") or ""),
        hypothesis=excerpt(acc, "hypothesis", inv.get("hypothesis") or ""),
        approach=excerpt(acc, "approach", inv.get("approach") or ""),
        impacts=excerpt(acc, "researchImpacts", inv.get("researchImpacts") or ""),
        dates={"start": _iso(inv.get("investigationStartDate")), "end": _iso(inv.get("investigationEndDate")),
               "release": _iso(inv.get("releaseDate")), "modified": _iso(inv.get("modifiedDate"))},
        doi=opt("doi"), license=lic, publications=pubs, people=people,
        related=[r.strip() for r in (inv.get("related_glds") or "").split(",") if r.strip()],
        data_volume=data_volume, experimental_tables=[p.name for p in tables], fuels=fuels, fuel_phase=phase,
        conditions=c, variables_varied=varied, held_constant=held, n_tests=n_tests,
        outcome_column_present=outcome_present, sensors=[], fire_safety_role=roles, decision_relevance=None,
        challenge_named=named, key_result=None, mechanisms=mechanisms(acc, inv), summary=[], flags=flags,
    )


def _with_summary(card: Card) -> Card:
    """Merge the cached, cited AI summary (scripts/cache_summaries.ts -> data/clean/card_summaries.json). Every
    citation must point at this card's own record (psi://<id>), and every citation_id must resolve; else no summary."""
    from pipeline.config import CLEAN_DIR
    from pipeline.models import Citation, CitedSentence
    p = CLEAN_DIR / "card_summaries.json"
    if not p.exists():
        return card
    entry = json.loads(p.read_text(encoding="utf-8")).get("summaries", {}).get(card.psi_id)
    if not entry:
        return card
    cits = [Citation(**c) for c in entry["citations"]]
    ids = {c.id for c in cits}
    sents = [CitedSentence(**s) for s in entry["sentences"]]
    own = all(i == f"psi://{card.id}" or i.startswith(f"psi://{card.id}~") for i in ids)
    if not sents or not own or any(i not in ids for s in sents for i in s.citation_ids):
        return card
    flags = [f for f in card.flags if not f.startswith("null:summary")]
    return card.model_copy(update={"summary": sents, "summary_citations": cits, "summary_model": entry.get("model"), "flags": flags})


def build_cards() -> list[Card]:
    accs = _search_accessions()
    if len(accs) != EXPECTED_CARDS:
        raise RuntimeError(f"PSI search cache has {len(accs)} combustion investigations, expected {EXPECTED_CARDS}")
    missing = set(PHASE) ^ set(accs)
    if missing:
        raise RuntimeError(f"curation tables out of sync with the PSI search cache: {sorted(missing)}")
    return [_with_summary(_card(a)) for a in accs]


def input_hashes() -> dict[str, str]:
    paths = [API_DIR / "search_combustion.json", *sorted((API_DIR / "investigations").glob("PSI-*.json")),
             *sorted(TABLE_DIR / n for n in TABLE_SPECS)]
    out = {p.relative_to(ROOT).as_posix(): _verified_sha(p) for p in paths}
    out["docs/CHALLENGE.md"] = _challenge_sha()
    return out


def write_clean(path: Path | None = None) -> Path:
    """data/clean/investigations.json: a schema-validated CardsFile (same content the pipeline publishes)."""
    from pipeline.publish import write_validated
    path = path or CLEAN_DIR / "investigations.json"
    meta = Meta(schema_name="cards_file", schema_version=SCHEMA_VERSION, placeholder=False,
                generated_by=f"pipeline.cards.build@{PIPELINE_VERSION}",
                generated_at=datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
                inputs_sha256=input_hashes())
    return write_validated(path, "cards_file", CardsFile(meta=meta, cards=build_cards()))


def main() -> int:
    p = write_clean()
    print(f"wrote {p.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
