"""Placeholder payloads for every published file. Infrastructure, not feature code.

GUARDRAILS #4/#9: placeholders contain NO science numbers. Lists are empty; scores are null. The only values present
are contract constants from config.py that already carry a source (mission presets, slider range, axis definitions).
Every placeholder file has meta.placeholder = true and a reason; the UI shows a banner.
"""
from __future__ import annotations

from pipeline.adapters.base import DataAdapter
from pipeline.config import DEFAULT, MISSION_PRESETS, PIPELINE_VERSION, REFUSAL, Config
from pipeline.models import (
    AccuracyReport, AnomaliesFile, AnswerRefusal, CardsFile, CompensationFile, GateResult, InterpreterAnswer,
    JoinStats, Meta, MinimumReport, MissionPreset, PassagesFile, PresetAnswersFile, RankFile, RankResult,
    RecordsFile, SensitivityFile, UCurveFile,
)
from pipeline.ranker.rank import DEFAULT_WEIGHTS


def presets() -> list[MissionPreset]:
    return [MissionPreset(id=p.id, label=p.label, o2_pct=p.o2_pct, pressure_psia=p.pressure_psia,
                          po2_psia_derived=p.po2_psia, g=p.g, microgravity_flow=p.microgravity_flow,
                          status=p.status, source=p.source, note=p.note) for p in MISSION_PRESETS]


def records(meta: Meta) -> RecordsFile:
    return RecordsFile(meta=meta, records=[])


def anomalies(meta: Meta) -> AnomaliesFile:
    return AnomaliesFile(meta=meta, anomalies=[])


def cards(meta: Meta) -> CardsFile:
    return CardsFile(meta=meta, cards=[])


def rank(meta: Meta) -> RankFile:
    return RankFile(meta=meta, presets=presets(), default_weights=dict(DEFAULT_WEIGHTS),
                    rankings=[RankResult(preset_id=p.id, weights=dict(DEFAULT_WEIGHTS), rows=[]) for p in MISSION_PRESETS])


def ucurve(meta: Meta, adapter: DataAdapter) -> UCurveFile:
    x, y = adapter.hero_axes()
    return UCurveFile(meta=meta, geometry=adapter.hero_geometry, x_axis=x, y_axis=y, points=[], lines=[], bands=[],
                      minimum=MinimumReport())


def sensitivity(meta: Meta) -> SensitivityFile:
    return SensitivityFile(meta=meta, routes=[])


def compensation(meta: Meta) -> CompensationFile:
    return CompensationFile(meta=meta, rows=[])


def accuracy(meta: Meta, config: Config = DEFAULT) -> AccuracyReport:
    return AccuracyReport(
        meta=meta, gold_sha256=None, sample_seed=config.gold_seed, sample_ids=[], pipeline_version=PIPELINE_VERSION,
        n_runs=0, n_scored=0, micro_accuracy=None, n=None, blind_accuracy=None, adjudicated_accuracy=None,
        wilson_ci_low=None, wilson_ci_high=None,
        per_field={}, outcome_accuracy=None, olson_micro=None, random20=None, purposive10=None,
        baseline={"rules_only": None, "rules_plus_llm": None}, coverage=None,
        join=JoinStats(joined=None, unmatched=[], key_conflicts=None),
        gate=GateResult(threshold=config.gold_threshold, passed=None, evaluated_at=None, by=None, join_ok=None),
    )


def interpreter_presets(meta: Meta) -> PresetAnswersFile:
    refusal = AnswerRefusal(kind="refusal", question="(placeholder) The interpreter is not built yet.",
                            text=REFUSAL, reason_code="not_implemented", cached=True)
    return PresetAnswersFile(meta=meta, answers=[InterpreterAnswer(refusal)])


def passages(meta: Meta) -> PassagesFile:
    return PassagesFile(meta=meta, passages=[])
