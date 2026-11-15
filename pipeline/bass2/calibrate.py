"""M-B2-CAL. Flow calibration: air display / pot / fan display -> cm/s Interval, per (GMT day, restrictor). No LLM.

Source: config.SOURCES["fan_cal"] (PSI-25 Fan calibration data.xlsx, sheet 'Fan Calibration data').
Chain (07_data_plan §1.4), every result cites its cells:
 1. air -> cm/s: u = 1.0066 * air (CAL A33); interval +/-0.5 display count (TM printed p. 66 = PDF p. 74, see AIR_RES_QUOTE).
    air 0 -> [0, 0.50].
 2. pot -> fan display: fixed piecewise-linear map POT_TO_FAN (CAL rows 7-13 cols A-B; AA32; BK11).
 3. fan -> air per (block, restrictor): piecewise-linear on that block's (fan, air) nodes; the 0-flow fan-38 point is
    NOT a node (CAL D1).
 4. blocks start at a DATE cell in row 3; exclude the example block A-E (CAL_LABEL_CONFLICT) and GMT 210 0-restrictor
    (CAL_BLOCK_DUPLICATE).
 5. day match on gmt_day (after the O10 fix); two-block days (188, 212) -> pick by video time or union (CAL_BLOCK_AMBIGUOUS).
 6. missing day/restrictor -> union of nearest earlier and later blocks, method calibrated_bracketed_days.
 7. below calibration -> [0, 1.0066 * (air_at_lowest + 0.5)], method bound_below_calibration, confidence low.
 8. errors: air +/-0.5, fan +/-0.25 count; no invented percentages; drift never averaged away.
Hand-computed fixtures: pipeline/tests/fixtures/calibration_cases.json (e.g. O8b fan 78 GMT 177 2R -> 18.03 [17.52, 18.53]).
Never tuned to hit any target (GUARDRAILS #7).

PUBLIC API (reconcile calls these)
- load_blocks(path=None) -> list[CalBlock]: one CalBlock per (sheet block, restrictor run) that has >= 1 air reading,
  plus every excluded run (excluded_reason set, never dropped).
- block_anomalies(blocks) -> list[dict]: one anomaly dict per excluded run (Anomaly fields minus anomaly_id).
- air_to_cms(air) -> Interval.            pot_to_fan(pot) -> float.
- fan_to_cms(fan, gmt_day, restrictor, blocks, *, block_label=None, year=2014, fan_half_count=FAN_HALF_COUNT) -> Interval
- pot_to_cms(pot, gmt_day, restrictor, blocks, *, block_label=None, year=2014) -> Interval
- calibrate_fan(...) / calibrate_pot(...) -> CalResult(interval, calibration_applied: tuple[dict], anomalies: tuple[dict])
  with the same arguments. `calibration_applied` items are 07 §1.3 {block_label, restrictor, cells, n_points}.
  Anomaly dicts carry every pipeline.models.Anomaly field except anomaly_id (reconcile assigns ids, run_id, field).

Implementation choices (each stated, none tuned):
- A pot equal to a calibration row's pot with an air reading is read straight from that row (the measured point);
  other pots go pot -> POT_TO_FAN -> fan nodes. If the mapped fan falls outside the block's fan nodes (row with a
  blank fan cell, e.g. CA32, or the <= 0.5-count map/sheet difference such as 46.5 vs 47), the result is the
  envelope of the two adjacent calibrated rows, mid = None.
- Fan readings carry +/-fan_half_count; the air range is taken over [fan - d, fan + d]. Where fan - d drops below
  the lowest node the union includes the below-calibration bound, so lo = 0 (confidence low). fan + d is capped at
  122 (ReadMe: "Maximum was 122").
- Unions (two-block days, bracketing days) have mid = None: drift is never averaged.
"""
from __future__ import annotations

import csv
import datetime as _dt
import re
from dataclasses import dataclass, field, replace as _replace
from functools import lru_cache
from pathlib import Path

from openpyxl.utils import get_column_letter

from pipeline.config import ROOT, SOURCES
from pipeline.models import Interval, Provenance
from pipeline.provenance.chain import file_sha256

VERSION = "v1"
AIR_TO_CMS = 1.0066       # CAL A33 "*U =1.0066(AIR)"
AIR_HALF_COUNT = 0.5      # TM printed p. 66 (PDF p. 74) "effective resolution of ±0.5 cm/s"; checked in the PDF, not the text layer
FAN_HALF_COUNT = 0.25     # fan display read to 0.5 (07 §1.4 step 8)
FAN_MAX = 122.0           # ReadMe: fan display "Maximum was 122"
FAN_ZERO_FLOW = 38.0      # CAL D1: 3.8 V zero-flow value, not a node
# CAL rows 7-13 cols A-B, AA32, BK11 (07 §1.4 step 2). Asserted cell by cell in test_calibration.py.
POT_TO_FAN: tuple[tuple[float, float], ...] = (
    (0.0, 38.0), (0.5, 42.0), (1.0, 46.5), (1.6, 52.0), (2.0, 55.0), (4.0, 72.0), (6.0, 88.5), (8.0, 105.0), (10.0, 122.0),
)
SHEET = "Fan Calibration data"
A33_QUOTE = "*U =1.0066(AIR)"
AIR_RES_QUOTE = ("its digital display only read out to the units place (no decimals) yielding an effective "
                 "resolution of ±0.5 cm/s")
AIR_RES_LOCATOR = "txt:printed_page=66"
D1_QUOTE = ("Note that the fan turns off at a finite voltage (above 3.8 volts), so it is recommended to not use the "
            "3.8 volts zero flow value.")
_FIRST_DATA_ROW = 7
_DETECTED_BY = f"calibrate.load_blocks@{VERSION}"


@dataclass(frozen=True)
class CalBlock:
    label: str                     # verbatim GMT cell text, e.g. '2014-177', '2014-212- post soot cleaning'
    gmt_day: int | None            # None when label and DATE cell disagree (example block)
    restrictor: int                # 0, 1, 2
    nodes: tuple[tuple[float, float], ...] = field(default_factory=tuple)   # (fan_display, air_display), fan-38 excluded
    cells: str = ""                # A1 range of the whole run (pot:air columns)
    lowest_pot_with_air: float | None = None
    excluded_reason: str | None = None
    # --- additions (defaults keep the original constructor valid)
    year: int | None = None
    column: str = ""               # first column of the sheet block (the DATE label column)
    date_text: str = ""            # DATE cell value as text (e.g. '2014-06-26', '7/31/2014 a.m.')
    order: int = 0                 # left-to-right position of the sheet block (chronological within a day)
    rows: tuple[tuple[int, float | None, float | None, float | None], ...] = field(default_factory=tuple)
    # every row of the run: (sheet_row, pot, fan, air); blanks are None, never dropped
    label_day: int | None = None   # day parsed from the GMT label
    date_day: int | None = None    # day-of-year of the DATE cell

    @property
    def pot_col(self) -> str:
        return _col_shift(self.column, 0)

    @property
    def fan_col(self) -> str:
        return _col_shift(self.column, 1)

    @property
    def air_col(self) -> str:
        return _col_shift(self.column, 2)

    @property
    def node_rows(self) -> tuple[tuple[int, float, float], ...]:
        """(sheet_row, fan, air) for every usable node, ascending fan."""
        out = [(r, f, a) for r, _p, f, a in self.rows if f is not None and a is not None and f != FAN_ZERO_FLOW]
        return tuple(sorted(out, key=lambda t: t[1]))

    @property
    def pot_rows_with_air(self) -> tuple[tuple[int, float, float | None, float], ...]:
        """(sheet_row, pot, fan, air) for rows with a pot and an air reading, excluding the fan-38 zero point."""
        out = [(r, p, f, a) for r, p, f, a in self.rows
               if p is not None and a is not None and f != FAN_ZERO_FLOW]
        return tuple(sorted(out, key=lambda t: t[1]))


@dataclass(frozen=True)
class CalResult:
    interval: Interval
    calibration_applied: tuple[dict, ...] = ()
    anomalies: tuple[dict, ...] = ()


# ----------------------------------------------------------------------------------------------- helpers

def _col_shift(col: str, k: int) -> str:
    from openpyxl.utils import column_index_from_string
    return get_column_letter(column_index_from_string(col) + k) if col else ""


def _num(v) -> float | None:
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    return None


def _fmt(v) -> str:
    if v is None:
        return "(blank)"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


@lru_cache(maxsize=None)
def _verified_sha(source_id: str) -> str:
    """Recompute the source hash and check it against the MANIFEST row (07 §1.1). Refuse on mismatch."""
    rel = SOURCES[source_id][0]
    path = ROOT / rel
    manifest = path.parent / "MANIFEST.csv"
    want = None
    with open(manifest, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["file"] == path.name:
                want = row["sha256"]
    got = file_sha256(path)
    if want is None or got != want:
        raise RuntimeError(f"source hash check failed for {rel}: manifest={want} file={got}")
    return got


def _prov(source_id: str, locator: str, quote: str) -> Provenance:
    quote = " ".join(str(quote).split())
    return Provenance(source_id=source_id, source_file=SOURCES[source_id][0], sha256=_verified_sha(source_id),
                      locator=locator, quote=quote[:400])


def _cal_locator(block_label: str, cells: str) -> str:
    return f"xlsx:sheet={SHEET};block={block_label};cells={cells}"


def _air_provs() -> list[Provenance]:
    return [_prov("fan_cal", _cal_locator("(sheet note)", "A33"), A33_QUOTE),
            _prov("tm_txt", AIR_RES_LOCATOR, AIR_RES_QUOTE)]


def _u(air: float) -> float:
    return AIR_TO_CMS * air


def _anomaly(code: str, reason: str, resolution: str, locator: str, raw: str, *, severity: str = "affects_field",
             detected_by: str = f"calibrate@{VERSION}", value_used=None, alternatives=None) -> dict:
    """Anomaly dict: every pipeline.models.Anomaly field except anomaly_id (assigned by reconcile)."""
    return {"adapter": "bass2", "run_id": None, "field": None, "source_id": "fan_cal", "locator": locator,
            "raw": raw, "reason_code": code, "reason": reason, "resolution": resolution, "value_used": value_used,
            "alternatives": list(alternatives or []), "severity": severity, "detected_by": detected_by,
            "status": "open", "reviewer": None}


# ----------------------------------------------------------------------------------------------- step 4: blocks

def _date_parts(v) -> tuple[int | None, int | None, str]:
    """(year, day_of_year, text) from a DATE cell: Excel date or text such as '7/31/2014 a.m.'."""
    if isinstance(v, _dt.datetime):
        return v.year, v.timetuple().tm_yday, v.date().isoformat()
    if isinstance(v, str):
        m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", v)
        if m:
            d = _dt.date(int(m.group(3)), int(m.group(1)), int(m.group(2)))
            return d.year, d.timetuple().tm_yday, v.strip()
        return None, None, v.strip()
    return None, None, "" if v is None else str(v)


def _read_grid(path: Path) -> tuple[dict[tuple[int, int], object], int]:
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        ws = wb[SHEET]
        grid: dict[tuple[int, int], object] = {}
        max_row = 0
        for r_idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
            for c_idx, v in enumerate(row, start=1):
                if v is not None:
                    grid[(r_idx, c_idx)] = v
                    max_row = max(max_row, r_idx)
        return grid, max_row
    finally:
        wb.close()


def _runs(grid, c: int, max_row: int) -> list[list[tuple[int, object, object, object]]]:
    """Restrictor runs: start at pot == 10 at/below row 7, continue while the row has a numeric pot or fan."""
    runs: list[list[tuple[int, object, object, object]]] = []
    cur: list | None = None
    for r in range(_FIRST_DATA_ROW, max_row + 1):
        pot, fan, air = grid.get((r, c)), grid.get((r, c + 1)), grid.get((r, c + 2))
        if _num(pot) == 10.0 and cur is None:
            cur = []
            runs.append(cur)
        if cur is not None:
            if _num(pot) is None and _num(fan) is None:
                cur = None
                continue
            cur.append((r, pot, fan, air))
    return runs


@lru_cache(maxsize=4)
def _load_blocks_cached(path_str: str) -> tuple[CalBlock, ...]:
    grid, max_row = _read_grid(Path(path_str))
    starts = sorted(c for (r, c), v in grid.items() if r == 3 and v == "DATE")
    out: list[CalBlock] = []
    for order, c in enumerate(starts):
        col = get_column_letter(c)
        label_raw = grid.get((4, c + 1))
        label = " ".join(str(label_raw).split()) if label_raw is not None else ""
        m = re.match(r"^\s*(\d{4})-(\d{1,3})", label)
        label_year, label_day = (int(m.group(1)), int(m.group(2))) if m else (None, None)
        year, date_day, date_text = _date_parts(grid.get((3, c + 1)))
        label_conflict = label_day is None or date_day is None or label_day != date_day or label_year != year
        runs = _runs(grid, c, max_row)
        if len(runs) != 3:
            raise ValueError(f"block {col} '{label}': expected 3 restrictor runs, found {len(runs)}")
        built: list[CalBlock] = []
        for restrictor, run in enumerate(runs):
            for r, pot, fan, air in run:
                for name, v in (("pot", pot), ("fan", fan), ("air", air)):
                    if v is not None and _num(v) is None:
                        raise ValueError(f"non-numeric {name} cell in run row {r} of block {col}: {v!r}")
            rows = tuple((r, _num(p), _num(f), _num(a)) for r, p, f, a in run)
            first, last = rows[0][0], rows[-1][0]
            cells = f"{col}{first}:{_col_shift(col, 2)}{last}"
            blk = CalBlock(label=label, gmt_day=None if label_conflict else date_day, restrictor=restrictor,
                           cells=cells, year=year, column=col, date_text=date_text, order=order, rows=rows,
                           label_day=label_day, date_day=date_day)
            nodes = tuple((f, a) for _r, f, a in blk.node_rows)
            pra = blk.pot_rows_with_air
            reason = None
            if label_conflict:
                reason = (f"CAL_LABEL_CONFLICT: GMT label '{label}' (day {label_day}) does not match DATE cell "
                          f"{_col_shift(col, 1)}3 = {date_text} (day {date_day})")
            blk = _replace(blk, **{"nodes": nodes,
                              "lowest_pot_with_air": pra[0][1] if pra else None, "excluded_reason": reason})
            built.append(blk)
        # Duplicate runs inside one block: identical (pot, air) readings under different restrictors are physically
        # inconsistent. Flag the run with the lower restrictor number (less restriction must give more flow; 07 F11).
        for i, a in enumerate(built):
            for b in built[i + 1:]:
                sa = [(p, x) for _r, p, _f, x in a.pot_rows_with_air]     # fan-38 zero point not compared (D1)
                sb = [(p, x) for _r, p, _f, x in b.pot_rows_with_air]
                if sa and sa == sb and a.excluded_reason is None:
                    built[i] = _replace(a, **{"excluded_reason": (
                        f"CAL_BLOCK_DUPLICATE: {a.restrictor}-restrictor run {a.cells} repeats the air readings of "
                        f"the {b.restrictor}-restrictor run {b.cells} exactly")})
        for blk in built:
            if blk.nodes or blk.pot_rows_with_air or blk.excluded_reason:
                out.append(blk)
    return tuple(out)


def load_blocks(path: Path | None = None) -> list[CalBlock]:
    """Parse every (sheet block, restrictor) run that has an air reading; excluded runs are returned with a reason."""
    p = Path(path) if path is not None else ROOT / SOURCES["fan_cal"][0]
    if path is None:
        _verified_sha("fan_cal")
    return list(_load_blocks_cached(str(p.resolve())))


def _quote_rows(blk: CalBlock, rows: list[int]) -> str:
    by_row = {r: (p, f, a) for r, p, f, a in blk.rows}
    parts = []
    for r in rows:
        p, f, a = by_row[r]
        parts.append(f"{blk.pot_col}{r}={_fmt(p)}; {blk.fan_col}{r}={_fmt(f)}; {blk.air_col}{r}={_fmt(a)}")
    return " | ".join(parts)


def block_anomalies(blocks: list[CalBlock]) -> list[dict]:
    """One anomaly dict per excluded run. Never silently dropped (07 §1.4 step 4)."""
    out = []
    for b in blocks:
        if not b.excluded_reason:
            continue
        code = b.excluded_reason.split(":", 1)[0]
        out.append(_anomaly(code, b.excluded_reason + "; run excluded from every calibration lookup",
                            "flagged_only", _cal_locator(b.label, b.cells),
                            _quote_rows(b, [r for r, *_ in b.rows]), detected_by=_DETECTED_BY))
    return out


# ----------------------------------------------------------------------------------------------- steps 1-2

def air_to_cms(air: float) -> Interval:
    """Logged air display -> cm/s, +/-0.5 display count. air 0 -> [0, 0.50]."""
    if air is None or air < 0:
        raise ValueError(f"air display must be >= 0, got {air!r}")
    return Interval(lo=_u(max(0.0, air - AIR_HALF_COUNT)), hi=_u(air + AIR_HALF_COUNT), mid=_u(air), unit="cm/s",
                    method="logged_air_display", prov=_air_provs(),
                    transform=f"calibrate.air_to_cms@{VERSION}(air={_fmt(float(air))})", confidence="high")


def _interp(x: float, pts: tuple[tuple[float, float], ...]) -> float:
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 if x1 == x0 else y0 + (x - x0) * (y1 - y0) / (x1 - x0)
    raise ValueError(f"{x} outside [{pts[0][0]}, {pts[-1][0]}]")


def pot_to_fan(pot: float) -> float:
    """Piecewise-linear on POT_TO_FAN; ValueError outside [0, 10]."""
    if pot is None or not (POT_TO_FAN[0][0] <= pot <= POT_TO_FAN[-1][0]):
        raise ValueError(f"pot must be in [0, 10], got {pot!r}")
    return _interp(float(pot), POT_TO_FAN)


# ----------------------------------------------------------------------------------------------- per-block evaluation

@dataclass(frozen=True)
class _Eval:
    lo: float
    hi: float
    mid: float | None
    method: str            # calibrated | bound
    cells: str
    quote: str
    note: str
    low_conf: bool


def _bound(blk: CalBlock, row: int, air: float, why: str) -> _Eval:
    return _Eval(0.0, _u(air + AIR_HALF_COUNT), None, "bound", f"{blk.fan_col}{row}:{blk.air_col}{row}",
                 _quote_rows(blk, [row]), why, True)


def _eval_fan(blk: CalBlock, fan: float, d: float) -> _Eval | None:
    """Fan reading on one block. None when the block cannot speak to this fan value (above its highest node)."""
    nr = blk.node_rows
    if not nr:
        return None
    lowest_row, lowest_fan, lowest_air = nr[0]
    if fan < lowest_fan:
        return _bound(blk, lowest_row, lowest_air, f"fan {_fmt(fan)} < lowest calibrated fan {_fmt(lowest_fan)}")
    if fan > nr[-1][1]:
        return None
    pts = tuple((f, a) for _r, f, a in nr)
    f_lo, f_hi = fan - d, min(fan + d, FAN_MAX, nr[-1][1])
    notes = []
    if fan + d > f_hi:
        notes.append(f"fan+{d} capped at {_fmt(f_hi)}")
    below = f_lo < lowest_fan
    f_eval_lo = max(f_lo, lowest_fan)
    airs = [_interp(f_eval_lo, pts), _interp(f_hi, pts)] + [a for _r, f, a in nr if f_eval_lo < f < f_hi]
    a_min, a_max = min(airs), max(airs)
    lo = 0.0 if below else _u(max(0.0, a_min - AIR_HALF_COUNT))
    hi = _u(a_max + AIR_HALF_COUNT)
    if below:
        notes.append(f"fan-{d} below lowest node {_fmt(lowest_fan)}: union with bound, lo = 0")
        hi = max(hi, _u(lowest_air + AIR_HALF_COUNT))
    # cited rows: from the node at/below f_eval_lo to the node at/above f_hi
    fans = [f for _r, f, _a in nr]
    i0 = max(i for i, f in enumerate(fans) if f <= f_eval_lo)
    i1 = min(i for i, f in enumerate(fans) if f >= f_hi)
    used = sorted({nr[i][0] for i in range(i0, i1 + 1)})
    cells = f"{blk.fan_col}{used[0]}:{blk.air_col}{used[-1]}"
    return _Eval(lo, hi, _u(_interp(fan, pts)), "calibrated", cells, _quote_rows(blk, used),
                 "; ".join(notes), below)


def _eval_pot(blk: CalBlock, pot: float) -> _Eval | None:
    pra = blk.pot_rows_with_air
    if not pra:
        return None
    if pot < pra[0][1]:
        r, p, _f, a = pra[0]
        return _bound(blk, r, a, f"pot {_fmt(pot)} < lowest pot with air {_fmt(p)}")
    for r, p, _f, a in pra:
        if p == pot:      # the measured calibration point itself
            return _Eval(_u(max(0.0, a - AIR_HALF_COUNT)), _u(a + AIR_HALF_COUNT), _u(a), "calibrated",
                         f"{blk.fan_col}{r}:{blk.air_col}{r}", _quote_rows(blk, [r]),
                         f"pot {_fmt(pot)} read directly from row {r}", False)
    if pot > pra[-1][1]:
        return None
    fan = pot_to_fan(pot)
    nr = blk.node_rows
    if nr and nr[0][1] <= fan <= nr[-1][1]:
        ev = _eval_fan(blk, fan, 0.0)
        return _Eval(ev.lo, ev.hi, ev.mid, ev.method, ev.cells, ev.quote,
                     f"pot {_fmt(pot)} -> fan {fan:.4g} (POT_TO_FAN)", ev.low_conf)
    # mapped fan outside the block's fan nodes: envelope of the adjacent calibrated pot rows, no interpolation
    below = max((t for t in pra if t[1] < pot), key=lambda t: t[1])
    above = min((t for t in pra if t[1] > pot), key=lambda t: t[1])
    a_lo, a_hi = min(below[3], above[3]), max(below[3], above[3])
    rows = sorted({below[0], above[0]})
    return _Eval(_u(max(0.0, a_lo - AIR_HALF_COUNT)), _u(a_hi + AIR_HALF_COUNT), None, "calibrated",
                 f"{blk.fan_col}{rows[0]}:{blk.air_col}{rows[-1]}", _quote_rows(blk, rows),
                 f"pot {_fmt(pot)} -> fan {fan:.4g} outside fan nodes; envelope of pot rows {_fmt(below[1])}"
                 f"-{_fmt(above[1])}", False)


# ----------------------------------------------------------------------------------------------- steps 5-8

def _eligible(blocks: list[CalBlock], year: int, restrictor: int) -> list[CalBlock]:
    return [b for b in blocks if not b.excluded_reason and b.year == year and b.restrictor == restrictor
            and b.gmt_day is not None]


def _excluded_hits(blocks: list[CalBlock], year: int, gmt_day: int, restrictor: int) -> list[dict]:
    hits = [b for b in blocks if b.excluded_reason and b.restrictor == restrictor and b.year == year
            and gmt_day in {b.label_day, b.date_day}]
    return block_anomalies(hits)


def _calibrate(kind: str, value: float, gmt_day: int, restrictor: int, blocks: list[CalBlock], *,
               block_label: str | None, year: int, fan_half_count: float) -> CalResult:
    if restrictor not in (0, 1, 2):
        raise ValueError(f"restrictor must be 0, 1 or 2, got {restrictor!r}")
    if kind == "fan":
        if value is None or not (FAN_ZERO_FLOW <= value <= FAN_MAX):
            raise ValueError(f"fan display must be in [38, 122], got {value!r}")
        evaluate = lambda b: _eval_fan(b, float(value), fan_half_count)   # noqa: E731
    else:
        pot_to_fan(value)   # range check
        evaluate = lambda b: _eval_pot(b, float(value))                  # noqa: E731
    elig = _eligible(blocks, year, restrictor)
    anomalies: list[dict] = list(_excluded_hits(blocks, year, gmt_day, restrictor))
    q = f"{kind}={_fmt(float(value))}, GMT {year}-{gmt_day:03d}, {restrictor}R"

    same = [b for b in elig if b.gmt_day == gmt_day]
    if block_label is not None:
        same = [b for b in same if b.label == block_label or b.column == block_label]
        if not same:
            raise ValueError(f"no calibration block '{block_label}' for GMT {gmt_day} {restrictor}R")
    evals = [(b, evaluate(b)) for b in same]
    evals = [(b, e) for b, e in evals if e is not None]
    if evals:
        if len(evals) > 1:
            labels = ", ".join(f"'{b.label}' ({b.date_text}) {e.cells}" for b, e in evals)
            anomalies.append(_anomaly(
                "CAL_BLOCK_AMBIGUOUS", f"{q}: {len(evals)} same-day blocks ({labels}) and no block chosen; "
                "result is the union, mid withheld", "bounded",
                _cal_locator(" + ".join(b.label for b, _ in evals), ", ".join(e.cells for _, e in evals)),
                " || ".join(e.quote for _, e in evals)))
        return _finish(kind, value, evals, "same_day", anomalies, q, fan_half_count)

    # step 6: bracketing days
    has_day = any(b.gmt_day == gmt_day for b in blocks if not b.excluded_reason and b.year == year)
    code = "CAL_RESTRICTOR_MISSING" if has_day else "CAL_DAY_MISSING"
    why = (f"no usable same-day {restrictor}R calibration covering this value" if has_day
           else f"no calibration block for GMT {year}-{gmt_day:03d}")
    earlier = _nearest_side(elig, gmt_day, evaluate, -1)
    later = _nearest_side(elig, gmt_day, evaluate, +1)
    if not earlier or not later:
        anomalies.append(_anomaly(code, f"{q}: {why}; bracketing needs blocks on both sides, found "
                                  f"earlier={'yes' if earlier else 'no'}, later={'yes' if later else 'no'}",
                                  "null_with_reason", _cal_locator("(none)", "(none)"), q))
        iv = Interval(lo=None, hi=None, mid=None, unit="cm/s", method="none",
                      transform=f"calibrate.{kind}_to_cms@{VERSION}({q}) -> no calibration", confidence=None)
        return CalResult(iv, (), tuple(anomalies))
    evals = earlier + later
    anomalies.append(_anomaly(
        code, f"{q}: {why}; union of nearest earlier day {earlier[0][0].gmt_day} and later day "
        f"{later[0][0].gmt_day}", "value_from_alt_source",
        _cal_locator(" + ".join(b.label for b, _ in evals), ", ".join(e.cells for _, e in evals)),
        " || ".join(e.quote for _, e in evals)))
    return _finish(kind, value, evals, "bracketed", anomalies, q, fan_half_count)


def _nearest_side(elig, gmt_day, evaluate, direction):
    days = sorted({b.gmt_day for b in elig if (b.gmt_day - gmt_day) * direction > 0},
                  key=lambda d: abs(d - gmt_day))
    for d in days:
        evs = [(b, evaluate(b)) for b in elig if b.gmt_day == d]
        evs = [(b, e) for b, e in evs if e is not None]
        if evs:
            return evs        # every block on that day (union): two-block days are not resolved here
    return []


def _finish(kind, value, evals, mode, anomalies, q, fan_half_count) -> CalResult:
    lo = min(e.lo for _, e in evals)
    hi = max(e.hi for _, e in evals)
    all_bound = all(e.method == "bound" for _, e in evals)
    any_low = any(e.low_conf for _, e in evals)
    if mode == "bracketed":
        method, conf, mid = "calibrated_bracketed_days", ("low" if any_low else "medium"), None
    elif all_bound:
        method, conf, mid = "bound_below_calibration", "low", None
    else:
        method = "calibrated_same_day"
        conf = "low" if any_low else ("medium" if len(evals) > 1 else "high")
        mid = evals[0][1].mid if len(evals) == 1 else None
    if all_bound:
        for b, e in evals:
            anomalies.append(_anomaly("BELOW_CALIBRATION", f"{q}: {e.note}; u bounded to [0, {e.hi:.2f}] cm/s "
                                      "(lower bound 0: the fan stops at a finite voltage, CAL D1)", "bounded",
                                      _cal_locator(b.label, e.cells), e.quote, value_used=round(e.hi, 4)))
    prov: list[Provenance] = []
    applied = []
    for b, e in evals:
        prov.append(_prov("fan_cal", _cal_locator(b.label, e.cells), e.quote))
        applied.append({"block_label": b.label, "restrictor": b.restrictor, "cells": e.cells,
                        "n_points": len(b.nodes), "method": "bound" if e.method == "bound" else "interpolated",
                        "note": e.note})
    if any(e.method == "bound" for _, e in evals):
        prov.append(_prov("fan_cal", _cal_locator("(sheet note)", "D1"), D1_QUOTE))
    prov.extend(_air_provs())
    blocks_txt = ", ".join(f"'{b.label}' {e.cells}" for b, e in evals)
    extra = f", fan_half_count={fan_half_count}" if kind == "fan" else ""
    transform = f"calibrate.{kind}_to_cms@{VERSION}({q}{extra}; blocks={blocks_txt})"
    iv = Interval(lo=lo, hi=hi, mid=mid, unit="cm/s", method=method, prov=prov, transform=transform, confidence=conf)
    return CalResult(iv, tuple(applied), tuple(anomalies))


def calibrate_fan(fan: float, gmt_day: int, restrictor: int, blocks: list[CalBlock], *, block_label: str | None = None,
                  year: int = 2014, fan_half_count: float = FAN_HALF_COUNT) -> CalResult:
    """Fan display reading -> CalResult (steps 3-8)."""
    return _calibrate("fan", fan, gmt_day, restrictor, blocks, block_label=block_label, year=year,
                      fan_half_count=fan_half_count)


def calibrate_pot(pot: float, gmt_day: int, restrictor: int, blocks: list[CalBlock], *, block_label: str | None = None,
                  year: int = 2014) -> CalResult:
    """Pot setpoint -> CalResult (step 2, then 3-8, or the step-7 bound). A setpoint has no display-reading error."""
    return _calibrate("pot", pot, gmt_day, restrictor, blocks, block_label=block_label, year=year, fan_half_count=0.0)


def fan_to_cms(fan: float, gmt_day: int, restrictor: int, blocks: list[CalBlock], *, block_label: str | None = None,
               year: int = 2014, fan_half_count: float = FAN_HALF_COUNT) -> Interval:
    """Steps 3-8. Use calibrate_fan for the anomalies and calibration_applied block."""
    return calibrate_fan(fan, gmt_day, restrictor, blocks, block_label=block_label, year=year,
                         fan_half_count=fan_half_count).interval


def pot_to_cms(pot: float, gmt_day: int, restrictor: int, blocks: list[CalBlock], *, block_label: str | None = None,
               year: int = 2014) -> Interval:
    """pot -> fan (step 2) -> fan_to_cms, or the below-calibration bound (step 7)."""
    return calibrate_pot(pot, gmt_day, restrictor, blocks, block_label=block_label, year=year).interval
