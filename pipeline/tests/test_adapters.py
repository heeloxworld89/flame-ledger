"""M-ADAPT / M-B2-ADAPTER / M-FLEX. One interface, two implementations, same output schema."""
from __future__ import annotations

import inspect

import pytest

from pipeline.adapters import DataAdapter, get_adapter
from pipeline.adapters.bass2 import Bass2Adapter
from pipeline.adapters.flex import FlexAdapter
from pipeline.publish import validate
from pipeline.tests._marks import wave2

METHODS = ("source_ids", "records", "limit_points", "anomalies", "accuracy", "receipt", "hero_axes")


@pytest.mark.parametrize("cls", [Bass2Adapter, FlexAdapter])
def test_both_adapters_implement_the_one_interface(cls):
    assert issubclass(cls, DataAdapter)
    for m in METHODS:
        assert inspect.signature(getattr(cls, m)) == inspect.signature(getattr(DataAdapter, m)), m


def test_factory_and_unknown_adapter():
    assert isinstance(get_adapter("bass2"), Bass2Adapter)
    assert isinstance(get_adapter("flex"), FlexAdapter)
    with pytest.raises(ValueError):
        get_adapter("nope")


def test_bass2_records_complete_and_valid():
    recs = Bass2Adapter().records()
    assert len(recs) == 129
    assert len({r.run_id for r in recs}) == 129
    for r in recs:
        assert validate("record", r.model_dump(mode="json")) == []


def test_flex_records_complete_and_valid():
    recs = FlexAdapter().records()
    assert len(recs) == 274
    for r in recs:
        assert validate("record", r.model_dump(mode="json")) == []


def test_bass2_anomalies_reference_runs():
    a = Bass2Adapter()
    ids = {r.run_id for r in a.records()}
    anomalies = a.anomalies()
    assert all(x.run_id in ids for x in anomalies if x.run_id)
    codes = {(x.run_id, x.reason_code) for x in anomalies}
    for need in [("P22b", "O2_CORRUPT_BLANK_RAW"), ("F3", "O2_CORRUPT_BLANK_RAW"), ("O10", "GMT_DATE_CONFLICT"),
                 ("T15", "FAN_MERGED_CELL"), ("O20", "NOT_IN_APPENDIX_A"), ("B14", "O2_MISSING")]:
        assert need in codes, need


def test_bass2_nulls_are_explained():
    a = Bass2Adapter()
    by_run = {}
    for x in a.anomalies():
        by_run.setdefault(x.run_id, set()).add(x.field)
    for r in a.records():
        if r.o2_end_pct.value is None:
            assert "o2_end_pct" in by_run.get(r.run_id, set()), r.run_id


def test_bass2_receipt():
    rc = Bass2Adapter().receipt("bass2:O8b", "o2_end_pct")
    assert rc.value == 15.2 and any(p.locator.startswith("csv:row=57;") for p in rc.prov)
    with pytest.raises(KeyError):
        Bass2Adapter().receipt("bass2:NOPE", "o2_end_pct")
