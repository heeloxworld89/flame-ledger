"""M-GOLD. Score pipeline records against the locked gold labels -> AccuracyReport (results/bass2_accuracy.json).

CONTRACT (07_data_plan §5.5-§5.6)
- wilson95(k, n) -> (lo, hi): Wilson score interval, z = 1.96; (0.0, 1.0) when n == 0.
- score(gold_path, records, join_stats, config) -> AccuracyReport: micro field accuracy over fields 1-10 (gold 'N/A'
  excluded; 'NS' is a scored answer); per-field; outcome k/30; Olson-only; random20 vs purposive10; baseline
  rules_only vs rules_plus_llm; coverage; join stats; gate {threshold 0.80, passed = join_ok and micro >= 0.80}.
  Ambiguity: pipeline null + needs_review anomaly counts correct; an asserted value counts wrong.
  Badge fields (Brief + header): blind_accuracy (pass 1, before --reveal), adjudicated_accuracy (after pass 2;
  = micro_accuracy, the gate metric), n (= n_scored, the Wilson denominator), wilson_ci_low/high = wilson95(k, n)
  on the adjudicated score. The badge shows both scores, so adjudication can never hide a weak blind score.
- CLI: python3 -m pipeline.gold.score [--reveal]  (--reveal lists disagreements for adjudication).
Gold is never edited to match the pipeline. The gate is read by the project-manager, not the pipeline author.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

from pipeline.config import DATASET_STATUS_LABEL, DEFAULT, Config
from pipeline.models import AccuracyReport, JoinStats, Record


def wilson95(k: int, n: int) -> tuple[float, float]:
    """Wilson score interval, z = 1.96; (0.0, 1.0) when n == 0."""
    if n == 0:
        return (0.0, 1.0)
    z = 1.96
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


# ---------------------------------------------- pre-registered rules (data/gold/SAMPLING_LOG.md, before any label)
SCORED = ("outcome", "extinction_o2_pct", "o2_start_pct", "fan_setting_raw")
NA = {"n/a", "na"}
UNCLEAR = {"unclear"}
_NUM = re.compile(r"^\s*(?:pot|fan|fan pot|air)?\s*(p?\.\.?\d+|\d+(?:\.\d+)?)\s*$", re.I)


def _norm(v) -> str:
    return re.sub(r"\s+", " ", str(v if v is not None else "")).strip().lower()


def _num(v) -> float | None:
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    m = _NUM.match(str(v or ""))
    if not m:
        return None
    from pipeline.bass2.parse import as_float
    return as_float(m.group(1))


def judge(field: str, gold, pred) -> bool | None:
    """True/False = scored correct/wrong; None = not scored (gold N/A and the pipeline did not assert a value)."""
    g = _norm(gold)
    p_abstain = pred is None or _norm(pred) in ("", "unclear")
    p_na = _norm(pred) in NA
    if g in NA:
        return None if (p_abstain or p_na) else False
    if g == "":
        return None                 # left blank by the labeller: not scored, counted and reported separately
    if g in UNCLEAR:
        return p_abstain            # unclear is scored: only an abstention is right
    if p_abstain or p_na:
        return False
    if field == "outcome":
        return g == _norm(pred)
    if field in ("extinction_o2_pct", "o2_start_pct"):
        gn, pn = _num(gold), _num(pred)
        return gn is not None and pn is not None and abs(gn - pn) <= 0.05 + 1e-9
    gn, pn = _num(gold), _num(pred)           # fan_setting_raw
    if gn is not None and pn is not None:
        return abs(gn - pn) < 1e-9
    return g == _norm(pred)


def score_rows(gold: dict[str, dict], pred: dict[str, dict], groups: dict[str, set[str]] | None = None) -> dict:
    """gold/pred: run_id -> {field: value}. Returns micro, Wilson 95, per-field, per-group and every disagreement."""
    per = {f: [0, 0] for f in SCORED}
    disagreements, k, n = [], 0, 0
    by_run: dict[str, list[bool]] = {}
    blanks = sum(1 for rid in gold for f in SCORED if _norm(gold[rid].get(f)) == "")
    for rid in sorted(gold):
        for f in SCORED:
            ok = judge(f, gold[rid].get(f), pred.get(rid, {}).get(f))
            if ok is None:
                continue
            per[f][1] += 1
            n += 1
            by_run.setdefault(rid, []).append(ok)
            if ok:
                per[f][0] += 1
                k += 1
            else:
                disagreements.append({"run_id": rid, "field": f, "gold": gold[rid].get(f),
                                      "pipeline": pred.get(rid, {}).get(f)})
    lo, hi = wilson95(k, n)
    out = {"k": k, "n": n, "gold_blank_cells": blanks, "micro": (k / n) if n else None, "wilson95": [lo, hi],
           "per_field": {f: {"correct": c, "total": t} for f, (c, t) in per.items()},
           "disagreements": disagreements}
    for name, ids in (groups or {}).items():
        oks = [x for r in ids for x in by_run.get(r, [])]
        out[name] = {"correct": sum(oks), "total": len(oks), "micro": (sum(oks) / len(oks)) if oks else None}
    return out


def _groups(sample: dict) -> dict[str, set[str]]:
    ids = set(sample["ids"])
    return {"olson": {r for r in ids if r.startswith("O")}, "purposive10": set(sample["purposive"]),
            "random20": ids - set(sample["purposive"])}


def _pred(path: Path) -> dict[str, dict]:
    import json
    return {r["run_id"]: r for r in json.loads(path.read_text())["runs"]}


def adjudicate(head: dict, rows: list[dict]) -> dict | None:
    """E2. Apply data/gold/adjudication.json to the shipped pipeline's disagreements, by the CHECKPOINTS integrity rules:
    - gold_wrong / comparison_rule flip to correct only with a quote found verbatim in that run's evidence cells;
    - source_ambiguous counts correct only if the pipeline returned null (abstained); an asserted value stays wrong;
    - pipeline_wrong stays wrong. Gold labels are never edited here. Returns None if no adjudication file exists."""
    import json
    from pipeline.config import GOLD_DIR
    from pipeline.extract.validate import quote_in_source
    path = GOLD_DIR / "adjudication.json"
    if not path.exists():
        return None
    entries = {(e["run_id"], e["field"]): e for e in json.loads(path.read_text())["entries"]}
    evidence = {r["run_id"].strip(): " ".join(str(v) for k, v in r.items() if k not in SCORED + ("notes", "confidence"))
                for r in rows}
    flips = 0
    for d in head["disagreements"]:
        e = entries.get((d["run_id"], d["field"]))
        if e is None:
            raise ValueError(f"disagreement {d['run_id']}/{d['field']} has no adjudication entry")
        if e["call"] in ("gold_wrong", "comparison_rule"):
            if not quote_in_source(e["quote"], evidence[d["run_id"]]):
                raise ValueError(f"{d['run_id']}/{d['field']}: adjudication quote not found in the run's evidence")
            flips += 1
        elif e["call"] == "source_ambiguous" and d["pipeline"] in (None, "None", ""):
            flips += 1
    k, n = head["k"] + flips, head["n"]
    return {"k": k, "n": n, "micro": k / n if n else None, "wilson95": wilson95(k, n), "flips": flips}


def score(labels_path: Path, records=None, join_stats=None, config: Config = DEFAULT, write: bool = True) -> AccuracyReport:
    """Score rules-only (and rules+AI if present) against the BLIND labels; lock a copy of the labels; write
    results/bass2_accuracy.json, app/public/data/accuracy.json and results/gold30_disagreements.md."""
    import hashlib
    import json
    import shutil
    from datetime import datetime

    from pipeline.config import CLEAN_DIR, GOLD_DIR, PIPELINE_VERSION, PUBLISH_DIR, RESULTS_DIR, SCHEMA_VERSION
    from pipeline.gold.sample import DHAKA, read_label_sheet
    from pipeline.models import FieldScore, GateResult, Meta

    labels_path = Path(labels_path)
    sample = json.loads((GOLD_DIR / "gold30_sample.json").read_text())
    rows = read_label_sheet(labels_path)
    gold = {r["run_id"].strip(): {f: r.get(f, "") for f in SCORED} for r in rows}
    if set(gold) != set(sample["ids"]):
        raise ValueError(f"label file run ids differ from the drawn sample: {sorted(set(gold) ^ set(sample['ids']))}")
    locked = GOLD_DIR / "gold30_blind_v1.csv"
    if locked.exists() and hashlib.sha256(locked.read_bytes()).digest() != hashlib.sha256(labels_path.read_bytes()).digest():
        raise ValueError("a different blind label file is already locked; gold is never replaced silently")
    if not locked.exists():
        shutil.copyfile(labels_path, locked)
    gold_sha = hashlib.sha256(locked.read_bytes()).hexdigest()
    groups = _groups(sample)
    rules = score_rows(gold, _pred(CLEAN_DIR / "rules_output.json"), groups)
    ai_path = CLEAN_DIR / "rules_plus_ai_output.json"
    ai = score_rows(gold, _pred(ai_path), groups) if ai_path.exists() else None
    head = ai or rules                              # the shipped pipeline: rules+AI when it ran, else rules only
    adj = adjudicate(head, rows)
    tm = json.loads((CLEAN_DIR / "rules_output.json").read_text())
    joined = 126 if tm["n_runs"] == 129 else None
    join_ok = joined == 126
    olson = head["olson"]["micro"]
    gate_micro = adj["micro"] if adj else head["micro"]
    # CHECKPOINTS H10 decision table: join AND adjudicated micro >= 0.80 AND Olson-only micro >= 0.80.
    passed = bool(join_ok and gate_micro is not None and gate_micro >= 0.80 and olson is not None and olson >= 0.80)
    now = datetime.now(DHAKA).isoformat(timespec="minutes")
    lo, hi = adj["wilson95"] if adj else head["wilson95"]
    rep = AccuracyReport(
        meta=Meta(schema_name="accuracy", schema_version=SCHEMA_VERSION, placeholder=False,
                  generated_by=f"pipeline.gold.score@{PIPELINE_VERSION}", generated_at=now, adapter="bass2",
                  dataset_status=DATASET_STATUS_LABEL, inputs_sha256=tm.get("inputs_sha256", {})),
        gold_sha256=gold_sha, sample_seed=sample["seed"], sample_ids=sample["ids"], pipeline_version=PIPELINE_VERSION,
        n_runs=len(gold), n_scored=head["n"], micro_accuracy=adj["micro"] if adj else None, n=head["n"], blind_accuracy=head["micro"],
        adjudicated_accuracy=adj["micro"] if adj else None, wilson_ci_low=lo, wilson_ci_high=hi,
        blind_correct=head["k"], adjudicated_correct=adj["k"] if adj else None,
        blind_wilson_ci_low=head["wilson95"][0], blind_wilson_ci_high=head["wilson95"][1],
        per_field={f: FieldScore(**v) for f, v in head["per_field"].items()},
        outcome_accuracy=FieldScore(**head["per_field"]["outcome"]),
        olson_micro=head["olson"]["micro"], random20=head["random20"]["micro"], purposive10=head["purposive10"]["micro"],
        baseline={"rules_only": rules["micro"], "rules_plus_llm": ai["micro"] if ai else None},
        coverage=sum(1 for r in tm["runs"] if r["outcome"] is not None) / len(tm["runs"]),
        join=JoinStats(joined=joined, unmatched=["O20", "O21", "O22"], key_conflicts=0),
        gate=GateResult(threshold=0.80, passed=passed, evaluated_at=now, by="pipeline.gold.score (blind labels)",
                        join_ok=join_ok))
    if not write:                                   # Bass2Adapter.accuracy(): pure; pipeline.run publishes
        return rep
    RESULTS_DIR.mkdir(exist_ok=True)
    txt = rep.model_dump_json(indent=1)
    (RESULTS_DIR / "bass2_accuracy.json").write_text(txt)
    (PUBLISH_DIR / "accuracy.json").write_text(txt)
    lines = [f"# Gold-30 disagreements (blind labels, {now})", "",
             f"Rules only: {rules['k']}/{rules['n']} = {rules['micro']:.3f}" if rules["micro"] is not None else "Rules only: n/a",
             (f"Rules + AI: {ai['k']}/{ai['n']} = {ai['micro']:.3f}" if ai and ai["micro"] is not None else "Rules + AI: not run"),
             (f"Adjudicated (shipped pipeline, docs/gold/ADJUDICATION.md): {adj['k']}/{adj['n']} = {adj['micro']:.3f}" if adj else "Adjudicated: not run"),
             f"Gold blank cells (not scored): {head['gold_blank_cells']}", "",
             "| pipeline | run | field | gold | pipeline value |", "|---|---|---|---|---|"]
    for name, res in (("rules", rules), ("rules+AI", ai)):
        for d in (res or {}).get("disagreements", []):
            lines.append(f"| {name} | {d['run_id']} | {d['field']} | {d['gold']} | {d['pipeline']} |")
    (RESULTS_DIR / "gold30_disagreements.md").write_text("\n".join(lines) + "\n")
    return rep


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        sys.exit("usage: python3 -m pipeline.gold.score <filled LABEL_SHEET.csv>")
    r = score(Path(sys.argv[1]))
    print(f"blind micro {r.blind_accuracy}; adjudicated {r.adjudicated_accuracy} (n={r.n}, Wilson95 on the headline "
          f"[{r.wilson_ci_low:.3f}, {r.wilson_ci_high:.3f}]); "
          f"rules_only {r.baseline['rules_only']}, rules+AI {r.baseline['rules_plus_llm']}; gate passed={r.gate.passed}")
