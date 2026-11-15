"""M-B2-REC. Joined row + calibration -> one Record (+ anomalies). Rules first; LLM only for outcome sentences the
rules leave 'unknown', and every LLM-drafted value must pass pipeline.extract.validate (verbatim quote) or be dropped.

CONTRACT
- classify_outcome_rules(tm_observation, csv_fan, csv_air) -> OutcomeCall: precedence TMA > CSV > unknown
  (+ OUTCOME_UNSTATED); ignition failure phrases ('no sustained flame', 'would not sustain', 'no joy', 'brief
  ignition/flash ... went out', 'no ign at any flow') -> ignition_failure, NEVER an extinction point.
  Fan-down 'went out' is not a material limit unless quench_low_flow. LE blowoff and full blowoff are separate kinds.
- classify_outcome_llm(...) -> OutcomeCall | None: via pipeline.extract.retry; model from Config.llm_model; fail closed.
- build_record(raw, tm, blocks, config) -> (Record, list[Anomaly]): O2 rules (07 §1.3): o2_end null for B2, F3,
  P22a, P22b, T28a, T28b (O2_CORRUPT_BLANK_RAW) and B14 (O2_MISSING); the 'raw_final + offset' candidate goes into
  the anomaly's alternatives, never into the record. Pressure: B {99.2-99.5 kPa} TM p.38; T '1 atm' TM p.94 (low
  confidence); O/P/M/F null 'not stated per test in any opened source'.
- derive_limit_points(record, ...) -> list[LimitPoint]: TM p.75 definition (last stable speed + extinguishing speed +
  postburn O2); setpoint superseded by a TM reading (R9, e.g. O8b fan 78 over pot 6.0); no point if o2_end is null.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from pipeline.bass2.calibrate import CalBlock
from pipeline.bass2.parse import RawRow
from pipeline.bass2.tm_appendix import TmRow
from pipeline.config import DEFAULT, Config
from pipeline.models import Anomaly, LimitPoint, Provenance, Record


@dataclass(frozen=True)
class OutcomeCall:
    outcome_class: str
    extinction_mode: str | None
    blowoff_kind: str | None
    evidence: tuple                # Provenance, or {source_id, locator, quote} dicts before record assembly
    method: str                    # 'rules@v1' | 'llm@<model>'
    conflict: str | None = None    # set when TM and CSV point to different classes


# ------------------------------------------------------------------------------------------- outcome rules
# Written against the 99 non-gold runs only (the gold-30 rows were not read while writing these patterns).
IGN_FAIL = [r"would not sustain", r"no joy", r"did not ignite", r"\bno ign", r"would not stay lit",
            r"only brief(?:ly)? (?:ignition|flash)", r"briefly flashed", r"brief ignition but flame extinguished",
            r"ignited briefly but did not spread", r"extinguished before spreading",
            r"extinguished while the igniter was still on", r"no ignition"]
BLOW_NEG = [r"did not blow ?off", r"no blow ?off", r"blow ?off without success", r"tried to blow ?off,? but did not",
            r"did not blowoff", r"without blow ?off"]
BLOW_POS = [r"\bblow ?off\b", r"\bblew (?:out|off)\b", r"\bblown off\b", r"\ble blow", r"\ble blew"]
EXT_NEG = [r"did not (?:get )?extinguish", r"did not get extinction", r"still did not extinguish", r"without extinction"]
EXT_POS = [r"extinguish", r"extinction", r"quench", r"flame out", r"\bwent out\b", r"\bout (?:at|immediately|when)\b",
           r"\bdied\b", r"\(flame out\)", r"\bout\b(?= at)"]
NO_LIMIT = [r"burned (?:the )?entire sample", r"complete burnout", r"fuel is burned out", r"burn(?:ed)? full sample",
            r"spread whole sample", r"flame burned entire sample", r"did not blow ?off", r"no blowoff attained"]
FLOW_OFF = [r"turn(?:ed|ing)? (?:the )?flow off", r"turn(?:ed|ing)? off (?:the )?flow", r"pot (?:turned )?to 0\b",
            r"flow to 0\b", r"by turning off flow", r"until turned (?:off )?flow off", r"turned pot to 0"]
CSV_EXT = r"\bext\b|extinguish|extinction|\bout\b"
CSV_BLOW = r"blow ?off"
CSV_IGN = r"no ign"


def _hits(pats, text):
    return [m for p in pats for m in [re.search(p, text, re.I)] if m]


def _quote(text: str, m: re.Match, words: int = 12) -> str:
    """Verbatim window (<= ~25 words) around a match, whitespace collapsed."""
    t = re.sub(r"\s+", " ", text)
    a, b = m.start(), m.end()
    left = t[:a].split(" ")[-words:]
    right = t[b:].split(" ")[:words]
    return (" ".join(left) + t[a:b] + " ".join(right)).strip()


def _class_from(text: str) -> tuple[str | None, re.Match | None, str | None, str | None]:
    """(class, match, extinction_mode, blowoff_kind) from one text, or (None, None, None, None)."""
    if not text:
        return None, None, None, None
    ig = _hits(IGN_FAIL, text)
    if ig:
        return "ignition_failure", ig[0], None, None
    blow_neg = _hits(BLOW_NEG, text)
    blow = [] if blow_neg and not re.search(r"successful blow ?off|blew (?:out|off) at", text, re.I) else _hits(BLOW_POS, text)
    # "blew out at X" is a blowoff phrase; its "out at" must not also count as extinction
    ext_text = re.sub(r"\bblew out\b", "blew_", text, flags=re.I)
    ext = [] if _hits(EXT_NEG, ext_text) else _hits(EXT_POS, ext_text)
    if blow and ext:
        return "conflict", blow[0], None, None
    if blow:
        kind = "leading_edge" if re.search(r"\ble\b", text, re.I) else "full"
        return "blowoff", blow[0], None, kind
    if ext:
        mode = "flow_off" if _hits(FLOW_OFF, text) else "unspecified"
        return "extinction", ext[0], mode, None
    nl = _hits(NO_LIMIT, text)
    if nl:
        return "no_limit_reached", nl[0], None, None
    return None, None, None, None


def classify_outcome_rules(tm_observation: str | None, csv_fan: str, csv_air: str,
                           tm_locator: str = "", csv_locators: tuple[str, str] = ("", "")) -> OutcomeCall:
    """TM observation > CSV keywords > unknown. Both sources stating different classes -> unknown + conflict."""
    tm_cls, tm_m, mode, kind = _class_from(tm_observation or "")
    csv_text = f"{csv_fan} | {csv_air}"
    if re.search(CSV_IGN, csv_text, re.I):
        csv_cls = "ignition_failure"
    elif re.search(CSV_BLOW, csv_text, re.I) and not re.search(r"did not|without", csv_text, re.I):
        csv_cls = "blowoff"
    elif re.search(CSV_EXT, csv_text, re.I):
        csv_cls = "extinction"
    else:
        csv_cls = None
    if tm_cls == "conflict":
        return OutcomeCall("unknown", None, None, (), "rules@v1", conflict="TM sentence names both blowoff and extinction")
    if tm_cls:
        ev = ({"source_id": "tm", "locator": tm_locator, "quote": _quote(tm_observation, tm_m)},)
        conflict = None
        consistent = {("ignition_failure", "extinction")}   # a brief flame that went out: CSV 'ext' agrees
        if csv_cls and csv_cls != tm_cls and tm_cls != "no_limit_reached" and (tm_cls, csv_cls) not in consistent:
            conflict = f"TM says {tm_cls}, CSV keywords say {csv_cls}"
        return OutcomeCall(tm_cls, mode, kind, ev, "rules@v1", conflict=conflict)
    if csv_cls:
        cell, loc = (csv_fan, csv_locators[0]) if re.search(CSV_IGN + "|" + CSV_BLOW + "|" + CSV_EXT, csv_fan, re.I) else (csv_air, csv_locators[1])
        mode = "flow_off" if csv_cls == "extinction" and re.search(r"\b0 ext\b|\boff\b", csv_text) else ("unspecified" if csv_cls == "extinction" else None)
        return OutcomeCall(csv_cls, mode, "full" if csv_cls == "blowoff" else None,
                           ({"source_id": "psi25_csv", "locator": loc, "quote": re.sub(r"\s+", " ", cell).strip()},), "rules@v1")
    return OutcomeCall("unknown", None, None, (), "rules@v1")


# ------------------------------------------------------------------------------------- scored gold fields
# Definitions = the LABEL GUIDE in docs/gold/LABEL_SHEET.csv (pre-registered in data/gold/SAMPLING_LOG.md).
O2_INI, O2_FIN = "Calibrated  initial O2 % by vol ", "Calibrated final O2 % by vol"
NULL_RE = re.compile(r"^\s*(-{2,}|—+|none|NA|N/A)?\s*$", re.I)


def _f(x):
    try:
        return float(str(x).strip())
    except (TypeError, ValueError):
        return None


def o2_end_check(raw: RawRow, tm: TmRow | None) -> tuple[float | None, str | None, str]:
    """(value or None, reason_code, reason). Mechanistic rules only (07 §1.3): 'none'/blank; TM raw O2 cell blank
    (the calibrated value then reproduces offset arithmetic on a missing reading, F6); end > start + 0.1."""
    end_raw, start = raw.cells[O2_FIN], _f(raw.cells[O2_INI])
    end = _f(end_raw)
    if end is None:
        return None, "O2_MISSING", f"calibrated final O2 cell is {end_raw.strip() or 'blank'!r}"
    if tm is not None:
        blank = [h for h in ("Initial O2, vol%", "Final O2, vol%") if NULL_RE.match(tm.cells.get(h, ""))]
        if blank:
            return None, "O2_CORRUPT_BLANK_RAW", (f"TM raw O2 cell(s) {blank} blank, so the calibrated final O2 "
                                                  f"{end_raw.strip()} rests on a missing reading")
    if start is not None and end > start + 0.1 + 1e-9:
        return None, "O2_CORRUPT_BLANK_RAW", f"final O2 {end} exceeds initial {start} by more than sensor resolution 0.1"
    return end, None, ""


# a number counts only when a flow word comes right before it ('at 0.36', 'pot 0.28', 'a pot of 4.0', 'fan 78')
NUM_AFTER = re.compile(r"\b(?:at|pot|fan|of|reading)\s+(?:an?\s+)?(?:air\s+reading\s+(?:of\s+)?)?(?:fan\s+)?(?:pot\s+)?(?:down\s+to\s+)?(?:of\s+)?"
                       r"(\d*\.?\d+)(?!\d)(?!\s*\+?\s*(?:-?min|s\b|cm|%|percent))", re.I)


def _tm_limit_numbers(call: OutcomeCall, tm_obs: str) -> list[str]:
    """Verbatim numbers within 40 characters after a limit phrase in the TM sentence ('extinguished at pot 0.35'),
    skipping durations and cm/s or % values. Stops at ';' or a sentence end."""
    pats = BLOW_POS if call.outcome_class == "blowoff" else EXT_POS
    obs = re.sub(r"\bblew out\b", "blew_", tm_obs, flags=re.I) if call.outcome_class == "extinction" else tm_obs
    out = []
    for p in pats:
        for m in re.finditer(p, obs, re.I):
            window = re.split(r";|\.\s|,\s(?=[a-z])", obs[m.end():m.end() + 40])[0]
            out += NUM_AFTER.findall(window)
    return out


def _cell_keyword_token(call: OutcomeCall, cell: str) -> str | None:
    """Token in a PSI cell next to its own limit keyword. 'down/decr/lower/slow' between number and keyword means the
    number is a starting point ('5 down to ext'), not the limit reading."""
    from pipeline.bass2.parse import numbers
    kw = CSV_BLOW if call.outcome_class == "blowoff" else r"\bext\b|extinguish|extinction|\bout\b|(?<=\d)ext\b|\boff\b"
    m = re.search(kw, cell, re.I)
    if not m:
        return None
    if call.outcome_class == "blowoff":
        after = numbers(cell[m.end():])
        if after:
            return after[0][0]
    before = [t for t, par in numbers(cell[:m.start()]) if not par]
    if not before:
        return None
    tail = cell[:m.start()].rsplit(before[-1], 1)[-1]
    if re.search(r"down|decr|lower|slow|and", tail, re.I):
        return None
    return before[-1]


def fan_setting_raw(call: OutcomeCall, csv_fan: str, tm_obs: str | None, csv_air: str = "") -> tuple[str | None, str]:
    """Guide definition: the flow-control reading at the limit, verbatim; from the PSI fan cell if it is there,
    otherwise the PSI air cell or the TM cells. Returns (token | 'N/A' | None, how). None = the rules abstain."""
    from pipeline.bass2.parse import as_float, numbers
    if call.outcome_class in ("ignition_failure", "no_limit_reached"):
        return "N/A", "outcome has no limit"
    if call.outcome_class not in ("extinction", "blowoff"):
        return None, "outcome unknown"
    said = _tm_limit_numbers(call, tm_obs) if tm_obs else []
    said_f = {as_float(x) for x in said} - {None}
    for name, cell in (("PSI fan cell", csv_fan or ""), ("PSI air cell", csv_air or "")):
        tok = _cell_keyword_token(call, cell)
        if tok is not None:
            return tok, f"number next to the limit keyword in the {name}"
        cands = [t for t, _ in numbers(cell) if as_float(t) in said_f]
        if len({as_float(t) for t in cands}) == 1:
            return cands[-1], f"number after a limit phrase in the TM observation, found in the {name}"
    if len(said_f) == 1:
        return said[0], "number after a limit phrase in the TM observation (not in the PSI cells)"
    return None, "no limit keyword in the PSI cells and no unique reading after a TM limit phrase"


def scored_fields(raw: RawRow, tm: TmRow | None) -> tuple[dict, list[dict]]:
    """The four pre-registered fields, rules only. None = abstain (always with an issue entry)."""
    obs = tm.cells.get("Test observations and anomalies") if tm else None
    call = classify_outcome_rules(obs, raw.cells["Fan display"], raw.cells["Air display"],
                                  tm.locator("Test observations and anomalies") if tm else "",
                                  (raw.locator("Fan display"), raw.locator("Air display")))
    issues: list[dict] = []
    out: dict = {"run_id": raw.run_id, "method": "rules@v1"}
    if call.outcome_class == "unknown":
        out["outcome"] = None
        code = "OUTCOME_CONFLICT" if call.conflict else "OUTCOME_UNSTATED"
        issues.append({"field": "outcome", "reason_code": code,
                       "reason": call.conflict or "no outcome phrase in the TM observation or the PSI fan/air cells",
                       "raw": obs or "[not in Appendix A]"})
    else:
        out["outcome"] = call.outcome_class
        if call.conflict:
            issues.append({"field": "outcome", "reason_code": "OUTCOME_CONFLICT", "reason": call.conflict,
                           "raw": obs or ""})
    out["outcome_evidence"] = list(call.evidence)
    out["extinction_mode"], out["blowoff_kind"] = call.extinction_mode, call.blowoff_kind
    start = _f(raw.cells[O2_INI])
    out["o2_start_pct"] = start
    if start is None:
        issues.append({"field": "o2_start_pct", "reason_code": "O2_MISSING", "reason": "initial O2 not numeric",
                       "raw": raw.cells[O2_INI]})
    end, code, why = o2_end_check(raw, tm)
    out["o2_end_pct"] = end
    if code:
        issues.append({"field": "o2_end_pct", "reason_code": code, "reason": why, "raw": raw.cells[O2_FIN]})
    if call.outcome_class in ("ignition_failure", "no_limit_reached"):
        out["extinction_o2_pct"] = "N/A"
    elif call.outcome_class in ("extinction", "blowoff"):
        out["extinction_o2_pct"] = end
        if end is None:
            issues.append({"field": "extinction_o2_pct", "reason_code": code, "reason": why, "raw": raw.cells[O2_FIN]})
    else:
        out["extinction_o2_pct"] = None
    tok, how = fan_setting_raw(call, raw.cells["Fan display"], obs, raw.cells["Air display"])
    out["fan_setting_raw"], out["fan_setting_how"] = tok, how
    if tok is None and call.outcome_class in ("extinction", "blowoff"):
        issues.append({"field": "fan_setting_raw", "reason_code": "LIMIT_READING_UNRESOLVED",
                       "reason": how, "raw": raw.cells["Fan display"]})
    return out, issues


def classify_outcome_llm(tm_observation: str, csv_fan: str, csv_air: str, config: Config = DEFAULT) -> OutcomeCall | None:
    """TODO(M-B2-REC): Anthropic tool-use call (strict JSON schema), validated, max 2 retries; None on failure."""
    raise NotImplementedError("TODO(M-B2-REC): classify_outcome_llm")




# =========================================================================================== record assembly
# 07_data_plan §1.3 / §1.4 / §1.5. Deterministic. The gold-scored helpers above are called, never changed.
# Physics limit reading (R9) is separate from the gold field fan_setting_raw: a TM observation reading ("Blowoff
# fan 78") supersedes a CSV setpoint ("blowoff fan pot 6.0"); the setpoint is kept as a superseded FlowStep.

from datetime import date as _date                                   # noqa: E402

from pipeline import sources                                         # noqa: E402
from pipeline.bass2 import calibrate as cal                          # noqa: E402
from pipeline.bass2 import facts                                     # noqa: E402
from pipeline.bass2.parse import as_float, numbers                   # noqa: E402
from pipeline.models import (                                        # noqa: E402
    FlowStep, Interval, RecordProvenanceSummary, SourcedValue, StretchRadius,
)

REC_VERSION = "v1"
HERO_GEOMETRY = "rod_concurrent_stagnation"
PSI_TO_KPA = 6.894757          # psi = kPa / 6.894757 (07 §1.3)

# TM prose (tm_txt; printed page = the footer that precedes the line in the text layer = PDF - 8)
TM_LIMIT_DEF = ("txt:printed_page=74", "For each test, the flow speed at which the flames extinguished and the last "
                "flow speed at which a stable flame was observed")
TM_LIMIT_O2 = ("txt:printed_page=75", "along with the postburn O2 sensor reading were used to generate a "
               "flammability boundary")
TM_STRETCH = ("txt:printed_page=75", "The x-axis of Figure 6.9 uses a forced a, which is defined as "
              "a = (3/2)(U/r)(r/ro)½ where U is the free stream velocity.")
TM_ROD_R = ("txt:printed_page=67", "Three radii r of clear cast PMMA cylindrical rods were tested (primarily 0.318 cm; "
            "but also 0.476 and 0.635 cm).")
TM_P_B = ("txt:printed_page=38", "The total pressure is also monitored, which varied from 99.2 to 99.5 kPa in the "
          "tests reported.")
TM_P_T = ("txt:printed_page=94", "Ambient pressure was 1 atm.")
# ReadMe paragraphs (docx:para=<n>, 1-based over all paragraphs)
README = {
    "B": (5, "Subrata Bhattacharjee burned various thickness of very thin pmma films."),
    "F": (6, "Paul Ferkul burned Nomex III and a candle to round out the BASS-I testing."),
    "M": (7, "Fletcher Miller burned various thickness and widths of thick pmma slabs (one sided and two sided burns)."),
    "O": (8, "Sandra Olson burned three sizes of pmma rods (mostly clear), igniting the upstream end for a stagnation "
             "flame / concurrent flow geometry."),
    "P": (9, "Carlos Fernandez-Pello burned three sizes of pmma rods (mostly black), igniting the downstream end for an "
             "opposed flow flame spread geometry."),
    "T": (10, "James T’ien burned mostly SIBAL fabric (75/25 cotton/fiberglass blend). Also had 1 sample/2 tests with 4 "
              "cm pmma spherical section."),
}
GEOMETRY_BY_SERIES = {"B": "film_opposed", "M": "slab_opposed", "O": "rod_concurrent_stagnation", "P": "rod_opposed"}
ROD_SIZES = ((r'1/4\s*"?', 6.35, 0.318), (r'3/8\s*"?', 9.525, 0.476), (r'1/2\s*"?|0\.5\s*"', 12.7, 0.635))
_TMP = [0]


def _tmp_anomaly(run_id, fld, source_id, locator, raw, code, reason, resolution, severity="affects_field",
                 value_used=None, alternatives=None, detected_by=f"rule:build_record@{REC_VERSION}") -> Anomaly:
    """Temporary id; Bass2Adapter renumbers A-0001.. in a stable order."""
    _TMP[0] += 1
    return Anomaly(anomaly_id=f"A-{50000 + _TMP[0]:05d}", adapter="bass2", run_id=run_id, field=fld,
                   source_id=source_id, locator=locator or "(none)", raw=str(raw) if str(raw) else "[blank]",
                   reason_code=code, reason=reason, resolution=resolution, value_used=value_used,
                   alternatives=alternatives or [], severity=severity, detected_by=detected_by)


def _from_cal_dict(d: dict, run_id: str, fld: str) -> Anomaly:
    _TMP[0] += 1
    return Anomaly(**{**d, "anomaly_id": f"A-{50000 + _TMP[0]:05d}", "run_id": run_id, "field": fld})


def _p(source_id: str, locator: str, quote: str) -> Provenance:
    return sources.prov(source_id, locator, quote)


def _csv_p(raw: RawRow, col: str) -> list[Provenance]:
    q = " ".join(raw.cells.get(col, "").split())
    return [_p("psi25_csv", raw.locator(col), q)] if q else []


def _tm_p(tm: TmRow | None, col: str) -> list[Provenance]:
    if tm is None:
        return []
    q = " ".join((tm.cells.get(col) or "").split())
    return [_p("tm", tm.locator(col), q)] if q else []


# ------------------------------------------------------------------------------------- identity, material

def _date_gmt(raw: RawRow) -> tuple[_date | None, int | None, list[tuple[str, str]]]:
    """(date with the year rule applied, gmt_day for calibration, [(reason_code, reason)])."""
    issues = []
    m = re.match(r"^\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*$", raw.cells["Date"])
    gmt_csv = _f(raw.cells["GMT"])
    if not m:
        return None, int(gmt_csv) if gmt_csv is not None else None, [("CSV_TM_VALUE_DIFF", "date not m/d/yyyy")]
    mo, dd, yy = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if yy == 2018:
        issues.append(("DATE_YEAR_ARTIFACT", f"CSV year 2018 for a BASS-II run; Test.Matrices header 'GMT 2014-' -> "
                                             f"2014 (07 F9)"))
        yy = 2014
    d = _date(yy, mo, dd)
    doy = d.timetuple().tm_yday
    if gmt_csv is not None and int(gmt_csv) != doy:
        issues.append(("GMT_DATE_CONFLICT", f"CSV GMT {int(gmt_csv)} does not match day-of-year {doy} of CSV date "
                                            f"{raw.cells['Date'].strip()}; the date's day is used for calibration (07 F8)"))
    return d, doy, issues


def _rod(material_raw: str) -> tuple[float, float] | None:
    """(diameter mm, TM-rounded radius cm) for rods, else None."""
    if not re.search(r"\brod\b", material_raw, re.I):
        return None
    for pat, d_mm, r_cm in ROD_SIZES:
        if re.search(pat, material_raw):
            return d_mm, r_cm
    return None


def _material(series: str, material_raw: str) -> str:
    if series == "T":
        return "PMMA" if re.search(r"spher", material_raw, re.I) else "SIBAL"
    if series == "F":
        return "Japan wax candle" if re.search(r"candle", material_raw, re.I) else "Nomex III"
    return "PMMA"


def _geometry(series: str, material_raw: str) -> str:
    if series == "T":
        return "sphere_section" if re.search(r"spher", material_raw, re.I) else "fabric_concurrent"
    if series == "F":
        return "candle" if re.search(r"candle", material_raw, re.I) else "nomex_fabric"
    return GEOMETRY_BY_SERIES[series]


def _flow_config_conflict(series: str, cfg: str | None) -> str | None:
    """07 §1.3 geometry rule: P runs printed 'Concurrent' and O runs printed '?' conflict with the ReadMe class."""
    c = (cfg or "").strip()
    if series == "P" and c.lower() == "concurrent":
        return f"TM flow-configuration column says '{c}' but the ReadMe puts Fernandez-Pello rods in opposed flow"
    if series == "O" and c == "?":
        return "TM flow-configuration column is '?' for this Olson rod (kept in the Olson class, flagged)"
    return None


# ------------------------------------------------------------------------------------- readings (R1-R10 subset)

@dataclass(frozen=True)
class Reading:
    token: str
    value: float
    role: str                      # pot | fan_display | air_display_cms | invalid
    cell: str                      # FlowStep.cell literal
    index: int
    rule: str
    prov: Provenance


def _role_by_magnitude(v: float) -> tuple[str, str]:
    if v <= 10:
        return "pot", "R6"           # ReadMe para 19: pot "10 is max"
    if 38 <= v <= 122:
        return "fan_display", "R5"   # ReadMe para 19: fan display max 122
    return "invalid", "R10"


def _tm_reading(call: OutcomeCall, obs: str, tm: TmRow) -> Reading | None:
    """R9: the reading the TM observation names after its limit phrase. None if absent or not unique."""
    toks = _tm_limit_numbers(call, obs)
    vals = {as_float(t) for t in toks} - {None}
    if len(vals) != 1:
        return None
    tok = toks[0]
    v = as_float(tok)
    esc = re.escape(tok)
    m = re.search(rf"\b(fan|pot)\s+(?:of\s+)?{esc}(?![\d.])", obs, re.I)
    if m:
        role = "fan_display" if m.group(1).lower() == "fan" else "pot"
    elif re.search(rf"(?<![\d.]){esc}\s*pot\b", obs, re.I):
        role = "pot"
    else:
        role, _ = _role_by_magnitude(v)
    mm = re.search(rf"(?<![\d.]){esc}(?![\d.])", obs)
    quote = _quote(obs, mm, 8) if mm else obs
    return Reading(tok, v, role, "tm_observation", 0, "R9", _p("tm", tm.locator("Test observations and anomalies"), quote))


def _cell_role(cell_name: str, cell: str, tok: str, in_paren: bool, v: float) -> tuple[str, str]:
    if cell_name == "csv_fan":
        return _role_by_magnitude(v)
    # Air cell: R4 pot words, R8 parenthetical fan displays, else R1 logged air
    pos = cell.find(tok)
    before = cell[:pos] if pos >= 0 else ""
    if re.search(r"\bpots?\b", before, re.I) or re.search(rf"(?<![\d.]){re.escape(tok)}\s*pot", cell, re.I):
        return "pot", "R4"
    if in_paren:
        return ("fan_display", "R8") if 38 <= v <= 122 else ("invalid", "R10")
    return "air_display_cms", "R1"


def _csv_reading(raw: RawRow, tok: str, how: str) -> Reading | None:
    v = as_float(tok)
    if v is None:
        return None
    for cell_name, col in (("csv_fan", "Fan display"), ("csv_air", "Air display")):
        if (cell_name == "csv_fan") != ("fan cell" in how):
            continue
        cell = raw.cells[col]
        toks = numbers(cell)
        idx = [i for i, (t, _p_) in enumerate(toks) if t == tok]
        if not idx:
            return None
        i = idx[-1]
        role, rule = _cell_role(cell_name, cell, tok, toks[i][1], v)
        return Reading(tok, v, role, cell_name, i, rule, _csv_p(raw, col)[0])
    return None


def _r2_leading_cms(cell: str) -> bool:
    """R2: the fan cell's first token is 5 and every later number is < 1 -> the 5 is cm/s (TM p. 67)."""
    vals = [as_float(t) for t, par in numbers(cell) if not par]
    vals = [x for x in vals if x is not None]
    return len(vals) >= 2 and vals[0] == 5 and all(x < 1 for x in vals[1:])


def _sequence_with(raw: RawRow, value: float) -> tuple[str, str, list[tuple[str, bool]], int] | None:
    """(cell_name, col, token list, index) of the list (fan outer, fan parenthetical, air outer) holding `value`."""
    for cell_name, col, want_paren in (("csv_fan", "Fan display", False), ("csv_fan", "Fan display", True),
                                       ("csv_air", "Air display", False)):
        toks = [(t, par) for t, par in numbers(raw.cells[col]) if par == want_paren]
        hits = [i for i, (t, _p_) in enumerate(toks) if as_float(t) == value]
        if hits:
            return cell_name, col, toks, hits[-1]
    return None


def _last_stable(raw: RawRow, limit: Reading) -> Reading | None:
    """Quench branch: the recorded step before the limit in the same sequence (TM p. 74 'last flow speed at which a
    stable flame was observed'). None when the limit value is not in a CSV sequence or the step before is the R2
    ignition flow."""
    found = _sequence_with(raw, limit.value)
    if not found:
        return None
    cell_name, col, toks, i = found
    if i == 0:
        return None
    tok, par = toks[i - 1]
    v = as_float(tok)
    if v is None:
        return None
    if i - 1 == 0 and cell_name == "csv_fan" and not par and _r2_leading_cms(raw.cells[col]):
        return None
    role, rule = _cell_role(cell_name, raw.cells[col], tok, par, v)
    if role == "air_display_cms" and limit.role != "air_display_cms":
        return None
    all_toks = numbers(raw.cells[col])
    return Reading(tok, v, role, cell_name, all_toks.index((tok, par)), rule, _csv_p(raw, col)[0])


def _monotone_down_to(raw: RawRow, value: float) -> bool:
    found = _sequence_with(raw, value)
    if not found:
        return False
    cell_name, col, toks, i = found
    vals = [as_float(t) for t, _ in toks[: i + 1]]
    if cell_name == "csv_fan" and _r2_leading_cms(raw.cells[col]) and not toks[0][1]:
        vals = vals[1:]
    return len(vals) >= 2 and all(a is not None and b is not None and a >= b for a, b in zip(vals, vals[1:]))


def _refine_mode(call: OutcomeCall, obs: str, raw: RawRow, limit: Reading | None) -> str | None:
    """Only quench_low_flow yields a quench limit point (07 §1.3). Classifier mode is refined, never overridden
    when it already says flow_off."""
    if call.outcome_class != "extinction":
        return call.extinction_mode
    if call.extinction_mode == "flow_off":
        return "flow_off"
    if re.search(r"overshot", obs, re.I):
        return "turndown_overshoot"
    if re.search(r"sample (?:mostly )?gone|sample consumed", obs, re.I):
        return "sample_consumed"
    cells = f"{raw.cells['Fan display']} {raw.cells['Air display']}"
    if re.search(r"quench|decreas|turn(?:ed|ing)? (?:the )?(?:flow )?down|pot decreases|reduc", obs, re.I) \
            or re.search(r"down to ext|slow decr", cells, re.I) \
            or (limit is not None and _monotone_down_to(raw, limit.value)):
        return "quench_low_flow"
    return "unspecified"


def _calibrate(reading: Reading, gmt_day: int | None, restrictor: int | None, year: int | None,
               blocks: list[CalBlock]) -> tuple[Interval | None, tuple[dict, ...], tuple[dict, ...]]:
    if reading.role == "air_display_cms":
        iv = cal.air_to_cms(reading.value)
        res = cal.CalResult(iv)
    elif reading.role in ("pot", "fan_display") and gmt_day is not None and restrictor is not None and year:
        try:
            if reading.role == "pot":
                res = cal.calibrate_pot(reading.value, gmt_day, restrictor, blocks, year=year)
            else:
                res = cal.calibrate_fan(reading.value, gmt_day, restrictor, blocks, year=year)
        except ValueError:
            return None, (), ()
    else:
        return None, (), ()
    iv = res.interval
    iv = iv.model_copy(update={"prov": [reading.prov] + list(iv.prov),
                               "transform": f"{reading.role}={reading.token} ({reading.rule}) -> {iv.transform}"})
    return iv, res.calibration_applied, res.anomalies


def _step(reading: Reading, iv: Interval | None, flags: list[str]) -> FlowStep:
    return FlowStep(index=reading.index, token_raw=reading.token, cell=reading.cell,
                    unit_role=reading.role if reading.role != "invalid" else "invalid", rule=reading.rule,
                    value=reading.value, u_cm_s=iv, flags=flags)


# ------------------------------------------------------------------------------------- the record

def _sv_float(raw: RawRow, tm: TmRow | None, col: str, tm_col: str | None, unit: str) -> SourcedValue | None:
    v = _f(raw.cells[col])
    if v is None:
        return None
    return facts.sourced(v, unit, _csv_p(raw, col) + (_tm_p(tm, tm_col) if tm_col else []), confidence="high")


_AI_SRC = {"psi_fan_display": ("psi25_csv", "Fan display"), "psi_air_display": ("psi25_csv", "Air display"),
           "tm_fan_display": ("tm", "Fan display"), "tm_air_display": ("tm", "Air display"),
           "tm_observations": ("tm", "Test observations and anomalies")}


def _ai_prov(raw: RawRow, tm: TmRow | None, src: str | None, quote: str) -> Provenance | None:
    """Provenance for an AI-verified value: the named source cell and the verbatim quote (re-checked here)."""
    from pipeline.extract.validate import quote_in_source
    if src not in _AI_SRC or not quote:
        return None
    sid, col = _AI_SRC[src]
    if sid == "tm":
        if tm is None or not quote_in_source(quote, tm.cells.get(col, "")):
            return None
        return _p("tm", tm.locator(col), quote)
    if not quote_in_source(quote, raw.cells[col]):
        return None
    return _p("psi25_csv", raw.locator(col), quote)


def _ai_reading(raw: RawRow, tm: TmRow | None, ai_v: dict, ai_a: dict) -> Reading | None:
    """The limit reading the AI filled (verified quote), as a Reading on the same calibration path as rule readings."""
    tok = (ai_v.get("fan_setting_raw") or {}).get("value")
    v = as_float(tok) if tok and tok != "N/A" else None
    src = ai_a.get("fan_source")
    prov = _ai_prov(raw, tm, src, ai_a.get("fan_quote", "")) if v is not None else None
    if prov is None:
        return None
    if src in ("psi_fan_display", "psi_air_display"):
        r = _csv_reading(raw, tok, "PSI fan cell" if src == "psi_fan_display" else "PSI air cell")
        return Reading(r.token, r.value, r.role, r.cell, r.index, "ai_verified_quote", prov) if r else None
    q = ai_a.get("fan_quote", "")
    m = re.search(rf"\b(fan|pot)\s+(?:of\s+)?{re.escape(tok)}(?![\d.])", q, re.I)
    role = ("fan_display" if m.group(1).lower() == "fan" else "pot") if m else _role_by_magnitude(v)[0]
    cell = {"tm_observations": "tm_observation", "tm_fan_display": "tm_fan", "tm_air_display": "tm_air"}[src]
    return Reading(tok, v, role, cell, 0, "ai_verified_quote", prov)


def build_record(raw: RawRow, tm: TmRow | None, blocks: list[CalBlock], config: Config = DEFAULT, *,
                 prior_same_sample: tuple[str, ...] = (), join_codes: frozenset = frozenset(),
                 ai: dict | None = None) -> tuple[Record, list[Anomaly]]:
    """Assemble one Record. Every leaf is a SourcedValue with prov or a null with null_reason; every null required
    field gets an anomaly. `prior_same_sample` = earlier runs (chronological) with the same case-folded sample
    number (reburn rule); `join_codes` = reason codes the join already logged for this run (no duplicates)."""
    rid, series = raw.run_id, raw.run_id[0]
    anoms: list[Anomaly] = []
    obs = (tm.cells.get("Test observations and anomalies") if tm else None) or ""
    obs = "" if NULL_RE.match(obs) else obs
    fan_cell, air_cell, mat_raw = raw.cells["Fan display"], raw.cells["Air display"], raw.cells["Fuel Sample Material"]
    reasons: list[str] = []

    # identity / date
    d, gmt_day, date_issues = _date_gmt(raw)
    for code, why in date_issues:
        if code in join_codes:
            continue
        anoms.append(_tmp_anomaly(rid, "test_date" if code == "DATE_YEAR_ARTIFACT" else "gmt_day", "psi25_csv",
                                  raw.locator("Date"), raw.cells["Date"], code, why, "value_from_alt_source",
                                  value_used=d.isoformat() if code == "DATE_YEAR_ARTIFACT" and d else gmt_day))
    test_date = (facts.sourced(d.isoformat(), None, _csv_p(raw, "Date"),
                               transform="m/d/yyyy -> ISO; year rule 2014 except O20-O22 2016 (07 §1.3)")
                 if d else facts.unknown("CSV date not parseable"))
    pi = facts.sourced(raw.cells["PI"].strip(), None, _csv_p(raw, "PI"))
    year = d.year if d else None

    # material / geometry
    rp, rquote = README[series]
    readme_prov = _p("readme", f"docx:para={rp}", rquote)
    material = facts.sourced(_material(series, mat_raw), None, _csv_p(raw, "Fuel Sample Material") + [readme_prov],
                             transform="series + material text -> enum (07 §1.3)")
    geom = _geometry(series, mat_raw)
    cfg_raw = tm.cells.get("Sample distance (flow configuration)") if tm else None
    gconf = _flow_config_conflict(series, cfg_raw)
    geometry_class = facts.sourced(geom, None, [readme_prov] + _csv_p(raw, "Fuel Sample Material"),
                                   transform="ReadMe PI text (primary); TM flow column cross-check",
                                   confidence="low" if gconf else "high")
    if gconf:
        anoms.append(_tmp_anomaly(rid, "geometry_class", "tm", tm.locator("Sample distance (flow configuration)"),
                                  cfg_raw, "FLOW_CONFIG_CONFLICT", gconf,
                                  "excluded_from_panel" if series == "P" else "flagged_only",
                                  "blocks_hero" if series == "O" else "affects_field", value_used=geom))
        reasons.append("flow configuration conflict")
    rod = _rod(mat_raw) if series in ("O", "P") else None

    # O2
    o2_start = _sv_float(raw, tm, O2_INI, "Calibrated initial O2, vol%", "vol%") or facts.unknown("initial O2 not numeric")
    if o2_start.value is None:
        anoms.append(_tmp_anomaly(rid, "o2_start_pct", "psi25_csv", raw.locator(O2_INI), raw.cells[O2_INI],
                                  "O2_MISSING", "initial O2 not numeric", "null_with_reason"))
    end, code, why = o2_end_check(raw, tm)
    if code == "O2_MISSING" and tm is not None and _f(tm.cells.get("Calibrated final O2, vol%")) is not None:
        blank = [h for h in ("Initial O2, vol%", "Final O2, vol%") if NULL_RE.match(tm.cells.get(h, "") or "")]
        if blank:   # F3: CSV 'none', TM prints a calibrated value that rests on a blank raw reading (07 F6)
            code = "O2_CORRUPT_BLANK_RAW"
            why = (f"CSV final O2 is {raw.cells[O2_FIN].strip()!r}; TM prints calibrated final "
                   f"{tm.cells.get('Calibrated final O2, vol%')} but its raw cell(s) {blank} are blank (07 F6)")
    if end is not None:
        o2_end = facts.sourced(end, "vol%", _csv_p(raw, O2_FIN) + _tm_p(tm, "Calibrated final O2, vol%"), confidence="high")
    else:
        alts = []
        if code == "O2_CORRUPT_BLANK_RAW" and tm is not None:
            ri, rf = _f(tm.cells.get("Initial O2, vol%")), _f(tm.cells.get("Final O2, vol%"))
            ci = _f(raw.cells[O2_INI])
            if ci is not None:
                cand = (rf or 0.0) + (ci - (ri or 0.0))
                alts.append({"value": round(cand, 2), "basis": "raw_final + (cal_init - raw_init), blanks read as 0 "
                             "(07 F6 mechanism); unused", "used": False})
        o2_end = (facts.unstated("no final O2 reading recorded") if code == "O2_MISSING"
                  else facts.unknown(f"{code}: {why}"))
        anoms.append(_tmp_anomaly(rid, "o2_end_pct", "psi25_csv", raw.locator(O2_FIN), raw.cells[O2_FIN], code, why,
                                  "null_with_reason", value_used=None, alternatives=alts))
        reasons.append("final O2 null")

    # pressure (07 §1.3): stated per section only
    if series == "B":
        pk = facts.sourced("99.2-99.5", "kPa", [_p("tm_txt", *TM_P_B)], transform="TM §2 range", confidence="medium")
        pp = facts.sourced(f"{99.2 / PSI_TO_KPA:.2f}-{99.5 / PSI_TO_KPA:.2f}", "psi", [_p("tm_txt", *TM_P_B)],
                           transform="psi = kPa / 6.894757", confidence="medium")
    elif series == "T":
        pk = facts.sourced(101.325, "kPa", [_p("tm_txt", *TM_P_T)], transform="stated as 1 atm = 101.325 kPa",
                           confidence="low")
        pp = facts.sourced(round(101.325 / PSI_TO_KPA, 2), "psi", [_p("tm_txt", *TM_P_T)],
                           transform="psi = kPa / 6.894757", confidence="low")
    else:
        pk = facts.unstated("pressure not stated per test in any opened source")
        pp = facts.unstated("pressure not stated per test in any opened source")
        for fld in ("pressure_kpa", "pressure_psi"):
            anoms.append(_tmp_anomaly(rid, fld, "psi25_csv", raw.locator("Test #"), rid, "PRESSURE_NOT_STATED",
                                      "no per-test pressure in the CSV, Test.Matrices, Appendix A, ReadMe or SRD "
                                      "(07 F14)", "null_with_reason", "cosmetic"))

    # fan cell defects (R10)
    for tok, par in numbers(fan_cell):
        v = as_float(tok)
        if v is None or v <= 122:
            continue
        tm_toks = [t for t, _ in numbers(tm.cells.get("Fan display", "") if tm else "")]
        split = next(((a, b) for a, b in zip(tm_toks, tm_toks[1:]) if a + b == tok), None)
        if split:
            anoms.append(_tmp_anomaly(rid, "fan_cell", "psi25_csv", raw.locator("Fan display"), fan_cell,
                                      "FAN_MERGED_CELL", f"CSV fan token {tok} > 122 (fan max); TM Appendix A shows "
                                      f"'{split[0]}, {split[1]}'", "value_from_alt_source",
                                      value_used=f"{split[0]}, {split[1]}",
                                      alternatives=[{"value": tok, "basis": "CSV merged digits", "used": False}]))
        else:
            anoms.append(_tmp_anomaly(rid, "fan_cell", "psi25_csv", raw.locator("Fan display"), fan_cell,
                                      "FAN_OUT_OF_RANGE", f"fan token {tok} > 122 (ReadMe: max 122); no TM split; "
                                      "token invalid (R10)", "flagged_only"))

    # outcome
    call = classify_outcome_rules(obs or None, fan_cell, air_cell,
                                  tm.locator("Test observations and anomalies") if tm else "",
                                  (raw.locator("Fan display"), raw.locator("Air display")))
    # AI reconciliation (R2-3): fills ONLY what the rules left unknown, and only with a value whose verbatim quote passed
    # the deterministic check (data/clean/ai_reconcile_log.json). A verified AI outcome that contradicts a rules
    # outcome is never applied: it becomes an OUTCOME_CONFLICT (needs_review, blocks_hero).
    ai_v = (ai or {}).get("verdict", {})
    ai_a = (ai or {}).get("answer") or {}
    ai_model = (ai or {}).get("meta", {}).get("served_by", "claude")
    ai_out = (ai_v.get("outcome") or {}).get("value")
    if ai_out:
        ai_ev = _ai_prov(raw, tm, ai_a.get("outcome_source"), ai_a.get("outcome_quote", ""))
        if call.outcome_class == "unknown" and ai_ev is not None:
            rules_conflict = call.conflict
            kind = (("leading_edge" if re.search(r"\bLE\b|leading edge", ai_ev.quote, re.I) else "full")
                    if ai_out == "blowoff" else None)
            call = OutcomeCall(ai_out, None, kind,
                               ({"source_id": ai_ev.source_id, "locator": ai_ev.locator, "quote": ai_ev.quote},),
                               f"ai@{ai_model}")
            if rules_conflict:      # the rules saw contradicting phrases: the AI's choice is used, the conflict stays logged
                anoms.append(_tmp_anomaly(rid, "outcome_class", "tm" if tm else "psi25_csv",
                                          tm.locator("Test observations and anomalies") if tm else raw.locator("Fan display"),
                                          obs or f"{fan_cell} | {air_cell}", "OUTCOME_CONFLICT",
                                          f"{rules_conflict}; AI reconciliation chose {ai_out} from the verified quote "
                                          f"\"{ai_ev.quote}\"", "needs_review", "affects_field", value_used=ai_out))
                reasons.append("outcome chosen by AI over a rules conflict")
        elif call.outcome_class not in ("unknown", ai_out) and not (
                call.outcome_class == "ignition_failure" and ai_out == "extinction"):
            anoms.append(_tmp_anomaly(rid, "outcome_class", "tm" if tm else "psi25_csv",
                                      tm.locator("Test observations and anomalies") if tm else raw.locator("Fan display"),
                                      obs or f"{fan_cell} | {air_cell}", "OUTCOME_CONFLICT",
                                      f"rules say {call.outcome_class}; AI reconciliation (verified quote "
                                      f"\"{ai_a.get('outcome_quote', '')}\") says {ai_out}",
                                      "needs_review", "blocks_hero"))
            reasons.append("outcome conflict (rules vs AI)")
    outcome = {"no_limit_reached": "no_terminal_event"}.get(call.outcome_class, call.outcome_class)
    evidence = [_p(e["source_id"], e["locator"], e["quote"]) for e in call.evidence]
    if outcome == "unknown":
        c = "OUTCOME_CONFLICT" if call.conflict else "OUTCOME_UNSTATED"
        anoms.append(_tmp_anomaly(rid, "outcome_class", "tm" if tm else "psi25_csv",
                                  tm.locator("Test observations and anomalies") if tm else raw.locator("Fan display"),
                                  obs or f"{fan_cell} | {air_cell}", c,
                                  call.conflict or "no outcome phrase in the TM observation or the PSI fan/air cells",
                                  "needs_review" if call.conflict else "null_with_reason"))
    elif call.conflict:
        anoms.append(_tmp_anomaly(rid, "outcome_class", "tm", tm.locator("Test observations and anomalies") if tm else "",
                                  obs, "OUTCOME_CONFLICT", call.conflict, "needs_review", "blocks_hero"))
        reasons.append("outcome conflict")

    # limit readings (physics, R9) + calibration
    steps: list[FlowStep] = []
    applied: list[dict] = []
    restrictor = int(_f(raw.cells["Flow restrictor"])) if _f(raw.cells["Flow restrictor"]) is not None else None
    limits: list[tuple[str, str, Reading]] = []            # (branch, kind, reading)
    csv_tok, how = fan_setting_raw(call, fan_cell, obs or None, air_cell)
    limit = None
    if call.outcome_class in ("extinction", "blowoff"):
        tm_r = _tm_reading(call, obs, tm) if obs and tm else None
        in_cell = "PSI fan cell" in how or "PSI air cell" in how
        csv_r = _csv_reading(raw, csv_tok, how) if csv_tok not in (None, "N/A") and in_cell else None
        limit = tm_r or csv_r
        if limit is None:
            limit = _ai_reading(raw, tm, ai_v, ai_a)
        if tm_r and csv_r and (tm_r.value != csv_r.value or tm_r.role != csv_r.role):
            iv_s, _a, _x = _calibrate(csv_r, gmt_day, restrictor, year, blocks)
            steps.append(_step(csv_r, iv_s, ["superseded_by:tm_reading"]))
            anoms.append(_tmp_anomaly(rid, "u_at_limit_cm_s", "tm", tm.locator("Test observations and anomalies"),
                                      obs, "SETPOINT_VS_READING",
                                      f"TM names the reading {tm_r.role} {tm_r.token}; CSV setpoint {csv_r.role} "
                                      f"{csv_r.token} kept as superseded (R9, TM p. 74 limit = measured flow)",
                                      "value_from_alt_source", value_used=f"{tm_r.role} {tm_r.token}",
                                      alternatives=[{"value": f"{csv_r.role} {csv_r.token}", "basis": "CSV setpoint",
                                                     "used": False}]))
        if limit is None:
            anoms.append(_tmp_anomaly(rid, "u_at_limit_cm_s", "psi25_csv", raw.locator("Fan display"), fan_cell,
                                      "LIMIT_READING_UNRESOLVED", how, "needs_review"))
    mode = _refine_mode(call, obs, raw, limit)
    if limit is not None:
        if call.outcome_class == "blowoff":
            limits.append(("blowoff", call.blowoff_kind or "full", limit))
            if call.blowoff_kind == "leading_edge":
                mx = re.search(r"blow ?off at max\w*(?: flow)?", obs, re.I)
                if mx:
                    limits.append(("blowoff", "full", Reading(
                        "max", 10.0, "pot", "tm_observation", 0, "max->pot 10 (07 §1.4)",
                        _p("tm", tm.locator("Test observations and anomalies"), _quote(obs, mx, 8)))))
        elif mode == "quench_low_flow":
            limits.append(("quench", "quench_low_flow", limit))
    for branch, kind, r in limits:
        iv, app, cal_anoms = _calibrate(r, gmt_day, restrictor, year, blocks)
        applied += list(app)
        anoms += [_from_cal_dict(a, rid, "u_at_limit_cm_s") for a in cal_anoms]
        steps.append(_step(r, iv, [f"limit:{branch}:{kind}"]))
        if branch == "quench":
            ls = _last_stable(raw, r)
            if ls is not None:
                iv2, app2, cal2 = _calibrate(ls, gmt_day, restrictor, year, blocks)
                applied += list(app2)
                anoms += [_from_cal_dict(a, rid, "u_last_stable_cm_s") for a in cal2]
                steps.append(_step(ls, iv2, [f"last_stable:{branch}:{kind}"]))
    if call.outcome_class in ("extinction", "blowoff") and limit is not None and not limits:
        reasons.append(f"extinction mode {mode}: no quench limit point (07 §1.3)")

    # reburn
    reburn_word = bool(re.search(r"\breburn", obs, re.I))
    reburn = bool(prior_same_sample) or reburn_word
    if reburn:
        anoms.append(_tmp_anomaly(rid, "reburn", "psi25_csv", raw.locator("Sample #"), raw.cells["Sample #"],
                                  "SAMPLE_REUSE", f"sample {raw.cells['Sample #'].strip()} used earlier by "
                                  f"{', '.join(prior_same_sample) or '(TM says reburn)'}", "flagged_only", "cosmetic"))
        reasons.append("reburn")

    # adapter fields
    af: dict[str, SourcedValue] = {
        "sample_number": facts.sourced(raw.cells["Sample #"].strip(), None, _csv_p(raw, "Sample #")),
    }
    if restrictor is not None:
        af["flow_restrictor"] = facts.sourced(restrictor, "count", _csv_p(raw, "Flow restrictor"))
    if gmt_day is not None:
        af["gmt_day"] = facts.sourced(gmt_day, "day", _csv_p(raw, "Date") + _csv_p(raw, "GMT"),
                                      transform="day-of-year of the CSV date (07 §1.3)")
    if rod:
        af["rod_diameter_mm"] = facts.sourced(rod[0], "mm", _csv_p(raw, "Fuel Sample Material"),
                                              transform='1/4"->6.35, 3/8"->9.525, 1/2"->12.7')
        af["stretch_r_cm"] = facts.sourced(rod[1], "cm", [_p("tm_txt", *TM_ROD_R)] + _csv_p(raw, "Fuel Sample Material"),
                                           transform="TM-rounded radius 0.318/0.476/0.635 (07 §1.3)")
    color = "black" if re.search(r"\bblac", mat_raw, re.I) else ("clear" if re.search(r"clear", mat_raw, re.I) else None)
    if color and series in ("O", "P"):
        af["pmma_color"] = facts.sourced(color, None, _csv_p(raw, "Fuel Sample Material"))
    if cfg_raw and cfg_raw.strip():
        af["flow_config_tm_raw"] = facts.sourced(cfg_raw.strip(), None, _tm_p(tm, "Sample distance (flow configuration)"))
    if obs:
        af["tm_observation"] = facts.sourced(" ".join(obs.split()), None, _tm_p(tm, "Test observations and anomalies"))

    terminal = [s for s in steps if any(f.startswith("limit:") for f in s.flags)]
    u_inf = None
    if terminal:
        full = [s for s in terminal if "limit:blowoff:full" in s.flags]
        u_inf = (full or terminal)[-1].u_cm_s

    status = "needs_review" if (call.conflict or gconf and series == "P" or "JOIN_KEY_CONFLICT" in join_codes) else "extracted"
    if outcome == "unknown" or not evidence:
        conf = "low"
    elif any(r in reasons for r in ("outcome conflict", "flow configuration conflict")):
        conf = "low"
    else:
        conf = "high" if evidence[0].source_id == "tm" else "medium"
    for s in terminal:
        if s.u_cm_s is not None and s.u_cm_s.method == "bound_below_calibration":
            conf = "low"
            reasons.append("limit flow is an upper bound only")
        elif s.u_cm_s is not None and s.u_cm_s.method == "calibrated_bracketed_days" and conf == "high":
            conf = "medium"
            reasons.append("limit flow from bracketing calibration days")
    if reburn and conf == "high":
        conf = "medium"

    fca = None
    if applied:
        fca = {"block_label": sorted({a["block_label"] for a in applied}),
               "restrictor": int(applied[0]["restrictor"]),
               "cells": [f"{a['block_label']}!{a['cells']}" for a in applied],
               "n_points": int(max(a["n_points"] for a in applied))}
    raw_text = {c: raw.cells[c] for c in ("Fan display", "Air display", "Fuel Sample Material", O2_INI, O2_FIN)}
    if obs:
        raw_text["Test observations and anomalies"] = obs
    rec = Record(
        record_id=f"bass2:{rid}", adapter="bass2", investigation_id="PSI-25", run_id=rid, status=status,
        pi=pi, test_date=test_date, material=material, geometry_class=geometry_class, o2_start_pct=o2_start,
        o2_end_pct=o2_end, pressure_kpa=pk, pressure_psi=pp, flow_steps=steps, u_inf_cm_s=u_inf,
        outcome_class=outcome, outcome_evidence=evidence, extinction_mode=mode if outcome == "extinction" else None,
        blowoff_kind=call.blowoff_kind if outcome == "blowoff" else None, reburn=reburn,
        reburn_of=list(prior_same_sample), adapter_fields=af, confidence=conf, confidence_reasons=reasons,
        provenance=RecordProvenanceSummary(
            psi_row_id=raw.psi_row_id, raw_cell_text=raw_text,
            tm_appendix_ref=None if tm is None else f"Table {tm.table}, PDF p. {tm.pdf_page} (printed {tm.printed_page})",
            fan_calibration_applied=fca),
    )
    rec = rec.model_copy(update={"limit_points": derive_limit_points(rec, config)})
    return rec, anoms


def _stretch(u: Interval | None, r_cm: float, config: Config) -> Interval | None:
    if u is None or u.method == "none" or u.hi is None:
        return None
    from pipeline.hero.ucurve import stretch_interval
    try:
        return stretch_interval(u, r_cm, config)
    except NotImplementedError:      # TODO(M-HERO-A): stretch_interval lands in pipeline/hero/ucurve.py
        return None


def derive_limit_points(record: Record, config: Config = DEFAULT) -> list[LimitPoint]:
    """quench / blowoff / ignition_failure points (TM p. 74-75 definition). No point when o2_end is null.
    Stretch only for rod_concurrent_stagnation, via pipeline.hero.ucurve.stretch_interval."""
    if record.o2_end_pct.value is None:
        return []
    geom = record.geometry_class.value
    o2s = record.o2_start_pct
    o2_iv = None
    if o2s.value is not None:
        lo, hi = sorted((float(record.o2_end_pct.value), float(o2s.value)))
        o2_iv = Interval(lo=lo, hi=hi, unit="vol%", method="derived", prov=list(record.o2_end_pct.prov) + list(o2s.prov),
                         transform="[o2_end, o2_start] (07 §1.3; postburn reading is the plotted value)")
    basis = [_p("tm_txt", *TM_LIMIT_DEF), _p("tm_txt", *TM_LIMIT_O2)] + list(record.outcome_evidence)
    excl: list[str] = []
    if geom != HERO_GEOMETRY:
        excl.append(f"geometry {geom} is not the hero geometry {HERO_GEOMETRY} (never pooled)")
    if record.geometry_class.confidence == "low":
        excl.append("flow-configuration conflict (FLOW_CONFIG_CONFLICT)")
    if "outcome conflict" in record.confidence_reasons:
        excl.append("outcome conflict between TM and CSV (OUTCOME_CONFLICT)")
    r_sv = record.adapter_fields.get("stretch_r_cm")
    out: list[LimitPoint] = []
    lim_steps = [s for s in record.flow_steps if any(f.startswith("limit:") for f in s.flags)]
    for s in lim_steps:
        tag = next(f for f in s.flags if f.startswith("limit:"))
        _, branch, kind = tag.split(":")
        ls = next((x for x in record.flow_steps if f"last_stable:{branch}:{kind}" in x.flags), None)
        u_at = s.u_cm_s if s.u_cm_s is not None and s.u_cm_s.method != "none" else None
        u_ls = ls.u_cm_s if ls is not None and ls.u_cm_s is not None and ls.u_cm_s.method != "none" else None
        reasons = list(excl)
        if u_at is None:
            reasons.append("limit flow not calibrated (no calibration for this day/restrictor or unresolved reading)")
        st_at = st_ls = sr = None
        if geom == HERO_GEOMETRY and r_sv is not None:
            st_at, st_ls = _stretch(u_at, float(r_sv.value), config), _stretch(u_ls, float(r_sv.value), config)
            if st_at is not None or st_ls is not None:
                sr = StretchRadius(r_cm=float(r_sv.value), r0_cm=config.r0_cm, convention="tm_rounded",
                                   source="NASA/TM-20210011385 p. 67 (rod radii) and p. 75 (a definition)")
        bounded = any(x is not None and x.method == "bound_below_calibration" for x in (u_at, u_ls))
        out.append(LimitPoint(
            point_id=f"bass2:{record.run_id}:{branch}:{kind}", record_id=record.record_id, run_id=record.run_id,
            adapter="bass2", branch=branch, kind=kind, geometry_class=geom, u_last_stable_cm_s=u_ls,
            u_at_limit_cm_s=u_at, stretch_last_stable_a_per_s=st_ls, stretch_at_limit_a_per_s=st_at, stretch_r=sr,
            bound_below_calibration=bounded, o2_pct=record.o2_end_pct, o2_interval=o2_iv,
            is_reburn=bool(record.reburn), excluded_from_hero=bool(reasons),
            exclusion_reason="; ".join(reasons) or None, basis=basis + ([_p("tm_txt", *TM_STRETCH)] if sr else [])))
    if record.outcome_class == "ignition_failure":
        out.append(LimitPoint(
            point_id=f"bass2:{record.run_id}:ignition_failure:ignition_failure", record_id=record.record_id,
            run_id=record.run_id, adapter="bass2", branch="ignition_failure", kind="ignition_failure",
            geometry_class=geom, o2_pct=record.o2_end_pct, o2_interval=o2_iv, is_reburn=bool(record.reburn),
            excluded_from_hero=bool(excl), exclusion_reason="; ".join(excl) or None,
            basis=list(record.outcome_evidence) or basis))
    return out
