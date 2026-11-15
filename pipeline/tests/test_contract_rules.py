"""Contract rules added by the Wave 1 step 6 gate review (pass now; they guard the schemas, not features).

Numbers below are TEST FIXTURES that exercise validators (not science, not shipped), except the K values and slider
marks, which are the sourced config constants themselves.
"""
from __future__ import annotations

import re
import typing

import pytest
from pydantic import ValidationError

from pipeline.config import (
    CF_TARGET_CONDITION, DEFAULT, GRAVITY_PRESETS, K_NOT_INDEPENDENT_LABEL, K_VARIANTS, MISSION_PRESETS, SENSITIVITY_CAPTION,
    U_B_MARKS, U_B_SWEEP_NOTE, ZS_LINE_BASIS, ZS_TARGET_CONDITION, Config, GravityPreset, check_ug_label,
)
from pipeline.models import (
    COINCIDENCE_DISCLAIMER, AccuracyReport, ComponentName, Interval, LimitPoint, MinimumReport, MissionPreset,
    Provenance, SensitivityRoute, SourcedValue, StretchRadius, UCurveFile,
)
from pipeline.placeholder import accuracy as ph_accuracy
from pipeline.publish import validate
from pipeline.ranker.rank import DEFAULT_WEIGHTS

SHA = "0" * 64
PROV = Provenance(source_id="test", source_file="test.csv", sha256=SHA, locator="test:row=0", quote="test quote")
AXIS = {"name": "O2", "unit": "vol%", "formula": None, "scale_default": "linear"}


# --------------------------------------------------------------------------------------------- 1. Panel B routes

def _k(k: float, basis: str, independent: bool, label: str | None) -> dict:
    return {"label": "test", "k": k, "basis": basis, "independent": independent, "independence_label": label,
            "parameters": [], "estimate_o2_pct": None}


def _zs(**over) -> dict:
    base = {"route_id": "zero_stretch_extrapolation", "material": "PMMA", "label": "l", "equation": "e",
            "equation_source": "s", "target_condition": ZS_TARGET_CONDITION, "line_basis": ZS_LINE_BASIS,
            "slider_driven": False, "output": AXIS, "line_points": [], "observed": None,
            "reproduced_by": "pipeline.sensitivity.routes", "caption": SENSITIVITY_CAPTION,
            "k_variants": [_k(v.k, v.basis, v.independent, None if v.independent else v.label) for v in K_VARIANTS]}
    return {**base, **over}


def _cf(**over) -> dict:
    base = {"route_id": "compensation_factor", "material": "PMMA", "label": "l", "equation": "e", "equation_source": "s",
            "target_condition": CF_TARGET_CONDITION,
            "input": {"name": "U_b", "unit": "cm/s", "formula": None, "scale_default": "linear"},
            "input_range": [DEFAULT.u_b_min_cm_s, DEFAULT.u_b_max_cm_s],
            "input_marks": [{"value": m.value_cm_s, "label": m.label, "origin": m.origin} for m in U_B_MARKS],
            "sweep_note": U_B_SWEEP_NOTE, "output": AXIS, "variants": [],
            "reproduced_by": "pipeline.sensitivity.routes", "caption": SENSITIVITY_CAPTION}
    return {**base, **over}


def _both_reject(data: dict) -> None:
    with pytest.raises(ValidationError):
        SensitivityRoute.model_validate(data)
    assert validate("sensitivity_route", data) != []


def test_routes_valid_shapes_pass():
    for d in (_cf(), _zs()):
        SensitivityRoute.model_validate(d)
        assert validate("sensitivity_route", d) == []


def test_k_calibrated_on_ug_boundary_is_never_independent():
    _both_reject(_zs(k_variants=[_k(1.44, "calibrated_on_ug_boundary", True, None)]))
    _both_reject(_zs(k_variants=[_k(1.44, "calibrated_on_ug_boundary", False, "not independent")]))


def test_config_k_variants():
    by_k = {v.k: v for v in K_VARIANTS}
    assert by_k[1.44].basis == "calibrated_on_ug_boundary" and by_k[1.44].independent is False
    assert by_k[1.44].label == K_NOT_INDEPENDENT_LABEL == "K calibrated on this µg boundary; not independent"
    assert by_k[0.82].basis == "a_priori_density_ratio" and by_k[0.82].independent is True
    with pytest.raises(ValueError):
        Config(k_candidates=(1.44, 0.5))       # a K without metadata is refused


def test_slider_cannot_drive_zero_stretch_route():
    _both_reject(_zs(input_range=[17.0, 35.0]))
    _both_reject(_zs(input={"name": "U_b", "unit": "cm/s", "formula": None, "scale_default": "linear"}))
    _both_reject(_zs(slider_driven=True))


def test_target_conditions_are_consts():
    assert CF_TARGET_CONDITION == "1g→lunar ΔO2, 5.2 cm by 14.0 cm samples, 8.2 psia, one-tailed 95 percent confidence interval"
    assert ZS_TARGET_CONDITION == "µg PMMA rod minimum, ~1 atm"
    assert "TM Eq. 6.1" in ZS_LINE_BASIS and "not from digitized 1 g data" in ZS_LINE_BASIS
    _both_reject(_cf(target_condition=ZS_TARGET_CONDITION))
    _both_reject(_zs(target_condition=CF_TARGET_CONDITION))
    _both_reject(_zs(line_basis="digitized"))


def test_u_b_marks_labelled_by_origin():
    assert [(m.value_cm_s, m.label, m.origin) for m in U_B_MARKS] == [
        (17.0, "17: rod-tip stretch equivalent (ICES-2017-370)", "M17"),
        (20.0, "20: Hirano", "H74"),
        (35.0, "35: Takahashi via ICES-2025-392", "I25"),
    ]
    assert "not a physical range" in U_B_SWEEP_NOTE
    with pytest.raises(ValidationError):
        SensitivityRoute.model_validate(_cf(input_marks=[{"value": 40.0, "label": "x", "origin": "x"}]))
    with pytest.raises(ValueError):
        Config(u_b_marks_cm_s=(17.0, 25.0))     # an unlabelled mark is refused


# --------------------------------------------------------------------------------------------- 2. disclaimer

def test_coincidence_disclaimer_wording():
    assert "gap between the BASS-II microgravity low-flow minimum and a 1 g upward-burning limit" in COINCIDENCE_DISCLAIMER
    assert "coincidental" in COINCIDENCE_DISCLAIMER
    assert not re.search(r"(?<![\d.])0\s*g\b", COINCIDENCE_DISCLAIMER)


# --------------------------------------------------------------------------------------------- 3. Panel A geometry

def _iv(method: str = "calibrated_same_day", lo: float = 1.0, hi: float = 2.0) -> Interval:
    return Interval(lo=lo, hi=hi, unit="cm/s", method=method)


def _lp(**over) -> dict:
    base = dict(point_id="p1", record_id="bass2:T1", run_id="T1", adapter="bass2", branch="quench", kind="quench_low_flow",
                geometry_class="rod_concurrent_stagnation", u_last_stable_cm_s=_iv(), o2_pct=SourcedValue(value=None, null_reason="test fixture"),
                basis=[PROV])
    return {**base, **over}


R = StretchRadius(r_cm=0.318, r0_cm=0.318, convention="tm_rounded", source="TM p. 67")


def test_stretch_only_for_concurrent_rods_and_needs_r():
    LimitPoint(**_lp(stretch_last_stable_a_per_s=_iv(), stretch_r=R))
    with pytest.raises(ValidationError):
        LimitPoint(**_lp(geometry_class="rod_opposed", stretch_at_limit_a_per_s=_iv(), stretch_r=R))
    with pytest.raises(ValidationError):
        LimitPoint(**_lp(stretch_last_stable_a_per_s=_iv()))           # r used not recorded
    with pytest.raises(ValidationError):
        LimitPoint(**_lp(geometry_class="pmma_anything"))              # enum
    bad = LimitPoint(**_lp(stretch_last_stable_a_per_s=_iv(), stretch_r=R)).model_dump(mode="json")
    bad["geometry_class"] = "rod_opposed"
    assert validate("limit_point", bad) != []                          # JSON Schema enforces it too


def test_bound_below_calibration_flag_matches_intervals():
    LimitPoint(**_lp(u_last_stable_cm_s=_iv("bound_below_calibration", 0.0, 2.0), bound_below_calibration=True))
    with pytest.raises(ValidationError):
        LimitPoint(**_lp(u_last_stable_cm_s=_iv("bound_below_calibration", 0.0, 2.0)))
    with pytest.raises(ValidationError):
        LimitPoint(**_lp(bound_below_calibration=True))


def test_excluded_points_need_a_reason():
    with pytest.raises(ValidationError):
        LimitPoint(**_lp(excluded_from_hero=True))


def _ucurve(points, minimum=None) -> dict:
    meta = {"schema_name": "ucurve_file", "schema_version": "t", "placeholder": True, "placeholder_reason": "test",
            "generated_by": "t", "generated_at": "t", "adapter": "bass2", "dataset_status": None, "config": {}, "inputs_sha256": {}}
    return dict(meta=meta, geometry="rod_concurrent_stagnation", x_axis=AXIS, y_axis=AXIS, points=points, lines=[], bands=[],
                minimum=minimum or MinimumReport())


def test_ucurve_one_geometry_per_file():
    other = LimitPoint(**_lp(point_id="p2", geometry_class="rod_opposed"))
    with pytest.raises(ValidationError):
        UCurveFile(**_ucurve([LimitPoint(**_lp()), other]))
    other_ex = LimitPoint(**_lp(point_id="p2", geometry_class="rod_opposed", excluded_from_hero=True, exclusion_reason="opposed rods: separate panel"))
    UCurveFile(**_ucurve([LimitPoint(**_lp()), other_ex]))


def test_ignition_failure_never_sets_the_minimum():
    ign = LimitPoint(**_lp(point_id="ig", branch="ignition_failure", kind="ignition_failure"))
    with pytest.raises(ValidationError):
        UCurveFile(**_ucurve([ign], MinimumReport(lowest_limit_point_id="ig")))
    UCurveFile(**_ucurve([ign, LimitPoint(**_lp())], MinimumReport(lowest_limit_point_id="p1", lowest_ignition_failure_point_id="ig")))


# --------------------------------------------------------------------------------------------- 5/6. presets, ranker

def test_ranker_components_split_o2_and_pressure():
    names = set(typing.get_args(ComponentName))
    assert {"o2_fraction_overlap", "total_pressure_overlap"} <= names and "atmosphere_overlap" not in names
    assert set(DEFAULT_WEIGHTS) == names


def test_po2_is_derived_and_checked():
    for p in MISSION_PRESETS:
        assert p.po2_psia == round(p.o2_pct / 100 * p.pressure_psia, 4)
    ok = dict(id="lunar", label="Lunar habitat (0.16 g)", o2_pct=34.0, pressure_psia=8.2, po2_psia_derived=2.788, g=0.16,
              microgravity_flow=None, status="sourced", source="s", note="")
    MissionPreset(**ok)
    with pytest.raises(ValidationError):
        MissionPreset(**{**ok, "po2_psia_derived": 3.0})


def test_every_zero_g_preset_names_its_flow():
    for gp in GRAVITY_PRESETS:
        if gp.g == 0:
            assert gp.label in ("µg, quiescent", "µg, forced flow")
    assert {gp.flow for gp in GRAVITY_PRESETS if gp.g == 0} == {"quiescent", "forced_flow"}
    for p in MISSION_PRESETS:
        if p.g == 0:
            assert p.microgravity_flow and ("µg, quiescent" in p.label or "µg, forced flow" in p.label)
    with pytest.raises(ValueError):
        check_ug_label("ISS (0 g)", 0.0, None)
    with pytest.raises(ValueError):
        Config(g_presets=(GravityPreset("orbit", "orbit", 0.0, "buoyant"),))
    with pytest.raises(ValidationError):
        MissionPreset(id="iss", label="ISS cabin (µg)", o2_pct=21.0, pressure_psia=14.7, po2_psia_derived=3.087, g=0.0,
                      microgravity_flow="forced_flow", status="pending_source", source="s", note="")


# --------------------------------------------------------------------------------------------- 9. accuracy badge fields

def test_accuracy_badge_fields_consistent():
    base = ph_accuracy(_meta_acc()).model_dump()
    AccuracyReport.model_validate(base)
    scored = {**base, "n_scored": 10, "n": 10, "micro_accuracy": 0.5, "adjudicated_accuracy": 0.5, "blind_accuracy": 0.4,
              "wilson_ci_low": 0.2, "wilson_ci_high": 0.8}
    AccuracyReport.model_validate(scored)
    for bad in ({"wilson_ci_high": None}, {"wilson_ci_low": 0.6}, {"micro_accuracy": 0.4}, {"n": 9},
                {"wilson_ci_low": None, "wilson_ci_high": None}):
        with pytest.raises(ValidationError):
            AccuracyReport.model_validate({**scored, **bad})


def _meta_acc():
    from pipeline.models import Meta
    return Meta(schema_name="accuracy_report", schema_version="t", placeholder=True, placeholder_reason="test",
                generated_by="t", generated_at="t")
