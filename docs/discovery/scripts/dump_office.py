"""Dump text of a .docx or cells of an .xlsx using only the stdlib (zip + XML)."""
import sys, zipfile, re
from xml.etree import ElementTree as ET

def docx(p):
    z = zipfile.ZipFile(p)
    x = z.read("word/document.xml").decode("utf8")
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    root = ET.fromstring(x)
    for para in root.iter("{%s}p" % ns["w"]):
        t = "".join(n.text or "" for n in para.iter("{%s}t" % ns["w"]))
        if t.strip():
            print(t)

def xlsx(p):
    z = zipfile.ZipFile(p)
    M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(M + "si"):
            ss.append("".join(t.text or "" for t in si.iter(M + "t")))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    names = [s.get("name") for s in wb.iter(M + "sheet")]
    sheets = sorted(n for n in z.namelist() if re.match(r"xl/worksheets/sheet\d+\.xml", n))
    for i, sh in enumerate(sheets):
        print("=== sheet", names[i] if i < len(names) else sh)
        for row in ET.fromstring(z.read(sh)).iter(M + "row"):
            vals = []
            for c in row.iter(M + "c"):
                v = c.find(M + "v"); f = c.find(M + "f")
                val = v.text if v is not None else ""
                if c.get("t") == "s" and val: val = ss[int(val)]
                if c.get("t") == "inlineStr":
                    val = "".join(t.text or "" for t in c.iter(M + "t"))
                if f is not None and f.text: val += " {=" + f.text + "}"
                vals.append(f"{c.get('r')}={val}")
            if vals: print(" | ".join(vals))

p = sys.argv[1]
docx(p) if p.endswith(".docx") else xlsx(p)
