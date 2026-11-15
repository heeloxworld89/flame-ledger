"""THE CONTRACT. Pydantic models that generate schemas/*.schema.json (draft 2020-12).

These schemas are the interface between the data pipeline, the UI and the interpreter. Change them only through the
project-manager: edit here, run `python3 -m pipeline.export_schemas`, regenerate app types (`npm run gen:types` in app/),
and note the change in docs/plan/04_modules.md. `pipeline/tests/test_schemas.py` fails if schemas/ drifts from this file.

Binding rules encoded here:
- Non-negotiable 2 / GUARDRAILS #9: a non-null SourcedValue must carry >= 1 Provenance; a null one must say why.
- GUARDRAILS #8: InterpreterAnswer is either cited sentences (each with >= 1 citation id) or the exact refusal string.
- GUARDRAILS #10: AccuracyReport carries the "candidate contribution pending expert review" label as a const.
- GUARDRAILS #1: CompensationFile carries the "coincidental" disclaimer as a const.
- Every published file has `meta.placeholder`; the UI shows a banner whenever it is true.
- Panel B: the two published routes are separate types with separate inputs and const target conditions; the U_b
  slider exists only on the compensation-factor route; K = 1.44 must carry independent = false (gate review, step 6).
- Panel A: one geometry per hero file; stretch only for rod_concurrent_stagnation; ignition failures never set the
  minimum; upper-bound-only flows carry `bound_below_calibration` (gate review, step 6).
"""
from __future__ import annotations

from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, RootModel, field_validator, model_validator

from pipeline.config import (
    CF_TARGET_CONDITION, DATASET_STATUS_LABEL, K_NOT_INDEPENDENT_LABEL, REFUSAL, SENSITIVITY_CAPTION, U_B_SWEEP_NOTE,
    ZS_LINE_BASIS, ZS_TARGET_CONDITION, check_ug_label,
)

SHA256 = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
Confidence = Literal["high", "medium", "low"]
AdapterName = Literal["bass2", "flex"]

COINCIDENCE_DISCLAIMER = (
    "Compensation factors (ICES-2025-392) are a 1 g blow-off slope times an assumed buoyant velocity. "
    "They are not the gap between the BASS-II microgravity low-flow minimum and a 1 g upward-burning limit. "
    "Any numerical similarity between the two is coincidental."
)


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_serialization_defaults_required=True)


# --------------------------------------------------------------------------------------------- provenance

class Provenance(_Strict):
    """Where one value came from. `quote` is verbatim (whitespace collapsed to single spaces, nothing else)."""
    source_id: Annotated[str, Field(pattern=r"^[a-z0-9_]+$", description="Key in config.SOURCES or a passage/source registry id")]
    source_file: str = Field(description="Path relative to repo root, or a URL for non-local sources")
    sha256: SHA256
    locator: Annotated[str, Field(min_length=1, description="e.g. csv:row=57;col=Fan display | pdf:page=119;printed=111;table=A.5;row=O8b;col=...")]
    quote: Annotated[str, Field(min_length=1, max_length=400)]


class SourcedValue(_Strict):
    """Every leaf value in a record or card. Derived values carry prov for EVERY input plus a `transform`."""
    model_config = ConfigDict(
        extra="forbid",
        json_schema_serialization_defaults_required=True,
        json_schema_extra={
            "if": {"properties": {"value": {"type": "null"}}},
            "then": {"properties": {"null_reason": {"type": "string", "minLength": 1}}},
            "else": {"properties": {"prov": {"minItems": 1}}},
        },
    )
    value: float | int | str | bool | None
    unit: str | None = None
    prov: list[Provenance] = Field(default_factory=list)
    transform: str | None = Field(default=None, description="Function@version(args), e.g. calibrate.fan_to_cms@v1(block='2014-177', restrictor=2)")
    confidence: Confidence | None = None
    null_reason: str | None = Field(default=None, description="Required when value is null. 'unknown' and 'unstated' are different things.")

    @model_validator(mode="after")
    def _sourced_or_explained(self) -> "SourcedValue":
        if self.value is None and not self.null_reason:
            raise ValueError("null value needs null_reason (never guess, never drop silently)")
        if self.value is not None and not self.prov:
            raise ValueError("non-null value needs >= 1 provenance entry (non-negotiable 2)")
        return self


UInfMethod = Literal[
    "logged_air_display", "calibrated_same_day", "calibrated_bracketed_days", "bound_below_calibration",
    "cms_explicit", "derived", "none",
]


class Interval(_Strict):
    """A closed interval with its derivation. Calibrated flows and O2 ranges are ALWAYS intervals, never points."""
    lo: float | None
    hi: float | None
    mid: float | None = None
    unit: str
    method: UInfMethod
    prov: list[Provenance] = Field(default_factory=list)
    transform: str | None = None
    confidence: Confidence | None = None

    @model_validator(mode="after")
    def _ordered(self) -> "Interval":
        if self.lo is not None and self.hi is not None and self.lo > self.hi:
            raise ValueError("Interval lo > hi")
        return self


class CitedSentence(_Strict):
    """One sentence of AI-written text. Uncited sentences do not exist in this contract."""
    text: Annotated[str, Field(min_length=1)]
    citation_ids: Annotated[list[str], Field(min_length=1)]


# --------------------------------------------------------------------------------------------- records

UnitRole = Literal["air_display_cms", "pot", "fan_display", "cms_explicit", "qualitative", "invalid"]
OutcomeClass = Literal[
    "ignition_failure", "extinction", "blowoff",      # DECISION classes (BASS-II)
    "no_terminal_event", "unknown",                    # honest residuals
    "disruption", "burnout",                           # FLEX "Test end" classes
]
ExtinctionMode = Literal["quench_low_flow", "flow_off", "turndown_overshoot", "sample_consumed", "unspecified"]
BlowoffKind = Literal["full", "leading_edge", "local"]


class FlowStep(_Strict):
    """One token of a parsed Fan/Air cell sequence (07_data_plan §1.4, rules R1-R10)."""
    index: int = Field(ge=0)
    token_raw: str
    cell: Literal["csv_fan", "csv_air", "tm_fan", "tm_air", "tm_observation"]
    unit_role: UnitRole
    rule: str = Field(description="R1..R10 or a named qualitative rule")
    value: float | None = None
    u_cm_s: Interval | None = None
    transform: list[str] = Field(default_factory=list, description="Named pre-normalisation rewrites applied, in order")
    flags: list[str] = Field(default_factory=list, description="e.g. transient, superseded_by:tm_reading")


# 07_data_plan §1.2 geometry enum (BASS-II) + FLEX droplets. Geometries are never pooled on one boundary.
GeometryClass = Literal[
    "rod_concurrent_stagnation", "rod_opposed", "film_opposed", "slab_opposed", "fabric_concurrent",
    "sphere_section", "nomex_fabric", "candle", "droplet",
]
STRETCH_GEOMETRY = "rod_concurrent_stagnation"   # TM Sec. 6.1 stretch is defined for these rods only
_STRETCH_FIELDS = ("stretch_last_stable_a_per_s", "stretch_at_limit_a_per_s", "stretch_r")
_FLOW_FIELDS = ("u_last_stable_cm_s", "u_at_limit_cm_s", "x_value")


class StretchRadius(_Strict):
    """The rod radius used to turn flow into stretch, recorded so the transform is reproducible (07 §1.2)."""
    r_cm: float = Field(gt=0)
    r0_cm: float = Field(gt=0, description="TM Sec. 6.1 reference radius, 0.318 cm")
    convention: Literal["tm_rounded", "exact_d_over_2"] = Field(description="TM's own rounding (0.318/0.476/0.635) or D/2")
    source: str


class LimitPoint(_Strict):
    """A derived limit point. Feeds Panel A. Ignition failures are their own layer, never on the extinction boundary
    and never the reported minimum. Stretch fields exist only for rod_concurrent_stagnation."""
    model_config = ConfigDict(
        extra="forbid",
        json_schema_serialization_defaults_required=True,
        json_schema_extra={
            "allOf": [
                {"if": {"not": {"properties": {"geometry_class": {"const": STRETCH_GEOMETRY}}}},
                 "then": {"properties": {f: {"type": "null"} for f in _STRETCH_FIELDS}}},
                {"if": {"properties": {"excluded_from_hero": {"const": True}}},
                 "then": {"properties": {"exclusion_reason": {"type": "string", "minLength": 1}}}},
            ],
        },
    )
    point_id: str
    record_id: str
    run_id: str
    adapter: AdapterName
    branch: Literal["quench", "blowoff", "ignition_failure", "extinction_diameter"]
    kind: str = Field(description="full | leading_edge | local | quench_low_flow | flex_extinction ...")
    geometry_class: GeometryClass
    u_last_stable_cm_s: Interval | None = None
    u_at_limit_cm_s: Interval | None = None
    stretch_last_stable_a_per_s: Interval | None = Field(
        default=None, description="a = (3/2)(U/r)(r/r0)^0.5 (TM Sec. 6.1) at the last stable flow. rod_concurrent_stagnation only")
    stretch_at_limit_a_per_s: Interval | None = Field(
        default=None, description="Same transform at the flow where the limit occurred. rod_concurrent_stagnation only")
    stretch_r: StretchRadius | None = Field(default=None, description="Required whenever a stretch field is set")
    x_value: Interval | None = Field(default=None, description="Generic x for non-BASS heroes (e.g. FLEX d_ext/d0)")
    bound_below_calibration: bool = Field(
        default=False,
        description="True iff a flow interval is only an upper bound (method bound_below_calibration, e.g. GMT 177 "
                    "quench <= 8.56 cm/s). The UI draws an upper-bound glyph, never a dot with symmetric error bars.")
    o2_pct: SourcedValue
    o2_interval: Interval | None = None
    is_reburn: bool = False
    excluded_from_hero: bool = False
    exclusion_reason: str | None = None
    basis: list[Provenance] = Field(min_length=1)

    @model_validator(mode="after")
    def _geometry_stretch_bounds(self) -> "LimitPoint":
        has_stretch = self.stretch_last_stable_a_per_s is not None or self.stretch_at_limit_a_per_s is not None
        if (has_stretch or self.stretch_r is not None) and self.geometry_class != STRETCH_GEOMETRY:
            raise ValueError(f"stretch fields are allowed only for {STRETCH_GEOMETRY} (got {self.geometry_class})")
        if has_stretch != (self.stretch_r is not None):
            raise ValueError("stretch_r (the r used) is required exactly when a stretch field is set")
        bounded = any(getattr(self, f) is not None and getattr(self, f).method == "bound_below_calibration" for f in _FLOW_FIELDS)
        if bounded != self.bound_below_calibration:
            raise ValueError("bound_below_calibration must be true iff a flow interval has method bound_below_calibration")
        if self.excluded_from_hero and not self.exclusion_reason:
            raise ValueError("excluded points need exclusion_reason")
        return self


class RecordProvenanceSummary(_Strict):
    """Record-level summary block (bass2-rebuild skill contract)."""
    psi_row_id: int | None
    raw_cell_text: dict[str, str] = Field(default_factory=dict)
    tm_appendix_ref: str | None = None
    fan_calibration_applied: dict[str, str | int | list[str]] | None = None
    notes: list[str] = Field(default_factory=list, description="Anomaly ids")


class Record(_Strict):
    """The ONE normalized per-run record. Both Bass2Adapter and FlexAdapter emit exactly this."""
    record_id: Annotated[str, Field(pattern=r"^(bass2|flex):[A-Za-z0-9_-]+$")]
    adapter: AdapterName
    investigation_id: Annotated[str, Field(pattern=r"^PSI-\d+$")]
    run_id: str
    status: Literal["extracted", "needs_review", "unextracted"]
    pi: SourcedValue
    test_date: SourcedValue
    material: SourcedValue
    geometry_class: SourcedValue
    o2_start_pct: SourcedValue
    o2_end_pct: SourcedValue
    pressure_kpa: SourcedValue
    pressure_psi: SourcedValue
    flow_steps: list[FlowStep] = Field(default_factory=list)
    u_inf_cm_s: Interval | None = Field(default=None, description="Flow at the terminal event, if any")
    outcome_class: OutcomeClass
    outcome_evidence: list[Provenance] = Field(default_factory=list)
    extinction_mode: ExtinctionMode | None = None
    blowoff_kind: BlowoffKind | None = None
    limit_points: list[LimitPoint] = Field(default_factory=list)
    reburn: bool | None = None
    reburn_of: list[str] = Field(default_factory=list)
    adapter_fields: dict[str, SourcedValue] = Field(
        default_factory=dict,
        description="Adapter-specific leaves. BASS-II: co_end_ppm, sample_number, flow_restrictor ... FLEX: d0_mm, d_ext_mm, burning_rate, x_he_pct ...",
    )
    anomaly_ids: list[str] = Field(default_factory=list)
    confidence: Confidence
    confidence_reasons: list[str] = Field(default_factory=list)
    provenance: RecordProvenanceSummary

    @model_validator(mode="after")
    def _outcome_needs_evidence(self) -> "Record":
        if self.outcome_class != "unknown" and not self.outcome_evidence:
            raise ValueError("outcome_class other than 'unknown' needs outcome_evidence")
        return self


class Anomaly(_Strict):
    """07_data_plan §4. Every null in a required field has >= 1 anomaly naming that field."""
    anomaly_id: Annotated[str, Field(pattern=r"^A-\d{4,}$")]
    adapter: AdapterName
    run_id: str | None
    field: str | None
    source_id: str
    locator: str
    raw: str
    reason_code: Literal[
        "O2_CORRUPT_BLANK_RAW", "O2_MISSING", "DATE_YEAR_ARTIFACT", "GMT_DATE_CONFLICT", "FAN_MERGED_CELL",
        "FAN_OUT_OF_RANGE", "UNIT_SWAP_PAREN", "LEADING_5_CMS", "POT_IN_AIR_COL", "SEQ_LENGTH_MISMATCH",
        "QUALITATIVE_STEP", "TRANSIENT_AIR_READING", "BELOW_CALIBRATION", "CAL_DAY_MISSING",
        "CAL_RESTRICTOR_MISSING", "CAL_BLOCK_AMBIGUOUS", "CAL_BLOCK_DUPLICATE", "CAL_LABEL_CONFLICT",
        "SETPOINT_VS_READING", "LE_VS_FULL_BLOWOFF", "NOT_IN_APPENDIX_A", "JOIN_KEY_CONFLICT",
        "CSV_TM_VALUE_DIFF", "FLOW_CONFIG_CONFLICT", "CENSORED_CO", "NEGATIVE_CO", "SAMPLE_REUSE",
        "OUTCOME_UNSTATED", "OUTCOME_CONFLICT", "PRESSURE_NOT_STATED", "LIMIT_READING_UNRESOLVED",
        # FLEX (07_data_plan §6)
        "FLEX_DUPLICATE_IDENTIFIER", "FLEX_ZERO_PRESSURE", "FLEX_COMPOSITION_SUM", "FLEX_EXTINCTION_NO_DEXT",
        "FLEX_UNIT_UNTRUSTED", "FLEX_APPROXIMATE_VALUE",
    ]
    reason: str
    resolution: Literal["excluded_from_panel", "null_with_reason", "value_from_alt_source", "bounded", "flagged_only", "needs_review"]
    value_used: float | int | str | None = None
    alternatives: list[dict[str, str | float | bool | None]] = Field(default_factory=list)
    severity: Literal["blocks_hero", "affects_field", "cosmetic"]
    detected_by: str
    status: Literal["open", "resolved", "wont_fix"] = "open"
    reviewer: str | None = None


class Receipt(_Strict):
    """What one click on any value shows (DataAdapter.receipt). Not a published file; built on demand / in the UI."""
    record_id: str
    field: str
    value: float | int | str | bool | None
    unit: str | None
    prov: list[Provenance]
    transform: str | None
    confidence: Confidence | None
    anomalies: list[Anomaly] = Field(default_factory=list)


# --------------------------------------------------------------------------------------------- cards (explorer)

class Excerpt(_Strict):
    text: Annotated[str, Field(min_length=1)]
    prov: Annotated[list[Provenance], Field(min_length=1)]


class RangeValue(_Strict):
    lo: float | None
    hi: float | None
    unit: str | None
    raw: str | None = Field(default=None, description="As printed in the source, before normalisation")
    prov: list[Provenance] = Field(default_factory=list)
    null_reason: str | None = None

    @model_validator(mode="after")
    def _explained(self) -> "RangeValue":
        if self.lo is None and self.hi is None and not self.null_reason:
            raise ValueError("empty range needs null_reason, e.g. 'no PSI experimental table'")
        if (self.lo is not None or self.hi is not None) and not self.prov:
            raise ValueError("non-empty range needs provenance")
        return self


class Conditions(_Strict):
    o2: RangeValue
    pressure: RangeValue
    airflow: RangeValue
    gravity: RangeValue


class Publication(_Strict):
    title: str
    authors: str = Field(description="Author list exactly as PSI gives it")
    doi: str | None = None


class Person(_Strict):
    """Name, role, affiliation only. Email/phone/address are stripped at fetch time."""
    name: str
    roles: list[str] = Field(default_factory=list)
    affiliation: str | None = None


MechanismName = Literal["radiative_loss", "buoyancy", "low_velocity_flow", "extinction", "soot", "cool_flames",
                        "strain_residence"]


class MechanismLink(_Strict):
    """A mechanism the PSI record itself names (keyword match on PSI text; the verbatim sentence is the evidence).
    It links investigations across fuel phases without forcing them onto one axis (Gate 2). Not a regime claim."""
    mechanism: MechanismName
    field: Literal["objective", "hypothesis", "approach", "researchImpacts"]
    quote: Excerpt


class Card(_Strict):
    """One PSI combustion investigation (24 total). 07_data_plan §7.2 + challenge schema."""
    id: str
    psi_id: Annotated[str, Field(pattern=r"^PSI-\d+$")]
    name: str
    acronym: str | None
    source_url: str
    hardware: str | None = None
    platform: str | None = None
    research_area: str | None = None
    sub_area: str | None = None
    objectives: Excerpt | None = None
    hypothesis: Excerpt | None = None
    approach: Excerpt | None = None
    impacts: Excerpt | None = None
    dates: dict[str, str | None] = Field(default_factory=dict, description="start, end, release, modified (ISO)")
    doi: str | None = None
    license: str | None = None
    publications: list[Publication] = Field(default_factory=list)
    people: list[Person] = Field(default_factory=list)
    related: list[str] = Field(default_factory=list)
    data_volume: dict[str, int] = Field(default_factory=dict, description="total_bytes and counts by extension")
    experimental_tables: list[str] = Field(default_factory=list)
    fuels: list[str] = Field(default_factory=list)
    fuel_phase: Literal["gas", "gas_emulator", "droplet", "solid", "aerosol", "mixed", "unknown"]
    conditions: Conditions
    variables_varied: list[str] = Field(default_factory=list)
    held_constant: list[str] = Field(default_factory=list)
    n_tests: int | None = None
    outcome_column_present: bool | None = None
    sensors: list[str] = Field(default_factory=list)
    fire_safety_role: list[Literal["prevention", "detection", "suppression", "recovery"]] = Field(default_factory=list)
    decision_relevance: str | None = None
    challenge_named: bool = False
    key_result: Excerpt | None = None
    mechanisms: list[MechanismLink] = Field(default_factory=list, description="mechanisms named in PSI's own text, one quote each")
    summary: list[CitedSentence] = Field(default_factory=list, description="AI summary; critic-checked; every sentence cited")
    summary_citations: list["Citation"] = Field(default_factory=list, description="the quotes behind summary citation_ids (this card's own PSI record only)")
    summary_model: str | None = None
    flags: list[str] = Field(default_factory=list)


# --------------------------------------------------------------------------------------------- ranker

# O2 fraction and total pressure are separate components (gate review): flammability responds to each differently,
# and pO2 alone hides that. pO2 is shown as a derived display value (MissionPreset.po2_psia_derived), never scored.
ComponentName = Literal[
    "o2_fraction_overlap", "total_pressure_overlap", "fuel_class_match", "flow_regime_match", "fire_safety_role",
    "gravity_relevance",
]


class MissionPreset(_Strict):
    id: Literal["iss", "lunar", "lunar_alt", "rover", "mars"]
    label: str = Field(description="A g = 0 preset says 'µg, quiescent' or 'µg, forced flow' in its label")
    o2_pct: float = Field(description="O2 mole (volume) fraction, %. Scored on its own (o2_fraction_overlap)")
    pressure_psia: float = Field(description="Total pressure. Scored on its own (total_pressure_overlap)")
    po2_psia_derived: float = Field(description="Derived for display: o2_pct / 100 x pressure_psia. Never a score input")
    g: float
    microgravity_flow: Literal["quiescent", "forced_flow"] | None = Field(default=None, description="Required iff g == 0")
    status: Literal["sourced", "assumed", "pending_source"]
    source: str
    note: str = ""

    @model_validator(mode="after")
    def _derived_and_labelled(self) -> "MissionPreset":
        if abs(self.po2_psia_derived - round(self.o2_pct / 100.0 * self.pressure_psia, 4)) > 1e-9:
            raise ValueError("po2_psia_derived must equal round(o2_pct / 100 * pressure_psia, 4)")
        check_ug_label(self.label, self.g, self.microgravity_flow)
        return self


class ScoreComponent(_Strict):
    name: ComponentName
    raw: float = Field(ge=0, le=1, description="Feature value in [0,1], computed by pipeline.ranker only")
    weight: float = Field(ge=0)
    contribution: float = Field(description="weight * raw. The UI may recompute with user weights; it never recomputes raw")
    reason: str
    card_fields: list[str] = Field(default_factory=list, description="Card fields this component read, e.g. conditions.o2")


class RankRow(_Strict):
    investigation_id: str
    rank: int = Field(ge=1)
    score: float
    components: list[ScoreComponent]
    reasons: list[str] = Field(default_factory=list)


class RankResult(_Strict):
    preset_id: str
    weights: dict[str, float]
    rows: list[RankRow]
    tie_break: str = "score desc, then psi_id asc"


# --------------------------------------------------------------------------------------------- hero panels

class CurvePoint(_Strict):
    x: float
    y: float


class AnalyticLine(_Strict):
    """A labelled analytical line from a cited equation. Never mixed with data traces (GUARDRAILS #4)."""
    line_id: str
    label: str
    equation: str
    source: str
    valid_x: tuple[float, float] | None = None
    points: list[CurvePoint] = Field(default_factory=list)


class Band(_Strict):
    band_id: str
    label: str
    axis: Literal["x", "y"]
    lo: float
    hi: float
    source: str
    quote: str | None = None


class Axis(_Strict):
    name: str
    unit: str
    formula: str | None = None
    scale_default: Literal["linear", "log"] = "linear"


class MinimumReport(_Strict):
    """The honest check (07_data_plan §1.5). Reported as found; never tuned (GUARDRAILS #7).
    lowest_limit_* is taken over non-excluded quench/blowoff/extinction_diameter points only: an ignition failure
    is not an extinction limit and is reported separately (UCurveFile validator enforces this)."""
    lowest_limit_o2: SourcedValue | None = None
    lowest_limit_point_id: str | None = None
    lowest_limit_run_id: str | None = None
    lowest_ignition_failure_o2: SourcedValue | None = None
    lowest_ignition_failure_point_id: str | None = None
    lowest_ignition_failure_run_id: str | None = None
    ignition_failure_note: str | None = None      # a lower run whose outcome is disputed (OUTCOME_CONFLICT), named
    target: Band | None = None
    finding: str | None = None


class Parameter(_Strict):
    """A named route input/output. `method` separates what the cited source PRINTS ('printed': `quote` is verbatim and
    required) from what this project COMPUTES ('derived': `transform` gives the formula and inputs, required). A derived
    number is never attributed to a paper's table (CLAIMS_LEDGER 'Corrections from PC-0')."""
    name: str
    value: float
    unit: str
    source: str
    quote: str | None = None
    method: Literal["printed", "derived"]
    transform: str | None = Field(default=None, description="Required when method = 'derived': formula with its inputs")
    note: str | None = Field(default=None, description="Caveats, conflicts between sources (each side quoted)")

    @model_validator(mode="after")
    def _printed_quoted_derived_explained(self) -> "Parameter":
        if self.method == "printed" and not self.quote:
            raise ValueError("a printed parameter needs its verbatim quote")
        if self.method == "derived" and not self.transform:
            raise ValueError("a derived parameter needs its transform (formula + inputs)")
        return self


class RouteVariant(_Strict):
    label: str
    parameters: list[Parameter]
    points: list[CurvePoint] = Field(default_factory=list)


class InputMark(_Strict):
    """A slider mark labelled by where the value comes from (config.U_B_MARKS)."""
    value: float
    label: str
    origin: str = Field(description="Source key: M17 | H74 | I25")


class CompensationFactorRoute(_Strict):
    """Panel B, route 1 (ICES-2025-392): compensation factor = one-tailed 95 percent confidence interval slope x U_b.
    The U_b slider drives ONLY this route. Its target is a 1 g -> lunar O2 shift for the paper's 5.2 cm by 14.0 cm
    samples at 8.2 psia, not a rod minimum. Curve values are this project's arithmetic; Table 2 prints only U_b = 35."""
    route_id: Literal["compensation_factor"]
    material: str
    label: str
    equation: str
    equation_source: str
    target_condition: Literal[CF_TARGET_CONDITION]  # type: ignore[valid-type]
    input: Axis
    input_range: tuple[float, float]
    input_marks: Annotated[list[InputMark], Field(min_length=1)]
    sweep_note: Literal[U_B_SWEEP_NOTE]  # type: ignore[valid-type]
    output: Axis
    variants: list[RouteVariant]
    reproduced_by: str = Field(description="Module/script that reproduces every number, e.g. pipeline.sensitivity.routes")
    caption: Literal[SENSITIVITY_CAPTION] = SENSITIVITY_CAPTION  # type: ignore[valid-type]

    @model_validator(mode="after")
    def _marks_in_range(self) -> "CompensationFactorRoute":
        lo, hi = self.input_range
        if not lo < hi:
            raise ValueError("input_range must be increasing")
        if not all(lo <= m.value <= hi for m in self.input_marks):
            raise ValueError("input marks must lie inside input_range")
        return self


class KVariant(_Strict):
    """One discrete buoyant-stretch constant K for the zero-stretch route. A K fitted on the same µg boundary
    cannot test it: calibrated_on_ug_boundary => independent = false + the fixed label. basis 'a_priori_density_ratio'
    means "not fitted on this boundary"; the K = 0.82 value is derived by this project, never published."""
    model_config = ConfigDict(
        extra="forbid",
        json_schema_serialization_defaults_required=True,
        json_schema_extra={
            "allOf": [
                {"if": {"properties": {"basis": {"const": "calibrated_on_ug_boundary"}}},
                 "then": {"properties": {"independent": {"const": False}}}},
                {"if": {"properties": {"independent": {"const": False}}},
                 "then": {"properties": {"independence_label": {"const": K_NOT_INDEPENDENT_LABEL}}}},
            ],
        },
    )
    label: str
    k: float = Field(gt=0)
    basis: Literal["a_priori_density_ratio", "calibrated_on_ug_boundary"]
    independent: bool
    independence_label: str | None = Field(default=None, description=f"Exactly {K_NOT_INDEPENDENT_LABEL!r} when not independent")
    parameters: list[Parameter]
    estimate_o2_pct: float | None = Field(default=None, description="Route output for this K (vol% O2)")

    @model_validator(mode="after")
    def _independence(self) -> "KVariant":
        if self.basis == "calibrated_on_ug_boundary" and self.independent:
            raise ValueError("a K calibrated on this µg boundary is not independent")
        if not self.independent and self.independence_label != K_NOT_INDEPENDENT_LABEL:
            raise ValueError(f"non-independent K must carry the label {K_NOT_INDEPENDENT_LABEL!r}")
        return self


class ZeroStretchRoute(_Strict):
    """Panel B, route 2 (ICES-2017-370 / Marcum 2016 + TM Eq. 6.1): extrapolate the implied 1 g line to zero
    stretch to estimate the µg PMMA rod minimum near 1 atm. Driven by discrete K variants. It has no slider
    input by construction (no `input` / `input_range` fields; extra keys are rejected)."""
    route_id: Literal["zero_stretch_extrapolation"]
    material: str
    label: str
    equation: str
    equation_source: str
    target_condition: Literal[ZS_TARGET_CONDITION]  # type: ignore[valid-type]
    line_basis: Literal[ZS_LINE_BASIS]  # type: ignore[valid-type]
    slider_driven: Literal[False] = False
    output: Axis
    k_variants: Annotated[list[KVariant], Field(min_length=1)]
    line_points: list[CurvePoint] = Field(default_factory=list, description="Implied 1 g line from TM Eq. 6.1 (analytic)")
    observed: Parameter | None = Field(default=None, description="Published observed µg minimum it is compared with, quoted")
    reproduced_by: str
    caption: Literal[SENSITIVITY_CAPTION] = SENSITIVITY_CAPTION  # type: ignore[valid-type]


class SensitivityRoute(RootModel[Annotated[Union[CompensationFactorRoute, ZeroStretchRoute], Field(discriminator="route_id")]]):
    """Panel B. One of NASA's two published 1g->low-g routes. Separate inputs, separate target conditions; never merged."""


class CompensationFactorRow(_Strict):
    """Panel C. One material row from ICES-2025-392 Table 2 plus its centrifuge sign. Each number quoted."""
    material: str
    sample_spec: str | None
    slope_95: SourcedValue
    assumed_u_b_cm_s: SourcedValue
    compensation_factor_pts: SourcedValue
    pressure_psia: SourcedValue
    centrifuge_sign: Literal[
        "lunar_limit_below_cf_extrapolation",   # centrifuge lunar-g O2 limit lower than (1 g limit - compensation factor)
        "lunar_limit_above_1g_data",            # centrifuge lunar-g O2 limit higher than the 1 g limit
        "not_tested", "unknown",                # honest residuals; any other ordering stays 'unknown' until a schema change
    ] = Field(description="Physical ordering, quoted from the source. The UI maps it to a display label; raw enums never render")
    centrifuge_evidence: list[Provenance] = Field(default_factory=list)
    citation: str


# --------------------------------------------------------------------------------------------- accuracy

class FieldScore(_Strict):
    correct: int = Field(ge=0)
    total: int = Field(ge=0)


class GateResult(_Strict):
    threshold: float
    passed: bool | None = Field(description="null until evaluated. 07 §5.6 calls this 'pass'")
    evaluated_at: str | None = None
    by: str | None = None
    join_ok: bool | None = None


class JoinStats(_Strict):
    joined: int | None
    unmatched: list[str] = Field(default_factory=list)
    key_conflicts: int | None = None


# --------------------------------------------------------------------------------------------- interpreter

class Citation(_Strict):
    id: str = Field(description="Stable receipt id, e.g. psi25://run/O8b, tm20210011385://appA/p118/O8b, script://ranker/lunar")
    title: str
    source_id: str
    locator: str | None = None
    cited_text: str | None = None


class AnswerOk(_Strict):
    kind: Literal["answer"]
    question: str
    sentences: Annotated[list[CitedSentence], Field(min_length=1)]
    citations: Annotated[list[Citation], Field(min_length=1)]
    model: str
    cached: bool
    receipt_digest: SHA256 | None = None
    not_in_sources: Annotated[list[Annotated[str, Field(min_length=1, max_length=200)]], Field(max_length=3)] = Field(
        default_factory=list,
        description="Parts of the question the sources do not answer; the UI shows each with the exact refusal string.")

    @model_validator(mode="after")
    def _citations_resolve(self) -> "AnswerOk":
        known = {c.id for c in self.citations}
        missing = {cid for s in self.sentences for cid in s.citation_ids} - known
        if missing:
            raise ValueError(f"citation ids do not resolve: {sorted(missing)}")
        return self


class AnswerRefusal(_Strict):
    kind: Literal["refusal"]
    question: str
    text: Literal[REFUSAL]  # type: ignore[valid-type]
    reason_code: Literal["out_of_scope", "ungrounded", "guardrail", "not_implemented", "api_error"]
    cached: bool


class InterpreterAnswer(RootModel[Annotated[Union[AnswerOk, AnswerRefusal], Field(discriminator="kind")]]):
    """Either every sentence cited, or exactly: 'Not in the PSI dataset or indexed NASA reports.'"""


class Passage(_Strict):
    """An indexed report passage for get_passage / search (grounded-interpreter skill)."""
    id: str
    source_id: str
    title: str
    locator: str
    page: int | None = None
    text: Annotated[str, Field(min_length=1)]
    sha256: SHA256


# --------------------------------------------------------------------------------------------- published files

class Meta(_Strict):
    schema_name: str
    schema_version: str
    placeholder: bool
    placeholder_reason: str | None = None
    generated_by: str
    generated_at: str
    adapter: AdapterName | None = None
    dataset_status: str | None = None
    config: dict = Field(default_factory=dict)
    inputs_sha256: dict[str, SHA256] = Field(default_factory=dict)

    @field_validator("placeholder_reason")
    @classmethod
    def _reason_if_placeholder(cls, v, info):
        if info.data.get("placeholder") and not v:
            raise ValueError("placeholder files must say why")
        return v


class RecordsFile(_Strict):
    meta: Meta
    records: list[Record]


class AnomaliesFile(_Strict):
    meta: Meta
    anomalies: list[Anomaly]


class CardsFile(_Strict):
    meta: Meta
    cards: list[Card]


class RankFile(_Strict):
    meta: Meta
    presets: list[MissionPreset]
    default_weights: dict[str, float]
    rankings: list[RankResult]


class UCurveFile(_Strict):
    """Panel A. Points are real run ids; lines are analytic; bands are cited. One geometry per file: every
    non-excluded point matches `geometry` (other geometries go to separate panels, never pooled)."""
    meta: Meta
    geometry: GeometryClass
    x_axis: Axis
    y_axis: Axis
    points: list[LimitPoint]
    lines: list[AnalyticLine]
    bands: list[Band]
    minimum: MinimumReport

    @model_validator(mode="after")
    def _one_geometry_honest_minimum(self) -> "UCurveFile":
        wrong = [p.point_id for p in self.points if not p.excluded_from_hero and p.geometry_class != self.geometry]
        if wrong:
            raise ValueError(f"non-excluded points must match file geometry {self.geometry}: {wrong}")
        by_id = {p.point_id: p for p in self.points}
        m = self.minimum
        if m.lowest_limit_point_id is not None:
            p = by_id.get(m.lowest_limit_point_id)
            if p is None or p.excluded_from_hero or p.branch == "ignition_failure":
                raise ValueError("minimum.lowest_limit must be a non-excluded, non-ignition-failure point in this file")
        if m.lowest_ignition_failure_point_id is not None:
            p = by_id.get(m.lowest_ignition_failure_point_id)
            if p is None or p.branch != "ignition_failure":
                raise ValueError("minimum.lowest_ignition_failure must be an ignition_failure point in this file")
        return self


class SensitivityFile(_Strict):
    """Panel B. At most one route per (route_id, material). Routes are never combined."""
    meta: Meta
    routes: list[SensitivityRoute]

    @model_validator(mode="after")
    def _unique_routes(self) -> "SensitivityFile":
        keys = [(r.root.route_id, r.root.material) for r in self.routes]
        if len(keys) != len(set(keys)):
            raise ValueError("duplicate (route_id, material) in routes")
        return self


class CompensationFile(_Strict):
    meta: Meta
    disclaimer: Literal[COINCIDENCE_DISCLAIMER] = COINCIDENCE_DISCLAIMER  # type: ignore[valid-type]
    rows: list[CompensationFactorRow]


class AccuracyReport(_Strict):
    """07_data_plan §5.5. The badge reads only this. Also written to results/bass2_accuracy.json."""
    meta: Meta
    label: Literal[DATASET_STATUS_LABEL] = DATASET_STATUS_LABEL  # type: ignore[valid-type]
    gold_sha256: SHA256 | None
    sample_seed: int
    sample_ids: list[str] = Field(default_factory=list)
    pipeline_version: str
    n_runs: int = Field(ge=0)
    n_scored: int = Field(ge=0)
    micro_accuracy: float | None = Field(ge=0, le=1, description="Gate metric (07 §5.5) = adjudicated_accuracy")
    n: int | None = Field(ge=0, description="Wilson denominator: scored fields (= n_scored once scored)")
    blind_accuracy: float | None = Field(ge=0, le=1, description="Pass 1, before reveal/adjudication (07 §5.4)")
    adjudicated_accuracy: float | None = Field(ge=0, le=1, description="After pass 2 adjudication")
    wilson_ci_low: float | None = Field(ge=0, le=1, description="Wilson 95% interval on adjudicated_accuracy, n")
    wilson_ci_high: float | None = Field(ge=0, le=1)
    blind_correct: int | None = Field(default=None, ge=0, description="Pass 1 correct fields (of n)")
    adjudicated_correct: int | None = Field(default=None, ge=0, description="After adjudication, correct fields (of n)")
    blind_wilson_ci_low: float | None = Field(default=None, ge=0, le=1, description="Wilson 95% interval on blind_accuracy, n")
    blind_wilson_ci_high: float | None = Field(default=None, ge=0, le=1)
    per_field: dict[str, FieldScore] = Field(default_factory=dict)
    outcome_accuracy: FieldScore | None = None
    olson_micro: float | None = None
    random20: float | None = None
    purposive10: float | None = None
    baseline: dict[str, float | None] = Field(default_factory=dict, description="rules_only, rules_plus_llm")
    coverage: float | None = None
    join: JoinStats
    gate: GateResult

    @model_validator(mode="after")
    def _badge_fields_consistent(self) -> "AccuracyReport":
        lo, hi = self.wilson_ci_low, self.wilson_ci_high
        if (lo is None) != (hi is None):
            raise ValueError("wilson_ci_low and wilson_ci_high are set together")
        if lo is not None and hi is not None and lo > hi:
            raise ValueError("wilson_ci_low > wilson_ci_high")
        if lo is not None and self.adjudicated_accuracy is not None and not lo <= self.adjudicated_accuracy <= hi:
            raise ValueError("adjudicated_accuracy must lie inside its Wilson interval")
        if self.micro_accuracy is not None and self.micro_accuracy != self.adjudicated_accuracy:
            raise ValueError("micro_accuracy (gate metric) must equal adjudicated_accuracy")
        if self.n is not None and self.n != self.n_scored:
            raise ValueError("n must equal n_scored")
        if self.adjudicated_accuracy is not None and (lo is None or self.n is None):
            raise ValueError("a scored report needs its Wilson interval and n")
        return self


class PresetAnswersFile(_Strict):
    meta: Meta
    answers: list[InterpreterAnswer]


class PassagesFile(_Strict):
    meta: Meta
    passages: list[Passage]


# Exported schemas: file stem -> model. Order is stable (diff-friendly).
EXPORTED: dict[str, type[BaseModel]] = {
    "provenance": Provenance,
    "sourced_value": SourcedValue,
    "record": Record,
    "limit_point": LimitPoint,
    "anomaly": Anomaly,
    "receipt": Receipt,
    "card": Card,
    "mission_preset": MissionPreset,
    "rank_result": RankResult,
    "sensitivity_route": SensitivityRoute,
    "compensation_factor_row": CompensationFactorRow,
    "accuracy_report": AccuracyReport,
    "interpreter_answer": InterpreterAnswer,
    "passage": Passage,
    "records_file": RecordsFile,
    "anomalies_file": AnomaliesFile,
    "cards_file": CardsFile,
    "rank_file": RankFile,
    "ucurve_file": UCurveFile,
    "sensitivity_file": SensitivityFile,
    "compensation_file": CompensationFile,
    "presets_file": PresetAnswersFile,
    "passages_file": PassagesFile,
}

# Published files (app/public/data/<name>) -> schema stem. The UI fetches exactly these.
PUBLISHED: dict[str, str] = {
    "records.json": "records_file",
    "anomalies.json": "anomalies_file",
    "investigations.json": "cards_file",
    "rank.json": "rank_file",
    "hero_ucurve.json": "ucurve_file",
    "sensitivity.json": "sensitivity_file",
    "compensation.json": "compensation_file",
    "accuracy.json": "accuracy_report",
    "interpreter_presets.json": "presets_file",
    "passages.json": "passages_file",
}
