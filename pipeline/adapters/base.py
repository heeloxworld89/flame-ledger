"""The ONE data-adapter interface. Bass2Adapter and FlexAdapter both implement it and emit the same
`Record` / `LimitPoint` / `Anomaly` / `AccuracyReport` shapes (pipeline/models.py), so the UI, ranker and
interpreter never know which dataset feeds the hero.

CONTRACT (all methods are pure functions of the raw files + Config; no network; deterministic order):
- name: "bass2" | "flex";  investigation_id: "PSI-25" | "PSI-69"
- hero_geometry: the ONE GeometryClass the hero panel shows (BASS-II: rod_concurrent_stagnation; FLEX: droplet).
                  Points of any other geometry are excluded from the hero with a reason, never pooled.
- source_ids()          -> source ids from config.SOURCES this adapter reads (hash-checked by pipeline.sources)
- records()             -> list[Record], one per raw table row, ALWAYS (BASS-II: 129; FLEX: 274). A row that cannot be
                           extracted is still a Record with status="unextracted" and >= 1 anomaly. Sorted by run order.
- limit_points()        -> list[LimitPoint] for the hero panel (flattened from records; excluded points kept with
                           excluded_from_hero=True and a reason)
- anomalies()           -> list[Anomaly]; every anomaly.run_id exists in records(); ids stable across runs
- accuracy()            -> AccuracyReport (BASS-II: gold-30; FLEX: 20-row hand check + PSI-117 consistency)
- receipt(record_id, field) -> Receipt: value, unit, prov[], transform, anomalies touching that field.
                           Raises KeyError for an unknown record or field.
- hero_axes()           -> (x Axis, y Axis) for Panel A (BASS-II: stretch a vs O2; FLEX: d_ext/d0 vs O2)

Failure rule: unimplemented -> NotImplementedError (pipeline.run then publishes a flagged placeholder);
any other exception fails the run (fail closed). Never return partial data silently.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar, get_args

from pipeline.config import DEFAULT, Config
from pipeline.models import AccuracyReport, Anomaly, Axis, GeometryClass, LimitPoint, Receipt, Record


class DataAdapter(ABC):
    name: ClassVar[str]
    investigation_id: ClassVar[str]
    hero_geometry: ClassVar[str]          # one of models.GeometryClass

    def __init__(self, config: Config = DEFAULT) -> None:
        if self.hero_geometry not in get_args(GeometryClass):
            raise ValueError(f"{type(self).__name__}.hero_geometry {self.hero_geometry!r} is not a GeometryClass")
        self.config = config

    @abstractmethod
    def source_ids(self) -> list[str]: ...

    @abstractmethod
    def records(self) -> list[Record]: ...

    @abstractmethod
    def limit_points(self) -> list[LimitPoint]: ...

    @abstractmethod
    def anomalies(self) -> list[Anomaly]: ...

    @abstractmethod
    def accuracy(self) -> AccuracyReport: ...

    @abstractmethod
    def receipt(self, record_id: str, field: str) -> Receipt: ...

    @abstractmethod
    def hero_axes(self) -> tuple[Axis, Axis]: ...


def get_adapter(name: str, config: Config = DEFAULT) -> DataAdapter:
    """Factory used by pipeline.run. `name` comes from Config.hero_adapter."""
    from pipeline.adapters.bass2 import Bass2Adapter
    from pipeline.adapters.flex import FlexAdapter

    registry: dict[str, type[DataAdapter]] = {"bass2": Bass2Adapter, "flex": FlexAdapter}
    if name not in registry:
        raise ValueError(f"unknown adapter {name!r}; expected one of {sorted(registry)}")
    return registry[name](config)
