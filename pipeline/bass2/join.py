"""M-B2-JOIN. CSV rows x TM Appendix A rows by exact run_id, with confirmation keys and field-level precedence.

CONTRACT (07_data_plan §3)
- join(csv_rows, tm_rows) -> JoinResult: 126 one-to-one pairs; unmatched == ['O20', 'O21', 'O22'] (CSV-only, kept,
  NOT_IN_APPENDIX_A); 0 duplicates; no fuzzy matching.
- Confirmation keys must all agree else JOIN_KEY_CONFLICT and the pair is held for review: case-folded sample_number,
  flow_restrictor, o2_start_pct. gmt_day disagreement on O10 is explained (F8) and logged, not held.
- resolve(field, csv_value, tm_value) -> Resolution: precedence table 07 §3.3 (CSV is the dataset of record for
  identity/conditions; TM observation wins for outcome and limit reading; TM resolves CSV defects like T15 '80122';
  TM null markers never override CSV values; both numeric and different -> CSV used, TM stored as alt). Never averages.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from pipeline.bass2.parse import RawRow
from pipeline.bass2.tm_appendix import TmRow
from pipeline.models import Anomaly

CONFIRMATION_KEYS = ("sample_number_casefold", "flow_restrictor", "o2_start_pct")
EXPECTED_JOINED = 126
EXPECTED_UNMATCHED = ("O20", "O21", "O22")


@dataclass
class JoinResult:
    pairs: list[tuple[RawRow, TmRow | None]] = field(default_factory=list)
    unmatched: list[str] = field(default_factory=list)
    key_conflicts: list[str] = field(default_factory=list)
    anomalies: list[Anomaly] = field(default_factory=list)


@dataclass(frozen=True)
class Resolution:
    value: str | float | None
    source_id: str                 # 'psi25_csv' | 'tm'
    alt: str | float | None
    reason_code: str | None        # anomaly reason code if logged


NULL_MARKER = re.compile(r"^\s*(-{2,}|—+|NA|N/A|none)?\s*$", re.I)
_tmp = [0]


def anomaly(run_id, fld, source_id, locator, raw, code, reason, resolution, severity="affects_field",
            value_used=None, alternatives=None, detected_by="rule:join@v1") -> Anomaly:
    """Anomaly with a temporary id; the record assembler renumbers ids A-0001.. in a stable order."""
    _tmp[0] += 1
    return Anomaly(anomaly_id=f"A-{9000 + _tmp[0]:04d}", adapter="bass2", run_id=run_id, field=fld,
                   source_id=source_id, locator=locator, raw=str(raw), reason_code=code, reason=reason,
                   resolution=resolution, value_used=value_used, alternatives=alternatives or [],
                   severity=severity, detected_by=detected_by)


def _num(x: str | None) -> float | None:
    try:
        return float(str(x).strip())
    except (TypeError, ValueError):
        return None


def _gmt_from_tm(text: str) -> str | None:
    """'7/8/2014 GMT 189' -> '189'; '2/20/14 GMT 2014- 051' -> '51'."""
    m = re.search(r"GMT\s*(?:\d{4}\s*-?\s*)?0*(\d{1,3})\s*$", text or "")
    return m.group(1) if m else None


def join(csv_rows: list[RawRow], tm_rows: list[TmRow]) -> JoinResult:
    """Exact run_id join (no fuzzy matching) + confirmation keys (07 §3.1)."""
    tm_by = {}
    for t in tm_rows:
        if t.run_id in tm_by:
            raise ValueError(f"duplicate TM run id {t.run_id}")
        tm_by[t.run_id] = t
    res = JoinResult()
    seen = set()
    for r in csv_rows:
        t = tm_by.get(r.run_id)
        res.pairs.append((r, t))
        if t is None:
            res.unmatched.append(r.run_id)
            res.anomalies.append(anomaly(r.run_id, "tm_appendix_ref", "psi25_csv", r.locator("Test #"), r.run_id,
                                         "NOT_IN_APPENDIX_A", "run is in the PSI-25 CSV but has no row in TM Appendix A",
                                         "flagged_only"))
            continue
        seen.add(r.run_id)
        checks = {
            "sample_number_casefold": (r.cells["Sample #"].strip().casefold(), t.cells.get("Sample number", "").strip().casefold()),
            "flow_restrictor": (r.cells["Flow restrictor"].strip(), t.cells.get("Flow restrictor", "").strip()),
            "o2_start_pct": (_num(r.cells["Calibrated  initial O2 % by vol "]), _num(t.cells.get("Calibrated initial O2, vol%"))),
        }
        bad = [k for k, (a, b) in checks.items() if a != b]
        if bad:
            res.key_conflicts.append(r.run_id)
            res.anomalies.append(anomaly(r.run_id, ",".join(bad), "tm", t.locator(",".join(bad)),
                                         str({k: checks[k] for k in bad}), "JOIN_KEY_CONFLICT",
                                         "confirmation keys disagree between PSI-25 CSV and TM Appendix A; held for review",
                                         "needs_review", severity="blocks_hero" if r.run_id[0] == "O" else "affects_field"))
        g_tm = _gmt_from_tm(t.cells.get("Actual date (GMT day)", ""))
        g_csv = r.cells["GMT"].strip()
        date_cell = t.cells.get("Actual date (GMT day)")
        if date_cell is None:
            res.anomalies.append(anomaly(r.run_id, "gmt_day", "tm", t.locator("Actual date (GMT day)"), "[blank cell]",
                                         "CSV_TM_VALUE_DIFF", "TM date cell is blank; CSV date and GMT used",
                                         "flagged_only", "cosmetic", value_used=g_csv))
        if g_tm is None:
            pass                                  # TM prints a date without a GMT day: nothing to compare
        elif g_tm != g_csv.lstrip("0"):
            res.anomalies.append(anomaly(r.run_id, "gmt_day", "psi25_csv", r.locator("GMT"), g_csv, "GMT_DATE_CONFLICT",
                                         f"CSV GMT {g_csv} does not match TM GMT {g_tm}", "needs_review",
                                         alternatives=[{"value": g_tm, "basis": "TM Appendix A date cell", "used": False}]))
    extra = sorted(set(tm_by) - seen)
    if extra:
        raise ValueError(f"TM rows with no CSV row: {extra}")
    return res


LIMIT_FIELDS = {"limit_token", "outcome", "observation"}


def resolve(field_name: str, csv_value: str | None, tm_value: str | None) -> Resolution:
    """Field-level precedence (07 §3.3). Never averages."""
    tm_null = tm_value is None or bool(NULL_MARKER.match(tm_value))
    csv_null = csv_value is None or bool(NULL_MARKER.match(csv_value))
    if field_name in LIMIT_FIELDS and not tm_null:
        code = None
        if not csv_null and re.search(r"\bpot\b", csv_value or "", re.I) and re.search(r"\bfan\s*\d", tm_value, re.I):
            code = "SETPOINT_VS_READING"
        return Resolution(tm_value, "tm", None if csv_null else csv_value, code)
    if tm_null and not csv_null:
        return Resolution(csv_value, "psi25_csv", None, None if tm_value is None else "CSV_TM_VALUE_DIFF")
    if csv_null and not tm_null:
        return Resolution(tm_value, "tm", None, "CSV_TM_VALUE_DIFF")
    if csv_null and tm_null:
        return Resolution(None, "psi25_csv", None, None)
    a, b = _num(csv_value), _num(tm_value)
    if a is not None and b is not None:
        return Resolution(csv_value, "psi25_csv", None if a == b else tm_value, None if a == b else "CSV_TM_VALUE_DIFF")
    same = re.sub(r"[\s,]+", " ", csv_value.lower()).strip() == re.sub(r"[\s,]+", " ", tm_value.lower()).strip()
    return Resolution(csv_value, "psi25_csv", None if same else tm_value, None if same else "CSV_TM_VALUE_DIFF")
