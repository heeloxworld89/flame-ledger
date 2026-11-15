"""M-FLEX. FlexAdapter parsers, conversions and invariants over PSI-69 (07_data_plan §6)."""
from __future__ import annotations

from collections import Counter
from datetime import date
from decimal import Decimal

import pytest

from pipeline.adapters import flex
from pipeline.adapters.flex import FlexAdapter
from pipeline.models import UCurveFile


@pytest.fixture(scope="module")
def ad():
    return FlexAdapter()


# ---------------------------------------------------------------- parsers

def test_decode_null_marker_is_en_dash():
    assert flex.decode(b"\x96") == flex.NULL_MARKER == "–"


def test_parse_number_kinds():
    assert flex.parse_number("1.69") == (1.69, "number")
    assert flex.parse_number("0") == (0.0, "number")
    assert flex.parse_number("") == (None, "blank")
    assert flex.parse_number("–") == (None, "null_marker")
    assert flex.parse_number("~6", allow_approx=True) == (6.0, "approximate")
    with pytest.raises(ValueError):
        flex.parse_number("~6")                 # approximate only where allowed (burn time)
    for bad in ("n/a", "1.2.3", "-", "1,5"):
        with pytest.raises(ValueError):
            flex.parse_number(bad)


def test_parse_date_both_formats():
    assert flex.parse_date("3/5/2009") == (date(2009, 3, 5), "M/D/YYYY")
    assert flex.parse_date("11/18/11") == (date(2011, 11, 18), "M/D/YY->20YY")
    with pytest.raises(ValueError):
        flex.parse_date("2009-03-05")


def test_read_table_rejects_changed_header():
    with pytest.raises(ValueError):
        flex.read_table("a,b\n1,2\n")


# ---------------------------------------------------------------- conversions

def test_mole_fraction_to_pct_is_exact():
    assert flex.mole_fraction_to_pct("0.21") == 21.0
    assert flex.mole_fraction_to_pct("0.7") == 70.0
    assert flex.mole_fraction_to_pct("0") == 0.0


def test_pressure_conversions():
    assert flex.mmhg_to_kpa("760") == round(760 * 0.133322, 4) == 101.3247
    assert flex.mmhg_to_psi("760") == round(760 * 0.133322 / 6.894757, 4)
    assert flex.mmhg_to_kpa("757.7") == 101.0181


def test_composition_sum_decimal():
    assert flex.composition_sum(["0.21", "0.79", "0", "0"]) == Decimal("1.00")
    assert abs(flex.composition_sum(["0.13", "0.85", "0", "0"]) - 1) > flex.COMPOSITION_TOL
    assert not abs(flex.composition_sum(["0.2", "0.45", "0.35", "0.01"]) - 1) > flex.COMPOSITION_TOL


# ---------------------------------------------------------------- adapter invariants

def test_row_counts_and_order(ad):
    recs = ad.records()
    assert [r.run_id for r in recs] == [f"flex-{i}" for i in range(1, 275)]
    assert Counter(r.outcome_class for r in recs) == {"extinction": 186, "disruption": 61, "burnout": 27}
    assert Counter(r.material.value for r in recs) == {"methanol": 157, "heptane": 117}
    assert all(r.o2_start_pct.unit == "mol%" and r.o2_end_pct.value is None for r in recs)


def test_limit_points(ad):
    pts = ad.limit_points()
    assert len(pts) == 186 and all(p.branch == "extinction_diameter" and p.geometry_class == "droplet" for p in pts)
    hero = [p for p in pts if not p.excluded_from_hero]
    assert len(hero) == 159
    assert all(p.x_value is not None and p.x_value.prov and p.basis for p in hero)
    excl = [p for p in pts if p.excluded_from_hero]
    assert len(excl) == 27 and all(p.exclusion_reason for p in excl)


def test_anomaly_seed_list(ad):
    a = ad.anomalies()
    ids = {r.run_id for r in ad.records()}
    assert all(x.run_id in ids for x in a if x.run_id)
    assert [x.anomaly_id for x in a] == [f"A-{i:04d}" for i in range(1, len(a) + 1)]
    codes = {(x.run_id, x.reason_code) for x in a}
    for need in [("flex-70", "FLEX_DUPLICATE_IDENTIFIER"), ("flex-73", "FLEX_DUPLICATE_IDENTIFIER"),
                 ("flex-114", "FLEX_ZERO_PRESSURE"), ("flex-223", "FLEX_APPROXIMATE_VALUE"),
                 ("flex-4", "FLEX_EXTINCTION_NO_DEXT")]:
        assert need in codes, need
    assert sorted(x.run_id for x in a if x.reason_code == "FLEX_COMPOSITION_SUM") == \
        sorted(f"flex-{n}" for n in (69, 75, 76, 79, 80, 81))
    assert sum(x.reason_code == "FLEX_EXTINCTION_NO_DEXT" for x in a) == 27
    # every hero exclusion has an anomaly
    excl_runs = {p.run_id for p in ad.limit_points() if p.excluded_from_hero}
    assert excl_runs == {x.run_id for x in a if x.reason_code == "FLEX_EXTINCTION_NO_DEXT"}


def test_nulls_in_required_fields_are_explained(ad):
    named = {(x.run_id, x.field) for x in ad.anomalies()}
    for r in ad.records():
        for f in ("pressure_kpa", "pressure_psi"):
            if getattr(r, f).value is None:
                assert (r.run_id, f) in named, (r.run_id, f)
        assert (None, "o2_end_pct") in named


def test_null_marker_vs_blank_reasons(ad):
    by = {r.run_id: r for r in ad.records()}
    assert by["flex-40"].adapter_fields["d_ext_mm"].null_reason == flex.NULL_DASH
    assert by["flex-40"].adapter_fields["d_ext_mm"].prov[0].quote == "–"
    assert by["flex-4"].adapter_fields["d_ext_mm"].null_reason == flex.NULL_BLANK


def test_receipt(ad):
    rc = ad.receipt("flex:flex-1", "d_ext_mm")
    assert rc.value == 0.89 and rc.unit == "mm"
    assert rc.prov[0].locator == "csv:row=1;col=Visible flame extinction diameter; mm" and rc.prov[0].quote == "0.89"
    rc = ad.receipt("flex:flex-1", "pressure_kpa")
    assert rc.value == 101.0181 and rc.prov[0].quote == "757.7"
    with pytest.raises(KeyError):
        ad.receipt("flex:nope", "d_ext_mm")
    with pytest.raises(KeyError):
        ad.receipt("flex:flex-1", "nope")


def test_accuracy_not_run(ad):
    with pytest.raises(NotImplementedError, match=r"FLEX consistency check \(FX-2\) not run yet"):
        ad.accuracy()


def test_flex_hero_has_no_bass2_lines(ad):
    from pipeline.hero.ucurve import build
    pts, lines, bands, minimum = build(ad)
    assert lines == [] and bands == [] and minimum.target is None
    assert "not tuned" in minimum.finding and "not a flammability limit" in minimum.finding
    x, y = ad.hero_axes()
    meta = {"schema_name": "ucurve_file", "schema_version": "t", "placeholder": False, "generated_by": "t",
            "generated_at": "t", "adapter": "flex"}
    UCurveFile(meta=meta, geometry="droplet", x_axis=x, y_axis=y, points=pts, lines=lines, bands=bands,
               minimum=minimum)
