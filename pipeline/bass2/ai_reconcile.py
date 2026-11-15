"""R2-3. AI reconciliation, ONLY for rows the rules could not resolve. Claude reads the same evidence a human labeller
sees and must return an exact source quote for every value it fills. A value is kept only if a deterministic
string-match check (pipeline.extract.validate.quote_in_source) finds the quote verbatim in the named source cell AND
the value itself appears inside that quote. Anything else stays null, with the reason logged.

What counts as "unresolved" (from data/clean/rules_output.json):
- outcome is null (OUTCOME_UNSTATED or OUTCOME_CONFLICT);
- outcome is extinction/blowoff but fan_setting_raw is null (LIMIT_READING_UNRESOLVED).
Deliberate rule nulls (corrupt or missing O2) are resolved findings, never sent to the model.

Key: ANTHROPIC_API_KEY from the process environment, or from the repo-root .env that Rokib creates. The key is never
printed, logged or written. Run: python3 -m pipeline.bass2.ai_reconcile
Outputs: data/clean/rules_plus_ai_output.json, data/clean/ai_reconcile_log.json (every call, verdict and check).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from datetime import datetime

from pipeline.bass2 import parse
from pipeline.bass2.reconcile import O2_FIN
from pipeline.bass2.tm_appendix import TmRow
from pipeline.config import CLEAN_DIR, DEFAULT, ROOT
from pipeline.extract.validate import normalise_ws, quote_in_source
from pipeline.gold.sample import DHAKA, GUIDE

MODEL = DEFAULT.llm_model if getattr(DEFAULT, "llm_model", None) else "claude-opus-5-5"
SOURCES = ("psi_fan_display", "psi_air_display", "tm_fan_display", "tm_air_display", "tm_observations")
OUTCOMES = ["ignition_failure", "extinction", "blowoff", "no_limit_reached", "unclear"]

SCHEMA = {
    "type": "object",
    "properties": {
        "outcome": {"type": "string", "enum": OUTCOMES},
        "outcome_source": {"type": "string", "enum": list(SOURCES) + ["none"]},
        "outcome_quote": {"type": "string"},
        "fan_setting_raw": {"type": "string"},
        "fan_source": {"type": "string", "enum": list(SOURCES) + ["none"]},
        "fan_quote": {"type": "string"},
    },
    "required": ["outcome", "outcome_source", "outcome_quote", "fan_setting_raw", "fan_source", "fan_quote"],
    "additionalProperties": False,
}

SYSTEM = (
    "You label one BASS-II microgravity flame test from NASA's own records. You see the verbatim PSI-25 table cells "
    "and the verbatim TM-20210011385 Appendix A cells for that test, nothing else. Use only that text.\n\n"
    "Field definitions (identical to the human labelling guide):\n"
    + "\n".join(f"- {g}" for g in GUIDE[1:9])
    + "\n\nRules:\n"
    "- outcome_quote: copy, character for character, the shortest span (at most 25 words) of ONE source cell that "
    "states the outcome, and name that cell in outcome_source. If no cell states it, outcome = \"unclear\", "
    "outcome_source = \"none\", outcome_quote = \"\".\n"
    "- fan_setting_raw: the reading exactly as written in the cell (for example 0.36 or pot 6.0); fan_quote is a "
    "verbatim span of the cell named in fan_source that contains that reading. Use \"N/A\" with source \"none\" "
    "and an empty quote when no limit was reached, and \"unclear\" with source \"none\" when the cells do not say.\n"
    "- Never compute, convert, round or infer a number. Never use outside knowledge. \"unclear\" always beats a guess."
)


def _load_key() -> bool:
    if os.environ.get("ANTHROPIC_API_KEY"):
        return True
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            k, _, v = line.partition("=")
            if k.strip() == "ANTHROPIC_API_KEY" and v.strip():
                os.environ["ANTHROPIC_API_KEY"] = v.strip().strip('"').strip("'")
                return True
    return False


def evidence(raw, tm: TmRow | None) -> dict[str, str]:
    c = tm.cells if tm else {}
    return {
        "psi_fan_display": raw.cells["Fan display"], "psi_air_display": raw.cells["Air display"],
        "tm_fan_display": c.get("Fan display", ""), "tm_air_display": c.get("Air display", ""),
        "tm_observations": c.get("Test observations and anomalies", ""),
    }


def unresolved(run: dict) -> list[str]:
    need = []
    if run["outcome"] is None:
        need += ["outcome", "fan_setting_raw"]
    elif run["outcome"] in ("extinction", "blowoff") and run["fan_setting_raw"] is None:
        need.append("fan_setting_raw")
    return need


# A verbatim quote must also be ABOUT the claimed outcome: it has to contain a word from that outcome's family.
SUPPORT = {
    "ignition_failure": r"ign|sustain|joy|flash|brief|lit\b|light",
    "extinction": r"ext|quench|\bout\b|died|self",
    "blowoff": r"blow|blew",
    "no_limit_reached": r"burn|spread|steady|consum|entire|did not|no ",
}


def check(answer: dict, ev: dict[str, str]) -> dict:
    """Deterministic acceptance. Returns {field: (value | None, reason)}."""
    out = {}
    o, src, q = answer["outcome"], answer["outcome_source"], answer["outcome_quote"]
    if o == "unclear":
        out["outcome"] = (None, "model said unclear")
    elif src not in ev or not quote_in_source(q, ev[src]):
        out["outcome"] = (None, f"outcome quote not found verbatim in {src}")
    elif not re.search(SUPPORT[o], q, re.I):
        out["outcome"] = (None, f"quote is verbatim but has no {o} wording")
    else:
        out["outcome"] = (o, f"quote verified in {src}")
    f, fsrc, fq = answer["fan_setting_raw"], answer["fan_source"], answer["fan_quote"]
    if normalise_ws(f).lower() in ("unclear", ""):
        out["fan_setting_raw"] = (None, "model said unclear")
    elif normalise_ws(f).upper() == "N/A":
        ok = out["outcome"][0] in ("ignition_failure", "no_limit_reached")
        out["fan_setting_raw"] = ("N/A" if ok else None, "N/A follows a verified no-limit outcome" if ok
                                  else "N/A without a verified no-limit outcome")
    elif fsrc not in ev or not quote_in_source(fq, ev[fsrc]):
        out["fan_setting_raw"] = (None, f"fan quote not found verbatim in {fsrc}")
    elif normalise_ws(f) not in normalise_ws(fq):
        out["fan_setting_raw"] = (None, "reading not inside its own quote")
    else:
        out["fan_setting_raw"] = (normalise_ws(f), f"quote verified in {fsrc}")
    return out


def ask(client, run_id: str, ev: dict[str, str]) -> tuple[dict | None, dict]:
    import anthropic
    user = "Test " + run_id + "\n" + "\n".join(f"{k}: {v if v.strip() else '[blank cell]'}" for k, v in ev.items())
    meta = {"model": MODEL, "prompt_sha256": hashlib.sha256((SYSTEM + user).encode()).hexdigest()}
    try:
        resp = client.beta.messages.create(
            model=MODEL, max_tokens=8000, system=SYSTEM,
            messages=[{"role": "user", "content": user}],
            output_config={"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}},
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
        )
    except anthropic.APIStatusError as e:
        return None, {**meta, "error": f"API {e.status_code}"}
    except anthropic.APIConnectionError:
        return None, {**meta, "error": "connection error"}
    meta.update(served_by=resp.model, stop_reason=resp.stop_reason, request_id=resp._request_id)
    if resp.stop_reason != "end_turn":
        return None, {**meta, "error": f"stop_reason {resp.stop_reason}"}
    text = next((b.text for b in resp.content if b.type == "text"), "")
    try:
        return json.loads(text), meta
    except json.JSONDecodeError:
        return None, {**meta, "error": "invalid JSON"}      # fail closed: nothing is filled


def run(only: set[str] | None = None) -> dict:
    if not _load_key():
        sys.exit("ANTHROPIC_API_KEY is not set (env or repo-root .env). Nothing was sent; rules-only output stands.")
    import anthropic
    client = anthropic.Anthropic()
    rules = json.loads((CLEAN_DIR / "rules_output.json").read_text())
    rows = {r.run_id: r for r in parse.read_csv()}
    tm = {r["run_id"]: TmRow(**r) for r in json.loads((CLEAN_DIR / "tm_appendix_a.json").read_text())["rows"]}
    log, merged = [], []
    for run_ in rules["runs"]:
        rid, out = run_["run_id"], dict(run_)
        need = unresolved(run_)
        if need and (only is None or rid in only):
            ev = evidence(rows[rid], tm.get(rid))
            answer, meta = ask(client, rid, ev)
            verdict = check(answer, ev) if answer else {f: (None, meta.get("error", "no answer")) for f in need}
            for f in need:
                val, why = verdict[f]
                if val is not None:
                    out[f] = val
                    out[f + "_method"] = f"ai@{meta.get('served_by', MODEL)}"
            if "outcome" in need and out["outcome"] is not None:
                if out["outcome"] in ("ignition_failure", "no_limit_reached"):
                    out["extinction_o2_pct"] = "N/A"
                    out["fan_setting_raw"] = "N/A" if out["fan_setting_raw"] is None else out["fan_setting_raw"]
                else:                                      # final O2 only if the rules found it usable
                    out["extinction_o2_pct"] = run_["o2_end_pct"]
            log.append({"run_id": rid, "fields": need, "answer": answer, "meta": meta,
                        "verdict": {f: {"value": v, "reason": r} for f, (v, r) in verdict.items()},
                        "o2_end_source": f"csv:row={rows[rid].psi_row_id};col={O2_FIN}"})
        merged.append(out)
    now = datetime.now(DHAKA).isoformat(timespec="minutes")
    (CLEAN_DIR / "rules_plus_ai_output.json").write_text(json.dumps(
        {"method": "rules@v1 + ai (unresolved rows only, verified quotes)", "model": MODEL, "generated_at": now,
         "n_runs": len(merged), "runs": merged}, indent=1, ensure_ascii=False))
    (CLEAN_DIR / "ai_reconcile_log.json").write_text(json.dumps(
        {"generated_at": now, "model": MODEL, "n_calls": len(log), "calls": log}, indent=1, ensure_ascii=False))
    kept = sum(1 for c in log for v in c["verdict"].values() if v["value"] is not None)
    print(f"{len(log)} rows sent, {kept} values kept after the quote check")
    return {"calls": len(log), "kept": kept}


if __name__ == "__main__":
    run()
