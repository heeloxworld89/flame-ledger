"""Discovery probe (not product code): CO/CO2 production ratio vs O2 in BASS-II (PSI-25) table.
dCO (ppm) / dCO2 (% vol -> ppm). Flags sensor artefacts. Source: PSI-25 Experimental table (CC0)."""
import csv, sys, re
path = sys.argv[1]
def num(s):
    s = (s or "").strip()
    try: return float(s)
    except ValueError: return None
rows = list(csv.reader(open(path, encoding="utf-8-sig")))
hdr, data = rows[0], rows[1:]
out = []
for r in data:
    test, mat = r[1], r[5]
    o2i, o2f, co2i, co2f, coi, cof = map(num, r[11:17])
    if None in (o2i, o2f, co2i, co2f, coi, cof): 
        out.append((test, mat, "SKIP (missing/OR)", r[11:17])); continue
    if not (10 < o2f <= o2i <= 23): 
        out.append((test, mat, "SKIP (O2 artefact)", r[11:17])); continue
    dco2_ppm = (co2f - co2i) * 1e4
    dco = cof - coi
    if dco2_ppm < 500 or cof >= 1000:
        out.append((test, mat, "SKIP (small dCO2 or CO near range)", r[11:17])); continue
    out.append((test, mat, round(dco/dco2_ppm, 4), (o2i, o2f)))
good = [o for o in out if isinstance(o[2], float)]
for o in sorted(good, key=lambda x: x[3][0]): print(f"{o[0]:6s} O2 {o[3][0]:5.1f}->{o[3][1]:5.1f}  dCO/dCO2={o[2]:.4f}  {o[1][:35]}")
print(f"\nusable {len(good)} / {len(out)}")
import statistics as st
lo = [o[2] for o in good if o[3][0] < 17]; hi = [o[2] for o in good if o[3][0] >= 20]
print("initial O2 <17%:", len(lo), "median", round(st.median(lo),4) if lo else None)
print("initial O2 >=20%:", len(hi), "median", round(st.median(hi),4) if hi else None)
