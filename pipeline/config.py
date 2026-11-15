"""Frozen run configuration. One instance per pipeline run; `to_dict()` goes into every output's `meta.config`.

Pattern (frozen dataclass + `__post_init__` checks + `to_dict`) follows ormas-monitor `config.py`;
rewritten, not copied. Every constant names its source. A constant without a source does not belong here.

Sources (opened 2026-11-14; see docs/discovery/scripts/physics_check_numbers.py and docs/CLAIMS_LEDGER.md):
  [TM]   NASA/TM-20210011385 Sec. 6.1: a = (3/2)(U/r)(r/r0)^0.5, r0 = 0.318 cm; Eq. 6.1 boundary fit.
  [M17]  Marcum, Ferkul, Olson, ICES-2017-370: a_b = K sqrt(g/r), K = 1.44; 17 cm/s rod-tip equivalent.
  [OT00] Olson & T'ien 2000 (NTRS 20000004509): density-ratio form. K = 0.82 is NOT printed there: it is derived by this
         project from Table 1 (K = a sqrt(R/g); rows give 0.80 to 0.84), see pipeline.sensitivity.routes.
  [I25]  ICES-2025-392 Table 2: dO2 at 35 cm/s from the one-tailed 95 percent confidence interval slope (Takahashi
         buoyant velocity). Table 2 prints PMMA 1.9; 100 x 0.00056 x U_b values (0.95/1.12/1.96) are our arithmetic.
  [H74]  Hirano 1974 base-of-flame 20 cm/s, as used in TM 6.1.5.
  [EAWG] NTRS 20150021491: 8.2 psia / 34% O2 (CLAIMS_LEDGER row 6, VERIFIED).
  [I26]  ICES-2026-324: alternate 9.6 psia / 28.5% O2 (CLAIMS_LEDGER row 6, VERIFIED).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_DIR = ROOT / "schemas"
PUBLISH_DIR = ROOT / "app" / "public" / "data"      # static JSON the app reads (deployed)
CLEAN_DIR = ROOT / "data" / "clean"                 # intermediates (not read by the app)
GOLD_DIR = ROOT / "data" / "gold"
RESULTS_DIR = ROOT / "results"
RAW_DIR = ROOT / "data" / "raw"

PIPELINE_VERSION = "0.1.0-wave1"
SCHEMA_VERSION = "0.1.0"

# GUARDRAILS #8. The interpreter's only permitted non-answer. Byte-exact; mirrored in api/interpret.ts and
# enforced as a JSON Schema `const` in schemas/interpreter_answer.schema.json.
REFUSAL = "Not in the PSI dataset or indexed NASA reports."

# GUARDRAILS #10 label, printed beside every accuracy number.
DATASET_STATUS_LABEL = "candidate contribution pending expert review"

# Panel B caption (instrument-ui skill). Shown verbatim under the slider.
SENSITIVITY_CAPTION = "Sensitivity of NASA's published methods to an undetermined input. Not a prediction."

# Panel B: the two published routes are kept apart. Each has its own input and its own target condition (schema consts).
# [I25] compensation factor: a 1 g -> lunar O2 shift for the paper's samples at 8.2 psia. The U_b slider drives ONLY this
# route. Wording is the paper's own (ICES-2025-392 p.6 "5.2 cm by 14.0 cm samples"; p.10 "one-tailed 95 percent
# confidence interval"), not our gloss ("flat sheets", "upper-95%"): CLAIMS_LEDGER 'Corrections from PC-0'.
CF_TARGET_CONDITION = "1g→lunar ΔO2, 5.2 cm by 14.0 cm samples, 8.2 psia, one-tailed 95 percent confidence interval"
# [M17]/[TM] zero-stretch extrapolation: the µg PMMA rod minimum near 1 atm. Driven by discrete K variants, never the slider.
ZS_TARGET_CONDITION = "µg PMMA rod minimum, ~1 atm"
# The implied 1 g line is the linear tail of TM Eq. 6.1 shifted by the [M17] alignment; no 1 g data were digitized.
ZS_LINE_BASIS = "Built from TM Eq. 6.1 (NASA/TM-20210011385), not from digitized 1 g data."
# K = 1.44 was fitted so that 1 g blowoff aligns with this same BASS-II µg boundary [M17], so it cannot test it.
K_NOT_INDEPENDENT_LABEL = "K calibrated on this µg boundary; not independent"
# The U_b marks are published values from different papers and definitions, not the ends of a measured range.
U_B_SWEEP_NOTE = "Literature-value sweep across published buoyant velocities, not a physical range."

# Source registry: source_id -> (path relative to ROOT, locator grammar). Hashes live in the MANIFEST.csv files;
# pipeline/sources.py recomputes and refuses to run on mismatch (07_data_plan §1.1).
SOURCES: dict[str, tuple[str, str]] = {
    "psi25_csv": ("data/raw/psi_experimental_tables/PSI-25_Experimental table_BASS-II.csv",
                  "csv:row=<1-based data row>;col=<exact header>"),
    "psi25_xlsx": ("data/raw/psi_bass2_docs/PSI-25_Science Documents_BASS-II_Test.Matrices.xlsx",
                   "xlsx:sheet=<PI>;cell=<A1 ref>"),
    "fan_cal": ("data/raw/psi_bass2_docs/PSI-25_Reference Data_Fan calibration data.xlsx",
                "xlsx:sheet=Fan Calibration data;block=<GMT label>;cells=<range>"),
    "readme": ("data/raw/psi_bass2_docs/PSI-25_Science Documents_BASS-II_ReadMe.docx", "docx:para=<n>"),
    "srd": ("data/raw/psi_bass2_docs/PSI-25_Science Documents_BASS-II_SRD.pdf", "pdf:page=<n>"),
    "tm": ("data/raw/ntrs/TM-20210011385.pdf",
           "pdf:page=<PDF n>;printed=<n>;table=A.<k>;row=<test #>;col=<header> | ...;section=<x.y>"),
    "tm_txt": ("data/raw/ntrs/TM-20210011385.pdf.txt", "txt:printed_page=<n> (prose only, never table cells)"),
    "ices2025_392": ("data/raw/ntrs/ICES_2025-392-correctedcaptions.pdf", "pdf:page=<n>;printed=<n>;table=<k>;row=<r> | section=<x>"),
    "ices2017_370": ("data/raw/ntrs/20170006615.pdf", "pdf:page=<n>;printed=<n>;table=<k>;row=<r> | section=<x>"),
    "marcum2016": ("data/raw/ntrs/20160012691.pdf", "pdf:page=<n>;printed=<n>;table=<k>;row=<r> | section=<x>"),
    "olson_tien2000": ("data/raw/ntrs/20000004509.pdf", "pdf:page=<n>;printed=<n>;table=<k>;row=<r> | section=<x>"),
    "psi69_csv": ("data/raw/psi_experimental_tables/PSI-69_Experimental table_FLEX.csv",
                  "csv:row=<1-based data row>;col=<exact header> (cp1252)"),
}


@dataclass(frozen=True)
class UbMark:
    """One U_b slider mark, labelled by where the value comes from (a literature value, not a measured bound)."""
    value_cm_s: float
    label: str
    origin: str                   # source key in the legend above


U_B_MARKS: tuple[UbMark, ...] = (
    UbMark(17.0, "17: rod-tip stretch equivalent (ICES-2017-370)", "M17"),
    UbMark(20.0, "20: Hirano", "H74"),
    UbMark(35.0, "35: Takahashi via ICES-2025-392", "I25"),
)


@dataclass(frozen=True)
class KVariantSpec:
    """One buoyant-stretch constant for the zero-stretch route. `independent` is False when K was fitted on the
    same µg boundary the route is compared against (circular)."""
    k: float
    basis: Literal["a_priori_density_ratio", "calibrated_on_ug_boundary"]
    independent: bool
    label: str
    source: str


K_VARIANTS: tuple[KVariantSpec, ...] = (
    # Not printed in any source: derived by this project (never "published"). Independent = not fitted on the BASS-II boundary.
    KVariantSpec(0.82, "a_priori_density_ratio", True,
                 "K = 0.82, derived by this project from Olson & T'ien 2000 Table 1 (density ratio). K is not fitted on "
                 "BASS-II, but the line it shifts (Eq. 6.1 intercept, 80 1/s alignment) is, so this variant is only partly independent",
                 "Derived by this project from Olson & T'ien 2000 Table 1 (density ratio): K = a sqrt(R/g) = 16.2 sqrt(2.5/980) "
                 "= 0.82 (R = 2.5 cm row); all Table 1 rows give K = 0.80 to 0.84. Not printed in any source."),
    # ICES-2017-370 values (80 1/s, 17 cm/s, K 1.44). Marcum 2016 prints 78 1/s, 16.5 cm/s, K = 1.4 (kept, flagged, unused).
    KVariantSpec(1.44, "calibrated_on_ug_boundary", False, K_NOT_INDEPENDENT_LABEL,
                 "ICES-2017-370 Eq. 5 and p.7: a_b = 80 1/s, 17 cm/s, K = 1.44"),
)


@dataclass(frozen=True)
class GravityPreset:
    """A gravity level for UI read-outs. Every g = 0 preset says which µg flow condition it means: a quiescent
    µg flame and a forced-flow µg flame are different physics (diffusion-limited vs convective O2 supply)."""
    id: str
    label: str
    g: float                      # fraction of Earth g
    flow: Literal["buoyant", "quiescent", "forced_flow"]


GRAVITY_PRESETS: tuple[GravityPreset, ...] = (
    GravityPreset("one_g", "1 g (buoyant)", 1.0, "buoyant"),
    GravityPreset("mars", "Mars 0.38 g (buoyant)", 0.38, "buoyant"),
    GravityPreset("moon", "Lunar 0.16 g (buoyant)", 0.16, "buoyant"),
    GravityPreset("ug_quiescent", "µg, quiescent", 0.0, "quiescent"),
    GravityPreset("ug_forced_flow", "µg, forced flow", 0.0, "forced_flow"),
)

UG_LABELS = {"quiescent": "µg, quiescent", "forced_flow": "µg, forced flow"}


def check_ug_label(label: str, g: float, flow: str | None) -> None:
    """Shared rule (config + models): g = 0 needs a µg flow condition named in the label; g > 0 has none."""
    if g == 0:
        if flow not in UG_LABELS:
            raise ValueError(f"g = 0 preset {label!r} must say 'quiescent' or 'forced_flow'")
        if UG_LABELS[flow] not in label:
            raise ValueError(f"g = 0 preset label {label!r} must contain {UG_LABELS[flow]!r}")
    elif flow in UG_LABELS:
        raise ValueError(f"preset {label!r} has g > 0 but a µg flow condition")


@dataclass(frozen=True)
class MissionPreset:
    id: str
    label: str
    o2_pct: float
    pressure_psia: float
    g: float                      # in units of Earth g; ISS microgravity is scored as 0
    status: Literal["sourced", "assumed", "pending_source"]
    source: str
    note: str = ""
    microgravity_flow: Literal["quiescent", "forced_flow"] | None = None   # required when g == 0

    def __post_init__(self) -> None:
        check_ug_label(self.label, self.g, self.microgravity_flow)

    @property
    def po2_psia(self) -> float:
        """Derived, never a score input: O2 partial pressure = (o2_pct / 100) x total pressure."""
        return round(self.o2_pct / 100.0 * self.pressure_psia, 4)


MISSION_PRESETS: tuple[MissionPreset, ...] = (
    MissionPreset("iss", "ISS cabin (µg, forced flow)", 21.0, 14.7, 0.0, "assumed",
                  "assumed: Earth sea-level air (the challenge text gives 14.7 psi as Earth sea-level pressure)",
                  "Earth sea-level air used until an ISS atmosphere source is quoted. Forced flow = cabin ventilation on; "
                  "quiescent µg (ventilation off) is not scored separately", "forced_flow"),
    MissionPreset("lunar", "Lunar habitat (0.16 g)", 34.0, 8.2, 0.16, "sourced", "NTRS 20150021491 (EAWG)",
                  ""),
    MissionPreset("lunar_alt", "Lunar alternate atmosphere (0.16 g)", 28.5, 9.6, 0.16, "sourced", "ICES-2026-324",
                  ""),
    MissionPreset("rover", "Pressurized rover (0.16 g)", 34.0, 8.2, 0.16, "assumed",
                  "Same as lunar preset. Challenge text: Moon base and rovers 'likely 30% or greater ... 10.2 psi or less'",
                  "No rover-specific atmosphere source opened"),
    MissionPreset("mars", "Mars habitat (assumed)", 34.0, 8.2, 0.38, "assumed",
                  "No source: the challenge gives no Mars habitat atmosphere; lunar values reused",
                  ""),
)


@dataclass(frozen=True)
class Config:
    # Stretch coordinates [TM] Sec. 6.1
    r0_cm: float = 0.318
    g0_cm_s2: float = 981.0                                    # [M17]
    # Buoyant-stretch coefficient candidates for the zero-stretch route ONLY (discrete; never slider-driven):
    # 1.44 [M17] calibrated on the BASS-II µg boundary (not independent); 0.82 derived by this project from [OT00]
    # Table 1 (independent of that boundary, not printed in any source). Metadata: K_VARIANTS.
    k_candidates: tuple[float, ...] = (1.44, 0.82)
    # U_b slider for the compensation-factor route ONLY: a literature-value sweep 17 [M17] .. 35 [I25], 20 [H74]
    # marked. Each mark is labelled by origin in U_B_MARKS.
    u_b_min_cm_s: float = 17.0
    u_b_max_cm_s: float = 35.0
    u_b_marks_cm_s: tuple[float, ...] = (17.0, 20.0, 35.0)
    # g presets: every g = 0 entry names its flow condition (µg, quiescent vs µg, forced flow)
    g_presets: tuple[GravityPreset, ...] = GRAVITY_PRESETS
    # [TM] Eq. 6.1: X_O2 = c1 exp(c2 a) + c3 a + c4  (vol%, a in 1/s); valid over the BASS-II concurrent-rod range only
    eq61: tuple[float, float, float, float] = (6.0, -0.5, 0.0167, 13.4)
    # Which adapter feeds the hero (Panel A) and the records file. Swap to "flex" at the H10 gate if it fails.
    hero_adapter: Literal["bass2", "flex"] = "bass2"
    # Gold-30 (07_data_plan §5)
    gold_seed: int = 20261114
    gold_threshold: float = 0.80
    # LLM (pipeline side: R2 reconcile + critic). Key is read from env at call time, never stored here.
    llm_model: str = "claude-opus-5-5"

    def __post_init__(self) -> None:
        if not self.r0_cm > 0:
            raise ValueError("r0_cm must be > 0")
        if not 0 < self.u_b_min_cm_s < self.u_b_max_cm_s:
            raise ValueError("need 0 < u_b_min < u_b_max")
        if not all(self.u_b_min_cm_s <= m <= self.u_b_max_cm_s for m in self.u_b_marks_cm_s):
            raise ValueError("u_b marks must lie inside the slider range")
        labelled = {m.value_cm_s for m in U_B_MARKS}
        if not all(m in labelled for m in self.u_b_marks_cm_s):
            raise ValueError("every u_b mark needs an origin label in U_B_MARKS")
        if not all(k > 0 for k in self.k_candidates):
            raise ValueError("K candidates must be > 0")
        known_k = {v.k for v in K_VARIANTS}
        if not all(k in known_k for k in self.k_candidates):
            raise ValueError("every K candidate needs basis/independence metadata in K_VARIANTS")
        for gp in self.g_presets:
            check_ug_label(gp.label, gp.g, gp.flow if gp.flow != "buoyant" else None)
        if self.hero_adapter not in ("bass2", "flex"):
            raise ValueError("hero_adapter must be 'bass2' or 'flex'")
        if not 0 < self.gold_threshold <= 1:
            raise ValueError("gold_threshold must be in (0, 1]")

    def to_dict(self) -> dict:
        d = asdict(self)
        d["mission_presets"] = [{**asdict(p), "po2_psia_derived": p.po2_psia} for p in MISSION_PRESETS]
        d["u_b_marks"] = [asdict(m) for m in U_B_MARKS if m.value_cm_s in self.u_b_marks_cm_s]
        d["k_variants"] = [asdict(v) for v in K_VARIANTS if v.k in self.k_candidates]
        d["pipeline_version"] = PIPELINE_VERSION
        d["schema_version"] = SCHEMA_VERSION
        return d


DEFAULT = Config()
