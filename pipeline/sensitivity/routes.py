"""M-SENS. Panel B: NASA's TWO published 1g->low-g routes, kept apart. Each has its own input and its own target
condition (schema consts); they are never overlaid on one axis, merged, or driven by the same control.
Ported from docs/discovery/scripts/physics_check_numbers.py sections A, D and E (our own discovery script).
Analytic lines only. Corrections from PC-0 (docs/CLAIMS_LEDGER.md, docs/plan/PC0_report.md) override the plan.

PRINTED vs DERIVED (models.Parameter.method)
- 'printed': the number is in the cited source; `quote` is the verbatim panel_quotes.json quote and `source` names the key.
- 'derived': this project's arithmetic; `transform` gives the formula with its inputs. Never attributed to a paper's table.

ROUTE 1: compensation factor (ICES-2025-392)  -> models.CompensationFactorRoute
- Target condition (const config.CF_TARGET_CONDITION), in the paper's words: "5.2 cm by 14.0 cm samples", 8.2 psia,
  "one-tailed 95 percent confidence interval" slope. Not a rod result; never carried to rods.
- Input: the U_b slider, and ONLY this route reads it. Range [config.u_b_min_cm_s, config.u_b_max_cm_s].
  Its quote slot carries the paper's exact sentence (p.10, §III.A): "Consequently, given the absence of a common
  understanding of the relevant velocity, the buoyant velocity is considered to be not determined in this paper."
- Marks (config.U_B_MARKS), labelled by origin, a literature-value sweep (sweep_note const), not a physical range:
    17  rod-tip stretch equivalent (ICES-2017-370; a forced-flow equivalent at the rod tip)
    20  Hirano (as used in TM 6.1.5)
    35  Takahashi via ICES-2025-392
- compensation_factor_pts(slope_95, u_b_cm_s) -> float: 100 * slope_95 * U_b  [the ICES-2025-392 Table 2 form].
  PMMA (printed slope 0.00056 s/cm): 17 -> 0.95, 20 -> 1.12, 35 -> 1.96 points. These are DERIVED (our arithmetic on
  the printed, rounded slope; fixtures/sensitivity_cases.json). Table 2 PRINTS 1.9 for PMMA at 35 cm/s; that value is
  carried separately with its verbatim row quote. The paper never prints 1.96, 1.12 or 0.95.

ROUTE 2: zero-stretch extrapolation (ICES-2017-370 / Marcum 2016, with TM Eq. 6.1)  -> models.ZeroStretchRoute
- Target condition (const): "µg PMMA rod minimum, ~1 atm".
- Input: discrete K variants (config.K_VARIANTS). NOT the slider: the model has no input/input_range fields.
    K = 1.44  ICES-2017-370 (a_b = 80 1/s, 17 cm/s, K 1.44)   independent = false  -> 13.40 % (the paper prints 13.4%)
              label (const): "K calibrated on this µg boundary; not independent". K = 1.44 makes the shift equal the
              80 1/s alignment, so its estimate returns Eq. 6.1's own intercept: circular by construction.
              Marcum 2016 prints 78 1/s, 16.5 cm/s and K = 1.4: shown with both quotes in a note, not used.
    K = 0.82  derived by this project from Olson & T'ien 2000 Table 1 (density ratio), independent = true -> 13.98 %.
              Not printed in any source. K = a sqrt(R/g) over all 8 Table 1 rows gives 0.80 to 0.84, i.e. an estimate
              range computed by zero_stretch_estimate (13.96 to 13.99 %). Never called "published".
- line_basis (const): the implied 1 g line X_1g(a_o) = 13.4 + 0.0167 (a_o + 80) is built from TM Eq. 6.1's linear
  tail and the ICES-2017-370 alignment, NOT from digitized 1 g data. line_points are sampled from that equation only,
  over the extrapolated segment a_o in [-80, 0] 1/s.
- zero_stretch_estimate(k, config) -> float: 13.4 + 0.0167 * (80 - k * sqrt(g0 / r0)).
- observed: the published µg boundary minimum (TM p. 75, approximately 13.5 %), quoted, for comparison only.
  ICES-2017-370's own comparison value (observed 13.6 %) is a printed parameter on the K = 1.44 variant.

BUILDERS
- build_cf_route(quotes, config) -> CompensationFactorRoute: every printed Parameter carries source + verbatim quote from
  data/clean/panel_quotes.json (S2); curve sampled over the slider range; marks from U_B_MARKS.
- build_zero_stretch_route(quotes, config) -> ZeroStretchRoute: one KVariant per config.k_candidates, metadata from
  K_VARIANTS (basis, independent, independence_label), estimate_o2_pct = zero_stretch_estimate(k).
- build_routes(quotes, config) -> list[SensitivityRoute]: [cf, zero_stretch], in that order.
GUARDRAILS #1/#2: never combined with the BASS-II shift; never presented as a forecast.
"""
from __future__ import annotations

import math

from pipeline.config import DEFAULT, K_NOT_INDEPENDENT_LABEL, K_VARIANTS, U_B_MARKS, U_B_SWEEP_NOTE, Config
from pipeline.config import CF_TARGET_CONDITION, ZS_LINE_BASIS, ZS_TARGET_CONDITION
from pipeline.models import (
    Axis, CompensationFactorRoute, CurvePoint, InputMark, KVariant, Parameter, Provenance, RouteVariant, SensitivityRoute,
    ZeroStretchRoute,
)

REPRODUCED_BY = "pipeline.sensitivity.routes"
PTS = "O2 percentage points"

# ICES-2017-370 p.6 (key ices2017_370.a_b): "buoyant stretch rate of ab=80 s-1 is used to align the data with the
# BASS-II boundary". Checked against the quote at build time.
A_B_ALIGN_PER_S = 80.0
# Olson & T'ien Table 1 back-out uses g = 980 cm/s^2, as physics_check_numbers.py section A does (the Table 1 rows
# carry no g; 980 vs 981 moves K by 0.0004).
G_OT00_CM_S2 = 980.0
OT00_TABLE1_KEYS = ("r2_5", "r5", "r20", "r50", "r75_1d", "r75_flamelet", "r100", "r200")
K_DECIMALS = 2          # K values are carried to 2 dp, as K = 0.82 and K = 1.44 are


# --------------------------------------------------------------------------------------------- formulas

def compensation_factor_pts(slope_95: float, u_b_cm_s: float) -> float:
    """ICES-2025-392 Table 2 form: dO2 [O2 percentage points] = 100 * slope_95 [s/cm = O2 mole fraction per cm/s] * U_b [cm/s]."""
    return 100.0 * slope_95 * u_b_cm_s


def buoyant_shift_per_s(k: float, config: Config = DEFAULT) -> float:
    """ICES-2017-370 Eq. 5 at the base rod: a_b = K sqrt(g0 / r0) [1/s], g0 = 981 cm/s^2, r0 = 0.318 cm."""
    return k * math.sqrt(config.g0_cm_s2 / config.r0_cm)


def implied_1g_line(a_o: float, config: Config = DEFAULT) -> float:
    """X_1g(a_o) = c4 + c3 (a_o + 80) [vol% O2]: TM Eq. 6.1 linear tail shifted by the ICES-2017-370 alignment."""
    _, _, c3, c4 = config.eq61
    return c4 + c3 * (a_o + A_B_ALIGN_PER_S)


def zero_stretch_estimate(k: float, config: Config = DEFAULT) -> float:
    """Zero total stretch (a_o + K sqrt(g0/r0) = 0) on the implied 1 g line: 13.4 + 0.0167 (80 - K sqrt(g0/r0)) [vol% O2]."""
    return implied_1g_line(-buoyant_shift_per_s(k, config), config)


def k_from_table1_row(a_per_s: float, radius_cm: float) -> float:
    """Back out K from an Olson & T'ien Table 1 row: a_b = K sqrt(g/R)  =>  K = a sqrt(R/g), g = 980 cm/s^2."""
    return a_per_s * math.sqrt(radius_cm / G_OT00_CM_S2)


# --------------------------------------------------------------------------------------------- quote helpers

def _rec(quotes: dict, key: str) -> dict:
    if key.startswith("_") or key not in quotes:
        raise KeyError(f"panel_quotes.json has no quote key {key!r} (S2); never invent a value")
    return quotes[key]


def _source(rec: dict) -> str:
    return f"{rec['report']} ({rec['source_id']}), {rec['locator']}; key {rec['key']}"


def prov(rec: dict) -> Provenance:
    return Provenance(source_id=rec["source_id"], source_file=rec["source_file"], sha256=rec["sha256"],
                      locator=rec["locator"], quote=rec["quote"])


def printed(quotes: dict, key: str, name: str, unit: str | None = None, *, expect: float | None = None,
            value: float | None = None, note: str | None = None) -> Parameter:
    """A Parameter whose number is printed in the source. `expect` asserts the quote record still carries that value."""
    rec = _rec(quotes, key)
    v = rec["value"] if value is None else value
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        raise ValueError(f"{key}: no scalar value in the quote record")
    if expect is not None and not math.isclose(float(v), expect, rel_tol=0, abs_tol=1e-12):
        raise ValueError(f"{key}: quote value {v} != expected {expect} (data wins: update the code, never the quote)")
    return Parameter(name=name, value=float(v), unit=unit or rec["unit"] or "", source=_source(rec), quote=rec["quote"],
                     method="printed", note=note)


def derived(name: str, value: float, unit: str, transform: str, note: str | None = None) -> Parameter:
    return Parameter(name=name, value=value, unit=unit, source=f"derived by this project ({REPRODUCED_BY})",
                     quote=None, method="derived", transform=transform, note=note)


def _qq(quotes: dict, key: str) -> str:
    """'"<verbatim quote>" (<report> p.<n>, key <key>)' for use inside a note."""
    rec = _rec(quotes, key)
    return f"\"{rec['quote']}\" ({rec['report']} p.{rec['pdf_page']}, key {key})"


# --------------------------------------------------------------------------------------------- route 1

def build_cf_route(quotes: dict, config: Config = DEFAULT) -> CompensationFactorRoute:
    """Route 1, slider-driven (U_b). PMMA, ICES-2025-392 Table 2."""
    slope = printed(quotes, "ices2025_392.table2.pmma.slope_95", "PMMA one-tailed 95 percent confidence interval slope "
                    "(ICES-2025-392 Table 2)", "s/cm", expect=0.00056,
                    note=f"Column header {_qq(quotes, 'ices2025_392.table2.header.slope_95')}. Method: "
                         f"{_qq(quotes, 'ices2025_392.cf_definition.conservative_slope')}. PMMA fit range: "
                         f"{_qq(quotes, 'ices2025_392.fig7.pmma_fit_range')}.")
    s95 = slope.value
    takahashi = _rec(quotes, "ices2025_392.u_b.takahashi_35")
    u_b = printed(quotes, "ices2025_392.buoyant_velocity_not_determined", "U_b, assumed 1 g buoyant velocity (slider input)",
                  "cm/s", value=float(takahashi["value"]),
                  note=f"The quote is the paper's status of this input. The 35 cm/s value: "
                       f"{_qq(quotes, 'ices2025_392.u_b.takahashi_35')}; "
                       f"{_qq(quotes, 'ices2025_392.u_b.conservatively_high')}")
    mark_17 = printed(quotes, "ices2017_370.u_equiv_17", "U_b mark 17 cm/s: rod-tip stretch equivalent", "cm/s", expect=17,
                      note="A forced-flow equivalent of the 80 1/s buoyant stretch at the 0.318 cm rod tip "
                           "(ICES-2017-370), not a buoyant velocity measured for these samples.")
    mark_20 = printed(quotes, "tm.p89.hirano_20", "U_b mark 20 cm/s: Hirano base-of-flame velocity, as used in TM 6.1.5",
                      "cm/s", expect=20)
    table2 = printed(quotes, "ices2025_392.table2.pmma.delta_o2_at_35",
                     "PMMA compensation factor at 35 cm/s, as printed in ICES-2025-392 Table 2", PTS, expect=1.9,
                     note=f"Column header {_qq(quotes, 'ices2025_392.table2.header.delta_o2')}. This is the paper's value.")
    derived_marks = []
    for u in config.u_b_marks_cm_s:
        cf = compensation_factor_pts(s95, u)
        derived_marks.append(derived(
            f"PMMA compensation factor at U_b = {u:g} cm/s (derived)", round(cf, 2), PTS,
            f"compensation_factor_pts: 100 x {s95:g} s/cm x {u:g} cm/s = {cf:.3f}, shown to 2 dp",
            note=("Our arithmetic on the printed (rounded) slope; not printed in ICES-2025-392. Table 2 prints its own "
                  "35 cm/s value (the parameter quoted from Table 2).") if u == 35 else
                 "Our arithmetic on the printed (rounded) slope; ICES-2025-392 gives values only at 35 cm/s."))
    lo, hi = config.u_b_min_cm_s, config.u_b_max_cm_s
    xs = [lo + i for i in range(int(round(hi - lo)) + 1)]
    if xs[-1] != hi:
        xs.append(hi)
    variant = RouteVariant(
        label="PMMA, one-tailed 95 percent confidence interval slope (ICES-2025-392 Table 2); curve = our arithmetic",
        parameters=[slope, u_b, mark_17, mark_20, table2, *derived_marks],
        points=[CurvePoint(x=float(u), y=round(compensation_factor_pts(s95, u), 4)) for u in xs],
    )
    return CompensationFactorRoute(
        route_id="compensation_factor",
        material="PMMA",
        label="Compensation factor vs the undetermined buoyant velocity U_b (ICES-2025-392 method)",
        equation="ΔO2 [O2 percentage points] = 100 × slope_95 [s/cm] × U_b [cm/s]",
        equation_source=("ICES-2025-392 (Urban et al., NTRS 20250002114) §III.A and Table 2 define the factor at "
                         "U_b = 35 cm/s; values at other U_b are derived by this project"),
        target_condition=CF_TARGET_CONDITION,
        input=Axis(name="U_b (assumed 1 g buoyant velocity)", unit="cm/s"),
        input_range=(lo, hi),
        input_marks=[InputMark(value=m.value_cm_s, label=m.label, origin=m.origin)
                     for m in U_B_MARKS if m.value_cm_s in config.u_b_marks_cm_s],
        sweep_note=U_B_SWEEP_NOTE,
        output=Axis(name="Compensation factor ΔO2 (1 g → lunar)", unit=PTS, formula="100 × slope_95 × U_b"),
        variants=[variant],
        reproduced_by=REPRODUCED_BY,
    )


# --------------------------------------------------------------------------------------------- route 2

def _line_parameters(quotes: dict, config: Config) -> list[Parameter]:
    _, _, c3, c4 = config.eq61
    eq = "tm.p75.eq_6_1"
    coeffs = _rec(quotes, eq)["value"]
    return [
        printed(quotes, eq, "TM Eq. 6.1 linear-tail slope", "vol% O2 per 1/s", value=float(coeffs["slope"]), expect=c3),
        printed(quotes, eq, "TM Eq. 6.1 intercept", "vol% O2", value=float(coeffs["intercept"]), expect=c4),
        printed(quotes, "ices2017_370.a_b", "1 g → µg alignment shift a_b (ICES-2017-370)", "1/s", expect=A_B_ALIGN_PER_S),
    ]


def _variant_1_44(quotes: dict, k: float, config: Config) -> list[Parameter]:
    shift = buoyant_shift_per_s(k, config)
    est = zero_stretch_estimate(k, config)
    conflict = ("Source conflict: Marcum 2016 (earlier version) prints "
                f"{_qq(quotes, 'marcum2016.a_b')}, {_qq(quotes, 'marcum2016.u_equiv_16_5')} and "
                f"{_qq(quotes, 'marcum2016.k')}. ICES-2017-370 prints {_qq(quotes, 'ices2017_370.k')}. "
                "This route uses the ICES-2017-370 values (80 1/s, 17 cm/s, K 1.44); the Marcum 2016 values are shown, "
                "not used.")
    return [
        printed(quotes, "ices2017_370.k", "K (ICES-2017-370 Eq. 5)", "dimensionless", expect=k,
                note=f"Fitted from the 80 1/s alignment to the BASS-II boundary: "
                     f"{_qq(quotes, 'ices2017_370.empirical_shift_caveat')}"),
        printed(quotes, "marcum2016.k", "K as printed in Marcum 2016 (not used)", "dimensionless", expect=1.4, note=conflict),
        *_line_parameters(quotes, config),
        derived("Buoyant shift K·sqrt(g0/r0)", round(shift, 2), "1/s",
                f"{k:g} x sqrt({config.g0_cm_s2:g} cm/s^2 / {config.r0_cm:g} cm) = {shift:.3f} 1/s "
                "(g0, r0 as printed with K in ICES-2017-370)"),
        derived("Zero-stretch estimate, K = 1.44 (derived)", round(est, 2), "vol% O2",
                f"zero_stretch_estimate: 13.4 + 0.0167 x (80 - {shift:.3f}) = {est:.4f}, shown to 2 dp",
                note="Circular by construction: K = 1.44 reproduces the 80 1/s alignment, so the estimate returns "
                     "Eq. 6.1's own intercept. The paper's printed value is the next parameter."),
        printed(quotes, "ices2017_370.zero_stretch_13_4", "Zero-stretch estimate as printed in ICES-2017-370", "vol% O2",
                expect=13.4),
        printed(quotes, "ices2017_370.observed_13_6", "Observed BASS-II minimum that ICES-2017-370 compares with",
                "vol% O2", expect=13.6),
    ]


def _variant_density_ratio(quotes: dict, k: float, config: Config) -> list[Parameter]:
    rows = []
    for rk in OT00_TABLE1_KEYS:
        rec = _rec(quotes, f"olson_tien2000.table1.{rk}")
        rows.append((rec, float(rec["value"]), float(rec["radius_cm"])))
    ks = [(round(k_from_table1_row(a, r), K_DECIMALS), k_from_table1_row(a, r), rec) for rec, a, r in rows]
    r25 = next(t for t in ks if t[2]["key"].endswith(".r2_5"))
    if r25[0] != k:
        raise ValueError(f"K from the Olson & T'ien R = 2.5 cm row is {r25[0]}, config says {k}")
    k_lo = min(ks, key=lambda t: t[1])
    k_hi = max(ks, key=lambda t: t[1])
    est = zero_stretch_estimate(k, config)
    est_hi, est_lo = zero_stretch_estimate(k_lo[0], config), zero_stretch_estimate(k_hi[0], config)
    shift = buoyant_shift_per_s(k, config)
    row_list = "; ".join(f"R = {t[2]['quote'].split()[0]} cm: {t[2]['value']:g} x sqrt({t[2]['radius_cm']:g}/980) = {t[1]:.3f}"
                         for t in ks)    # row label as printed: + one-dimensional flame, * flamelets
    form_note = (f"Form: {_qq(quotes, 'olson_tien2000.buoyant_stretch_form')}; "
                 f"{_qq(quotes, 'ices2017_370.k_density_ratio')} K is the coefficient of sqrt(g/R) in either reading.")
    return [
        printed(quotes, "olson_tien2000.table1.r2_5", "Olson & T'ien Table 1, R = 2.5 cm: buoyant stretch a", "1/s",
                expect=16.2),
        derived("K, derived by this project from Olson & T'ien 2000 Table 1 (density ratio)", k, "dimensionless",
                f"K = a sqrt(R/g) = 16.2 x sqrt(2.5 / 980) = {r25[1]:.4f}, carried to {K_DECIMALS} dp "
                "(g = 980 cm/s^2, as in physics_check_numbers.py section A)",
                note="Not printed in any source. K itself is not fitted on the BASS-II boundary, but the Eq. 6.1 intercept "
                     "(13.4) and the 80 1/s alignment it is applied to are, so the estimate is only partly independent. " + form_note),
        derived("K, lowest over Olson & T'ien Table 1 rows (derived)", k_lo[0], "dimensionless",
                f"min over 8 rows of K = a sqrt(R/980): {row_list}",
                note="Assumes one density ratio for every Table 1 row (one-dimensional flames and flamelets alike)."),
        derived("K, highest over Olson & T'ien Table 1 rows (derived)", k_hi[0], "dimensionless",
                "max over the same 8 rows (see the lowest-K transform)"),
        *[printed(quotes, t[2]["key"], f"Olson & T'ien Table 1, R = {t[2]['quote'].split()[0]} cm: buoyant stretch a", "1/s")
          for t in ks if t[2]["key"] in (k_lo[2]["key"], k_hi[2]["key"])],
        *_line_parameters(quotes, config),
        derived("Buoyant shift K·sqrt(g0/r0)", round(shift, 2), "1/s",
                f"{k:g} x sqrt({config.g0_cm_s2:g} cm/s^2 / {config.r0_cm:g} cm) = {shift:.3f} 1/s"),
        derived(f"Zero-stretch estimate, K = {k:g} (derived)", round(est, 2), "vol% O2",
                f"zero_stretch_estimate: 13.4 + 0.0167 x (80 - {shift:.3f}) = {est:.4f}, shown to 2 dp",
                note="Not printed in any source."),
        derived(f"Zero-stretch estimate, K = {k_hi[0]:g} (derived; lowest estimate across the Table 1 K range)", round(est_lo, 2),
                "vol% O2", f"zero_stretch_estimate(K = {k_hi[0]:g}) = {est_lo:.4f}, shown to 2 dp"),
        derived(f"Zero-stretch estimate, K = {k_lo[0]:g} (derived; highest estimate across the Table 1 K range)", round(est_hi, 2),
                "vol% O2", f"zero_stretch_estimate(K = {k_lo[0]:g}) = {est_hi:.4f}, shown to 2 dp"),
    ]


def build_zero_stretch_route(quotes: dict, config: Config = DEFAULT) -> ZeroStretchRoute:
    """Route 2, discrete K variants; K = 1.44 carries independent = false. Reads no U_b (the slider cannot drive it)."""
    specs = {v.k: v for v in K_VARIANTS}
    variants = []
    for k in config.k_candidates:
        spec = specs[k]
        if spec.basis == "calibrated_on_ug_boundary":
            params, label = _variant_1_44(quotes, k, config), f"K = {k:g}, ICES-2017-370 Eq. 5 (80 1/s, 17 cm/s)"
        else:
            params, label = _variant_density_ratio(quotes, k, config), spec.label
        variants.append(KVariant(
            label=label, k=k, basis=spec.basis, independent=spec.independent,
            independence_label=None if spec.independent else K_NOT_INDEPENDENT_LABEL,
            parameters=params, estimate_o2_pct=round(zero_stretch_estimate(k, config), 2)))
    a_o = [-A_B_ALIGN_PER_S + 5.0 * i for i in range(int(A_B_ALIGN_PER_S // 5) + 1)]
    return ZeroStretchRoute(
        route_id="zero_stretch_extrapolation",
        material="PMMA",
        label="Zero-stretch extrapolation of the implied 1 g blowoff line (ICES-2017-370 method)",
        equation="X0 [vol% O2] = 13.4 + 0.0167 × (80 − K·sqrt(g0/r0)),  g0 = 981 cm/s², r0 = 0.318 cm",
        equation_source=("ICES-2017-370 (Marcum, Ferkul, Olson; NTRS 20170006615) Eq. 5 and the 80 1/s alignment, "
                         "with the NASA/TM-20210011385 Eq. 6.1 linear tail; composed in physics_check_numbers.py section D"),
        target_condition=ZS_TARGET_CONDITION,
        line_basis=ZS_LINE_BASIS,
        output=Axis(name="Zero-stretch O2 estimate", unit="vol% O2"),
        k_variants=variants,
        line_points=[CurvePoint(x=x, y=round(implied_1g_line(x, config), 4)) for x in a_o],
        observed=printed(quotes, "tm.p75.minimum_band", "Published µg boundary minimum (TM p. 75), for comparison only",
                         "vol% O2", expect=13.5),
        reproduced_by=REPRODUCED_BY,
    )


def build_routes(quotes: dict, config: Config = DEFAULT) -> list[SensitivityRoute]:
    """[compensation factor (slider), zero-stretch (K variants)], in that order. Never merged."""
    return [SensitivityRoute(build_cf_route(quotes, config)), SensitivityRoute(build_zero_stretch_route(quotes, config))]
