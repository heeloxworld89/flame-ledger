"""Build data/clean/panel_quotes.json (BOARD PC-0). Every text-layer quote is asserted to be a verbatim substring of the
whitespace-collapsed page text (pdftotext raw or pdfplumber) of the hashed PDF before it is written. Quotes that had to be
transcribed from a page image (scanned PDF / garbled equation) carry quote_basis = "page_image_transcription".
Run: python3 -I build_panel_quotes.py <repo_root>
"""
import hashlib, json, re, subprocess, sys
from pathlib import Path

import pdfplumber

ROOT = Path(sys.argv[1])
NTRS = ROOT / "data" / "raw" / "ntrs"
OUT = ROOT / "data" / "clean" / "panel_quotes.json"
RETRIEVED = "2026-11-14"

SOURCES = {
    "ices2025_392": dict(
        file="data/raw/ntrs/ICES_2025-392-correctedcaptions.pdf",
        title="Solid Fuel Ignition Testing for Lunar Applications, Theory and Experimental Results",
        authors=["David Urban", "Sandra Olson", "Daniel Dietrich", "Dennis Stocker", "Michael Johnston", "Paul Ferkul",
                 "Gary Ruff", "Jennifer Zayac", "Susana Harper", "Alfredo Juarez", "Steven Peralta",
                 "Carlos Fernandez-Pello", "Maria Thomsen", "Ya-Ting Liao", "Harold Beeson", "Gregory Harrigan"],
        report="ICES-2025-392", venue="54th International Conference on Environmental Systems (ICES), 13-17 July 2025, Prague",
        ntrs_id="20250002114", url="https://ntrs.nasa.gov/citations/20250002114",
        download="https://ntrs.nasa.gov/api/citations/20250002114/downloads/ICES_2025-392-correctedcaptions.pdf",
        page_note="PDF page = printed page (footer numbers match)."),
    "ices2017_370": dict(
        file="data/raw/ntrs/20170006615.pdf",
        title="Mixed Convection Blowoff Limits as a Function of Oxygen Concentration and Upward Forced Stretch Rate for Burning Pmma Rods of Various Sizes",
        authors=["Marcum, Jeremy W.", "Ferkul, Paul V.", "Olson, Sandra L."],
        report="ICES-2017-370 (NTRS report no. GRC-E-DAA-TN39560)", venue="47th International Conference on Environmental Systems, 16-20 July 2017, Charleston SC",
        ntrs_id="20170006615", url="https://ntrs.nasa.gov/citations/20170006615",
        download="https://ntrs.nasa.gov/api/citations/20170006615/downloads/20170006615.pdf",
        page_note="PDF page = printed page."),
    "marcum2016": dict(
        file="data/raw/ntrs/20160012691.pdf",
        title="Correlation of Normal Gravity Mixed Convection Blowoff Limits with Microgravity Forced Flow Blowoff Limits",
        authors=["Marcum, Jeremy W.", "Olson, Sandra L.", "Ferkul, Paul V."],
        report="GRC-E-DAA-TN30478", venue="2016 Spring Technical Meeting of the Central States Section of The Combustion Institute, 15-17 May 2016, Knoxville TN",
        ntrs_id="20160012691", url="https://ntrs.nasa.gov/citations/20160012691",
        download="https://ntrs.nasa.gov/api/citations/20160012691/downloads/20160012691.pdf",
        page_note="PDF page = printed page."),
    "olson_tien2000": dict(
        file="data/raw/ntrs/20000004509.pdf",
        title="Buoyant Low Stretch Diffusion Flames Beneath Cylindrical PMMA Samples",
        authors=["Olson, S. L.", "Tien, J. S."],
        report="NTRS 20000004509 (manuscript; NTRS publication date 1999-04-15; journal version Combust. Flame 121 (2000) 439-452 not opened)",
        venue="NTRS manuscript (scanned typescript)",
        ntrs_id="20000004509", url="https://ntrs.nasa.gov/citations/20000004509",
        download="https://ntrs.nasa.gov/api/citations/20000004509/downloads/20000004509.pdf",
        page_note="Scanned typescript; OCR text layer is garbled, quotes transcribed from page images. Printed page = PDF page for p.3; Table 1 is PDF p.28, printed 29."),
    "tm": dict(
        file="data/raw/ntrs/TM-20210011385.pdf",
        title="Burning and Suppression of Solids–II (BASS-II) Summary Report",
        authors=["Sandra L. Olson", "Paul V. Ferkul", "Subrata Bhattacharjee", "Fletcher J. Miller", "Carlos Fernandez-Pello",
                 "Shmuel Link", "James S. T'ien", "Indrek Wichman"],
        report="NASA/TM-20210011385", venue="NASA Technical Memorandum",
        ntrs_id="20210011385", url="https://ntrs.nasa.gov/citations/20210011385",
        download="https://ntrs.nasa.gov/api/citations/20210011385/downloads/TM-20210011385.pdf",
        page_note="PDF page = printed page + 8."),
}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def collapse(s):
    return re.sub(r"\s+", " ", s).strip()


_cache = {}


def page_texts(sid, pdf_page):
    k = (sid, pdf_page)
    if k not in _cache:
        f = ROOT / SOURCES[sid]["file"]
        raw = subprocess.run(["pdftotext", "-f", str(pdf_page), "-l", str(pdf_page), str(f), "-"],
                             capture_output=True, text=True, check=True).stdout
        with pdfplumber.open(f) as pdf:
            pl = pdf.pages[pdf_page - 1].extract_text() or ""
        _cache[k] = {"pdftotext": collapse(raw), "pdfplumber": collapse(pl)}
    return _cache[k]


QUOTES = {}
FAIL = []


def q(key, sid, pdf_page, locator, quote, value=None, unit=None, unit_si=None, value_si=None, note=None,
      basis="text_layer", extra=None):
    quote = collapse(quote)
    if basis == "text_layer":
        t = page_texts(sid, pdf_page)
        found = [m for m, s in t.items() if quote in s]
        if not found:
            FAIL.append((key, sid, pdf_page, quote))
            return
        basis = "text_layer:" + found[0]
    s = SOURCES[sid]
    row = {"key": key, "source_id": sid, "title": s["title"], "authors": s["authors"], "report": s["report"],
           "ntrs_id": s["ntrs_id"], "url": s["url"], "source_file": s["file"], "sha256": SHA[sid],
           "locator": locator, "pdf_page": pdf_page, "quote": quote, "quote_basis": basis,
           "quote_words": len(quote.split()), "value": value, "unit": unit}
    if unit_si is not None:
        row["value_si"], row["unit_si"] = value_si, unit_si
    if extra:
        row.update(extra)
    row["note"] = note
    QUOTES[key] = row


SHA = {sid: sha(ROOT / s["file"]) for sid, s in SOURCES.items()}

# ---------------------------------------------------------------- ICES-2025-392 ---------------------------------------
I = "ices2025_392"
q("ices2025_392.buoyant_velocity_not_determined", I, 10, "pdf:page=10;printed=10;section=III.A Compensation Factor Determination",
  "Consequently, given the absence of a common understanding of the relevant velocity, the buoyant velocity is considered to be not determined in this paper.",
  note="Full sentence, verbatim. The BOARD/hook wording 'The buoyant velocity is considered to be not determined' is a trimmed paraphrase; "
       "use this key or the .fragment key for byte-exact UI text.")
q("ices2025_392.buoyant_velocity_not_determined.fragment", I, 10, "pdf:page=10;printed=10;section=III.A",
  "the buoyant velocity is considered to be not determined in this paper",
  note="Verbatim contiguous substring of the full sentence (lower-case 'the' in source).")
q("ices2025_392.u_b.takahashi_35", I, 10, "pdf:page=10;printed=10;section=III.A",
  "The 1-g buoyant velocity was estimated by Takahashi16 to be 35 cm/s, but the lunar gravity velocity is not known.",
  value=35, unit="cm/s", value_si=0.35, unit_si="m/s",
  note="'16' is the reference superscript (Takahashi) as it appears in the text layer.")
q("ices2025_392.u_b.conservatively_high", I, 10, "pdf:page=10;printed=10;section=III.A",
  "Given this uncertainty, 35 cm/s could be considered to be a conservatively high estimate of the buoyant 1-g velocity.",
  value=35, unit="cm/s", value_si=0.35, unit_si="m/s")
q("ices2025_392.cf_definition.slope_method", I, 10, "pdf:page=10;printed=10;section=III.A",
  "The method to determine the compensation factor involved performing a best fit line to the WSTF limit points (black circles).")
q("ices2025_392.cf_definition.conservative_slope", I, 10, "pdf:page=10;printed=10;section=III.A",
  "To get a conservative estimate of the slope (and thus the compensation factor) we used the one- tailed 95 percent confidence interval.",
  note="'one- tailed' is the PDF line-break hyphen after whitespace collapse (pdfplumber); pdftotext renders 'onetailed'. Reads 'one-tailed'.")
q("ices2025_392.cf_definition.extrapolation", I, 10, "pdf:page=10;printed=10;section=III.A",
  "worst-case 95% confidence interval slope from the data for each material (Table 2) from the presumed 1-g buoyant velocity of 35 cm/s to zero",
  note="Mid-sentence substring (sentence begins 'Extrapolating the'); trimmed to <25 words. Defines CF = slope_95 x 35 cm/s.")
q("ices2025_392.cf_definition.result", I, 10, "pdf:page=10;printed=10;section=III.A",
  "would give a conservative 1-g to lunar-g flammability delta that could be applied to other test methods.")
q("ices2025_392.cf.worst_case_delta", I, 10, "pdf:page=10;printed=10;section=III.A",
  "The worst-case delta for these materials can be seen to be 2.3%.", value=2.3, unit="O2 percentage points (paper: %)")
q("ices2025_392.conditions.pressure", I, 6, "pdf:page=6;printed=6;section=II Experimental Method",
  "the planned NASA lunar habitat pressure of 56.5 kPa (8.2 psia) for several materials",
  value=8.2, unit="psia", value_si=56500, unit_si="Pa",
  note="Applies to the WSTF UHOI and GRC centrifuge comparison program. Figure captions 7-12 also state '8.2 psia'.")
q("ices2025_392.conditions.sample_size", I, 6, "pdf:page=6;printed=6;section=II.A WSTF UHOI",
  "where the 5.2 cm by 14.0 cm samples were tested.", value=[5.2, 14.0], unit="cm", value_si=[0.052, 0.14], unit_si="m")
q("ices2025_392.conditions.sample_holder", I, 6, "pdf:page=6;printed=6;section=II.A WSTF UHOI",
  "The sample material was sandwiched between two, u-shaped, thin stainless-steel plates with the open end oriented downwards towards the igniter.",
  note="The paper does not use the word 'flat' or 'sheet'; 'flat sheets' (CF_TARGET_CONDITION) is our description of a planar sample in this holder.")
q("ices2025_392.conditions.pmma_thickness", I, 8, "pdf:page=8;printed=8;Figure 7 caption",
  "Figure 7: 0.8 mm PMMA Sample, 8.2 psia", value=0.8, unit="mm", value_si=0.0008, unit_si="m",
  note="Thickness stated for PMMA only. Thickness of polycarbonate, Nomex Velcro, P213 tape and Beefy-T: not stated.")
q("ices2025_392.fig7.pmma_fit_range", I, 8, "pdf:page=8;printed=8;Figure 7 caption",
  "UHOI values with the best fit for the WSTF data for 60 cm/s and above",
  value=60, unit="cm/s", value_si=0.6, unit_si="m/s",
  note="PMMA best-fit line uses WSTF points at >= 60 cm/s only (25 and 40 cm/s points excluded from the fit per caption).")
q("ices2025_392.conditions.wstf_flows", I, 8, "pdf:page=8;printed=8;section=III Results and Discussion",
  "at least 4 flow rates (60, 80, 100, 144 cm/s) with PMMA having additional testing at 25 and 40 cm/s",
  value=[60, 80, 100, 144], unit="cm/s", value_si=[0.6, 0.8, 1.0, 1.44], unit_si="m/s",
  extra={"flow_direction": "upward concurrent forced flow, 1 g (WSTF UHOI)"})
q("ices2025_392.conditions.extinction_criterion", I, 6, "pdf:page=6;printed=6;section=II Experimental Method",
  "a 5 second extinction limit rather than the 15 cm (6 inch) burn limit in NASA Test 1.",
  value=5, unit="s")
q("ices2025_392.conditions.limit_point", I, 8, "pdf:page=8;printed=8;section=III",
  "The limit (black circle) is the highest concentration where 5 (out of 5) consecutive passes were observed.")

TABLE2 = [  # (key slug, row label as printed, best-fit, 95%, delta as printed)
    ("pmma", "PMMA", 0.00022, 0.00056, 1.9),
    ("polycarbonate", "Polycarbonate", 0.00040, 0.00065, 2.3),
    ("nomex_velcro", "Nomex Velcro", 0.000016, 0.000090, 0.32),
    ("p213", "P 213", 0.00030, 0.00040, 1.4),
    ("beefy_t_flaming", "Beefy-T (flaming)", 0.00017, 0.00023, 0.82),
    ("beefy_t_smolder", "Beefy-T (smolder)", 0.00034, 0.00050, 1.8),
]
q("ices2025_392.table2.title", I, 11, "pdf:page=11;printed=11;table=2", "Table 2 Flammability Compensation Factors")
q("ices2025_392.table2.header.best_fit", I, 11, "pdf:page=11;printed=11;table=2;header col 1", "Best Fit Slope (s/cm)")
q("ices2025_392.table2.header.slope_95", I, 11, "pdf:page=11;printed=11;table=2;header col 2", "95% Confidence Interval Slope (s/cm)",
  note="Slope unit printed 's/cm' = O2 mole fraction per (cm/s); x 100 x U_b gives percentage points.")
q("ices2025_392.table2.header.delta_o2", I, 11, "pdf:page=11;printed=11;table=2;header col 3", "∆O2% (at 35 cm/s) for 95% Confidence Interval")
for slug, label, bf, s95, d in TABLE2:
    cells = {"pmma": "0.00022 0.00056 1.9", "polycarbonate": "0.00040 0.00065 2.3", "nomex_velcro": "0.000016 0.000090 0.32",
             "p213": "0.00030 0.00040 1.4", "beefy_t_flaming": "0.00017 0.00023 0.82", "beefy_t_smolder": "0.00034 0.00050 1.8"}[slug]
    rowq = f"{label} {cells}"
    pr = cells.split()
    loc = f"pdf:page=11;printed=11;table=2;row={label}"
    recomputed = round(100 * s95 * 35, 4)
    common_note = (f"Row as printed: '{rowq}'. Recomputed 100 x {s95} x 35 = {recomputed:g} (rounded slope). "
                   "Sample spec: 5.2 x 14.0 cm, 8.2 psia, upward concurrent 1 g UHOI.")
    q(f"ices2025_392.table2.{slug}.best_fit_slope", I, 11, loc + ";col=Best Fit Slope (s/cm)", rowq, value=bf, unit="s/cm",
      value_si=bf * 100, unit_si="s/m (O2 mole fraction per m/s)", note=common_note, extra={"material_as_printed": label, "value_as_printed": pr[0]})
    q(f"ices2025_392.table2.{slug}.slope_95", I, 11, loc + ";col=95% Confidence Interval Slope (s/cm)", rowq, value=s95, unit="s/cm",
      value_si=s95 * 100, unit_si="s/m (O2 mole fraction per m/s)", note=common_note, extra={"material_as_printed": label, "value_as_printed": pr[1]})
    q(f"ices2025_392.table2.{slug}.delta_o2_at_35", I, 11, loc + ";col=∆O2% (at 35 cm/s) for 95% Confidence Interval", rowq,
      value=d, unit="O2 percentage points (paper: ∆O2%)", note=common_note + (
          " CONFLICT: printed 1.9; DECISION/fixtures use 1.96, which is our recomputation from the rounded slope, not a printed value."
          if slug == "pmma" else ""), extra={"material_as_printed": label, "value_as_printed": pr[2], "recomputed_from_printed_slope": recomputed})

# Centrifuge signs (GRC 5.2 s drop-tower centrifuge, lunar g, quiescent buoyant flow)
q("ices2025_392.centrifuge.facility", I, 7, "pdf:page=7;printed=7;section=II.B GRC Partial Gravity Testing",
  "The GRC testing was conducted using the centrifuge test facility in the ZGRF 5.2 second drop tower (Fig. 6).")
q("ices2025_392.centrifuge.rpm", I, 7, "pdf:page=7;printed=7;section=II.B",
  "To achieve lunar gravity, the chamber was rotated at 20.4 RPM", value=20.4, unit="RPM")
q("ices2025_392.centrifuge.gravity_gradient", I, 7, "pdf:page=7;printed=7;section=II.B",
  "Owing to the short radius of rotation, there was a significant gravity gradient.")
q("ices2025_392.centrifuge.coriolis", I, 7, "pdf:page=7;printed=7;section=II.B",
  "The short radius of rotation also caused a significant Coriolis force in the tangential direction19.")
q("ices2025_392.centrifuge.velocity_unknown", I, 8, "pdf:page=8;printed=8;section=III",
  "shown with a horizontal line in the lower velocity range because the actual velocity (induced by the simulated gravity) is not known.",
  note="Subject of the sentence: 'The lunar gravity centrifuge data is'.")
q("ices2025_392.centrifuge.below_extrapolation", I, 9, "pdf:page=9;printed=9;section=III (Figures 7, 8, 9)",
  "the lunar-g buoyant limit was found to be less than the extrapolated value (for any assumed buoyant velocity) from the WSTF testing.",
  note="Preceded by 'In figures 7, 8 and 9,' = PMMA (Fig 7), P-213 tape (Fig 8), Beefy-T gas-phase flame (Fig 9).")
q("ices2025_392.centrifuge.below_extrapolation.materials", I, 9, "pdf:page=9;printed=9;section=III",
  "The lower extinction concentration for the lunar-g testing for PMMA, P213 and flaming Beefy-T suggest that the buoyant velocity is very low")
q("ices2025_392.centrifuge.contrary", I, 9, "pdf:page=9;printed=9;section=III",
  "This result is contrary to expected behavior.")
q("ices2025_392.centrifuge.unexplained", I, 9, "pdf:page=9;printed=9;section=III",
  "Further study of this unexplained behavior is warranted to before the UHOI can be accepted as a material flammability standard.",
  note="'warranted to before' is verbatim (source typo).")
q("ices2025_392.centrifuge.above_wstf", I, 11, "pdf:page=11;printed=11;section=III (Figures 11, 12)",
  "For both of these materials, the lunar-g buoyant extinction is at substantially higher oxygen concentrations that the WSTF data.",
  note="'these materials' = polycarbonate and Nomex Velcro (previous sentence: 'Figures 11 and 12 present the extinction data for polycarbonate and Nomex Velcro.'). "
       "'that' is verbatim (source typo for 'than'). Comparison is against the WSTF 1 g forced-flow (60-144 cm/s) limit data.")
q("ices2025_392.centrifuge.above_wstf.which", I, 11, "pdf:page=11;printed=11;section=III",
  "Figures 11 and 12 present the extinction data for polycarbonate and Nomex Velcro.")
q("ices2025_392.centrifuge.htl_explanation", I, 11, "pdf:page=11;printed=11;section=III",
  "putting the lunar-gravity tests on the quenching (HTL) branch.")
q("ices2025_392.conclusion.not_universal", I, 11, "pdf:page=11;printed=11;section=IV Conclusion",
  "increased flammability at lunar conditions may not be a universal issue, however further research is needed to validate this possibility.")

SIGN = {  # material slug -> (enum, evidence keys, note)
    "pmma": ("lunar_limit_below_cf_extrapolation", ["ices2025_392.centrifuge.below_extrapolation", "ices2025_392.centrifuge.below_extrapolation.materials"], None),
    "p213": ("lunar_limit_below_cf_extrapolation", ["ices2025_392.centrifuge.below_extrapolation", "ices2025_392.centrifuge.below_extrapolation.materials"], None),
    "beefy_t_flaming": ("lunar_limit_below_cf_extrapolation", ["ices2025_392.centrifuge.below_extrapolation", "ices2025_392.centrifuge.below_extrapolation.materials"], None),
    "polycarbonate": ("lunar_limit_above_1g_data", ["ices2025_392.centrifuge.above_wstf", "ices2025_392.centrifuge.above_wstf.which"],
                      "Paper compares to 'the WSTF data' (1 g, 60-144 cm/s forced flow), i.e. above the 1 g UHOI limit points."),
    "nomex_velcro": ("lunar_limit_above_1g_data", ["ices2025_392.centrifuge.above_wstf", "ices2025_392.centrifuge.above_wstf.which"],
                     "Paper compares to 'the WSTF data' (1 g, 60-144 cm/s forced flow), i.e. above the 1 g UHOI limit points."),
    "beefy_t_smolder": ("unknown", [], "Smolder extinction (Fig. 10): the text gives no lunar-vs-extrapolation sign; only 'the extinction shows similar flow dependence'. Not read off the figure."),
}
for slug, (enum, ev, note) in SIGN.items():
    src = QUOTES[ev[0]] if ev else None
    QUOTES[f"ices2025_392.centrifuge.{slug}.sign"] = {
        "key": f"ices2025_392.centrifuge.{slug}.sign", "source_id": I, "title": SOURCES[I]["title"], "authors": SOURCES[I]["authors"],
        "report": SOURCES[I]["report"], "ntrs_id": SOURCES[I]["ntrs_id"], "url": SOURCES[I]["url"], "source_file": SOURCES[I]["file"],
        "sha256": SHA[I], "locator": src["locator"] if src else "pdf:page=10;printed=10;section=III.A (Fig. 10 discussion)",
        "pdf_page": src["pdf_page"] if src else 10, "quote": src["quote"] if src else
        collapse("However, it is clear in figure 10 that the extinction shows similar flow dependence."),
        "quote_basis": src["quote_basis"] if src else "see verification below", "value": enum, "unit": None,
        "quote_words": len((src["quote"] if src else "However, it is clear in figure 10 that the extinction shows similar flow dependence.").split()), "evidence_keys": ev, "note": note or "Sign mapped from the quoted sentence; enum defined in pipeline/sensitivity/compensation.py."}
# verify the smolder quote too
_t = page_texts(I, 10)
_smq = QUOTES["ices2025_392.centrifuge.beefy_t_smolder.sign"]["quote"]
if not any(_smq in s for s in _t.values()):
    FAIL.append(("ices2025_392.centrifuge.beefy_t_smolder.sign", I, 10, _smq))
else:
    QUOTES["ices2025_392.centrifuge.beefy_t_smolder.sign"]["quote_basis"] = "text_layer:" + [m for m, s in _t.items() if _smq in s][0]

# ---------------------------------------------------------------- ICES-2017-370 ---------------------------------------
M = "ices2017_370"
q("ices2017_370.k", M, 7, "pdf:page=7;printed=7;section=III (Eq. 5)",
  "Using values ab = 80 s-1, g=981 cm/s2, and ro = 0.318 cm, the constant K in Eq. 5 is estimated to be 1.44.",
  value=1.44, unit="dimensionless", note="Eq. 5: a_b = K sqrt(g/r) (equation text garbled in text layer; form per the PDF). "
  "K is computed FROM a_b = 80 1/s, which was itself chosen to align 1 g data with the BASS-II boundary -> not independent of that boundary.")
q("ices2017_370.a_b", M, 6, "pdf:page=6;printed=6;section=III (Fig. 8 discussion)",
  "buoyant stretch rate of ab=80 s-1 is used to align the data with the BASS-II boundary (atotal = ao + ab).",
  value=80, unit="1/s", value_si=80, unit_si="1/s")
q("ices2017_370.u_equiv_17", M, 7, "pdf:page=7;printed=7;section=IV Conclusions",
  "which for the base rod size corresponds to a forced flow velocity of 17 cm/s",
  value=17, unit="cm/s", value_si=0.17, unit_si="m/s", note="Antecedent in the same sentence: 'empirically shifted to the right by a value ab =80 s-1,'. Source of the U_b slider mark 17 (rod-tip stretch equivalent, r0 = 0.318 cm).")
q("ices2017_370.empirical_shift_caveat", M, 7, "pdf:page=7;printed=7;section=III",
  "The use of an empirical shift to determine the buoyant stretch predicates knowledge of the microgravity boundary, which is not generally the case.",
  note="The paper's own statement of the circularity behind K_NOT_INDEPENDENT_LABEL.")
q("ices2017_370.k_density_ratio", M, 7, "pdf:page=7;printed=7;section=III", "Since K is a density ratio [19],",
  note="[19] = Olson & T'ien 2000 (source olson_tien2000).")
q("ices2017_370.zero_stretch_13_4", M, 7, "pdf:page=7;printed=7;section=III",
  "boundary to zero stretch, which estimates that 13.4% O2 is the limiting oxygen concentration below which the fuel cannot burn at any stretch rate.",
  value=13.4, unit="vol% O2", extra={"conditions": "PMMA rods, axial stagnation (concurrent) flow; BASS-II boundary ~1 atm"})
q("ices2017_370.observed_13_6", M, 7, "pdf:page=7;printed=7;section=III",
  "quite close to the observed 13.6% O2 minimum concentration needed to get stable flames in BASS-II",
  value=13.6, unit="vol% O2")
q("ices2017_370.conservative", M, 7, "pdf:page=7;printed=7;section=III",
  "From a fire safety perspective, it is a conservative estimate")
q("ices2017_370.k_applicability", M, 7, "pdf:page=7;printed=7;section=III",
  "Further research is needed to determine the applicability of the buoyant stretch constant K for different materials.")

# ---------------------------------------------------------------- Marcum 2016 -----------------------------------------
P = "marcum2016"
q("marcum2016.a_b", P, 7, "pdf:page=7;printed=7;section=3 (Figure 6 discussion)",
  "superposition of the buoyant stretch rate of ab=78 s-1 is used to align the data with the BASS-II boundary (atotal = ao + ab).",
  value=78, unit="1/s", note="CONFLICT with ICES-2017-370 (80 1/s). Both kept; ICES-2017-370 is the later version.")
q("marcum2016.u_equiv_16_5", P, 7, "pdf:page=7;printed=7;section=3",
  "For the smallest rod size, this is an effective forced flow of 16.5 cm/s,", value=16.5, unit="cm/s", value_si=0.165, unit_si="m/s",
  note="CONFLICT with ICES-2017-370 (17 cm/s). Both kept.")
q("marcum2016.k", P, 8, "pdf:page=8;printed=8;section=3",
  "Using values ab = 78 s-1, g=981 cm/s2, and ro = 0.318 cm, the constant K is estimated to be 1.4.",
  value=1.4, unit="dimensionless", note="CONFLICT with ICES-2017-370 (K = 1.44). Both kept.")
q("marcum2016.zero_stretch_13_4", P, 8, "pdf:page=8;printed=8;section=3",
  "zero stretch, which estimates that 13.4% O2 is the limiting oxygen concentration below which the fuel cannot burn at any stretch rate.",
  value=13.4, unit="vol% O2")
q("marcum2016.observed_13_6", P, 8, "pdf:page=8;printed=8;section=3",
  "still quite close to the observed 13.6% O2 minimum concentration needed to get stable flames in BASS-II [12].",
  value=13.6, unit="vol% O2")
q("marcum2016.empirical_shift_caveat", P, 8, "pdf:page=8;printed=8;section=3",
  "The use of an empirical shift to determine the buoyant stretch predicates knowledge of the microgravity boundary, which is not generally the case.")

# ---------------------------------------------------------------- Olson & T'ien (scanned) -----------------------------
O = "olson_tien2000"
q("olson_tien2000.buoyant_stretch_form", O, 3, "pdf:page=3;printed=3;para=2",
  "For purely buoyant flow, the equivalent stretch rate is ab = [(ρe-ρ*)/ρe] [g/R]½ [2,3].", basis="page_image_transcription",
  note="Scanned typescript: transcribed from the rendered page image (OCR layer garbled). Superscript/subscript placement simplified to plain text.")
q("olson_tien2000.mixed_stretch_form", O, 3, "pdf:page=3;printed=3;para=2",
  "a generalized expression for stretch rate due to mixed convection includes both buoyant and forced stretch, and is defined[2] as a = af(1+ ab²/af²)½.",
  basis="page_image_transcription", note="Quadrature combination (cites Foutch & T'ien). Transcribed from page image. Leading 'A' lower-cased? No: source reads 'A generalized expression ...'; see note.")
QUOTES["olson_tien2000.mixed_stretch_form"]["quote"] = ("A generalized expression for stretch rate due to mixed convection includes both buoyant and "
                                                       "forced stretch, and is defined[2] as a = af(1+ ab²/af²)½.")
QUOTES["olson_tien2000.mixed_stretch_form"]["quote_words"] = len(QUOTES["olson_tien2000.mixed_stretch_form"]["quote"].split())
QUOTES["olson_tien2000.mixed_stretch_form"]["note"] = "Quadrature combination (cites Foutch & T'ien). Transcribed from page image (scanned PDF)."
q("olson_tien2000.table1.r2_5", O, 28, "pdf:page=28;printed=29;table=1 Surface Energy Balance;row=R=2.5;col=a, sec-1",
  "2.5+ 16.2", value=16.2, unit="1/s", basis="page_image_transcription",
  extra={"radius_cm": 2.5}, note="Row label '2.5+' (+ = one-dimensional flames, pseudo-steady period). Input used by physics_check_numbers.py "
  "section A to back out the density ratio (16.2^2 x 2.5 / 980 = 0.6695) and K = sqrt(0.6695) = 0.818.")
q("olson_tien2000.table1.r200", O, 28, "pdf:page=28;printed=29;table=1;row=R=200;col=a, sec-1",
  "200* 1.8", value=1.8, unit="1/s", basis="page_image_transcription", extra={"radius_cm": 200},
  note="Row label '200*' (* = flamelets). Consistency check in physics_check_numbers.py section A.")
# PC-1 (2026-11-14): the remaining Table 1 rows, transcribed from the rendered page image (PDF p.28) so that the K spread
# backed out by pipeline.sensitivity.routes (K = a sqrt(R/g), every row) traces to keys, not to prose.
for _key, _label, _r, _a, _flag in (("r5", "5+", 5, 11.7, "+"), ("r20", "20+", 20, 5.9, "+"), ("r50", "50+", 50, 3.6, "+"),
                                    ("r75_1d", "75+", 75, 2.9, "+"), ("r75_flamelet", "75*", 75, 3, "*"),
                                    ("r100", "100*", 100, 2.5, "*")):
    q(f"olson_tien2000.table1.{_key}", O, 28, f"pdf:page=28;printed=29;table=1;row=R={_label};col=a, sec-1",
      f"{_label} {_a:g}", value=_a, unit="1/s", basis="page_image_transcription", extra={"radius_cm": _r},
      note=("Row label '%s' (%s). Added at PC-1 for the K spread across Table 1 rows (pipeline.sensitivity.routes)."
            % (_label, "+ = one-dimensional flames, pseudo-steady period" if _flag == "+" else "* = flamelets")))

# ---------------------------------------------------------------- TM-20210011385 --------------------------------------
T = "tm"
q("tm.p75.minimum_band", T, 83, "pdf:page=83;printed=75;section=6.1.4.4 Flammability Boundary",
  "The minimum in this boundary occurs at a = 8 to 12 s–1 at approximately 13.5 percent O2",
  value=13.5, unit="vol% O2", extra={"a_range_1_per_s": [8, 12]})
q("tm.p75.eq_6_1", T, 83, "pdf:page=83;printed=75;section=6.1.4.4;Eq. (6.1)",
  "XO2 = 6exp(−0.5a) + 0.0167a + 13.4 (6.1)", basis="page_image_transcription",
  value={"A": 6, "b": 0.5, "slope": 0.0167, "intercept": 13.4}, unit="vol% O2; a in 1/s",
  note="Equation text layer garbled; transcribed from rendered page. Figure 6.9 legend on the same page: 'Blowoff: 0.0167a + 13.4'. "
       "Zero-stretch route line X_1g(a_o) = 13.4 + 0.0167 (a_o + 80) is built from this linear tail.")
q("tm.p68.lowest_final_o2", T, 76, "pdf:page=76;printed=68;section=6.1.4.1 Ignition Delay Time",
  "flames ignited at a higher O2 survived to final O2 concentrations as low as 13.6 percent O2", value=13.6, unit="vol% O2")
q("tm.p76.upward_limit_15_4", T, 84, "pdf:page=84;printed=76;section=6.1.4.4",
  "the observed upward flame spread limit of 15.4 percent O2 (in normal gravity with an additional 4-cm/s forced flow (Ref. 23))",
  value=15.4, unit="vol% O2", note="GUARDRAILS #6: a 1 g upward-burning limit; never a Test 1 or MOC value.")
q("tm.p76.zero_stretch_needs_buoyant", T, 84, "pdf:page=84;printed=76;section=6.1.4.4",
  "to zero stretch may be a viable method to estimate this enhanced flammability if a buoyant stretch can be included.",
  note="Sentence begins 'Extrapolation of the normal-gravity blowoff boundary'.")
q("tm.p89.hirano_20", T, 97, "pdf:page=97;printed=89;section=6.1.5.5",
  "assuming linear superposition of the buoyant flow velocity at the base of the flame (20 cm/s (Ref. 32))",
  value=20, unit="cm/s", value_si=0.20, unit_si="m/s",
  note="Ref. 32 = Hirano, Noreikis & Waterman (1974), per TM reference list. Source of the U_b slider mark 20. Section per TM heading order (6.1.5.5 starts printed p.88).")
q("tm.p89.linear_extrapolation", T, 97, "pdf:page=97;printed=89;section=6.1.5.5",
  "one could linearly extrapolate to zero flow velocity and get a reasonable yet conservative estimate of the minimum flammability.")

if FAIL:
    for f in FAIL:
        print("QUOTE NOT FOUND:", f)
    sys.exit(1)

doc = {
    "_meta": {
        "board_task": "PC-0", "produced": RETRIEVED, "producer": "psi-data-extractor (scratch builder; quotes asserted against PDF text)",
        "format": "Flat map key -> quote record. Keys beginning with '_' are reserved metadata, not quotes; consumers must skip them.",
        "quote_rule": "Verbatim, whitespace-collapsed only. quote_basis 'text_layer:<tool>' = asserted substring of that tool's page text; "
                      "'page_image_transcription' = read from the rendered page (scanned PDF or garbled equation).",
        "derived_numbers": "0.95/1.12/1.96 pts (CF at 17/20/35 cm/s), K = 0.82, 13.98% and 13.40% are computed by "
                           "docs/discovery/scripts/physics_check_numbers.py (sections A, D, E) from the quoted inputs; they are not printed in any source.",
    },
    "_sources": {sid: {**{k: v for k, v in s.items()}, "sha256": SHA[sid], "retrieved": RETRIEVED} for sid, s in SOURCES.items()},
    "_unverified": [
        {"item": "K = 0.82 (density-ratio variant)", "tried": "ICES-2017-370 full text, Marcum 2016 full text, Olson & T'ien NTRS manuscript p.3 and Table 1",
         "finding": "Not stated in any opened source. It is backed out by physics_check_numbers.py section A from olson_tien2000.table1.r2_5 "
                    "(16.2 1/s at R = 2.5 cm, g = 980). Other Table 1 rows give K = 0.80-0.84 (e.g. R=5: 11.7/sqrt(980/5) = 0.836; R=100: 0.799), "
                    "i.e. a zero-stretch estimate of about 13.96-13.99%. Show as script-derived, not as a published K."},
        {"item": "13.98 % (zero-stretch estimate with K = 0.82)", "tried": "same sources",
         "finding": "Not printed anywhere; script output (section D). Maps to physics_check_numbers.py, not to a quote."},
        {"item": "13.40 % (two decimals)", "tried": "ICES-2017-370 p.7, Marcum 2016 p.8",
         "finding": "Sources print '13.4%' (keys ices2017_370.zero_stretch_13_4, marcum2016.zero_stretch_13_4). '13.40' is the script value (section D)."},
        {"item": "PMMA compensation factor 1.96 at 35 cm/s; 1.12 at 20; 0.95 at 17", "tried": "ICES-2025-392 Table 2 (pdfplumber + pdftotext)",
         "finding": "Table 2 prints 1.9 for PMMA (key ices2025_392.table2.pmma.delta_o2_at_35). 1.96/1.12/0.95 = 100 x 0.00056 x U_b, our arithmetic on the printed rounded slope."},
        {"item": "'flat sheets' wording", "tried": "ICES-2025-392 full text", "finding": "Paper never says 'flat' or 'sheet'; it gives 5.2 x 14.0 cm samples in u-shaped plates. Thickness given for PMMA only (0.8 mm)."},
        {"item": "'upper-95%' slope wording", "tried": "ICES-2025-392 p.10",
         "finding": "Paper says 'one-tailed 95 percent confidence interval' / 'worst-case 95% confidence interval slope'. 'upper-95%' is our gloss."},
        {"item": "Centrifuge signs for PMMA rods (Olson et al., Fire Safety J. 150 (2024) 104267)", "tried": "not re-attempted; recorded as paywalled in docs/discovery/05_physics_check.md",
         "finding": "Not opened. No rod centrifuge sign is included; all signs here are for ICES-2025-392 flat samples at 8.2 psia and must not be carried to rods."},
        {"item": "Beefy-T (smolder) centrifuge sign", "tried": "ICES-2025-392 pp.8-11 text", "finding": "Not stated in text; set to 'unknown'. Figure 10 not digitized."},
        {"item": "Hirano 20 cm/s from the 1974 paper itself", "tried": "not opened (Combust. Flame 23 (1974), not NTRS)",
         "finding": "20 cm/s is quoted as used in TM p.89 (key tm.p89.hirano_20) and as '~ 20 cm/s [17]' in ICES-2017-370 p.6 (two-column interleaving prevented a clean text-layer quote)."},
    ],
}
doc.update(QUOTES)
# Olson & T'ien 2000 is a scanned typescript whose OCR layer is word-scrambled: every quote from it was typed from the
# rendered page image. Say so in the locator, which every receipt displays, so it is never read as a text-layer quote.
for _k, _v in doc.items():
    if isinstance(_v, dict) and _v.get("source_id") == "olson_tien2000" and "transcribed" not in _v.get("locator", ""):
        _v["locator"] += ";transcribed from page image (OCR layer garbled)"
OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("wrote", OUT, "keys:", len(QUOTES))
for k, v in QUOTES.items():
    print(f"{k:60s} {v['quote_basis']:28s} w={v['quote_words']:2d} value={v['value']}")
