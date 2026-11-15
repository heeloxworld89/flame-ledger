"""Rules-only pass over all 129 BASS-II runs -> data/clean/rules_output.json + data/clean/anomalies_log.json.

No LLM, no gold labels read. Every abstention (None) and every ambiguous or dropped value has an anomaly entry with
its reason; nothing is dropped silently (no dropna anywhere). Run: python3 -m pipeline.bass2.rules_run
"""
from __future__ import annotations

import json
from datetime import datetime

from pipeline import sources
from pipeline.bass2 import join, parse, reconcile
from pipeline.bass2.tm_appendix import TmRow
from pipeline.config import CLEAN_DIR
from pipeline.gold.sample import DHAKA

RESOLUTION = {  # reason_code -> (resolution, severity)
    "OUTCOME_UNSTATED": ("null_with_reason", "affects_field"),
    "OUTCOME_CONFLICT": ("needs_review", "affects_field"),
    "O2_MISSING": ("null_with_reason", "affects_field"),
    "O2_CORRUPT_BLANK_RAW": ("null_with_reason", "affects_field"),
    "LIMIT_READING_UNRESOLVED": ("needs_review", "affects_field"),
}


def load_tm() -> list[TmRow]:
    path = CLEAN_DIR / "tm_appendix_a.json"
    if not path.exists():
        from pipeline.bass2 import tm_appendix
        tm_appendix.write_clean(tm_appendix.extract_appendix_a())
    return [TmRow(**r) for r in json.loads(path.read_text())["rows"]]


def run() -> tuple[list[dict], list[dict]]:
    inputs = sources.verify(["psi25_csv", "tm"])        # refuses to run on a hash mismatch
    run.inputs_sha256 = inputs
    csv_rows = parse.read_csv()
    res = join.join(csv_rows, load_tm())
    anomalies = [a.model_dump() for a in res.anomalies]
    out = []
    for raw, tm in res.pairs:
        fields, issues = reconcile.scored_fields(raw, tm)
        fields["tm_ref"] = None if tm is None else f"Table {tm.table}, PDF p. {tm.pdf_page}"
        out.append(fields)
        for it in issues:
            res_, sev = RESOLUTION[it["reason_code"]]
            col = {"outcome": "Test observations and anomalies", "fan_setting_raw": "Fan display"}.get(it["field"])
            if it["field"] in ("o2_end_pct", "extinction_o2_pct"):
                src, loc = "psi25_csv", raw.locator(reconcile.O2_FIN)
            elif it["field"] == "o2_start_pct":
                src, loc = "psi25_csv", raw.locator(reconcile.O2_INI)
            elif col and tm is not None and it["field"] == "outcome":
                src, loc = "tm", tm.locator(col)
            else:
                src, loc = "psi25_csv", raw.locator("Fan display")
            anomalies.append(join.anomaly(raw.run_id, it["field"], src, loc, it["raw"], it["reason_code"], it["reason"],
                                          res_, sev, detected_by="rule:scored_fields@v1").model_dump())
    for i, a in enumerate(anomalies, start=1):           # stable renumbering
        a["anomaly_id"] = f"A-{i:04d}"
    return out, anomalies


def main() -> None:
    out, anomalies = run()
    now = datetime.now(DHAKA).isoformat(timespec="minutes")
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    (CLEAN_DIR / "rules_output.json").write_text(json.dumps(
        {"method": "rules@v1", "generated_at": now, "inputs_sha256": run.inputs_sha256, "n_runs": len(out), "runs": out}, indent=1, ensure_ascii=False))
    (CLEAN_DIR / "anomalies_log.json").write_text(json.dumps(
        {"generated_at": now, "n": len(anomalies), "anomalies": anomalies}, indent=1, ensure_ascii=False))
    abst = {f: sum(1 for r in out if r[f] is None) for f in ("outcome", "extinction_o2_pct", "o2_start_pct", "fan_setting_raw")}
    print(f"{len(out)} runs, {len(anomalies)} anomalies; abstentions per field: {abst}")


if __name__ == "__main__":
    main()
