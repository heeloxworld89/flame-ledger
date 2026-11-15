"""M-SENS / M-HERO-A. Reproduce the published-route numbers in DECISION.md (physics_check_numbers.py)."""
from __future__ import annotations

import math

import pytest

from pipeline.hero import ucurve
from pipeline.sensitivity import routes


def test_compensation_factor(sensitivity_cases):
    """M-SENS: 100 * slope_95 * U_b. The fixture values are OUR arithmetic on the printed slope (Table 2 prints 1.9)."""
    for c in sensitivity_cases["compensation_factor"]:
        assert round(routes.compensation_factor_pts(c["slope_95"], c["u_b_cm_s"]), 2) == pytest.approx(c["pts"], abs=0.005)


def test_zero_stretch(sensitivity_cases):
    """M-SENS: K = 1.44 (ICES-2017-370, prints 13.4%) and K = 0.82 (derived by this project from Olson & T'ien Table 1)."""
    for c in sensitivity_cases["zero_stretch"]:
        assert round(routes.zero_stretch_estimate(c["k"]), 2) == pytest.approx(c["o2_pct"], abs=0.005)


def test_stretch():
    """M-HERO-A: stretch a = 1.5 U/r sqrt(r/r0)."""
    assert ucurve.stretch_a(10.0, 0.318) == pytest.approx(1.5 * 10 / 0.318)
    assert ucurve.stretch_a(10.0, 0.635) == pytest.approx(1.5 * 10 / 0.635 * math.sqrt(0.635 / 0.318))


def test_eq61_line():
    """M-HERO-A: Eq. 6.1 analytic line is labelled and cited."""
    line = ucurve.eq61_line()
    assert "6.1" in line.label + line.source and line.points
    y10 = [p.y for p in line.points if abs(p.x - 10) < 1e-9]
    if y10:
        assert y10[0] == pytest.approx(6 * math.exp(-5) + 0.167 + 13.4, abs=1e-6)


def test_build_routes_two_separate_routes(sensitivity_cases):
    """M-SENS: two separate routes, CF slider-driven, zero-stretch K-driven with K = 1.44 not independent."""
    import json
    from pipeline.config import CLEAN_DIR, K_NOT_INDEPENDENT_LABEL
    from pipeline.models import CompensationFactorRoute, ZeroStretchRoute
    quotes = json.loads((CLEAN_DIR / "panel_quotes.json").read_text()) if (CLEAN_DIR / "panel_quotes.json").exists() else {}
    got = [r.root for r in routes.build_routes(quotes)]
    assert [type(r) for r in got] == [CompensationFactorRoute, ZeroStretchRoute]
    cf, zs = got
    assert [m.value for m in cf.input_marks] == [17.0, 20.0, 35.0]
    by_k = {v.k: v for v in zs.k_variants}
    assert by_k[1.44].independent is False and by_k[1.44].independence_label == K_NOT_INDEPENDENT_LABEL
    assert by_k[0.82].independent is True
    for c in sensitivity_cases["zero_stretch"]:
        assert by_k[c["k"]].estimate_o2_pct == pytest.approx(c["o2_pct"], abs=0.005)


# --------------------------------------------------------------------------------------------- PB-0 / PC-1 corrections

def _quotes():
    import json
    from pipeline.config import CLEAN_DIR
    return json.loads((CLEAN_DIR / "panel_quotes.json").read_text(encoding="utf-8"))


def test_zero_stretch_route_ignores_u_b():
    """PB-0: moving the U_b slider range cannot change the zero-stretch output (it reads no U_b)."""
    from pipeline.config import Config
    q = _quotes()
    a = routes.build_zero_stretch_route(q, Config()).model_dump()
    b = routes.build_zero_stretch_route(q, Config(u_b_min_cm_s=20.0, u_b_max_cm_s=35.0, u_b_marks_cm_s=(20.0, 35.0))).model_dump()
    assert a == b


def test_cf_route_printed_vs_derived():
    """Table 2 prints 1.9 (quoted); 0.95 / 1.12 / 1.96 are derived with a transform and never attributed to Table 2."""
    from pipeline.config import CF_TARGET_CONDITION
    cf = routes.build_cf_route(_quotes())
    assert "flat" not in CF_TARGET_CONDITION and "upper" not in CF_TARGET_CONDITION
    assert "5.2 cm by 14.0 cm samples" in CF_TARGET_CONDITION and "one-tailed 95 percent confidence interval" in CF_TARGET_CONDITION
    params = cf.variants[0].parameters
    printed = [p for p in params if p.method == "printed"]
    derived = [p for p in params if p.method == "derived"]
    assert all(p.quote for p in printed) and all(p.transform and p.quote is None for p in derived)
    t2 = [p for p in printed if "Table 2" in p.name and p.unit == "O2 percentage points"]
    assert len(t2) == 1 and t2[0].value == 1.9 and t2[0].quote == "PMMA 0.00022 0.00056 1.9"
    assert sorted(p.value for p in derived) == [0.95, 1.12, 1.96]
    for p in derived:
        assert "Table 2" not in p.source and "derived" in p.name
    u_b = next(p for p in printed if p.name.startswith("U_b, assumed"))
    assert u_b.quote == ("Consequently, given the absence of a common understanding of the relevant velocity, the buoyant "
                         "velocity is considered to be not determined in this paper.")
    blob = cf.model_dump_json()
    assert "1.9 = 1.9" not in blob and "1.96 (Table 2" not in blob


def test_k_variants_labels_and_spread():
    """K = 0.82 is derived by this project (never 'published'), carries the 0.80-0.84 Table 1 spread; K = 1.44 is
    ICES-2017-370 (not independent) and records the Marcum 2016 conflict with both quotes."""
    zs = routes.build_zero_stretch_route(_quotes())
    by_k = {v.k: v for v in zs.k_variants}
    d = by_k[0.82]
    assert "derived by this project from Olson & T'ien 2000 Table 1 (density ratio)" in d.label
    assert "published" not in d.model_dump_json().lower()
    names = {p.name: p for p in d.parameters}
    lo = next(p for n, p in names.items() if n.startswith("K, lowest"))
    hi = next(p for n, p in names.items() if n.startswith("K, highest"))
    assert (lo.value, hi.value) == (0.80, 0.84) and lo.method == hi.method == "derived"
    ests = sorted(p.value for n, p in names.items() if n.startswith("Zero-stretch estimate"))
    assert ests == [round(routes.zero_stretch_estimate(0.84), 2), 13.98, round(routes.zero_stretch_estimate(0.80), 2)]
    assert ests[0] == 13.96 and ests[-1] == 13.99
    c = by_k[1.44]
    assert c.independent is False
    marcum = next(p for p in c.parameters if "Marcum 2016" in p.name)
    assert marcum.value == 1.4 and "ab=78 s-1" in marcum.note and "16.5 cm/s" in marcum.note and "estimated to be 1.44" in marcum.note
    assert any(p.method == "printed" and p.value == 13.4 and "13.4% O2" in p.quote for p in c.parameters)
    assert zs.observed is not None and zs.observed.value == 13.5 and zs.observed.quote


def test_build_rows_six_materials_signs():
    """PC-1: 6 Table 2 rows, printed names and values, signs only where ICES-2025-392 states them (8.2 psia samples)."""
    from pipeline.sensitivity import compensation
    rows = compensation.build_rows(_quotes())
    got = {r.material: (r.compensation_factor_pts.value, r.centrifuge_sign) for r in rows}
    assert got == {
        "PMMA": (1.9, "lunar_limit_below_cf_extrapolation"),
        "Polycarbonate": (2.3, "lunar_limit_above_1g_data"),
        "Nomex Velcro": (0.32, "lunar_limit_above_1g_data"),
        "P 213": (1.4, "lunar_limit_below_cf_extrapolation"),
        "Beefy-T (flaming)": (0.82, "lunar_limit_below_cf_extrapolation"),
        "Beefy-T (smolder)": (1.8, "unknown"),
    }
    for r in rows:
        assert r.pressure_psia.value == 8.2 and "5.2 cm by 14.0 cm samples" in r.sample_spec
        assert (r.centrifuge_sign == "unknown") == (r.centrifuge_evidence == [])
        for sv in (r.slope_95, r.assumed_u_b_cm_s, r.compensation_factor_pts, r.pressure_psia):
            assert sv.prov and all(p.quote and p.sha256 for p in sv.prov)
        assert r.compensation_factor_pts.prov[0].quote.endswith(f" {r.compensation_factor_pts.value:g}")
        assert "rod" not in r.model_dump_json().lower()


def test_disputed_lower_ignition_failure_is_named_not_skipped():
    """O12: the rules read 'extinction', the CSV keywords and the verified AI read 'ignition failure' (OUTCOME_CONFLICT).
    The Panel A readout keeps O5b as the lowest *classified* ignition failure but must name O12 next to it."""
    import json
    from pipeline.config import PUBLISH_DIR
    m = json.loads((PUBLISH_DIR / "hero_ucurve.json").read_text())["minimum"]
    assert m["lowest_ignition_failure_run_id"] == "O5b"
    note = m["ignition_failure_note"]
    assert note and note.startswith("Lowest ignition failure in the NASA records: run O12, 13.6% O2")
    assert "“no ign at any flow”" in note and "“No sustained flame at any flow”" in note
