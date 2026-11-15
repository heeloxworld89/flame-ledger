"""M-B2-JOIN. 07_data_plan §3 / H10 gate join criterion (§5.6)."""
from __future__ import annotations

from pipeline.bass2 import join, parse, tm_appendix
from pipeline.tests._marks import wave2


def test_join_counts():
    res = join.join(parse.read_csv(), tm_appendix.extract_appendix_a())
    assert sum(1 for _, tm in res.pairs if tm is not None) == join.EXPECTED_JOINED
    assert sorted(res.unmatched) == list(join.EXPECTED_UNMATCHED)
    assert res.key_conflicts == []


def test_precedence_limit_reading():
    r = join.resolve("limit_token", "blowoff fan pot 6.0", "Blowoff fan 78")
    assert r.source_id == "tm" and r.reason_code == "SETPOINT_VS_READING"


def test_precedence_null_marker():
    r = join.resolve("fan_cell", "62", "----")
    assert r.source_id == "psi25_csv" and r.value == "62"
