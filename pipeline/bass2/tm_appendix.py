"""M-B2-TM. NASA/TM-20210011385 Appendix A (Tables A.1-A.6) -> per-test cells with locators. Deterministic.

Source: config.SOURCES["tm"] (data/raw/ntrs/TM-20210011385.pdf, sha256 5ffa911f...f770). PDF pages 111-121
(printed 103-113). Use pdfplumber find_tables(); NEVER extract_text() for tables (interleaves columns).
Known quirks (02_open_source §1, 07 §3.2): rotated headers come out reversed -> hard-code column names; map body cells
to columns by x-position; drop all-None filler columns; merge continuation rows (no test number) upward.

CONTRACT
- extract_appendix_a(pdf_path=None) -> list[TmRow]: exactly 126 rows; per table counts == TABLE_COUNTS; every row has a
  non-empty 'Calibrated initial O2' cell. Cell text: newlines collapsed to single spaces (recorded in the manifest).
- write_clean(rows, path=CLEAN_DIR/'tm_appendix_a.json') -> Path.
- Locator per cell: f"pdf:page={pdf_page};printed={printed_page};table=A.{k};row={run_id};col={header}".
"""
from __future__ import annotations

import functools
import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

from pipeline.config import CLEAN_DIR, ROOT, SOURCES

PDF_PAGES = range(111, 122)          # 1-based PDF pages
PRINTED_OFFSET = 8                   # printed = pdf - 8 (111 -> 103)
TABLE_COUNTS = {"B": 22, "F": 4, "P": 27, "M": 20, "O": 24, "T": 29}   # 07 §3.2; sum 126
# TM p. ~102 (text layer line 5164): "Bhattacharjee in Table A.1, Ferkul in Table A.2, Fernandez-Pello in Table A.3,
# Miller in Table A.4, Olson in Table A.5, and T'ien in Table A.6."
TABLE_OF = {"B": "A.1", "F": "A.2", "P": "A.3", "M": "A.4", "O": "A.5", "T": "A.6"}
TID = re.compile(r"[BFMOPT]\d{1,2}[ab]?")


@dataclass(frozen=True)
class TmRow:
    run_id: str
    pdf_page: int
    printed_page: int
    table: str
    cells: dict[str, str] = field(default_factory=dict)

    def locator(self, col: str) -> str:
        return f"pdf:page={self.pdf_page};printed={self.printed_page};table={self.table};row={self.run_id};col={col}"


# Raw header text varies by page: footnote letters (a-h) differ, commas come and go, and fragments of the rotated
# page caption ("TABLE A.5 OLSON...") leak into neighbouring camera headers. Map by prefix to one canonical name.
# Order matters (longer / more specific prefixes first). Unmatched headers are kept raw and reported.
CANON = [
    ("calibrated initial o2", "Calibrated initial O2, vol%"), ("calibrated final o2", "Calibrated final O2, vol%"),
    ("initial o2", "Initial O2, vol%"), ("final o2", "Final O2, vol%"),
    ("initial co2", "Initial CO2, vol%"), ("final co2", "Final CO2, vol%"),
    ("initial co", "Initial CO, ppm"), ("final co", "Final CO, ppm"),
    ("test observations", "Test observations and anomalies"), ("test number", "Test number"),
    ("as-run test number", "As-run test number"), ("add 1 for leap year", "Actual date (GMT day)"),
    ("(video display time)", "Approximate start and end time"), ("sample number", "Sample number"),
    ("material", "Material"), ("igniter", "Igniter"), ("flow restrictor", "Flow restrictor"),
    ("sample distance", "Sample distance (flow configuration)"), ("fan display", "Fan display"),
    ("air display", "Air display"), ("radiometer gain", "Radiometer gain"), ("radiometer display", "Radiometer display"),
    ("gaseous nitrogen", "GN2 pot"), ("gn2 display", "GN2 display"), ("filter", "Filter (Y/N)"),
    ("release mode", "Release mode (CH/CL)"), ("exposure mode", "Exposure mode (M/A)"),
    ("exposure compensation", "Exposure compensation (-#EV)"), ("bracket frames", "Bracket frames"),
    ("(#f/1.0)", "(#F/1.0)"), ("shutter speed", "Shutter speed, s"), ("f stop", "F stop"), ("iso", "ISO"),
    ("shutter hold", "Shutter hold (s/cont)"), ("secure digital", "SD card serial"),
    ("total frames", "Total frames shot"),
]
O2_START = "Calibrated initial O2, vol%"


def canon(header: str) -> str:
    h = header.lower().replace(",", "").strip()
    for prefix, name in CANON:
        if h.startswith(prefix.replace(",", "")):
            return name
    return header


def _txt(page, bbox) -> str:
    return re.sub(r"\s+", " ", (page.crop(bbox).extract_text() or "").replace("\n", " ")).strip()


@functools.lru_cache(maxsize=2)
def _extract_cached(pdf_path: Path | None) -> tuple[TmRow, ...]:
    return tuple(_extract(pdf_path))


def extract_appendix_a(pdf_path: Path | None = None) -> list[TmRow]:
    """Cached per path within a process (the PDF pass takes ~60 s)."""
    return list(_extract_cached(Path(pdf_path) if pdf_path else None))


def _extract(pdf_path: Path | None = None) -> list[TmRow]:
    """pdfplumber find_tables() per page; rotated headers reversed; body cells mapped to headers by x-centre;
    continuation rows (no test number) merged upward. Ported from docs/discovery/scripts/07_data_plan_probe.py."""
    import pdfplumber  # local import: heavy, only the pipeline needs it

    path = Path(pdf_path) if pdf_path else ROOT / SOURCES["tm"][0]
    out: dict[str, dict] = {}
    with pdfplumber.open(path) as pdf:
        for pdf_page in PDF_PAGES:
            page = pdf.pages[pdf_page - 1]
            for tb in page.find_tables():
                hcols = []
                for c in tb.rows[0].cells:
                    if c is None:
                        continue
                    t = _txt(page, c)
                    if t:
                        hcols.append((c[0], c[2], canon(t if t.startswith("Test obs") else t[::-1])))
                cur = None
                for row in tb.rows[1:]:
                    d: dict[str, str] = {}
                    for c in row.cells:
                        if c is None:
                            continue
                        t = _txt(page, c)
                        if not t:
                            continue
                        xc = (c[0] + c[2]) / 2
                        h = next((h for x0, x1, h in hcols if x0 - 1 <= xc <= x1 + 1), f"?x{xc:.0f}")
                        d[h] = (d.get(h, "") + " " + t).strip()
                    tid = next((v for k, v in d.items() if "Test number" in k), "")
                    if TID.fullmatch(tid):
                        if tid in out:
                            raise ValueError(f"duplicate test number {tid} on PDF page {pdf_page}")
                        cur = {"run_id": tid, "pdf_page": pdf_page, "cells": d}
                        out[tid] = cur
                    elif cur is not None:      # continuation line of a multi-line cell
                        for k, v in d.items():
                            cur["cells"][k] = (cur["cells"].get(k, "") + " " + v).strip()
    rows = [TmRow(run_id=r["run_id"], pdf_page=r["pdf_page"], printed_page=r["pdf_page"] - PRINTED_OFFSET,
                  table=TABLE_OF[r["run_id"][0]], cells=r["cells"]) for r in out.values()]
    return rows


def write_clean(rows: list[TmRow], path: Path | None = None) -> Path:
    """Write data/clean/tm_appendix_a.json [{run_id, pdf_page, printed_page, table, cells}]."""
    path = Path(path) if path else CLEAN_DIR / "tm_appendix_a.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"source_id": "tm", "source_path": SOURCES["tm"][0],
               "note": "cell text: newlines collapsed to single spaces; rotated headers reversed; continuation rows merged",
               "rows": [asdict(r) for r in rows]}
    path.write_text(json.dumps(payload, indent=1, ensure_ascii=False))
    return path


if __name__ == "__main__":
    rs = extract_appendix_a()
    print(len(rs), write_clean(rs))
