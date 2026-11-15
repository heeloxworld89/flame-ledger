"""Discovery probe behind docs/plan/07_data_plan.md (NOT pipeline code).

Run from the project root:  python3 -I docs/discovery/scripts/07_data_plan_probe.py
Writes docs/discovery/scripts/out/07_probe.json and prints a summary.

Facts it reproduces (each cited in 07_data_plan.md as [P7-x]):
  P7-A  Appendix A (TM-20210011385, PDF pp. 111-121) extracts with pdfplumber; row count; join vs PSI CSV.
  P7-B  CSV vs TM field agreement (sample #, restrictor, O2, GMT, final CO) and residual Fan/Air text diffs.
  P7-C  The per-test flow-configuration column (header printed as "Sample distance") by PI.
  P7-D  O2 calibration offset (cal - raw) per test, and the blank-raw-cell mechanism behind corrupt final O2.
  P7-E  Date / GMT consistency in the CSV.
  P7-F  Sample-number reuse groups.
  P7-G  FLEX (PSI-69) table messiness.
"""
import csv
import collections
import datetime
import json
import os
import re
import sys

import pdfplumber

ROOT = os.getcwd()
CSV25 = os.path.join(ROOT, "data/raw/psi_experimental_tables/PSI-25_Experimental table_BASS-II.csv")
CSV69 = os.path.join(ROOT, "data/raw/psi_experimental_tables/PSI-69_Experimental table_FLEX.csv")
TM = os.path.join(ROOT, "data/raw/ntrs/TM-20210011385.pdf")
OUT = os.path.join(ROOT, "docs/discovery/scripts/out/07_probe.json")
TID = re.compile(r"[BFMOPT]\d{1,2}[ab]?")


def tm_appendix_a(path):
    """Map every body cell to its header column by x-position (headers are rotated, so text is reversed)."""
    pdf = pdfplumber.open(path)
    recs = {}
    for pg in range(110, 121):  # 0-based PDF pages 110..120 = PDF pages 111..121 = printed 103..113
        page = pdf.pages[pg]
        for tb in page.find_tables():
            hcols = []
            for c in tb.rows[0].cells:
                if c is None:
                    continue
                t = (page.crop(c).extract_text() or "").strip()
                if not t:
                    continue
                t = t.replace("\n", " ")
                lab = t if t.startswith("Test obs") else t[::-1]
                hcols.append((c[0], c[2], re.sub(r"\s+", " ", lab)))
            cur = None
            for row in tb.rows[1:]:
                d = {}
                for c in row.cells:
                    if c is None:
                        continue
                    t = (page.crop(c).extract_text() or "").replace("\n", " ").strip()
                    if not t:
                        continue
                    xc = (c[0] + c[2]) / 2
                    h = next((h for x0, x1, h in hcols if x0 - 1 <= xc <= x1 + 1), "?x%d" % xc)
                    d[h] = (d.get(h, "") + " " + t).strip()
                tid = next((v for k, v in d.items() if "Test number" in k), "")
                if TID.fullmatch(tid):
                    cur = d
                    cur["_pdf_page"] = pg + 1
                    recs[tid] = cur
                elif cur:  # continuation line of a multi-line cell
                    for k, v in d.items():
                        cur[k] = (cur.get(k, "") + " " + v).strip()
    return recs


def g(tr, key):
    k = next((k for k in tr if key in k), None)
    return tr.get(k, "") if k else ""


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def norm_seq(s):
    s = (s or "").replace("–", "-")
    s = re.sub(r"\bp?\.\.?(\d)", r"0.\1", s)  # .36 / p.36 / ..305 -> 0.36 / 0.305
    for a, b in [("extinguished", "extinguished"), ("extinction", "ext"), ("increase", "incr"), ("decrease", "decr"),
                 ("maximum", "max"), ("ignition", "ign"), ("pt ", "pot "), ("etc.", "etc")]:
        s = s.replace(a, b)
    return re.sub(r"[\s,;]+", " ", s.lower()).strip()


def main():
    out = {}
    rows = list(csv.DictReader(open(CSV25, encoding="utf-8-sig")))
    csvd = {r["Test #"].strip(): r for r in rows}
    tm = tm_appendix_a(TM)

    # P7-A join
    ids_csv, ids_tm = set(csvd), set(tm)
    out["P7-A"] = {"tm_rows": len(tm), "csv_rows": len(rows), "joined": len(ids_csv & ids_tm),
                   "csv_not_tm": sorted(ids_csv - ids_tm), "tm_not_csv": sorted(ids_tm - ids_csv),
                   "pdf_page_by_table": sorted({(t[0], v["_pdf_page"]) for t, v in tm.items()})}

    # P7-B field agreement
    agree = {}
    for col, key in [("Sample #", "Sample number"), ("Flow restrictor", "Flow restrictor"),
                     ("Calibrated  initial O2 % by vol ", "Calibrated initial"),
                     ("Calibrated final O2 % by vol", "Calibrated final"), ("Final CO (ppm)", "Final CO,")]:
        mism = []
        for t in sorted(ids_csv & ids_tm):
            cv, tv = csvd[t][col].strip(), g(tm[t], key).strip()
            if cv == tv or (fnum(cv) is not None and fnum(cv) == fnum(tv)):
                continue
            mism.append([t, cv, tv])
        agree[col.strip()] = {"n_compared": len(ids_csv & ids_tm), "mismatches": mism}
    gmt_m = []
    for t in sorted(ids_csv & ids_tm):
        m = re.search(r"GMT\s*(?:2014-\s*)?0*(\d{1,3})\b", g(tm[t], "Actual date"))
        if m and m.group(1) != csvd[t]["GMT"].strip():
            gmt_m.append([t, csvd[t]["GMT"].strip(), m.group(1)])
    agree["GMT"] = {"mismatches": gmt_m}
    fa = []
    for t in sorted(ids_csv & ids_tm):
        a = (norm_seq(csvd[t]["Fan display"]), norm_seq(csvd[t]["Air display"]))
        b = (norm_seq(g(tm[t], "Fan display")), norm_seq(g(tm[t], "Air display")))
        b = tuple("" if set(x) <= set("-") else x for x in b)
        if a != b:
            fa.append([t, csvd[t]["Fan display"], csvd[t]["Air display"], g(tm[t], "Fan display"), g(tm[t], "Air display")])
    agree["fan_air_residual_after_normalisation"] = fa
    out["P7-B"] = agree

    # P7-C flow configuration column
    cfg = collections.defaultdict(lambda: collections.defaultdict(list))
    for t, r in tm.items():
        cfg[t[0]][g(r, "Sample distance") or "<blank>"].append(t)
    out["P7-C"] = {pi: {k: sorted(v) for k, v in d.items()} for pi, d in cfg.items()}

    # P7-D O2 offsets and corrupt-final mechanism
    per_test, within_test_diff, mech = {}, [], []
    for t, r in tm.items():
        ci, cf, ri, rf = (g(r, k) for k in ["Calibrated initial", "Calibrated final", "Initial O2", "Final O2"])
        fi, ff, gi, gf = fnum(ci), fnum(cf), fnum(ri), fnum(rf)
        oi = None if fi is None or gi is None else round(fi - gi, 2)
        of = None if ff is None or gf is None else round(ff - gf, 2)
        per_test[t] = [oi, of]
        if oi is not None and of is not None and oi != of:
            within_test_diff.append(t)
        if ff is not None and fi is not None and (gi is None or gf is None):
            # hypothesis: cal_final = raw_final + (cal_init - raw_init), blanks read as 0
            pred = round((gf or 0.0) + (fi - (gi or 0.0)), 2)
            mech.append({"test": t, "cal_init": ci, "cal_final": cf, "raw_init": ri, "raw_final": rf,
                         "predicted_cal_final": pred, "reproduced": abs(pred - ff) < 0.051})
    day = collections.defaultdict(set)
    for t, (oi, of) in per_test.items():
        gmt = "203" if t == "O10" else csvd[t]["GMT"].strip()
        if oi is not None:
            day[gmt].add(oi)
    out["P7-D"] = {"tests_with_both_offsets": sum(1 for v in per_test.values() if None not in v),
                   "offset_init_ne_final": within_test_diff,
                   "days_with_multiple_offsets": {d: sorted(v) for d, v in day.items() if len(v) > 1},
                   "blank_raw_mechanism": mech}

    # P7-E dates
    bad = []
    for r in rows:
        m, d_, y = map(int, r["Date"].split("/"))
        doy = datetime.date(y, m, d_).timetuple().tm_yday
        if str(doy) != r["GMT"].strip() or y not in (2014, 2016):
            bad.append([r["Test #"], r["Date"], r["GMT"], doy])
    tm_years = [[t, g(v, "Actual date")] for t, v in tm.items() if "2018" in g(v, "Actual date")]
    out["P7-E"] = {"csv_date_issues": bad, "tm_2018_dates": sorted(tm_years)}

    # P7-F sample reuse
    reuse = collections.defaultdict(list)
    for r in rows:
        reuse[r["Sample #"].strip()].append(r["Test #"].strip())
    out["P7-F"] = {k: v for k, v in reuse.items() if len(v) > 1}

    # P7-G FLEX
    raw = open(CSV69, "rb").read()
    flex = list(csv.DictReader(open(CSV69, encoding="cp1252")))
    keys = list(flex[0].keys())
    sums = [[r[keys[0]], round(sum(fnum(r[k]) or 0 for k in keys[6:10]), 3)] for r in flex]
    ids = collections.Counter(r[keys[1]] for r in flex)
    out["P7-G"] = {
        "rows": len(flex), "header": keys,
        "byte_0x96_count": raw.count(b"\x96"),
        "pressure_mmHg_min_max": [min(fnum(r[keys[5]]) for r in flex), max(fnum(r[keys[5]]) for r in flex)],
        "rows_pressure_zero": [r[keys[0]] for r in flex if fnum(r[keys[5]]) == 0.0],
        "mole_fraction_sum_off": [s for s in sums if abs(s[1] - 1) > 0.011],
        "duplicate_identifiers": {k: [r[keys[0]] for r in flex if r[keys[1]] == k] for k, v in ids.items() if v > 1},
        "test_end_counts": dict(collections.Counter(r[keys[14]] for r in flex)),
        "extinction_without_dext": sum(1 for r in flex if r[keys[14]] == "Extinction" and fnum(r[keys[11]]) is None),
        "approx_burn_time": [[r[keys[0]], r[keys[13]]] for r in flex if r[keys[13]].startswith("~")],
        "co_column_max": max(fnum(r[keys[8]]) for r in flex),
    }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1, ensure_ascii=False, default=list)
    print(json.dumps({k: (v if k in ("P7-A", "P7-C") else "...") for k, v in out.items()}, indent=1, default=list))
    print("mechanism reproduced:", sum(m["reproduced"] for m in out["P7-D"]["blank_raw_mechanism"]),
          "of", len(out["P7-D"]["blank_raw_mechanism"]))
    print("fan/air residual diffs:", len(out["P7-B"]["fan_air_residual_after_normalisation"]))
    print("wrote", OUT)


if __name__ == "__main__":
    sys.exit(main())
