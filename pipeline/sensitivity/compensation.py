"""M-SENS. Panel C: ICES-2025-392 Table 2 compensation factors + NASA's published centrifuge signs, per material.

CONTRACT
- build_rows(quotes) -> list[CompensationFactorRow]: one row per material in the quotes file (S2; 6 expected), in
  Table 2 order, with the material name AS PRINTED (`material_as_printed`): "PMMA", "Polycarbonate", "Nomex Velcro",
  "P 213", "Beefy-T (flaming)", "Beefy-T (smolder)". Every number is a SourcedValue whose prov quotes the paper and page.
- compensation_factor_pts is the value Table 2 PRINTS (PMMA 1.9), with the verbatim row quote. Our recomputation from
  the rounded slope (PMMA 100 x 0.00056 x 35 = 1.96) is NOT put here; it lives in Panel B as a 'derived' Parameter.
- sample_spec uses the paper's words ("5.2 cm by 14.0 cm samples"); thickness only where stated (PMMA, 0.8 mm).
- centrifuge_sign only from a quoted source (ICES-2025-392, samples at 8.2 psia: key ices2025_392.centrifuge.<m>.sign
  with non-empty evidence_keys), else 'unknown'. The enum is a physical ordering, not a judgement:
    lunar_limit_below_cf_extrapolation  centrifuge lunar-g O2 limit < (1 g limit - compensation factor)
    lunar_limit_above_1g_data           centrifuge lunar-g O2 limit > 1 g limit
    not_tested | unknown                no centrifuge test for this material | not stated in an opened source
  Beefy-T (smolder) is 'unknown' (the text states no sign). Rod centrifuge results (Fire Safety J. 2024) were not
  opened (paywalled): no rod sign exists here, and rod results are never carried to these samples or to fabrics.
  The UI renders CENTRIFUGE_SIGN_LABEL (CentrifugeOverlay.tsx), never the raw enum.
"""
from __future__ import annotations

from pipeline.models import CompensationFactorRow, SourcedValue
from pipeline.sensitivity.routes import prov

TABLE2_PREFIX = "ices2025_392.table2."
SIGN_ENUM = {"lunar_limit_below_cf_extrapolation", "lunar_limit_above_1g_data", "not_tested", "unknown"}
PTS = "O2 percentage points"


def _materials(quotes: dict) -> list[str]:
    """Material slugs in file (Table 2) order, from keys ices2025_392.table2.<slug>.slope_95."""
    out = []
    for k in quotes:
        if k.startswith(TABLE2_PREFIX) and k.endswith(".slope_95") and "material_as_printed" in quotes[k]:
            out.append(k[len(TABLE2_PREFIX):-len(".slope_95")])     # skips the column-header keys
    return out


def _sv(rec: dict, unit: str, *extra: dict) -> SourcedValue:
    return SourcedValue(value=rec["value"], unit=unit, prov=[prov(rec), *(prov(e) for e in extra)], confidence="high")


def _citation(quotes: dict) -> str:
    s = quotes["_sources"]["ices2025_392"]
    return (f"{', '.join(s['authors'])}. \"{s['title']}\". {s['report']}, {s['venue']}. "
            f"NTRS {s['ntrs_id']}, Table 2 (p. 11). {s['url']}")


def _sign(quotes: dict, slug: str) -> tuple[str, list]:
    rec = quotes.get(f"ices2025_392.centrifuge.{slug}.sign")
    if not rec or rec.get("value") not in SIGN_ENUM or not rec.get("evidence_keys"):
        return "unknown", []
    return rec["value"], [prov(quotes[k]) for k in rec["evidence_keys"]]


def build_rows(quotes: dict) -> list[CompensationFactorRow]:
    size = quotes["ices2025_392.conditions.sample_size"]
    pressure = quotes["ices2025_392.conditions.pressure"]
    u_b = quotes["ices2025_392.u_b.takahashi_35"]
    not_determined = quotes["ices2025_392.buoyant_velocity_not_determined"]
    header_cf = quotes["ices2025_392.table2.header.delta_o2"]
    header_s95 = quotes["ices2025_392.table2.header.slope_95"]
    thickness = quotes.get("ices2025_392.conditions.pmma_thickness")
    citation = _citation(quotes)
    rows = []
    for slug in _materials(quotes):
        s95 = quotes[f"{TABLE2_PREFIX}{slug}.slope_95"]
        cf = quotes[f"{TABLE2_PREFIX}{slug}.delta_o2_at_35"]
        name = s95["material_as_printed"]
        spec = f"{size['quote'].removeprefix('where the ').removesuffix(' were tested.')}, 8.2 psia"   # "5.2 cm by 14.0 cm samples"
        if slug == "pmma" and thickness:
            spec = f"0.8 mm PMMA; {spec}"
        else:
            spec = f"{spec}; thickness not stated"
        sign, evidence = _sign(quotes, slug)
        rows.append(CompensationFactorRow(
            material=name,
            sample_spec=spec,
            slope_95=_sv(s95, "s/cm", header_s95),
            assumed_u_b_cm_s=_sv(u_b, "cm/s", header_cf, not_determined),
            compensation_factor_pts=_sv(cf, PTS, header_cf),
            pressure_psia=_sv(pressure, "psia"),
            centrifuge_sign=sign,
            centrifuge_evidence=evidence,
            citation=citation,
        ))
    return rows
