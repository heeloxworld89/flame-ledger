"""M-B2-REC. Outcome rules and record assembly on known cases (07_data_plan §1.3, §5.1 purposive set)."""
from __future__ import annotations

from pipeline.bass2 import reconcile
from pipeline.tests._marks import wave2


def test_o12_ignition_failure():
    call = reconcile.classify_outcome_rules(None, "pots 1.4   3   0.9   0.7", "no ign at any flow")
    assert call.outcome_class == "ignition_failure"


def test_unstated_is_unknown():
    call = reconcile.classify_outcome_rules(None, "62", "5")
    assert call.outcome_class == "unknown"


def test_p22b_corrupt_o2():
    from pipeline.adapters.bass2 import Bass2Adapter
    a = Bass2Adapter()
    rec = next(r for r in a.records() if r.run_id == "P22b")
    assert rec.o2_end_pct.value is None
    anom = [x for x in a.anomalies() if x.run_id == "P22b" and x.field == "o2_end_pct"]
    assert anom and anom[0].reason_code == "O2_CORRUPT_BLANK_RAW" and anom[0].value_used is None


def test_o8b_limit_point():
    from pipeline.adapters.bass2 import Bass2Adapter
    rec = next(r for r in Bass2Adapter().records() if r.run_id == "O8b")
    blow = [p for p in rec.limit_points if p.branch == "blowoff"]
    assert blow and abs(blow[0].u_at_limit_cm_s.mid - 18.03) <= 0.01
