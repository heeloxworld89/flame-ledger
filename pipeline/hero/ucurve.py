"""M-HERO-A. Panel A data: limit points (real run ids) + TM Eq. 6.1 analytic line + cited bands + the honest minimum.

CONTRACT
- One geometry per file: UCurveFile.geometry = adapter.hero_geometry; points of other geometries are kept with
  excluded_from_hero = True and a reason (never pooled; FP rods go to a separate opposed-rod panel).
- stretch_a(u_cm_s, r_cm, config) -> float: a = 1.5 * u / r * sqrt(r / r0)  [TM Sec. 6.1, r0 = 0.318 cm].
- stretch_interval(u: Interval, r_cm, config) -> Interval: monotone, so [a(lo), a(hi)]; method 'derived'.
  Stretch is set ONLY for rod_concurrent_stagnation, separately for the last stable flow
  (stretch_last_stable_a_per_s) and the flow at the limit (stretch_at_limit_a_per_s), with the r used recorded in
  stretch_r (TM-rounded 0.318/0.476/0.635 cm convention, 07 §1.2).
- bound_below_calibration: true iff a flow interval is an upper bound only (lo = 0). Panel A draws these as
  upper-bound glyphs; on the log axis lo = 0 is clipped to the axis floor, never plotted as log(0).
- eq61_line(config, a_range) -> AnalyticLine: X = 6 exp(-0.5 a) + 0.0167 a + 13.4, label cites TM Eq. 6.1, valid
  over the BASS-II concurrent-rod range only.
- minimum_report(points) -> MinimumReport: lowest o2 among NON-EXCLUDED quench/blowoff points (point id + run id);
  ignition_failure points are never candidates (an ignition failure is not an extinction limit) and are reported
  separately as lowest_ignition_failure_*;
  target: the TM's fitted minimum, "approximately 13.5 percent O2" at "a = 8 to 12 s–1" (printed p. 75), drawn as an
  O2 line plus an a-strip. O4's own TM reading (13.6, p. 69) is NOT part of the target: comparing O4 with a band built
  from O4 would be circular. A miss is a finding, never a tuning target (GUARDRAILS #7).
- build(adapter, config) -> (points, lines, bands, minimum) for UCurveFile.
"""
from __future__ import annotations

import math
import re

from pipeline.config import DEFAULT, Config
from pipeline.models import AnalyticLine, Band, CurvePoint, Interval, LimitPoint, MinimumReport, SourcedValue


TM_EQ61_SOURCE = "NASA/TM-20210011385, Sec. 6.1, Eq. (6.1), printed p. 75 (PDF p. 83)"
TM_MIN_QUOTE = ("The minimum in this boundary occurs at a = 8 to 12 s–1 at approximately 13.5 percent O2")
TM_O4_QUOTE = "the final O2 reading was 13.6 percent O2"


def stretch_a(u_cm_s: float, r_cm: float, config: Config = DEFAULT) -> float:
    """a = (3/2)(U/r)(r/r0)^0.5, s^-1 (TM Sec. 6.1, r0 = 0.318 cm)."""
    if r_cm <= 0:
        raise ValueError("r_cm must be > 0")
    return 1.5 * u_cm_s / r_cm * math.sqrt(r_cm / config.r0_cm)


def stretch_interval(u: Interval, r_cm: float, config: Config = DEFAULT) -> Interval:
    """Monotone in U, so [a(lo), a(hi)]. Keeps the flow interval's provenance; method 'derived'."""
    f = lambda v: None if v is None else stretch_a(v, r_cm, config)
    return Interval(lo=f(u.lo), hi=f(u.hi), mid=f(u.mid), unit="1/s", method="derived", prov=list(u.prov),
                    transform=f"hero.ucurve.stretch_a@v1(r_cm={r_cm}, r0_cm={config.r0_cm}) of [{u.method}] "
                              f"{u.transform or ''}".strip(),
                    confidence=u.confidence)


def eq61_line(config: Config = DEFAULT, a_range: tuple[float, float] = (1.0, 100.0)) -> AnalyticLine:
    """X_O2 = 6 exp(-0.5 a) + 0.0167 a + 13.4 (TM Eq. 6.1). Log-spaced points; an analytic line, never data."""
    c1, c2, c3, c4 = config.eq61
    lo, hi = a_range
    n = 60
    pts = []
    for i in range(n + 1):
        a = lo * (hi / lo) ** (i / n)
        pts.append(CurvePoint(x=a, y=c1 * math.exp(c2 * a) + c3 * a + c4))
    return AnalyticLine(line_id="tm_eq61", label="TM Eq. 6.1 boundary fit (NASA's, not ours)",
                        equation=f"X_O2 = {c1:g}·exp({c2:g}·a) + {c3:g}·a + {c4:g}", source=TM_EQ61_SOURCE,
                        valid_x=(lo, hi), points=pts)


TM_MIN_SOURCE = "NASA/TM-20210011385, Sec. 6.1, printed p. 75 (PDF p. 83)"
TM_MIN_O2 = 13.5          # "approximately 13.5 percent O2" (TM_MIN_QUOTE)
TM_MIN_A = (8.0, 12.0)    # "a = 8 to 12 s–1" (TM_MIN_QUOTE)


def eq61_minimum(config: Config = DEFAULT) -> tuple[float, float]:
    """(a*, X*) of TM Eq. 6.1, X = c1 exp(c2 a) + c3 a + c4 with c2 < 0: dX/da = c1 c2 exp(c2 a) + c3 = 0 at
    a* = ln(-c3 / (c1 c2)) / c2 (closed form)."""
    c1, c2, c3, c4 = config.eq61
    a = math.log(-c3 / (c1 * c2)) / c2
    return a, c1 * math.exp(c2 * a) + c3 * a + c4


def target_band() -> Band:
    """The TM's fitted-minimum O2 (a line: the TM gives one approximate value, so no band width is invented)."""
    return Band(band_id="tm_minimum_o2", label="TM's stated minimum, approximately 13.5% O2", axis="y",
                lo=TM_MIN_O2, hi=TM_MIN_O2, source=TM_MIN_SOURCE, quote=TM_MIN_QUOTE)


def target_a_band() -> Band:
    return Band(band_id="tm_minimum_a", label="TM's stated minimum location, a = 8–12 s⁻¹", axis="x",
                lo=TM_MIN_A[0], hi=TM_MIN_A[1], source=TM_MIN_SOURCE, quote=TM_MIN_QUOTE)


def minimum_report(points: list[LimitPoint], disputed_ign: tuple = ()) -> MinimumReport:
    """Lowest O2 among non-excluded quench/blowoff points; ignition failures reported separately. Never tuned.
    disputed_ign: (run_id, start O2, anomaly ids) for runs that one reading calls an ignition failure but the record
    does not; a lower one is named next to the readout instead of being silently skipped."""
    lim = [p for p in points if not p.excluded_from_hero and p.branch in ("quench", "blowoff")
           and p.o2_pct.value is not None]
    ign = [p for p in points if p.branch == "ignition_failure" and p.o2_pct.value is not None]
    best = min(lim, key=lambda p: (p.o2_pct.value, p.run_id), default=None)
    ib = min(ign, key=lambda p: (p.o2_pct.value, p.run_id), default=None)
    band = target_band()
    if best is None:
        finding = "No usable quench or blowoff point; the minimum cannot be placed."
    else:
        v = best.o2_pct.value
        a_eq, x_eq = eq61_minimum()
        finding = (f"Lowest rebuilt limit: {v:.1f}% O2 at run {best.run_id}. The TM states the minimum of its fitted "
                   f"boundary as approximately {TM_MIN_O2}% O2 at a = 8–12 s⁻¹; Eq. 6.1 as printed bottoms at "
                   f"{x_eq:.2f}% at a = {a_eq:.1f} s⁻¹ (our arithmetic). Reported as found, not tuned.")
        iv = best.stretch_at_limit_a_per_s
        if best.bound_below_calibration and iv is not None and iv.hi is not None:
            finding += (f" Its flow sits below the lowest calibrated fan setting, so stretch is only bounded "
                        f"(a ≤ {iv.hi:.1f} s⁻¹); the rebuild cannot place the minimum at NASA's a = 8–12 s⁻¹.")
    note = None
    lower = sorted((d for d in disputed_ign if d[1] is not None and (ib is None or d[1] < ib.o2_pct.value)), key=lambda d: d[1])
    if lower:
        rid, o2, ids, csv_q, tm_q = lower[0]
        said = " and ".join(x for x in ((f"the PSI table reads “{csv_q}”" if csv_q else ""),
                                         (f"TM Table A.5 reads “{tm_q}”" if tm_q else "")) if x)
        note = (f"Lowest ignition failure in the NASA records: run {rid}, {o2:.1f}% O2 at the start ({said}). Our "
                f"rule-based reader misread it as an extinction ({', '.join(ids)}, logged and scored as a pipeline "
                "error), so it has no plotted point.")
    return MinimumReport(
        ignition_failure_note=note,
        lowest_limit_o2=best.o2_pct if best else None, lowest_limit_point_id=best.point_id if best else None,
        lowest_limit_run_id=best.run_id if best else None,
        lowest_ignition_failure_o2=ib.o2_pct if ib else None,
        lowest_ignition_failure_point_id=ib.point_id if ib else None,
        lowest_ignition_failure_run_id=ib.run_id if ib else None,
        target=band, finding=finding)


def build(adapter, config: Config = DEFAULT):
    """(points, lines, bands, minimum) for UCurveFile. Points of other geometries are kept, excluded with a reason."""
    geom = getattr(adapter, "hero_geometry", "rod_concurrent_stagnation")
    pts = []
    for p in adapter.limit_points():
        if p.geometry_class != geom and not p.excluded_from_hero:
            p = p.model_copy(update={"excluded_from_hero": True,
                                     "exclusion_reason": f"geometry {p.geometry_class} is not {geom}; never pooled"})
        pts.append(p)
    if geom != "rod_concurrent_stagnation":
        # Eq. 6.1 and the TM 13.5% minimum belong to BASS-II stretch coordinates only; never drawn on another hero
        # (GUARDRAILS #4). Other adapters supply their own (lines, bands, minimum), or the panel stays a placeholder.
        extras = getattr(adapter, "hero_extras", None)
        if extras is None:
            raise NotImplementedError(f"{type(adapter).__name__}.hero_extras: no hero lines/minimum for {geom}")
        lines, bands, minimum = extras(pts)
        return pts, lines, bands, minimum
    # Runs whose NASA text reads as an ignition failure but whose record says otherwise (OUTCOME_CONFLICT): the readout
    # names the lowest one with both NASA quotes instead of skipping it (claims audit H24 #2).
    disputed: dict[str, dict] = {}
    for a in adapter.anomalies():
        if a.reason_code == "OUTCOME_CONFLICT" and "ignition_failure" in (a.reason or ""):
            d = disputed.setdefault(a.run_id, {"ids": [], "csv": None, "tm": None})
            d["ids"].append(a.anomaly_id)
            m = re.search(r'verified quote "([^"]+)"', a.reason or "")
            if m:
                d["csv"] = m.group(1)
            if a.source_id == "tm" and a.raw:
                d["tm"] = a.raw.split(",")[0].strip()
    recs = {r.run_id: r for r in adapter.records()}
    if disputed:
        # "the PSI table reads" only when the quote is really in that run's PSI-25 row
        from pipeline.bass2 import parse
        cells = {r.run_id: " ".join(map(str, r.cells.values())) for r in parse.read_csv()}
        for rid, d in disputed.items():
            if d["csv"] and d["csv"] not in cells.get(rid, ""):
                d["csv"] = None
    dis = tuple((rid, recs[rid].o2_start_pct.value if recs[rid].o2_start_pct else None, d["ids"], d["csv"], d["tm"])
                for rid, d in disputed.items() if rid in recs and recs[rid].outcome_class != "ignition_failure")
    return pts, [eq61_line(config)], [target_band(), target_a_band()], minimum_report(pts, dis)
