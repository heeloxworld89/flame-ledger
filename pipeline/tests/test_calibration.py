"""M-B2-CAL. Hand-computed fixtures from 07_data_plan §1.4 (calibration_cases.json). Never tuned.

Fan-reading fixtures: the hand calculations in 07 apply only the air +/-0.5 display count. 07 §1.4 step 8 also lists a
fan-display +/-0.25 count, which the calibrator applies by default (FAN_HALF_COUNT). So fan cases are checked twice:
with fan_half_count=0 the code must reproduce the hand calc to 0.01 cm/s; with the default the mid is identical and
the interval strictly contains the hand-calc interval. The discrepancy is reported, not hidden (pending a ruling).
"""
from __future__ import annotations

import json
from pathlib import Path

import openpyxl
import pytest

from pipeline.bass2 import calibrate
from pipeline.config import ROOT, SOURCES
from pipeline.models import Anomaly

FIX = json.loads((Path(__file__).parent / "fixtures" / "calibration_cases.json").read_text())
CASES = FIX["cases"]
TOL = 0.01


@pytest.fixture(scope="module")
def blocks():
    return calibrate.load_blocks()


@pytest.fixture(scope="module")
def sheet():
    wb = openpyxl.load_workbook(ROOT / SOURCES["fan_cal"][0], read_only=False, data_only=True)
    yield wb[calibrate.SHEET]
    wb.close()


def test_pot_to_fan_table_is_monotone():
    pots = [p for p, _ in calibrate.POT_TO_FAN]
    fans = [f for _, f in calibrate.POT_TO_FAN]
    assert pots == sorted(pots) and fans == sorted(fans) and pots[0] == 0 and pots[-1] == 10


def test_pot_to_fan_map_matches_cited_cells(sheet):
    """Closes the TODO: POT_TO_FAN is exactly CAL A7:B13 + AA32:AB32 + BK11:BL11 (07 §1.4 step 2)."""
    cells = [(f"A{r}", f"B{r}") for r in range(7, 14)] + [("AA32", "AB32"), ("BK11", "BL11")]
    from_sheet = sorted((float(sheet[p].value), float(sheet[f].value)) for p, f in cells)
    assert tuple(from_sheet) == calibrate.POT_TO_FAN


def test_pot_to_fan_map_vs_every_block_row(blocks):
    """Every calibration row with a pot and a fan cell sits within 0.5 display count of the fixed map."""
    worst = max(abs(calibrate.pot_to_fan(p) - f) for b in blocks for _r, p, f, _a in b.rows
                if p is not None and f is not None)
    assert worst <= 0.5


def test_pot_to_fan_interpolates_and_rejects_out_of_range():
    assert calibrate.pot_to_fan(0.36) == pytest.approx(38 + 0.36 / 0.5 * 4)
    assert calibrate.pot_to_fan(6.0) == 88.5
    for bad in (-0.1, 10.5):
        with pytest.raises(ValueError):
            calibrate.pot_to_fan(bad)


@pytest.mark.parametrize("case", CASES, ids=[c["case"] for c in CASES])
def test_calibration_case(case, blocks):
    kw = {"fan_half_count": 0.0} if case["kind"] == "fan" else {}
    if case["kind"] == "air":
        iv = calibrate.air_to_cms(case["input"])
    else:
        fn = calibrate.fan_to_cms if case["kind"] == "fan" else calibrate.pot_to_cms
        iv = fn(case["input"], case["gmt_day"], case["restrictor"], blocks, **kw)
    assert iv.method == case["method"]
    assert abs(iv.lo - case["lo"]) <= TOL and abs(iv.hi - case["hi"]) <= TOL
    if case["mid"] is not None:
        assert abs(iv.mid - case["mid"]) <= TOL
    else:
        assert iv.mid is None
    assert iv.prov, "every cm/s cites its calibration cells"
    assert iv.unit == "cm/s" and iv.transform


@pytest.mark.parametrize("case", [c for c in CASES if c["kind"] in ("fan", "pot")], ids=lambda c: c["case"])
def test_calibration_case_cites_fixture_cells(case, blocks):
    """The cells the code used are the cells the hand calc cites, and they appear in the provenance locator."""
    if case["kind"] == "fan":
        res = calibrate.calibrate_fan(case["input"], case["gmt_day"], case["restrictor"], blocks, fan_half_count=0.0)
    else:
        res = calibrate.calibrate_pot(case["input"], case["gmt_day"], case["restrictor"], blocks)
    (applied,) = res.calibration_applied
    assert applied["cells"] == case["cells"]
    assert applied["restrictor"] == case["restrictor"]
    assert any(f"cells={case['cells']}" in p.locator and p.source_id == "fan_cal" for p in res.interval.prov)


@pytest.mark.parametrize("case", [c for c in CASES if c["kind"] == "fan"], ids=lambda c: c["case"])
def test_fan_reading_error_widens_hand_calc(case, blocks):
    """Default (step 8, fan +/-0.25 count): same mid, interval strictly contains the air-only hand calc."""
    iv = calibrate.fan_to_cms(case["input"], case["gmt_day"], case["restrictor"], blocks)
    assert abs(iv.mid - case["mid"]) <= TOL
    assert iv.lo < case["lo"] - TOL / 2 and iv.hi > case["hi"] + TOL / 2


@pytest.mark.parametrize("b", FIX["below_calibration_bounds"], ids=lambda b: f"GMT{b['gmt_day']}-{b['restrictor']}R")
def test_below_calibration_bounds(b, blocks):
    res = calibrate.calibrate_pot(0.1, b["gmt_day"], b["restrictor"], blocks)
    iv = res.interval
    assert iv.method == "bound_below_calibration" and iv.lo == 0.0 and iv.mid is None
    assert abs(iv.hi - b["hi"]) <= TOL and iv.confidence == "low"
    assert [a["reason_code"] for a in res.anomalies] == ["BELOW_CALIBRATION"]
    assert any(p.locator.endswith("cells=D1") for p in iv.prov), "lower bound 0 cites CAL D1"


def test_air_zero_and_negative():
    iv = calibrate.air_to_cms(0)
    assert iv.lo == 0.0 and abs(iv.hi - 0.50) <= TOL and iv.method == "logged_air_display"
    with pytest.raises(ValueError):
        calibrate.air_to_cms(-1)


def test_excluded_blocks(blocks):
    reasons = {b.excluded_reason for b in blocks if b.excluded_reason}
    assert any("CAL_LABEL_CONFLICT" in r for r in reasons) and any("CAL_BLOCK_DUPLICATE" in r for r in reasons)


def test_excluded_blocks_are_exactly_the_expected_runs(blocks):
    excl = {(b.column, b.restrictor, b.excluded_reason.split(":")[0]) for b in blocks if b.excluded_reason}
    assert excl == {("A", 0, "CAL_LABEL_CONFLICT"), ("A", 1, "CAL_LABEL_CONFLICT"), ("A", 2, "CAL_LABEL_CONFLICT"),
                    ("CM", 0, "CAL_BLOCK_DUPLICATE")}


def test_block_anomalies_are_valid_anomaly_records(blocks):
    anoms = calibrate.block_anomalies(blocks)
    assert len(anoms) == 4
    for i, a in enumerate(anoms, 1):
        Anomaly(anomaly_id=f"A-{i:04d}", **a)


def test_block_inventory(blocks):
    """26 sheet blocks besides the example; every block's DATE matches its label; restrictors per 07 F11."""
    cols = {b.column for b in blocks}
    assert len(cols) == 27
    kept = [b for b in blocks if not b.excluded_reason]
    assert all(b.gmt_day == b.label_day == b.date_day and b.year == 2014 for b in kept)
    assert {(b.gmt_day, b.restrictor) for b in kept if b.label.startswith("2014-216")} == {(216, 1)}
    two = {}
    for b in kept:
        two.setdefault(b.gmt_day, set()).add(b.column)
    assert {d for d, c in two.items() if len(c) > 1} == {188, 212}


def test_excluded_duplicate_surfaces_in_result(blocks):
    """GMT 210 0R is never used, and the lookup says so instead of dropping it silently."""
    res = calibrate.calibrate_pot(4.0, 210, 0, blocks)
    codes = [a["reason_code"] for a in res.anomalies]
    assert "CAL_BLOCK_DUPLICATE" in codes
    assert all(c["block_label"] != "2014-210" for c in res.calibration_applied)


def test_example_block_surfaces_on_its_days(blocks):
    for day in (43, 91):
        codes = [a["reason_code"] for a in calibrate.calibrate_pot(4.0, day, 2, blocks).anomalies]
        assert "CAL_LABEL_CONFLICT" in codes


@pytest.mark.parametrize("day,restrictor", [(188, 2), (212, 1)])
def test_two_block_day_ambiguous_union(day, restrictor, blocks):
    res = calibrate.calibrate_pot(4.0, day, restrictor, blocks)
    iv = res.interval
    assert [a["reason_code"] for a in res.anomalies] == ["CAL_BLOCK_AMBIGUOUS"]
    assert len(res.calibration_applied) == 2 and iv.mid is None and iv.method == "calibrated_same_day"
    singles = [calibrate.pot_to_cms(4.0, day, restrictor, blocks, block_label=c["block_label"])
               for c in res.calibration_applied]
    assert iv.lo == min(s.lo for s in singles) and iv.hi == max(s.hi for s in singles)
    assert all(s.mid is not None and s.method == "calibrated_same_day" for s in singles)


def test_missing_day_brackets(blocks):
    """GMT 204 (no block, F12) 2R: union of GMT 203 and GMT 209, mid withheld."""
    res = calibrate.calibrate_pot(4.0, 204, 2, blocks)
    iv = res.interval
    assert iv.method == "calibrated_bracketed_days" and iv.mid is None and iv.confidence == "medium"
    assert [c["block_label"] for c in res.calibration_applied] == ["2014-203", "2014-209"]
    a203 = calibrate.pot_to_cms(4.0, 203, 2, blocks)
    a209 = calibrate.pot_to_cms(4.0, 209, 2, blocks)
    assert iv.lo == min(a203.lo, a209.lo) and iv.hi == max(a203.hi, a209.hi)
    assert [a["reason_code"] for a in res.anomalies] == ["CAL_DAY_MISSING"]


def test_no_calibration_is_null_not_guessed(blocks):
    """2016 tests (O20-O22): no calibration exists; never borrow 2014 days."""
    res = calibrate.calibrate_pot(4.0, 57, 2, blocks, year=2016)
    assert res.interval.method == "none" and res.interval.lo is None and res.interval.hi is None
    assert [a["reason_code"] for a in res.anomalies] == ["CAL_DAY_MISSING"]
    assert res.anomalies[0]["resolution"] == "null_with_reason"


def test_result_anomalies_validate(blocks):
    for res in (calibrate.calibrate_pot(4.0, 204, 2, blocks), calibrate.calibrate_pot(4.0, 188, 2, blocks),
                calibrate.calibrate_pot(0.36, 189, 2, blocks), calibrate.calibrate_pot(4.0, 57, 2, blocks, year=2016)):
        for i, a in enumerate(res.anomalies, 1):
            Anomaly(anomaly_id=f"A-{i:04d}", **a)


def test_fan_range_checked(blocks):
    for bad in (30, 125):
        with pytest.raises(ValueError):
            calibrate.fan_to_cms(bad, 177, 2, blocks)
