"""BASS-II parse probe (throwaway, discovery only; NOT product code).

Reads PSI-25 "Experimental table_BASS-II.csv" and the PSI-25 fan calibration
workbook, tries a purely rule-based (regex) conversion of each test row into
(test, PI, material, geometry, O2 init/final, flow sequence cm/s, outcome),
and reports what parses cleanly vs what is ambiguous.

Run:  python3 -I docs/discovery/scripts/bass2_parse_probe.py  (from project root)
Writes docs/discovery/scripts/out/bass2_probe.json
"""
import csv, json, re, sys, zipfile, os
from xml.etree import ElementTree as ET

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CSV = os.path.join(ROOT, "data/raw/psi_experimental_tables/PSI-25_Experimental table_BASS-II.csv")
CAL = os.path.join(ROOT, "data/raw/psi_bass2_docs/PSI-25_Reference Data_Fan calibration data.xlsx")
OUT = os.path.join(os.path.dirname(__file__), "out", "bass2_probe.json")

# ---------------------------------------------------------------- calibration
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

def col2n(c):
    n = 0
    for ch in c:
        n = n * 26 + ord(ch) - 64
    return n

def load_cal():
    """Return {gmt_day: {n_restrictors: [(pot, air_display), ...]}}.
    Layout: column groups (Pot, Fan Display, Air Display) per date; within a
    group, blocks for 0, 1, 2 restrictors, each starting at pot 10."""
    z = zipfile.ZipFile(CAL)
    ss = ["".join(t.text or "" for t in si.iter(M + "t"))
          for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(M + "si")]
    grid = {}
    for c in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(M + "c"):
        v = c.find(M + "v")
        if v is None:
            continue
        val = ss[int(v.text)] if c.get("t") == "s" else v.text
        col, row = re.match(r"([A-Z]+)(\d+)", c.get("r")).groups()
        grid[(col2n(col), int(row))] = val
    cal = {}
    for (cn, rn), val in grid.items():
        if rn == 4 and isinstance(val, str) and val.startswith("2014-"):
            gmt = int(re.match(r"2014-0*(\d+)", val).group(1))
            pc = cn - 1 if grid.get((cn - 1, 6)) == "Pot" else cn  # pot column
            if (cn, 6) in grid and grid[(cn, 6)] == "Pot":
                pc = cn
            blocks, cur = {}, None
            for r in range(7, 40):
                p, a = grid.get((pc, r)), grid.get((pc + 2, r))
                try:
                    p = float(p)
                except (TypeError, ValueError):
                    continue
                if p == 10:
                    # restrictor count from the block's starting row (sheet layout:
                    # rows 7-13 none; ~16-25 one; ~25-34 two restrictors)
                    k = 0 if r < 15 else (1 if r < 24 else 2)
                    cur = blocks.setdefault(k, [])
                if cur is None:
                    continue
                try:
                    cur.append((p, float(a)))
                except (TypeError, ValueError):
                    pass
            # first group (col A) has 3 blocks = 0,1,2 restrictors; others start
            # at the 0-restrictor block too (row 7). Assume block index = restrictors.
            cal[gmt] = {i: sorted(b) for i, b in blocks.items() if b}
    return cal

CALS = load_cal()

def pot_to_cms(pot, gmt, restr):
    """Linear interpolation of Air display vs pot from the nearest-in-time
    calibration with this restrictor count; U = 1.0066 * Air (cal sheet note).
    Returns (value, flag)."""
    days = [d for d in CALS if restr in CALS[d] and len(CALS[d][restr]) >= 3]
    if not days:
        return None, "no-cal"
    d = min(days, key=lambda x: (abs(x - gmt), -x))
    pts = CALS[d][restr]
    nz = [p for p, a in pts if a > 0]
    if pot <= 0:
        return 0.0, f"cal{d}"
    if nz and pot < min(nz):
        return None, f"below-cal-range(pot<{min(nz)} on GMT{d}; fan stalls near 3.8 V)"
    for (p0, a0), (p1, a1) in zip(pts, pts[1:]):
        if p0 <= pot <= p1:
            a = a0 + (a1 - a0) * (pot - p0) / (p1 - p0) if p1 > p0 else a0
            return round(1.0066 * a, 1), f"cal{d}"
    return None, "out-of-range"

# ---------------------------------------------------------------- geometry
def geometry(mat):
    m = mat.lower()
    g = {"kind": None}
    if "rod" in m:
        g["kind"] = "PMMA rod"
        d = re.search(r'(1/4|3/8|1/2|0\.5)', m)
        g["diameter_in"] = {"1/4": 0.25, "3/8": 0.375, "1/2": 0.5, "0.5": 0.5}[d.group(1)] if d else None
        g["color"] = "black" if "bla" in m else "clear"
    elif "sibal" in m:
        g["kind"] = "SIBAL fabric"
        w = re.search(r"(\d+)\s*cm", m)
        g["width_cm"] = float(w.group(1)) if w else None
    elif "nomex" in m:
        g["kind"] = "Nomex III fabric"
    elif "candle" in m:
        g["kind"] = "candle"
    elif "spherical" in m:
        g["kind"] = "PMMA sphere section"
    elif "pmma" in m or "film" in m or "micron" in m:
        g["kind"] = "PMMA sheet/film"
        t = re.search(r"(\d+)\s*micron", m)
        tm = re.search(r"(\d*\.?\d+)\s*mm", m)
        g["thickness_mm"] = int(t.group(1)) / 1000 if t else (float(tm.group(1)) if tm else None)
        w = re.search(r"(\d+)\s*cm", m)
        g["width_cm"] = float(w.group(1)) if w else None
        if "1 sided" in m: g["sides"] = 1
        if "2 sided" in m: g["sides"] = 2
    return g

# ---------------------------------------------------------------- flow + outcome
NUM = r"(?<![\d.])\.?\d+(?:\.\d+)?"

def outcome(fan, air):
    t = (fan + " " + air).lower()
    if re.search(r"no ign|would not stay lit", t):
        return "no-ignition"
    if "blowoff" in t or "blow off" in t:
        return "blowoff"
    if re.search(r"\bext\b|\d\s*ext\b|extinguished|\bout\b|\bext after", t):
        return "extinguished"
    if re.search(r"\boff\b", t):
        return "unclear('off' = fan off or flame off?)"
    return "not-stated"

def tokens(cell):
    c = cell.replace(";", " ; ")
    return [float(x) if not x.startswith(".") else float("0" + x) for x in re.findall(NUM, c)]

def flows(row, gmt, restr):
    """Return (list of flow steps in cm/s or None, list of issues)."""
    fan, air = row["Fan display"], row["Air display"]
    issues = []
    air_l = air.lower()
    # Air display numbers are cm/s directly (ReadMe; cal sheet U = 1.0066*Air)
    air_nums = [x for x in tokens(re.sub(r"\(.*?\)", "", air)) if "pot" not in air_l]
    paren_air = re.search(r"\((.*?)\)", air)
    if paren_air:
        issues.append("Air cell contains a parenthetical (fan displays or pots, not cm/s)")
    if re.search(r"down to ext|and down|decr|low|incr to|etc|see fan|\?|~|<|>", (fan + " " + air).lower()):
        issues.append("qualitative step ('down to ext', 'low', 'incr to', 'etc', '<1', '?')")
    if "pot" in air_l:
        issues.append("pot settings written in the Air column")
    # Fan cell: numbers <=10 are pot settings, 38-122 are fan V*10
    fan_nums = tokens(fan)
    pots = [x for x in fan_nums if x <= 10.0]
    disp = [x for x in fan_nums if 38 <= x <= 122]
    bad = [x for x in fan_nums if not (x <= 10 or 38 <= x <= 122)]
    if bad:
        issues.append(f"impossible fan value(s) {bad} (fan display max 122; e.g. '80122' = '80 122' merged, '233')")
    if pots and disp:
        issues.append("fan cell mixes pot settings and fan displays (parenthetical = the other unit)")
    if re.match(r"\s*(ign\s*)?5\b", fan) and "pot" not in fan[:6].lower():
        issues.append("leading '5' in Fan cell is probably 5 cm/s (ignition flow), not pot 5")
    lead5 = re.match(r"\s*(ign\s*)?5\b", fan) and "pot" not in fan[:6].lower()
    if lead5 and pots and pots[0] == 5.0:
        pots = pots[1:]
        air_nums = [5.0] + air_nums if not air_nums or air_nums[0] != 5.0 else air_nums
    pot_cms = []
    for p in pots:
        v, flag = pot_to_cms(p, gmt, restr)
        pot_cms.append((p, v, flag))
    if any(v is None for _, v, _ in pot_cms):
        issues.append("pot setting(s) below calibrated range -> flow only bounded (~0-3.75 cm/s)")
    if len(air_nums) and pots and len(air_nums) != len(pots):
        issues.append(f"Air ({len(air_nums)}) and pot ({len(pots)}) sequences have different lengths; cannot align")
    return air_nums, pot_cms, disp, issues

def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
    out = []
    for r in rows:
        gmt = int(r["GMT"])
        restr = int(r["Flow restrictor"])
        air, pots, disp, issues = flows(r, gmt, restr)
        o2i, o2f = r["Calibrated  initial O2 % by vol "], r["Calibrated final O2 % by vol"]
        try:
            fi, ff = float(o2i), float(o2f)
            if ff < 5 or ff > 25 or ff > fi + 0.2:
                issues.append(f"implausible final O2 {o2f} (initial {o2i})")
        except ValueError:
            issues.append(f"non-numeric O2 ({o2i!r}, {o2f!r})")
        y = r["Date"].split("/")[-1]
        if y not in ("2014", "2016"):
            issues.append(f"date year {y} contradicts GMT 2014")
        oc = outcome(r["Fan display"], r["Air display"])
        out.append({
            "test": r["Test #"], "pi": r["PI"], "material": r["Fuel Sample Material"].strip(),
            "geometry": geometry(r["Fuel Sample Material"]), "gmt": gmt, "restrictors": restr,
            "o2_initial": o2i, "o2_final": o2f, "air_cms": air,
            "pot_steps": [{"pot": p, "cms": v, "src": f} for p, v, f in pots],
            "fan_display": disp, "outcome": oc, "issues": issues,
            "raw_fan": r["Fan display"], "raw_air": r["Air display"],
        })
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1)
    # ---------- summary
    from collections import Counter
    clean = [x for x in out if not x["issues"] and x["outcome"] != "not-stated"]
    flow_clean = [x for x in out if not x["issues"]]
    print("rows", len(out))
    print("outcome counts", Counter(x["outcome"] for x in out))
    print("no issues in flow/O2 parsing:", len(flow_clean))
    print("no issues AND explicit outcome:", len(clean), [x["test"] for x in clean])
    ic = Counter(i.split("(")[0].split(" ->")[0].strip() for x in out for i in x["issues"])
    for k, v in ic.most_common():
        print(f"  {v:3d}  {k}")
    print("\nPMMA rods:")
    for x in out:
        g = x["geometry"]
        if g["kind"] == "PMMA rod":
            print(f'{x["test"]:5s} {g["diameter_in"]:<5} {g["color"]:5s} R{x["restrictors"]} O2 {x["o2_initial"]:>5}->{x["o2_final"]:<5} '
                  f'{x["outcome"][:14]:14s} air={x["air_cms"]} pots={[(s["pot"], s["cms"]) for s in x["pot_steps"]]}')
    print("\ncalibration days loaded:", sorted(CALS))

if __name__ == "__main__":
    main()


# ---------------------------------------------------------------- blowoff fan displays
# Fixed pot -> fan-display map from every calibration column (pot 0..10 -> 38..122).
POT_DISP = [(0, 38), (0.5, 42), (1, 46.5), (2, 55), (4, 72), (6, 88.5), (8, 105), (10, 122)]

def disp_to_pot(d):
    for (p0, d0), (p1, d1) in zip(POT_DISP, POT_DISP[1:]):
        if d0 <= d <= d1:
            return p0 + (p1 - p0) * (d - d0) / (d1 - d0)
    return None

# Blowoff fan displays quoted in NASA/TM-20210011385 Table A.5 observations
# (the PSI CSV gives pot setpoints instead; Olson 2015 defines blowoff flow by
# the fan reading when the stagnation region opened).
BLOWOFF_SR = [("O7", 177, 97), ("O8b", 177, 78), ("O9", 177, 68),
              ("O10", 203, 81), ("O17", 203, 72)]

def blowoff_table():
    print("\nBlowoff points from Summary Report fan displays (restrictors=2):")
    for t, gmt, d in BLOWOFF_SR:
        p = disp_to_pot(d)
        v, src = pot_to_cms(p, gmt, 2)
        print(f"  {t}: fan {d} -> pot {p:.2f} -> {v} cm/s ({src})")

if __name__ == "__main__":
    blowoff_table()
