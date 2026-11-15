"""M-RUN. End-to-end orchestrator:  python3 -m pipeline.run [--placeholder] [--adapter bass2|flex]

For each published file (models.PUBLISHED) it calls the real builder. If that builder raises NotImplementedError
(a Wave 1 stub), it publishes a schema-valid PLACEHOLDER with meta.placeholder = true and the TODO as the reason.
Any other exception fails the run (fail closed). Every file is validated against schemas/ before it is written.

Outputs: app/public/data/*.json (deployed), results/<adapter>_accuracy.json (gate input),
         data/clean/provenance_log.jsonl (hash-chained log of this run).
As Wave 2 fills a module, its file flips from placeholder to real with no change here.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

from pipeline import placeholder as ph
from pipeline.adapters import get_adapter
from pipeline.config import CLEAN_DIR, DATASET_STATUS_LABEL, DEFAULT, PIPELINE_VERSION, PUBLISH_DIR, RESULTS_DIR, SCHEMA_VERSION, Config
from pipeline.models import (
    AnomaliesFile, CardsFile, CompensationFile, Meta, PassagesFile, PresetAnswersFile, RankFile, RecordsFile,
    SensitivityFile, UCurveFile, PUBLISHED,
)
from pipeline.provenance.chain import ProvenanceLog, file_sha256
from pipeline.publish import write_validated


def _load_json(path: Path) -> dict:
    if not path.exists():
        raise NotImplementedError(f"TODO: {path.relative_to(path.parents[2])} not produced yet")
    return json.loads(path.read_text(encoding="utf-8"))


def run(config: Config = DEFAULT, force_placeholder: bool = False, publish_dir: Path = PUBLISH_DIR,
        results_dir: Path = RESULTS_DIR, clean_dir: Path = CLEAN_DIR) -> dict[str, bool]:
    """Build and publish every file. Returns {file name: placeholder?}."""
    run_time = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    adapter = get_adapter(config.hero_adapter, config)
    cfg = config.to_dict()

    def meta(schema: str, placeholder: bool, reason: str | None, with_status: bool = False) -> Meta:
        return Meta(schema_name=schema, schema_version=SCHEMA_VERSION, placeholder=placeholder,
                    placeholder_reason=reason, generated_by=f"pipeline.run@{PIPELINE_VERSION}", generated_at=run_time,
                    adapter=adapter.name, dataset_status=DATASET_STATUS_LABEL if with_status else None, config=cfg)

    # Real builders. Each returns a pydantic file model given a Meta. Imports are local so a stub's import errors
    # cannot break unrelated files.
    def real_records(m):
        return RecordsFile(meta=m, records=adapter.records())

    def real_anomalies(m):
        return AnomaliesFile(meta=m, anomalies=adapter.anomalies())

    cards_cache: dict = {}

    def real_cards(m):
        from pipeline.cards.build import build_cards
        cards_cache["cards"] = build_cards()
        return CardsFile(meta=m, cards=cards_cache["cards"])

    def real_rank(m):
        from pipeline.ranker.rank import DEFAULT_WEIGHTS, rank_all
        if "cards" not in cards_cache:
            raise NotImplementedError("TODO(M-RANK): needs real cards first (M-CARDS)")
        return RankFile(meta=m, presets=ph.presets(), default_weights=dict(DEFAULT_WEIGHTS), rankings=rank_all(cards_cache["cards"]))

    def real_ucurve(m):
        from pipeline.hero.ucurve import build
        points, lines, bands, minimum = build(adapter, config)
        x, y = adapter.hero_axes()
        return UCurveFile(meta=m, geometry=adapter.hero_geometry, x_axis=x, y_axis=y, points=points, lines=lines,
                          bands=bands, minimum=minimum)

    def real_sensitivity(m):
        from pipeline.sensitivity.routes import build_routes
        return SensitivityFile(meta=m, routes=build_routes(_load_json(clean_dir / "panel_quotes.json"), config))

    def real_compensation(m):
        from pipeline.sensitivity.compensation import build_rows
        return CompensationFile(meta=m, rows=build_rows(_load_json(clean_dir / "panel_quotes.json")))

    def real_accuracy(m):
        rep = adapter.accuracy()
        return rep.model_copy(update={"meta": m})

    def real_presets(m):
        data = _load_json(clean_dir / "interpreter_presets.json")   # written by the I1 caching script
        return PresetAnswersFile.model_validate({**data, "meta": m.model_dump()})

    def real_passages(m):
        from pipeline.index.passages import build_passages
        return PassagesFile(meta=m, passages=build_passages())

    plan: list[tuple[str, Callable, Callable, bool]] = [
        ("records.json", real_records, ph.records, True),
        ("anomalies.json", real_anomalies, ph.anomalies, True),
        ("investigations.json", real_cards, ph.cards, False),
        ("rank.json", real_rank, ph.rank, False),
        ("hero_ucurve.json", real_ucurve, lambda m: ph.ucurve(m, adapter), True),
        ("sensitivity.json", real_sensitivity, ph.sensitivity, False),
        ("compensation.json", real_compensation, ph.compensation, False),
        ("accuracy.json", real_accuracy, lambda m: ph.accuracy(m, config), True),
        ("interpreter_presets.json", real_presets, ph.interpreter_presets, False),
        ("passages.json", real_passages, ph.passages, False),
    ]
    assert [p[0] for p in plan] == list(PUBLISHED), "run plan out of sync with models.PUBLISHED"

    status: dict[str, bool] = {}
    with ProvenanceLog(clean_dir / "provenance_log.jsonl", run_time) as log:
        log.write("pipeline_start", pipeline_version=PIPELINE_VERSION, config=cfg)
        for name, real, fallback, with_status in plan:
            stem = PUBLISHED[name]
            model = None
            if not force_placeholder:
                try:
                    model = real(meta(stem, False, None, with_status))
                except NotImplementedError as exc:
                    reason = f"Wave 2: {exc}"
            else:
                reason = "forced with --placeholder"
            if model is None:
                model = fallback(meta(stem, True, reason, with_status))
            path = write_validated(publish_dir / name, stem, model)
            status[name] = model.meta.placeholder
            log.write("file_published", path=name, schema=stem, sha256=file_sha256(path), placeholder=model.meta.placeholder)
            if name == "accuracy.json":
                write_validated(results_dir / f"{adapter.name}_accuracy.json", stem, model)
                _publish_gold(model, publish_dir, log)
        log.write("pipeline_end", n_files=len(status))
    return status


def _publish_gold(report, publish_dir: Path, log) -> None:
    """RB-3: publish the locked gold-30 labels and the adjudication next to accuracy.json, only when the report was scored
    from exactly this lock (SHA-256 match). Byte copies: nothing is re-encoded."""
    import hashlib
    import shutil
    from pipeline.config import GOLD_DIR
    lock = GOLD_DIR / "gold30_blind_v1.csv"
    sha = getattr(report, "gold_sha256", None)
    if report.meta.placeholder or not lock.exists() or not sha or hashlib.sha256(lock.read_bytes()).hexdigest() != sha:
        return
    out = publish_dir / "gold"                   # a subfolder: the top level holds exactly the schema-validated set
    out.mkdir(parents=True, exist_ok=True)
    for src in (lock, GOLD_DIR / "adjudication.json"):
        if src.exists():
            shutil.copyfile(src, out / src.name)
            log.write("file_published", path=f"gold/{src.name}", schema=None, sha256=file_sha256(out / src.name), placeholder=False)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m pipeline.run", description=__doc__.splitlines()[0])
    ap.add_argument("--placeholder", action="store_true", help="publish placeholders for every file")
    ap.add_argument("--adapter", choices=["bass2", "flex"], default=DEFAULT.hero_adapter)
    args = ap.parse_args(argv)
    config = replace(DEFAULT, hero_adapter=args.adapter)
    status = run(config, force_placeholder=args.placeholder)
    width = max(map(len, status))
    for name, is_ph in status.items():
        print(f"  {name:<{width}}  {'PLACEHOLDER' if is_ph else 'real'}")
    print(f"wrote {len(status)} schema-valid files to {PUBLISH_DIR} (adapter={config.hero_adapter})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
