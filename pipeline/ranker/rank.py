"""M-RANK. Deterministic, inspectable ranking of the 24 cards for a mission preset (mission-ranker skill).

CONTRACT
- features(card, preset) -> dict[ComponentName, Feature]: raw in [0, 1] + a short reason naming the card fields read.
    o2_fraction_overlap     overlap of card conditions.o2 (mole/volume %) with preset.o2_pct (0 if no range; reason says so)
    total_pressure_overlap  overlap of card conditions.pressure with preset.pressure_psia, unit-converted (same rule)
      The two are SEPARATE components: O2 fraction sets flame temperature through the diluent share, total pressure
      sets diffusivity/radiative loss and the flow regime, and the same pO2 can be reached either way (34%/8.2 psia
      vs 21%/14.7 psia differ by ~10% in pO2 but are different flames). pO2 = o2_pct/100 x pressure is shown as a
      DERIVED display value (MissionPreset.po2_psia_derived) and is never a score input (no double counting).
    fuel_class_match     solid > gas emulator / droplet / aerosol for materials selection (curated table, cited)
    flow_regime_match    low-speed forced flow vs quiescent
    fire_safety_role     prevention / detection / suppression coverage
    gravity_relevance    µg data, split µg, quiescent vs µg, forced flow; partial-g has NO PSI data (say so);
                         E-FIELD labelled a mimic
- rank(cards, preset, weights=DEFAULT_WEIGHTS) -> RankResult: score = sum(weight * raw); ties -> psi_id asc.
  Pure function: same inputs -> byte-identical output. No ML, no hidden weights.
- rank_all(cards) -> list[RankResult]: one per config.MISSION_PRESETS, same order.
The UI may reweight using the published `raw` values; it never recomputes `raw`.

IMPLEMENTATION NOTES (X2-1)
- This ranks evidence relevance to a mission preset. It is not a hazard or acceptance rating of any material.
- A card field that is null (or fuel_phase "unknown", or an empty fire_safety_role list) gives raw = 0 with a reason
  that starts with NO_EVIDENCE. That means "the card holds no evidence for this term", never "low risk" and never an
  imputed value. The UI renders these as "no evidence", not as a measured 0.
- Every tolerance and table value below is OUR CHOICE (stated in each reason and adjustable through the weights);
  the facts they act on (card ranges, roles, phases) each carry their own provenance on the card.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from pipeline.config import MISSION_PRESETS, MissionPreset
from pipeline.models import Card, RangeValue, RankResult, RankRow, ScoreComponent

# Equal weights by default: a design choice, shown and adjustable in the UI (not a scientific claim).
# The atmosphere keeps its 0.2 share, split equally between O2 fraction and total pressure.
DEFAULT_WEIGHTS: dict[str, float] = {
    "o2_fraction_overlap": 0.1,
    "total_pressure_overlap": 0.1,
    "fuel_class_match": 0.2,
    "flow_regime_match": 0.2,
    "fire_safety_role": 0.2,
    "gravity_relevance": 0.2,
}
COMPONENTS: tuple[str, ...] = tuple(DEFAULT_WEIGHTS)

NO_EVIDENCE = "No evidence on the card"   # reason prefix the UI keys on (raw = 0 means "nothing to score")
TIE_BREAK = "score desc, then PSI number asc"

# Overlap rule for O2 fraction and total pressure (our choice): raw = 1 when the preset value lies inside the card's
# [lo, hi]; outside, raw falls linearly to 0 when the gap reaches OVERLAP_TOLERANCE x the preset value.
OVERLAP_TOLERANCE = 0.5

# Pressure units the card builder emits, to psia. 1 psi = 6.894757 kPa; 1 atm = 101.325 kPa (exact definitions).
_KPA_PER_PSI = 6.894757
_TO_PSIA = {"psia": 1.0, "psi": 1.0, "kpa": 1.0 / _KPA_PER_PSI, "pa": 0.001 / _KPA_PER_PSI,
            "atm": 101.325 / _KPA_PER_PSI, "bar": 100.0 / _KPA_PER_PSI}
_O2_UNITS = {"%", "vol%", "mol%"}   # mole fraction = volume fraction for an ideal-gas mixture

# fuel_class_match table (values our choice). Basis: docs/CHALLENGE.md line 13, "Prevention is achieved by
# controlling ignition sources and through material selection ... Flammability studies focus on solid materials such
# as fabrics and plastics"; line 46: BRE "burned gaseous fuels" as "a study of materials flammability" (an emulator).
# Droplets (suppression, FLEX) and aerosols (detection, SAME) are credited under fire_safety_role instead.
# Gaseous-fuel flames (ACME, SPICE, SLICE) inform flame physics, not materials selection directly: 0.25, like droplets.
FUEL_CLASS_RAW: dict[str, float] = {"solid": 1.0, "gas_emulator": 0.5, "mixed": 0.5, "gas": 0.25, "droplet": 0.25, "aerosol": 0.25}
FUEL_CLASS_BASIS = "challenge text: material selection centres on solids; BRE burned gaseous fuel as an emulator"

TRIAD = ("prevention", "detection", "suppression")   # CHALLENGE.md line 13: "prevention, detection, and suppression"

# flow_regime_match values (our choice)
FLOW_FORCED_TESTED = 1.0       # µg forced-flow preset: card ran at a non-zero imposed flow
FLOW_QUIESCENT_ONLY = 0.25     # µg forced-flow preset: card ran in still gas only
FLOW_VARIED = 1.0              # partial-g preset: card swept flow (hi > lo), bracketing an undetermined buoyant flow
FLOW_SINGLE = 0.5              # partial-g preset: card ran at one flow condition only
# gravity_relevance values (our choice). CHALLENGE.md line 61: "there is currently no partial-gravity combustion data
# available in PSI"; line 64: "Microgravity and normal-gravity results could bound what occurs at intermediate
# gravity levels"; line 62: E-FIELD "mimicked" partial gravity with an electric field.
G_MATCH = 1.0
G_UG_FOR_PARTIAL = 0.5

LABELS = {
    "o2_fraction_overlap": "O2 fraction", "total_pressure_overlap": "total pressure", "fuel_class_match": "fuel class",
    "flow_regime_match": "flow regime", "fire_safety_role": "fire-safety role", "gravity_relevance": "gravity",
}


@dataclass(frozen=True)
class Feature:
    raw: float
    reason: str
    card_fields: tuple[str, ...]


def _sig(v: float) -> str:
    return f"{v:.4g}"


def _range(r: RangeValue) -> tuple[float, float] | None:
    if r.lo is None and r.hi is None:
        return None
    lo = r.lo if r.lo is not None else r.hi
    hi = r.hi if r.hi is not None else r.lo
    return float(lo), float(hi)


def _flag(card: Card, prefix: str) -> str | None:
    return next((f for f in card.flags if f.startswith(prefix)), None)


def _no_evidence(what: str, why: str | None, fields: tuple[str, ...]) -> Feature:
    return Feature(0.0, f"{NO_EVIDENCE} for {what}: {why or 'field is empty'}", fields)


def _overlap(value: float, lo: float, hi: float) -> tuple[float, float]:
    """(raw, gap) for a preset point against a card interval, OVERLAP_TOLERANCE rule."""
    gap = 0.0 if lo <= value <= hi else min(abs(value - lo), abs(value - hi))
    raw = max(0.0, 1.0 - gap / (OVERLAP_TOLERANCE * value)) if value > 0 else (1.0 if gap == 0 else 0.0)
    return round(raw, 4), gap


def _rule_text() -> str:
    return f"raw = 1 inside; else 1 - gap/({OVERLAP_TOLERANCE:g} x preset), floor 0 (tolerance our choice)"


def _o2(card: Card, preset: MissionPreset) -> Feature:
    f = ("conditions.o2",)
    r = card.conditions.o2
    rng = _range(r)
    if rng is None:
        return _no_evidence("O2 fraction", r.null_reason, f)
    if (r.unit or "").strip().lower() not in _O2_UNITS:
        return _no_evidence("O2 fraction", f"unit {r.unit!r} is not a mole/volume percent", f)
    lo, hi = rng
    raw, gap = _overlap(preset.o2_pct, lo, hi)
    where = "inside" if gap == 0 else f"{_sig(gap)} pts outside"
    return Feature(raw, f"preset {_sig(preset.o2_pct)}% O2 is {where} card range {_sig(lo)}-{_sig(hi)} {r.unit}; "
                        f"{_rule_text()}", f)


def _pressure(card: Card, preset: MissionPreset) -> Feature:
    f = ("conditions.pressure",)
    r = card.conditions.pressure
    rng = _range(r)
    if rng is None:
        return _no_evidence("total pressure", r.null_reason, f)
    k = _TO_PSIA.get((r.unit or "").strip().lower())
    if k is None:
        return _no_evidence("total pressure", f"unit {r.unit!r} has no psia conversion here", f)
    lo, hi = rng[0] * k, rng[1] * k
    raw, gap = _overlap(preset.pressure_psia, lo, hi)
    where = "inside" if gap == 0 else f"{_sig(gap)} psia outside"
    conv = "" if k == 1.0 else f" (= {_sig(rng[0])}-{_sig(rng[1])} {r.unit}; 1 psi = 6.894757 kPa)"
    return Feature(raw, f"preset {_sig(preset.pressure_psia)} psia is {where} card range {_sig(lo)}-{_sig(hi)} psia"
                        f"{conv}; {_rule_text()}", f)


def _fuel(card: Card) -> Feature:
    basis = _flag(card, "basis:fuel_phase=")
    f = ("fuel_phase",) + (("flags[basis:fuel_phase]",) if basis else ())
    if card.fuel_phase not in FUEL_CLASS_RAW:
        note = _flag(card, "fuel_phase:")
        why = f"fuel_phase is '{card.fuel_phase}'" + (f" ({note.split(':', 1)[1].strip()})" if note else "")
        return _no_evidence("fuel class", why, f + (("flags[fuel_phase]",) if note else ()))
    raw = FUEL_CLASS_RAW[card.fuel_phase]
    return Feature(raw, f"fuel_phase '{card.fuel_phase}' -> {raw:g} for materials selection "
                        f"(table our choice; basis {FUEL_CLASS_BASIS})", f)


def _role(card: Card) -> Feature:
    basis = _flag(card, "basis:fire_safety_role=")
    f = ("fire_safety_role",) + (("flags[basis:fire_safety_role]",) if basis else ())
    roles = [r for r in TRIAD if r in card.fire_safety_role]
    if not card.fire_safety_role:
        note = _flag(card, "null:fire_safety_role:")
        why = note.split(":", 2)[2].strip() if note else "no role recorded"
        return _no_evidence("fire-safety role", why, f + (("flags[null:fire_safety_role]",) if note else ()))
    extra = [r for r in card.fire_safety_role if r not in TRIAD]
    raw = round(len(roles) / len(TRIAD), 4)
    return Feature(raw, f"covers {len(roles)} of 3 roles (prevention / detection / suppression): "
                        f"{', '.join(roles) or 'none'}" + (f"; also {', '.join(extra)} (not counted)" if extra else "")
                        + "; raw = roles/3 (our choice)", f)


def _flow(card: Card, preset: MissionPreset) -> Feature:
    f = ("conditions.airflow",)
    r = card.conditions.airflow
    rng = _range(r)
    if rng is None:
        return _no_evidence("flow regime", r.null_reason, f)
    lo, hi = rng
    span = f"{_sig(lo)}-{_sig(hi)} {r.unit or 'cm/s'}" if hi != lo else f"{_sig(lo)} {r.unit or 'cm/s'}"
    if preset.g == 0 and preset.microgravity_flow == "forced_flow":
        if hi > 0:
            return Feature(FLOW_FORCED_TESTED, f"preset is µg, forced flow; card ran imposed flow {span} -> "
                                               f"{FLOW_FORCED_TESTED:g} (our choice)", f)
        return Feature(FLOW_QUIESCENT_ONLY, f"preset is µg, forced flow; card ran still gas only ({span}) -> "
                                            f"{FLOW_QUIESCENT_ONLY:g} (our choice)", f)
    if preset.g == 0:   # µg, quiescent
        raw = 1.0 if lo == 0 else FLOW_QUIESCENT_ONLY
        return Feature(raw, f"preset is µg, quiescent; card flow {span} -> {raw:g} (our choice)", f)
    # partial g: buoyant flow whose velocity ICES-2025-392 calls "not determined"; a flow sweep scores above one condition
    if hi > lo:
        return Feature(FLOW_VARIED, f"ICES-2025-392 p.10: the buoyant velocity \"is considered to be not determined in this paper\"; card swept "
                                    f"flow {span} (a sweep, not one condition) -> {FLOW_VARIED:g} (our choice)", f)
    return Feature(FLOW_SINGLE, f"ICES-2025-392 p.10: the buoyant velocity \"is considered to be not determined in this paper\"; card ran one flow "
                                f"condition ({span}) -> {FLOW_SINGLE:g} (our choice)", f)


def _gravity(card: Card, preset: MissionPreset) -> Feature:
    f = ("conditions.gravity",)
    r = card.conditions.gravity
    rng = _range(r)
    if rng is None:
        return _no_evidence("gravity", r.null_reason, f)
    lo, hi = rng
    mimic = _flag(card, "gravity:")
    if mimic:
        f = f + ("flags[gravity]",)
    card_g = "µg" if hi == 0 else f"{_sig(lo)}-{_sig(hi)} g"
    if lo <= preset.g <= hi:
        return Feature(G_MATCH, f"card gravity {card_g} matches the preset ({'µg' if preset.g == 0 else f'{preset.g:g} g'})"
                                f" -> {G_MATCH:g}", f)
    if hi == 0 and preset.g > 0:
        tail = ("; card flag: partial gravity was mimicked (electric field), a mimic and not partial-g data, "
                "so not scored above µg" if mimic else "")
        return Feature(G_UG_FOR_PARTIAL, f"card is µg data, not {preset.g:g} g data (challenge text: no partial-gravity combustion data); "
                                         f"PSI holds no partial-g data (per the challenge text) -> {G_UG_FOR_PARTIAL:g} (our choice)"
                                         + tail, f)
    return Feature(0.0, f"card gravity {card_g} does not include the preset ({preset.g:g} g) -> 0", f)


def features(card: Card, preset: MissionPreset) -> dict[str, Feature]:
    out = {
        "o2_fraction_overlap": _o2(card, preset),
        "total_pressure_overlap": _pressure(card, preset),
        "fuel_class_match": _fuel(card),
        "flow_regime_match": _flow(card, preset),
        "fire_safety_role": _role(card),
        "gravity_relevance": _gravity(card, preset),
    }
    for name, ft in out.items():
        if not (0.0 <= ft.raw <= 1.0) or math.isnan(ft.raw):
            raise ValueError(f"{card.psi_id} {name}: raw {ft.raw} outside [0, 1]")
    return out


def _psi_num(card: Card) -> int:
    return int(card.psi_id.split("-")[1])


def _check_weights(weights: dict[str, float]) -> dict[str, float]:
    if set(weights) != set(COMPONENTS):
        raise ValueError(f"weights must name exactly {COMPONENTS}")
    if any(w < 0 or math.isnan(w) for w in weights.values()):
        raise ValueError("weights must be >= 0")
    return {k: float(weights[k]) for k in COMPONENTS}


def rank(cards: list[Card], preset: MissionPreset, weights: dict[str, float] | None = None) -> RankResult:
    w = _check_weights(dict(DEFAULT_WEIGHTS) if weights is None else weights)
    scored: list[tuple[float, int, str, list[ScoreComponent], list[str]]] = []
    for card in cards:
        feats = features(card, preset)
        comps = [ScoreComponent(name=n, raw=feats[n].raw, weight=w[n], contribution=round(w[n] * feats[n].raw, 6),
                                reason=feats[n].reason, card_fields=list(feats[n].card_fields)) for n in COMPONENTS]
        score = round(sum(c.contribution for c in comps), 6)
        top = sorted((c for c in comps if c.contribution > 0), key=lambda c: (-c.contribution, COMPONENTS.index(c.name)))
        reasons = [f"{LABELS[c.name]} +{c.contribution:.3f} ({', '.join(c.card_fields)})" for c in top[:3]]
        missing = [LABELS[c.name] for c in comps if c.reason.startswith(NO_EVIDENCE)]
        if missing:
            reasons.append(f"{NO_EVIDENCE} for: {', '.join(missing)} (scored 0, not imputed)")
        scored.append((score, _psi_num(card), card.psi_id, comps, reasons))
    scored.sort(key=lambda t: (-t[0], t[1]))
    rows = [RankRow(investigation_id=pid, rank=i + 1, score=s, components=comps, reasons=reasons)
            for i, (s, _, pid, comps, reasons) in enumerate(scored)]
    return RankResult(preset_id=preset.id, weights=w, rows=rows, tie_break=TIE_BREAK)


def rank_all(cards: list[Card], weights: dict[str, float] | None = None) -> list[RankResult]:
    return [rank(cards, p, weights) for p in MISSION_PRESETS]
