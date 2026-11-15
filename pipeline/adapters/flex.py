"""FlexAdapter: FLEX droplet tests (PSI-69, 274 rows) -> the same normalized Records. The H10 fallback hero.

Source: data/raw/psi_experimental_tables/PSI-69_Experimental table_FLEX.csv (config.SOURCES["psi69_csv"], hash-checked).
DECODE AS cp1252: byte 0x96 (en dash, U+2013) is the null marker (07_data_plan §6). Field map (07 §6):
  run_id "flex-<FLEX Test #>"; test_date (M/D/YYYY and M/D/YY, YY -> 20YY); fuel -> material (methanol | heptane);
  pressure mmHg x 0.133322 -> kPa, / 6.894757 -> psi (0.0 mmHg -> null + FLEX_ZERO_PRESSURE);
  O/N/He/"CO" mole fractions x 100 -> mol% (header says "mole fraction"; "CO" labelled "as printed; CO2 suspected
  [U]", never relabelled); o2_start_pct = x_o2 (unit "mol%"); o2_end_pct = null ("not measured in PSI-69 table");
  d0_mm, d_ext_mm, burning_rate ("mm (as printed) [U]"), burn_time_s ("~6" -> 6 + approximate) -> adapter_fields;
  outcome: Extinction -> extinction, Disruption -> disruption, Completion -> burnout.
Limit points: one per Extinction row, branch="extinction_diameter", x_value = d_ext/d0, o2 = x_o2 (mol%). Extinction
rows without a printed d_ext are kept, excluded from the hero with a reason. Never claims cool-flame behaviour.
Accuracy: FX-2 (20-row hand check, "consistency check, not validation") has not run -> NotImplementedError.

Fail closed: a numeric cell that is not a number, blank, the null marker or (burn time only) "~<number>" raises.
"""
from __future__ import annotations

import csv
import io
import re
from datetime import date
from decimal import Decimal
from functools import lru_cache
from typing import ClassVar

from pipeline.adapters.base import DataAdapter
from pipeline.config import ROOT, SOURCES, Config
from pipeline.models import (
    AccuracyReport, Anomaly, Axis, Interval, LimitPoint, MinimumReport, Provenance, Receipt, Record,
    RecordProvenanceSummary, SourcedValue,
)

SOURCE_ID = "psi69_csv"
ENCODING = "cp1252"
NULL_MARKER = "–"            # cp1252 byte 0x96
DETECTED_BY = "pipeline.adapters.flex@v1"
MMHG_TO_KPA = Decimal("0.133322")  # 07 §6
PSI_TO_KPA = 6.894757              # psi = kPa / 6.894757 (07 §1.3, §6)
COMPOSITION_TOL = Decimal("0.011")  # 07 §6: flag |sum - 1| > 0.011

H_TEST = "FLEX Test #"
H_ID = "FLEX Identifier"
H_DATE = "Test Date"
H_GMT = "Test GMT"
H_FUEL = "Fuel"
H_P = "Ambient pressure; mmHg"
H_O2 = "O initial ambient composition; mole fraction"
H_N2 = "N initial ambient composition; mole fraction"
H_CO = "CO initial ambient composition; mole fraction"
H_HE = "He initial ambient composition; mole fraction"
H_D0 = "Droplet initial diameter; mm"
H_DEXT = "Visible flame extinction diameter; mm"
H_BR = "Burning rate; mm"
H_BT = "Burn time; s"
H_END = "Test end"
HEADER = (H_TEST, H_ID, H_DATE, H_GMT, H_FUEL, H_P, H_O2, H_N2, H_CO, H_HE, H_D0, H_DEXT, H_BR, H_BT, H_END)

FUELS = {"Methanol": "methanol", "Heptane": "heptane"}
OUTCOMES = {"Extinction": "extinction", "Disruption": "disruption", "Completion": "burnout"}

NULL_BLANK = "cell blank in the PSI-69 table (unstated)"
NULL_DASH = "cell is the PSI-69 null marker '–' (cp1252 0x96)"

_NUM = re.compile(r"^\d+(?:\.\d+)?$")
_APPROX = re.compile(r"^~(\d+(?:\.\d+)?)$")
_DATE = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{2}|\d{4})$")
_TIME = re.compile(r"^\d{1,2}:\d{2}:\d{2}$")


# --------------------------------------------------------------------------------------------- parsers

def decode(raw: bytes) -> str:
    """cp1252 decode; 0x96 becomes U+2013, the table's null marker."""
    return raw.decode(ENCODING)


def read_table(text: str) -> tuple[list[str], list[list[str]]]:
    """(header, data rows). Raises if the header is not exactly the 15 expected columns or a row is ragged."""
    rows = list(csv.reader(io.StringIO(text, newline="")))
    header, data = rows[0], rows[1:]
    if tuple(header) != HEADER:
        raise ValueError(f"PSI-69 header changed: {header}")
    bad = [i for i, r in enumerate(data, start=1) if len(r) != len(HEADER)]
    if bad:
        raise ValueError(f"PSI-69 ragged rows: {bad}")
    return header, data


def parse_number(cell: str, allow_approx: bool = False) -> tuple[float | None, str]:
    """-> (value, kind) with kind in number | blank | null_marker | approximate. Anything else raises (fail closed)."""
    s = cell.strip()
    if s == "":
        return None, "blank"
    if s == NULL_MARKER:
        return None, "null_marker"
    if _NUM.match(s):
        return float(s), "number"
    m = _APPROX.match(s)
    if m and allow_approx:
        return float(m.group(1)), "approximate"
    raise ValueError(f"unparseable numeric cell {cell!r}")


def parse_date(cell: str) -> tuple[date, str]:
    """M/D/YYYY or M/D/YY (YY -> 20YY; the table spans 2009-2011). -> (date, format label). Raises otherwise."""
    m = _DATE.match(cell.strip())
    if not m:
        raise ValueError(f"unparseable date {cell!r}")
    mo, d, y = int(m.group(1)), int(m.group(2)), m.group(3)
    if len(y) == 2:
        return date(2000 + int(y), mo, d), "M/D/YY->20YY"
    return date(int(y), mo, d), "M/D/YYYY"


def mole_fraction_to_pct(cell: str) -> float:
    """Mole fraction (as printed) x 100 -> mol%, exact in decimal (0.21 -> 21.0, not 21.000000000000004)."""
    return float(Decimal(cell.strip()) * 100)


def mmhg_to_kpa(mmhg: float | str) -> float:
    """mmHg x 0.133322 -> kPa (07 §6), rounded to 4 dp."""
    return round(float(Decimal(str(mmhg).strip()) * MMHG_TO_KPA), 4)


def mmhg_to_psi(mmhg: float | str) -> float:
    """(mmHg x 0.133322) / 6.894757 -> psi, rounded to 4 dp (from the unrounded kPa)."""
    return round(float(Decimal(str(mmhg).strip()) * MMHG_TO_KPA) / PSI_TO_KPA, 4)


def composition_sum(cells: list[str]) -> Decimal:
    return sum((Decimal(c.strip()) for c in cells), Decimal(0))


# --------------------------------------------------------------------------------------------- assembly

def _prov(row: int | str, col: str, quote: str) -> Provenance:
    from pipeline import sources
    return sources.prov(SOURCE_ID, f"csv:row={row};col={col}", quote)


class _Row:
    """One CSV row with its 1-based data-row number and provenance helpers."""

    def __init__(self, n: int, header: list[str], cells: list[str]) -> None:
        self.n = n
        self.c = dict(zip(header, cells))

    def p(self, col: str) -> list[Provenance]:
        v = self.c[col]
        return [_prov(self.n, col, v)] if v.strip() else []

    def num(self, col: str, unit: str, allow_approx: bool = False, transform: str | None = None,
            scale_pct: bool = False) -> tuple[SourcedValue, str]:
        val, kind = parse_number(self.c[col], allow_approx)
        if val is None:
            reason = NULL_BLANK if kind == "blank" else NULL_DASH
            return SourcedValue(value=None, unit=unit, prov=self.p(col), null_reason=reason), kind
        if scale_pct:
            val = mole_fraction_to_pct(self.c[col])
        return SourcedValue(value=val, unit=unit, prov=self.p(col), transform=transform, confidence="high"), kind


def _anom(**kw) -> Anomaly:
    return Anomaly(anomaly_id="A-0000", adapter="flex", source_id=SOURCE_ID, detected_by=DETECTED_BY, **kw)


def _column_anomalies() -> list[Anomaly]:
    """Table-level issues (run_id None): header labels and units that the data cannot settle."""
    loc = lambda col: f"csv:row=header;col={col}"
    return [
        _anom(run_id=None, field="o2_start_pct", locator=loc(H_O2), raw=H_O2, reason_code="FLEX_UNIT_UNTRUSTED",
              reason="Header species is printed 'O' (subscript lost in the PSI export). Read as O2 [U, by context: "
                     "values 0.12-0.34 mole fraction]. The unit ('mole fraction' -> mol%) is as printed.",
              resolution="flagged_only", severity="affects_field"),
        _anom(run_id=None, field="x_n2_pct", locator=loc(H_N2), raw=H_N2, reason_code="FLEX_UNIT_UNTRUSTED",
              reason="Header species is printed 'N' (subscript lost). Read as N2 [U, by context].",
              resolution="flagged_only", severity="cosmetic"),
        _anom(run_id=None, field="x_co_or_co2_pct", locator=loc(H_CO), raw=H_CO, reason_code="FLEX_UNIT_UNTRUSTED",
              reason="Header species is printed 'CO'; values reach 0.70 mole fraction, so CO2 is suspected [U] "
                     "(02_data_inventory §2c). Kept as printed ('CO'), never relabelled without a source.",
              resolution="flagged_only", severity="affects_field"),
        _anom(run_id=None, field="burning_rate", locator=loc(H_BR), raw=H_BR, reason_code="FLEX_UNIT_UNTRUSTED",
              reason="Header unit printed 'mm'; a burning-rate constant is normally mm^2/s. Unit kept as printed "
                     "and marked [U]; no conversion applied.",
              resolution="flagged_only", severity="affects_field"),
        _anom(run_id=None, field="o2_end_pct", locator=f"csv:row=header;col=(no end-of-test O2 column)",
              raw=",".join(HEADER), reason_code="O2_MISSING",
              reason="PSI-69 table has no end-of-test O2 column; o2_end_pct is null for every row (only the initial "
                     "ambient composition is printed).",
              resolution="null_with_reason", severity="affects_field"),
    ]


@lru_cache(maxsize=4)
def _build(config: Config) -> tuple[tuple[Record, ...], tuple[Anomaly, ...]]:
    from pipeline import sources
    sources.verify([SOURCE_ID])                                     # refuse to run on a hash mismatch
    header, data = read_table(decode((ROOT / SOURCES[SOURCE_ID][0]).read_bytes()))

    test_nums = [r[0].strip() for r in data]
    if len(set(test_nums)) != len(test_nums) or not all(_NUM.match(t) and "." not in t for t in test_nums):
        raise ValueError("PSI-69 'FLEX Test #' must be unique integers")
    id_rows: dict[str, list[str]] = {}
    for r in data:
        id_rows.setdefault(r[1].strip(), []).append(r[0].strip())

    ordered: list[Anomaly] = _column_anomalies()
    built: list[tuple[Record, list[Anomaly]]] = []
    for n, cells in enumerate(data, start=1):
        rec, ra = _build_record(_Row(n, header, cells), id_rows)
        ordered += ra
        built.append((rec, ra))

    renum: dict[int, str] = {}
    final: list[Anomaly] = []
    for i, a in enumerate(ordered, start=1):
        renum[id(a)] = f"A-{i:04d}"
        final.append(a.model_copy(update={"anomaly_id": renum[id(a)]}))
    out = []
    for rec, ra in built:
        ids = [renum[id(a)] for a in ra]
        out.append(rec.model_copy(update={"anomaly_ids": ids,
                                          "provenance": rec.provenance.model_copy(update={"notes": ids})}))
    return tuple(out), tuple(final)


def _build_record(row: _Row, id_rows: dict[str, list[str]]) -> tuple[Record, list[Anomaly]]:
    c = row.c
    test_no = c[H_TEST].strip()
    run_id = f"flex-{test_no}"
    rid = f"flex:{run_id}"
    loc = lambda col: f"csv:row={row.n};col={col}"
    anoms: list[Anomaly] = []
    reasons: list[str] = []
    review = False

    # identifier (+ duplicate check)
    ident = c[H_ID].strip()
    af: dict[str, SourcedValue] = {
        "flex_test_number": SourcedValue(value=int(test_no), prov=row.p(H_TEST), confidence="high"),
        "identifier": SourcedValue(value=ident, prov=row.p(H_ID), confidence="high"),
    }
    if len(id_rows[ident]) > 1:
        others = [t for t in id_rows[ident] if t != test_no]
        anoms.append(_anom(run_id=run_id, field="identifier", locator=loc(H_ID), raw=c[H_ID],
                           reason_code="FLEX_DUPLICATE_IDENTIFIER",
                           reason=f"Identifier {ident!r} also appears on FLEX Test # {', '.join(others)}. run_id uses "
                                  f"the unique Test # instead.",
                           resolution="flagged_only", severity="cosmetic"))
        reasons.append("duplicate FLEX Identifier")

    # date / time
    d, fmt = parse_date(c[H_DATE])
    test_date = SourcedValue(value=d.isoformat(), unit="date", prov=row.p(H_DATE),
                             transform=f"flex.parse_date@v1({fmt})", confidence="high")
    if c[H_GMT].strip():
        if not _TIME.match(c[H_GMT].strip()):
            raise ValueError(f"row {row.n}: unparseable Test GMT {c[H_GMT]!r}")
        af["test_gmt"] = SourcedValue(value=c[H_GMT].strip(), unit="hh:mm:ss", prov=row.p(H_GMT),
                                      transform="verbatim (header 'Test GMT' holds a clock time, not a day-of-year)",
                                      confidence="high")
    else:
        af["test_gmt"] = SourcedValue(value=None, unit="hh:mm:ss", null_reason=NULL_BLANK)

    # fuel / outcome (closed enums; anything else fails the run)
    fuel_raw, end_raw = c[H_FUEL].strip(), c[H_END].strip()
    if fuel_raw not in FUELS or end_raw not in OUTCOMES:
        raise ValueError(f"row {row.n}: unknown Fuel {fuel_raw!r} or Test end {end_raw!r}")
    fuel = FUELS[fuel_raw]
    material = SourcedValue(value=fuel, prov=row.p(H_FUEL), transform="lower-case of the printed fuel name",
                            confidence="high")
    outcome = OUTCOMES[end_raw]
    af["test_end_raw"] = SourcedValue(value=end_raw, prov=row.p(H_END), confidence="high")

    geometry = SourcedValue(value="droplet", prov=[_prov("header", H_D0, H_D0)],
                            transform="geometry from the table header (PSI-69 rows are single-droplet tests)",
                            confidence="high")
    pi = SourcedValue(value=None, null_reason="not stated in the PSI-69 experimental table")

    # pressure
    p_val, _ = parse_number(c[H_P])
    if p_val is None:
        raise ValueError(f"row {row.n}: pressure cell {c[H_P]!r} is not a number")
    af["pressure_mmhg"] = SourcedValue(value=p_val, unit="mmHg", prov=row.p(H_P), transform="as printed",
                                       confidence="low" if p_val == 0 else "high")
    if p_val == 0:
        why = "printed 0 mmHg (not a possible ambient for a burning test); not converted (FLEX_ZERO_PRESSURE)"
        p_kpa = SourcedValue(value=None, unit="kPa", prov=row.p(H_P), null_reason=why)
        p_psi = SourcedValue(value=None, unit="psi", prov=row.p(H_P), null_reason=why)
        for f in ("pressure_kpa", "pressure_psi"):
            anoms.append(_anom(run_id=run_id, field=f, locator=loc(H_P), raw=c[H_P], reason_code="FLEX_ZERO_PRESSURE",
                               reason="Ambient pressure printed as 0 mmHg; a burning test cannot run at zero "
                                      "pressure. Value not converted; source value unknown.",
                               resolution="null_with_reason", severity="affects_field"))
        reasons.append("ambient pressure printed as 0 mmHg")
        review = True
    else:
        p_kpa = SourcedValue(value=mmhg_to_kpa(c[H_P]), unit="kPa", prov=row.p(H_P),
                             transform="flex.mmhg_to_kpa@v1(x 0.133322, round 4 dp)", confidence="high")
        p_psi = SourcedValue(value=mmhg_to_psi(c[H_P]), unit="psi", prov=row.p(H_P),
                             transform="flex.mmhg_to_psi@v1(x 0.133322 / 6.894757, round 4 dp)", confidence="high")

    # composition (mole fraction x 100 -> mol%)
    t_pct = "flex.mole_fraction_to_pct@v1(x100)"
    o2, _ = row.num(H_O2, "mol%", transform=f"{t_pct}; header species 'O' read as O2 [U]", scale_pct=True)
    if o2.value is None:
        raise ValueError(f"row {row.n}: O2 cell {c[H_O2]!r} is empty")
    o2_end = SourcedValue(value=None, unit="mol%", null_reason="not measured in PSI-69 table (no end-of-test O2 column)")
    af["x_n2_pct"], _ = row.num(H_N2, "mol%", transform=f"{t_pct}; header species 'N' read as N2 [U]", scale_pct=True)
    af["x_co_or_co2_pct"], _ = row.num(H_CO, "mol%", scale_pct=True,
                                       transform=f"{t_pct}; header 'CO' as printed; CO2 suspected [U]")
    af["x_he_pct"], _ = row.num(H_HE, "mol%", transform=t_pct, scale_pct=True)
    comp_cols = [H_O2, H_N2, H_CO, H_HE]
    s = composition_sum([c[k] for k in comp_cols])
    af["composition_sum"] = SourcedValue(value=float(s), unit="mole fraction",
                                         prov=[p for k in comp_cols for p in row.p(k)],
                                         transform="sum of the four printed mole fractions", confidence="high")
    if abs(s - 1) > COMPOSITION_TOL:
        anoms.append(_anom(run_id=run_id, field="composition_sum", locator=loc(H_O2) + " | cols O,N,CO,He",
                           raw=" + ".join(c[k] for k in comp_cols), reason_code="FLEX_COMPOSITION_SUM",
                           reason=f"Printed mole fractions sum to {s} (|sum - 1| > {COMPOSITION_TOL}). Values kept "
                                  "as printed; not renormalised.",
                           resolution="flagged_only", value_used=float(s), severity="affects_field"))
        reasons.append(f"composition sums to {s}")

    # droplet fields
    af["d0_mm"], _ = row.num(H_D0, "mm")
    af["d_ext_mm"], dext_kind = row.num(H_DEXT, "mm")
    d0v, dextv = af["d0_mm"].value, af["d_ext_mm"].value
    ratio = None
    if d0v is not None and dextv is not None and d0v > 0:
        ratio = dextv / d0v
        af["d_ext_over_d0"] = SourcedValue(value=ratio, unit="1", prov=row.p(H_DEXT) + row.p(H_D0),
                                           transform="flex.d_ext_over_d0@v1(d_ext_mm / d0_mm)", confidence="high")
    else:
        af["d_ext_over_d0"] = SourcedValue(value=None, unit="1", null_reason="d_ext_mm or d0_mm is null")
    af["burning_rate"], _ = row.num(H_BR, "mm (as printed) [U]")
    af["burn_time_s"], bt_kind = row.num(H_BT, "s", allow_approx=True)
    if bt_kind == "approximate":
        af["burn_time_s"] = af["burn_time_s"].model_copy(update={"confidence": "medium",
                                                                 "transform": "'~' prefix stripped; approximate"})
        anoms.append(_anom(run_id=run_id, field="burn_time_s", locator=loc(H_BT), raw=c[H_BT],
                           reason_code="FLEX_APPROXIMATE_VALUE",
                           reason=f"Burn time printed as {c[H_BT]!r}: value kept, flagged approximate.",
                           resolution="flagged_only", value_used=af["burn_time_s"].value, severity="cosmetic"))
        reasons.append("approximate burn time")
    if bt_kind in ("blank", "null_marker"):
        af["burn_time_approximate"] = SourcedValue(value=None, null_reason="burn time cell is null")
    else:
        af["burn_time_approximate"] = SourcedValue(value=bt_kind == "approximate", prov=row.p(H_BT),
                                                   transform="true iff the cell starts with '~'", confidence="high")

    # outcome evidence + limit point
    points: list[LimitPoint] = []
    if outcome == "extinction":
        if ratio is None:
            what = "blank" if dext_kind == "blank" else "the null marker '–'"
            anoms.append(_anom(run_id=run_id, field="d_ext_mm", locator=loc(H_DEXT), raw=c[H_DEXT] or "(blank)",
                               reason_code="FLEX_EXTINCTION_NO_DEXT",
                               reason=f"Test end is 'Extinction' but the extinction diameter is {what}. The run is "
                                      "kept; its point is excluded from the d_ext/d0 hero.",
                               resolution="excluded_from_panel", severity="affects_field"))
            reasons.append("extinction without a printed extinction diameter")
            review = True
            x_iv = None
        else:
            x_iv = Interval(lo=ratio, hi=ratio, mid=ratio, unit="1", method="derived",
                            prov=row.p(H_DEXT) + row.p(H_D0),
                            transform="flex.d_ext_over_d0@v1(d_ext_mm / d0_mm); zero width: the table prints no "
                                      "uncertainty", confidence="high")
        points.append(LimitPoint(
            point_id=f"{rid}:extinction_diameter:flex_extinction_{fuel}", record_id=rid, run_id=run_id,
            adapter="flex", branch="extinction_diameter", kind=f"flex_extinction_{fuel}", geometry_class="droplet",
            x_value=x_iv, o2_pct=o2, excluded_from_hero=x_iv is None,
            exclusion_reason=None if x_iv is not None else "Extinction with no printed extinction diameter (FLEX_EXTINCTION_NO_DEXT)",
            basis=row.p(H_END) + row.p(H_DEXT) + row.p(H_D0) + row.p(H_O2)))

    status = "needs_review" if review else "extracted"
    conf = "low" if p_val == 0 else ("medium" if anoms else "high")
    rec = Record(
        record_id=rid, adapter="flex", investigation_id="PSI-69", run_id=run_id, status=status, pi=pi,
        test_date=test_date, material=material, geometry_class=geometry, o2_start_pct=o2, o2_end_pct=o2_end,
        pressure_kpa=p_kpa, pressure_psi=p_psi, outcome_class=outcome, outcome_evidence=row.p(H_END),
        extinction_mode="unspecified" if outcome == "extinction" else None, limit_points=points,
        adapter_fields=af, confidence=conf, confidence_reasons=reasons,
        provenance=RecordProvenanceSummary(psi_row_id=row.n, raw_cell_text=dict(c)))
    return rec, anoms


# --------------------------------------------------------------------------------------------- adapter

class FlexAdapter(DataAdapter):
    name: ClassVar[str] = "flex"
    investigation_id: ClassVar[str] = "PSI-69"
    hero_geometry: ClassVar[str] = "droplet"

    def source_ids(self) -> list[str]:
        return [SOURCE_ID]

    def records(self) -> list[Record]:
        """274 Records in CSV row order (= FLEX Test # order)."""
        return list(_build(self.config)[0])

    def limit_points(self) -> list[LimitPoint]:
        """One per Extinction row; hero points first, then excluded ones (with reason), each in CSV order."""
        pts = [p for r in self.records() for p in r.limit_points]
        return [p for p in pts if not p.excluded_from_hero] + [p for p in pts if p.excluded_from_hero]

    def anomalies(self) -> list[Anomaly]:
        """Column-level anomalies (run_id None) first, then per row in CSV order; ids A-0001.. stable."""
        return list(_build(self.config)[1])

    def accuracy(self) -> AccuracyReport:
        raise NotImplementedError("FLEX consistency check (FX-2) not run yet")

    def receipt(self, record_id: str, field: str) -> Receipt:
        rec = next((r for r in self.records() if r.record_id == record_id), None)
        if rec is None:
            raise KeyError(record_id)
        leaf = getattr(rec, field, None) if field in type(rec).model_fields else rec.adapter_fields.get(field)
        if not isinstance(leaf, (SourcedValue, Interval)):
            raise KeyError(f"{record_id}: no sourced field {field!r}")
        anoms = [a for a in self.anomalies() if a.field == field and a.run_id in (rec.run_id, None)]
        if isinstance(leaf, SourcedValue):
            return Receipt(record_id=record_id, field=field, value=leaf.value, unit=leaf.unit, prov=leaf.prov,
                           transform=leaf.transform, confidence=leaf.confidence, anomalies=anoms)
        return Receipt(record_id=record_id, field=field, value=leaf.mid, unit=leaf.unit, prov=leaf.prov,
                       transform=leaf.transform, confidence=leaf.confidence, anomalies=anoms)

    def hero_axes(self) -> tuple[Axis, Axis]:
        return (
            Axis(name="extinction diameter ratio d_ext/d0", unit="1",
                 formula=f"d_ext/d0 = '{H_DEXT}' / '{H_D0}' (PSI-69 headers, both mm)"),
            Axis(name="O2 (initial ambient; header species printed 'O')", unit="mol%",
                 formula=f"'{H_O2}' x 100"),
        )

    def hero_extras(self, points: list[LimitPoint]):
        """(lines, bands, minimum) for the droplet hero. No analytic line and no target band: none is cited for this
        table. The finding is computed from the plotted points and reported as found."""
        fuel_of = {r.record_id: r.material.value for r in self.records()}
        hero = [p for p in points if not p.excluded_from_hero and p.branch == "extinction_diameter"
                and p.x_value is not None and p.o2_pct.value is not None]
        if not hero:
            return [], [], MinimumReport(finding="No plotted extinction point; nothing to report.")
        order = lambda p: int(p.run_id.split("-")[1])
        best = min(hero, key=lambda p: (p.o2_pct.value, order(p)))
        by_fuel = {f: [p for p in hero if fuel_of[p.record_id] == f] for f in ("heptane", "methanol")}
        xs = [p.x_value.mid for p in hero]
        ys = [p.o2_pct.value for p in hero]
        n_excl = sum(1 for p in points if p.excluded_from_hero)
        fuel_txt = ", ".join(f"{len(v)} {f}" for f, v in by_fuel.items())
        finding = (
            f"Plotted: {len(hero)} FLEX extinction runs with a printed extinction diameter ({fuel_txt}); "
            f"{n_excl} extinction runs without one are excluded and logged. d_ext/d0 spans {min(xs):.3f} to "
            f"{max(xs):.3f}; initial O2 spans {min(ys):g} to {max(ys):g} mol%. Lowest initial O2 among plotted runs: "
            f"{best.o2_pct.value:g} mol% (run {best.run_id}, {fuel_of[best.record_id]}). That is the lowest O2 tested "
            f"with a recorded extinction diameter, not a flammability limit. Pressure, He and 'CO' (CO2 suspected [U]) "
            f"differ between runs and are not shown on this axis. This table has no cool-flame column, so it cannot "
            f"show what follows visible extinction: any 'extinguished is not safe' statement for alkanes (heptane "
            f"here; methanol is an alcohol) must cite the FLEX papers or PSI-117. Reported as found, not tuned.")
        return [], [], MinimumReport(lowest_limit_o2=best.o2_pct, lowest_limit_point_id=best.point_id,
                                     lowest_limit_run_id=best.run_id, target=None, finding=finding)
