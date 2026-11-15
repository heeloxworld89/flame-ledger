"""Minimal stdlib XLSX dumper (no openpyxl). Usage: python3 -I xlsx_dump.py file.xlsx [maxrows]"""
import sys, zipfile, re, xml.etree.ElementTree as ET
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
def col2n(c):
    n = 0
    for ch in c:
        n = n * 26 + ord(ch) - 64
    return n - 1
def load(path):
    z = zipfile.ZipFile(path)
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            ss.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    names = [s.get("name") for s in wb.find("m:sheets", NS)]
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    targets = {r.get("Id"): r.get("Target") for r in rels}
    out = {}
    for s in wb.find("m:sheets", NS):
        rid = s.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
        t = targets[rid].lstrip("/")
        t = t if t.startswith("xl/") else "xl/" + t
        rows = []
        for r in ET.fromstring(z.read(t)).iter("{%s}row" % NS["m"]):
            row = {}
            for c in r.findall("m:c", NS):
                ref = re.match(r"([A-Z]+)", c.get("r")).group(1)
                v = c.find("m:v", NS)
                isv = c.find("m:is", NS)
                if c.get("t") == "s" and v is not None:
                    val = ss[int(v.text)]
                elif isv is not None:
                    val = "".join(x.text or "" for x in isv.iter("{%s}t" % NS["m"]))
                else:
                    val = v.text if v is not None else ""
                row[col2n(ref)] = val
            if row:
                rows.append([row.get(i, "") for i in range(max(row) + 1)])
        out[s.get("name")] = rows
    return out
if __name__ == "__main__":
    mx = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    for name, rows in load(sys.argv[1]).items():
        print("=== SHEET:", name, len(rows), "rows")
        for r in rows[:mx]:
            print(" | ".join(str(x).replace("\n", " ")[:60] for x in r))
