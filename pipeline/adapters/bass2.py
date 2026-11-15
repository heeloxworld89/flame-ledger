"""Bass2Adapter: BASS-II (PSI-25) three-way rebuild -> normalized Records.

Composition (each step is its own module so agents work in parallel):
  pipeline.bass2.parse        CSV rows -> raw rows + tokenised FlowSteps (rules R1-R10)
  pipeline.bass2.tm_appendix  TM-20210011385 Appendix A (PDF pp. 111-121) -> per-test cells with locators
  pipeline.bass2.calibrate    pot/fan/air -> cm/s Intervals, per GMT day and restrictor
  pipeline.bass2.join         CSV x Appendix A by run_id (+ confirmation keys) with field precedence (07 §3.3)
  pipeline.bass2.reconcile    rules first, LLM only for the outcome sentence; quote verifier rejects non-verbatim quotes
  pipeline.bass2.facts        never-guess helpers (None + null_reason, unknown vs unstated)
  pipeline.gold.score         gold-30 -> AccuracyReport

Invariants (tests): len(records()) == 129; join 126/129 with unmatched == {O20, O21, O22}; every non-null leaf has prov.
Axes: x = stretch a [1/s] = (3/2)(U/r)(r/r0)^0.5 with r0 = 0.318 cm (TM Sec. 6.1); y = O2 [vol%].
"""
from __future__ import annotations

from functools import lru_cache
from typing import ClassVar

from pipeline.adapters.base import DataAdapter
from pipeline.config import CLEAN_DIR, DEFAULT, Config
from pipeline.models import AccuracyReport, Anomaly, Axis, Interval, LimitPoint, Receipt, Record, SourcedValue

# Anomaly order (ids stable across runs): calibration-sheet blocks first, then per run in CSV row order (join
# anomalies, then record-assembly anomalies, in the order they were raised).


@lru_cache(maxsize=4)
def _build(config: Config) -> tuple[tuple[Record, ...], tuple[Anomaly, ...]]:
    from pipeline import sources
    from pipeline.bass2 import calibrate, join, parse, reconcile
    from pipeline.bass2.rules_run import load_tm

    sources.verify(["psi25_csv", "fan_cal", "readme", "tm", "tm_txt"])     # refuse to run on a hash mismatch
    blocks = calibrate.load_blocks()
    csv_rows = parse.read_csv()
    res = join.join(csv_rows, load_tm())
    join_by_run: dict[str, list[Anomaly]] = {}
    for a in res.anomalies:
        join_by_run.setdefault(a.run_id, []).append(a)

    # reburn rule: same case-folded sample number earlier in chronological order (date, as-run number, CSV row)
    def chron_key(pair):
        raw, tm = pair
        d, _g, _i = reconcile._date_gmt(raw)
        asrun = reconcile._f(tm.cells.get("As-run test number")) if tm else None
        return (d.isoformat() if d else "9999", asrun if asrun is not None else 1e9, raw.psi_row_id)

    prior: dict[str, tuple[str, ...]] = {}
    seen: dict[str, list[str]] = {}
    for raw, _tm in sorted(res.pairs, key=chron_key):
        key = raw.cells["Sample #"].strip().casefold()
        prior[raw.run_id] = tuple(seen.get(key, [])) if key else ()
        if key:
            seen.setdefault(key, []).append(raw.run_id)

    blk_anoms = [Anomaly(anomaly_id="A-0000", **d) for d in calibrate.block_anomalies(blocks)]
    ordered: list[Anomaly] = list(blk_anoms)
    recs: list[tuple[Record, list[Anomaly]]] = []
    ai_log = {}
    _ai_path = CLEAN_DIR / "ai_reconcile_log.json"
    if _ai_path.exists():                       # R2-3 output: verified AI fills for rule-unresolved rows only
        import json as _json
        ai_log = {c["run_id"]: c for c in _json.loads(_ai_path.read_text())["calls"] if c.get("answer")}
    for raw, tm in res.pairs:
        ja = join_by_run.get(raw.run_id, [])
        rec, ra = reconcile.build_record(raw, tm, blocks, config, prior_same_sample=prior[raw.run_id],
                                         join_codes=frozenset(a.reason_code for a in ja), ai=ai_log.get(raw.run_id))
        run_anoms = ja + ra
        ordered += run_anoms
        recs.append((rec, run_anoms))
    # stable renumbering
    renum: dict[int, str] = {}
    final: list[Anomaly] = []
    for i, a in enumerate(ordered, start=1):
        new_id = f"A-{i:04d}"
        renum[id(a)] = new_id
        final.append(a.model_copy(update={"anomaly_id": new_id}))
    out_recs = []
    for rec, run_anoms in recs:
        ids = [renum[id(a)] for a in run_anoms]
        prov = rec.provenance.model_copy(update={"notes": ids})
        out_recs.append(rec.model_copy(update={"anomaly_ids": ids, "provenance": prov}))
    return tuple(out_recs), tuple(final)


class Bass2Adapter(DataAdapter):
    name: ClassVar[str] = "bass2"
    investigation_id: ClassVar[str] = "PSI-25"
    hero_geometry: ClassVar[str] = "rod_concurrent_stagnation"   # Olson cast rods first (07 §1.5); others excluded

    def source_ids(self) -> list[str]:
        return ["psi25_csv", "psi25_xlsx", "fan_cal", "readme", "tm"]

    def records(self) -> list[Record]:
        """parse -> tm_appendix -> join -> calibrate -> reconcile; 129 Records in CSV row order."""
        return list(_build(self.config)[0])

    def limit_points(self) -> list[LimitPoint]:
        """Flattened from records; hero geometry (Olson rods) first, then the rest (excluded_from_hero, with reason)."""
        pts = [p for r in self.records() for p in r.limit_points]
        return [p for p in pts if p.geometry_class == self.hero_geometry] + \
               [p for p in pts if p.geometry_class != self.hero_geometry]

    def anomalies(self) -> list[Anomaly]:
        """Calibration-block anomalies (once) + join + record assembly; ids A-0001.. stable across runs."""
        return list(_build(self.config)[1])

    def accuracy(self) -> AccuracyReport:
        """Re-score from the LOCKED blind labels (data/gold/gold30_blind_v1.csv), so every pipeline run reproduces the
        same report from the same inputs. No lock yet means no score: the placeholder stays, labelled."""
        from pipeline.config import GOLD_DIR
        from pipeline.gold.score import score
        locked = GOLD_DIR / "gold30_blind_v1.csv"
        if not locked.exists():
            raise NotImplementedError("not scored yet: gold-30 blind labels pending")
        return score(locked, write=False)

    def receipt(self, record_id: str, field: str) -> Receipt:
        """The SourcedValue / Interval behind one field of one record, plus the anomalies naming that field."""
        rec = next((r for r in self.records() if r.record_id == record_id), None)
        if rec is None:
            raise KeyError(record_id)
        leaf = getattr(rec, field, None) if field in type(rec).model_fields else rec.adapter_fields.get(field)
        if not isinstance(leaf, (SourcedValue, Interval)):
            raise KeyError(f"{record_id}: no sourced field {field!r}")
        anoms = [a for a in self.anomalies() if a.run_id == rec.run_id and a.field == field]
        if isinstance(leaf, SourcedValue):
            return Receipt(record_id=record_id, field=field, value=leaf.value, unit=leaf.unit, prov=leaf.prov,
                           transform=leaf.transform, confidence=leaf.confidence, anomalies=anoms)
        return Receipt(record_id=record_id, field=field, value=leaf.mid, unit=leaf.unit, prov=leaf.prov,
                       transform=leaf.transform, confidence=leaf.confidence, anomalies=anoms)

    def hero_axes(self) -> tuple[Axis, Axis]:
        return (
            Axis(name="stretch rate a", unit="1/s", formula="a = (3/2)(U/r)(r/r0)^0.5, r0 = 0.318 cm (NASA/TM-20210011385 Sec. 6.1)", scale_default="log"),
            Axis(name="O2", unit="vol%"),
        )
