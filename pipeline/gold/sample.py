"""M-GOLD. Draw the gold-30 sample BEFORE any pipeline output exists, and export the blind labelling sheet.

CONTRACT (07_data_plan §5.1-§5.3, as amended by Rokib's Wave 2 brief, 2026-11-14)
- PURPOSIVE_10 fixed below; 20 random, stratified by PI (RANDOM_PER_PI), seed Config.gold_seed (20261114).
  Within a PI, a seeded shuffle is walked twice: pass 1 takes runs whose GMT test day is not yet in the sample and
  whose material text is not yet used in that PI; pass 2 fills any remaining quota in shuffled order.
- DEVIATION from 07 §5.1: no balancing on "provisional outcome classes" and no outcome coverage constraints. Those
  need a rules-based outcome guess before labelling, which is parser output; the brief forbids any of it near the
  blind sheet. Spread is by PI, test day and material instead. Logged in data/gold/SAMPLING_LOG.md.
- draw_sample(run_ids_by_pi, provisional_outcome, config, strata=None) -> GoldSample. provisional_outcome is ignored
  (kept for signature compatibility); strata maps run_id -> (gmt_day_raw, material_raw).
- export_label_sheet(sample, path=docs/gold/LABEL_SHEET.csv) -> Path: evidence ONLY (verbatim PSI-25 cells and
  verbatim TM Appendix A cells with locators). No parser output, no calibrated flow, no outcome guesses, no group
  membership (purposive vs random) and no hints. Rows in a seeded shuffled order. Blank label columns.
"""
from __future__ import annotations

import csv
import hashlib
import html
import json
import random
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

from pipeline.config import DEFAULT, GOLD_DIR, ROOT, SOURCES, Config

PURPOSIVE_10 = ("O4", "O8b", "O10", "O12", "O22", "P16", "P22b", "B16", "T15", "F3")
RANDOM_PER_PI = {"Olson": 5, "Fernandez-Pello": 3, "Bhattacharjee": 3, "Miller": 4, "T'ien": 4, "Ferkul": 1}
PI_OF_PREFIX = {"O": "Olson", "P": "Fernandez-Pello", "B": "Bhattacharjee", "M": "Miller", "T": "T'ien", "F": "Ferkul"}

# Rokib's label fields (Wave 2 brief). Scored: the first four. notes and confidence are not scored.
LABEL_FIELDS = ("outcome", "extinction_o2_pct", "o2_start_pct", "fan_setting_raw", "notes", "confidence")
SCORED_FIELDS = LABEL_FIELDS[:4]
OUTCOMES = ("ignition_failure", "extinction", "blowoff", "no_limit_reached", "unclear")

SHEET_DIR = ROOT / "docs" / "gold"
DHAKA = timezone(timedelta(hours=6))

PSI_COLS = [  # (sheet column, PSI-25 header exactly as printed)
    ("psi_date", "Date"), ("psi_gmt_day", "GMT"), ("psi_material", "Fuel Sample Material"),
    ("psi_flow_restrictor", "Flow restrictor"), ("psi_fan_display", "Fan display"), ("psi_air_display", "Air display"),
    ("psi_o2_initial_cal", "Calibrated  initial O2 % by vol "), ("psi_o2_final_cal", "Calibrated final O2 % by vol"),
]
TM_COLS = [  # (sheet column, canonical Appendix A header from pipeline.bass2.tm_appendix)
    ("tm_date_gmt", "Actual date (GMT day)"), ("tm_material", "Material"),
    ("tm_flow_config", "Sample distance (flow configuration)"), ("tm_fan_display", "Fan display"),
    ("tm_air_display", "Air display"), ("tm_o2_initial_cal", "Calibrated initial O2, vol%"),
    ("tm_o2_final_cal", "Calibrated final O2, vol%"), ("tm_observations", "Test observations and anomalies"),
]

GUIDE = [
    "LABEL GUIDE (read once). One row = one BASS-II test. Use only the text in this row, plus the cited TM PDF page if you open it. Never use memory of the papers.",
    "outcome: ignition_failure (never held a flame) | extinction (flame went out at low flow: extinguished, quenched) | blowoff (flame blown off at high flow) | no_limit_reached (burned with no extinction or blowoff) | unclear.",
    "extinction_o2_pct: O2 is logged only at test start and end, so write the calibrated FINAL O2 % shown when outcome is extinction or blowoff. N/A for ignition_failure or no_limit_reached.",
    "o2_start_pct: the calibrated INITIAL O2 % by vol for the test, as a number (e.g. 14.8).",
    "fan_setting_raw: the flow-control reading at which the flame went out or blew off, copied exactly as written (e.g. 0.36 or pot 6.0). Take it from the PSI fan cell if it is there; otherwise from the PSI air cell or the TM cells, and say which in notes. N/A when no limit was reached.",
    "unclear = the evidence in this row does not let you decide. It is a real, scored answer: the pipeline only gets it right by also abstaining. unclear always beats a guess.",
    "N/A = the field does not apply to this test (not the same as unclear).",
    "If PSI and TM disagree, pick the value you can defend and explain in notes, or write unclear. Never average, never round, never fix a number in your head.",
    "notes: anything odd (re-ignitions, two limits, a conflicting cell, which cell you used). confidence: high | med | low for the row as a whole.",
    "Do not open pipeline code, data/clean, app/public/data or any parser output until you have said 'labels done'. Fill only the six empty columns on the right; leave everything else untouched.",
]


@dataclass
class GoldSample:
    ids: list[str] = field(default_factory=list)
    seed: int = 0
    attempts: list[str] = field(default_factory=list)
    purposive: list[str] = field(default_factory=list)
    random_by_pi: dict[str, list[str]] = field(default_factory=dict)


def draw_sample(run_ids_by_pi: dict[str, list[str]], provisional_outcome: dict[str, str] | None = None,
                config: Config = DEFAULT, strata: dict[str, tuple[str, str]] | None = None) -> GoldSample:
    """Deterministic for a given seed. provisional_outcome is deliberately unused (see module docstring)."""
    strata = strata or {}
    seed = config.gold_seed
    rng = random.Random(seed)
    chosen = list(PURPOSIVE_10)
    days = {strata[r][0] for r in chosen if r in strata}
    random_by_pi: dict[str, list[str]] = {}
    for pi in sorted(RANDOM_PER_PI):                      # fixed order -> deterministic rng stream
        quota = RANDOM_PER_PI[pi]
        pool = sorted(r for r in run_ids_by_pi.get(pi, []) if r not in chosen)
        rng.shuffle(pool)
        mats = {strata[r][1] for r in chosen if r in strata and r[0] == pool[0][0]} if pool else set()
        picked: list[str] = []
        for r in pool:                                    # pass 1: new day and new material
            if len(picked) == quota:
                break
            day, mat = strata.get(r, ("", ""))
            if (not day or day not in days) and (not mat or mat not in mats):
                picked.append(r)
                days.add(day)
                mats.add(mat)
        for r in pool:                                    # pass 2: fill the quota in shuffled order
            if len(picked) == quota:
                break
            if r not in picked:
                picked.append(r)
        if len(picked) < quota:
            raise ValueError(f"{pi}: only {len(picked)} runs available for a quota of {quota}")
        random_by_pi[pi] = picked
        chosen.extend(picked)
    return GoldSample(ids=chosen, seed=seed, attempts=[f"seed {seed}: drawn, no outcome constraints (by design)"],
                      purposive=list(PURPOSIVE_10), random_by_pi=random_by_pi)


def _norm_material(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def build_real_sample(config: Config = DEFAULT):
    """Universe = the 129 PSI-25 runs. Returns (sample, csv_rows_by_id, tm_rows_by_id)."""
    from pipeline.bass2 import parse
    rows = {r.run_id: r for r in parse.read_csv()}
    missing = [r for r in PURPOSIVE_10 if r not in rows]
    if missing:
        raise ValueError(f"purposive ids not in PSI-25: {missing}")
    by_pi: dict[str, list[str]] = {}
    for rid, r in rows.items():
        pi = r.cells["PI"].strip()
        if PI_OF_PREFIX[rid[0]] != pi:
            raise ValueError(f"{rid}: PI column {pi!r} does not match its prefix")
        by_pi.setdefault(pi, []).append(rid)
    strata = {rid: (r.cells["GMT"].strip(), _norm_material(r.cells["Fuel Sample Material"])) for rid, r in rows.items()}
    sample = draw_sample(by_pi, None, config, strata)
    tm_path = ROOT / "data" / "clean" / "tm_appendix_a.json"
    tm = {r["run_id"]: r for r in json.loads(tm_path.read_text())["rows"]}
    return sample, rows, tm, strata


def _sheet_rows(sample: GoldSample, rows, tm, seed: int) -> list[dict]:
    order = list(sample.ids)
    random.Random(seed + 1).shuffle(order)                # hides which rows are purposive
    out = []
    for n, rid in enumerate(order, start=1):
        r = rows[rid]
        d = {"row_no": n, "run_id": rid, "pi": r.cells["PI"].strip(),
             "psi_locator": f"PSI-25 CSV data row {r.psi_row_id}"}
        for col, hdr in PSI_COLS:
            d[col] = r.cells[hdr]
        t = tm.get(rid)
        if t is None:
            d["tm_ref"] = "not in TM-20210011385 Appendix A"
            for col, _ in TM_COLS:
                d[col] = ""
        else:
            d["tm_ref"] = (f"TM-20210011385 Table {t['table']}, PDF page {t['pdf_page']} "
                           f"(printed {t['printed_page']}), row {rid}")
            for col, hdr in TM_COLS:
                d[col] = t["cells"].get(hdr, "[blank cell]")
        for f in LABEL_FIELDS:
            d[f] = ""
        out.append(d)
    return out


def export_label_sheet(sample: GoldSample, rows, tm, path: Path | None = None) -> Path:
    path = Path(path) if path else SHEET_DIR / "LABEL_SHEET.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    data = _sheet_rows(sample, rows, tm, sample.seed)
    cols = list(data[0])
    with open(path, "w", newline="", encoding="utf-8") as fh:
        for i, line in enumerate(GUIDE, start=1):
            fh.write(f"# {i}. {line}\n")
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(data)
    _export_html(data, cols, path.with_suffix(".html"))
    return path


def read_label_sheet(path: Path) -> list[dict]:
    """Inverse of export: skip the '#' guide lines."""
    with open(path, encoding="utf-8-sig", newline="") as fh:
        lines = [ln for ln in fh if not ln.startswith("#")]
    return list(csv.DictReader(lines))


def _export_html(data: list[dict], cols: list[str], path: Path) -> None:
    ev = [c for c in cols if c not in LABEL_FIELDS]
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    guide = "".join(f"<li>{html.escape(g)}</li>" for g in GUIDE)
    opts = "".join(f'<option value="{o}">' for o in (*OUTCOMES, "N/A"))
    path.write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Gold-30 label sheet</title>
<style>
:root{{--bg:#0f1115;--fg:#e6e6e6;--mut:#9aa3ad;--line:#2a2f37;--card:#161a20;--acc:#f0a030}}
body{{margin:0;background:var(--bg);color:var(--fg);font:14px/1.45 ui-sans-serif,system-ui,sans-serif;padding:16px}}
h1{{font-size:18px;margin:0 0 8px}} ol{{color:var(--mut);max-width:1100px;padding-left:20px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:12px;margin:12px 0;max-width:1100px}}
.ev{{display:grid;grid-template-columns:170px 1fr;gap:2px 12px;font-family:ui-monospace,Menlo,monospace;font-size:12.5px}}
.ev b{{color:var(--mut);font-weight:400}} .lab{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:8px;margin-top:10px}}
label{{font-size:12px;color:var(--mut)}} input,select{{width:100%;box-sizing:border-box;background:#0b0d10;color:var(--fg);border:1px solid var(--line);border-radius:4px;padding:5px}}
button{{background:var(--acc);border:0;border-radius:4px;padding:8px 14px;font-weight:600;cursor:pointer}}
.top{{position:sticky;top:0;background:var(--bg);padding:8px 0;z-index:1;display:flex;gap:12px;align-items:center}}
</style></head><body>
<h1>Gold-30 blind label sheet</h1><ol>{guide}</ol>
<div class="top"><button id="dl">Download LABEL_SHEET.csv</button><span id="st" style="color:var(--mut)"></span></div>
<datalist id="oc">{opts}</datalist><div id="rows"></div>
<script>
const D={payload}, EV={json.dumps(ev)}, LF={json.dumps(list(LABEL_FIELDS))}, G={json.dumps(GUIDE)};
const KEY="gold30-labels-v1"; let S={{}}; try{{S=JSON.parse(localStorage.getItem(KEY)||"{{}}")}}catch(e){{}}
const esc=s=>String(s).replace(/[&<>"]/g,c=>({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c]));
document.getElementById("rows").innerHTML=D.map(r=>`<div class="card"><div class="ev">${{EV.map(c=>`<b>${{c}}</b><span>${{esc(r[c])}}</span>`).join("")}}</div>
<div class="lab">${{LF.map(f=>`<div><label>${{f}}</label>${{f==="confidence"?`<select data-r="${{r.run_id}}" data-f="${{f}}"><option></option><option>high</option><option>med</option><option>low</option></select>`:`<input data-r="${{r.run_id}}" data-f="${{f}}" ${{f==="outcome"?'list="oc"':""}}>`}}</div>`).join("")}}</div></div>`).join("");
document.querySelectorAll("[data-r]").forEach(el=>{{el.value=(S[el.dataset.r]||{{}})[el.dataset.f]||"";
 el.addEventListener("input",()=>{{(S[el.dataset.r]=S[el.dataset.r]||{{}})[el.dataset.f]=el.value;try{{localStorage.setItem(KEY,JSON.stringify(S))}}catch(e){{}};count()}})}});
function count(){{const n=D.filter(r=>LF.slice(0,4).every(f=>((S[r.run_id]||{{}})[f]||"").trim())).length;document.getElementById("st").textContent=n+" / "+D.length+" rows have all four scored fields (saved in this browser only, download to keep)"}}count();
const q=v=>/[",\\n]/.test(v)?'"'+String(v).replace(/"/g,'""')+'"':String(v);
document.getElementById("dl").onclick=()=>{{const cols=Object.keys(D[0]);
 const lines=G.map((g,i)=>"# "+(i+1)+". "+g).concat([cols.join(",")]).concat(D.map(r=>cols.map(c=>q(LF.includes(c)?((S[r.run_id]||{{}})[c]||""):r[c])).join(",")));
 const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([lines.join("\\n")+"\\n"],{{type:"text/csv"}}));a.download="LABEL_SHEET.csv";a.click()}};
</script></body></html>
""", encoding="utf-8")


def write_sampling_log(sample: GoldSample, strata, sheet: Path) -> Path:
    path = GOLD_DIR / "SAMPLING_LOG.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    sha = hashlib.sha256(sheet.read_bytes()).hexdigest()
    days = sorted({strata[r][0] for r in sample.ids}, key=lambda x: (len(x), x))
    mats = sorted({strata[r][1] for r in sample.ids})
    now = datetime.now(DHAKA).strftime("%Y-%m-%d %H:%M %Z")
    lines = [
        "# Gold-30 sampling log", "",
        f"- Drawn: {now}, before any parser, calibration or outcome output exists (`records.json` is still the "
        "placeholder; `pipeline/bass2/reconcile.py` is unimplemented).",
        f"- Seed: {sample.seed}. Attempts: {'; '.join(sample.attempts)}.",
        "- Universe: the 129 runs in the PSI-25 CSV. Unit: one run.",
        f"- Purposive 10 (pre-registered in Wave 1, `pipeline/gold/sample.py`): {', '.join(sample.purposive)}.",
        *[f"- Random, {pi}: {', '.join(ids)}" for pi, ids in sample.random_by_pi.items()],
        f"- Spread: {len(days)} distinct GMT test days ({', '.join(days)}); {len(mats)} distinct material strings; 6 PIs.",
        "- Deviation from 07 §5.1: no balancing on provisional outcome classes and no outcome coverage constraints, "
        "because those need a rules-based outcome guess before blind labelling. Stratified by PI, then spread across "
        "test days and materials (two-pass seeded walk).",
        f"- Sheet: `docs/gold/LABEL_SHEET.csv`, SHA-256 `{sha}` (blank labels). Row order is a seeded shuffle "
        f"(seed {sample.seed + 1}); the sheet does not mark purposive vs random.",
        "",
        "## Pre-registered scoring (fixed before any label exists)", "",
        f"- Scored fields: {', '.join(SCORED_FIELDS)} (Rokib's Wave 2 field list). `notes` and `confidence` are not scored.",
        "- Primary metric: micro field accuracy = correct / scored over the scored fields for all 30 runs, with a "
        "Wilson 95% interval. Also per field, outcome k/30, Olson-only, random-20 vs purposive-10, and rules-only vs rules+AI.",
        "- outcome: exact enum match. o2_start_pct, extinction_o2_pct: numeric match within 0.05. fan_setting_raw: "
        "the numeric value of the token matches when both parse as one number (`.36` = `0.36`, `pot 6.0` = `6.0`); "
        "otherwise case- and whitespace-normalised string match.",
        "- Gold `unclear`: scored. The pipeline is correct only if it abstains (null plus an anomaly-log entry).",
        "- Gold `N/A`: excluded from the denominator, unless the pipeline asserted a value there, which counts as wrong.",
        "- H10 accuracy criterion: micro >= 0.80 on the blind labels (the join criterion in CHECKPOINTS.md is unchanged). "
        "Gold is never edited to match the pipeline; adjudication changes need a one-line reason and are reported "
        "separately from the blind score.",
    ]
    path.write_text("\n".join(lines) + "\n")
    (GOLD_DIR / "gold30_sample.json").write_text(json.dumps(
        {"seed": sample.seed, "ids": sample.ids, "purposive": sample.purposive, "random_by_pi": sample.random_by_pi,
         "sheet_sha256": sha, "drawn_at": now, "scored_fields": list(SCORED_FIELDS)}, indent=1))
    return path


if __name__ == "__main__":
    s, rows, tm, strata = build_real_sample()
    sheet = export_label_sheet(s, rows, tm)
    log = write_sampling_log(s, strata, sheet)
    print(sheet, log, sep="\n")
