// Panel A trace builder: pure, testable, no Plotly import. Every dot is a real run id (customdata = point_id).
// Colours are validated (dataviz validate_palette.js): dark #3a98d8/#c27c00/#c06aa0 on #121821, light
// #0072b2/#d55e00/#cc79a7 on #ffffff. Shape is the secondary encoding (circle / triangle / x / caret).
import type { Interval, LimitPoint, UCurveFile } from "../../types/generated";

/** Plain-language axis titles for a non-specialist; the technical symbol stays in the title. */
const PLAIN: Record<string, string> = { "stretch rate a": "Flow stretch on the flame, a", O2: "Oxygen at the limit, O₂" };
const plain = (name: string) => PLAIN[name] ?? name;

export type XField = "at_limit" | "last_stable";
export interface TraceOpts { logX: boolean; showReburns: boolean; xField: XField; dark: boolean }

const COLORS = {
  dark: { quench: "#e6edf3", blowoff: "#f5a524", ignition_failure: "#c06aa0", line: "#8a97a8", band: "rgba(245,165,36,0.16)", text: "#e6edf3", grid: "#263040" },
  light: { quench: "#0072b2", blowoff: "#d55e00", ignition_failure: "#cc79a7", line: "#5b6675", band: "rgba(245,165,36,0.22)", text: "#0b0f14", grid: "#d5dbe3" },
};
export const BRANCH_LABEL: Record<string, string> = {
  quench: "Quench (low-flow extinction)",
  blowoff: "Blowoff",
  ignition_failure: "Ignition failure (not a limit)",
};
export const LOG_FLOOR = 0.3; // s⁻¹; an upper-bound-only interval (lo = 0) is clipped here, never log(0)

const xInterval = (p: LimitPoint, f: XField): Interval | null =>
  (f === "at_limit" ? p.stretch_at_limit_a_per_s : p.stretch_last_stable_a_per_s) ?? p.x_value ?? null;

const fmt = (v: number | null | undefined, d = 1) => (v === null || v === undefined ? "?" : v.toFixed(d));

export interface Built { data: Record<string, unknown>[]; layout: Record<string, unknown>; plotted: string[]; unplotted: { run_id: string; why: string }[] }

export function buildUCurve(file: UCurveFile, o: TraceOpts): Built {
  const c = o.dark ? COLORS.dark : COLORS.light;
  const plotted: string[] = [];
  const unplotted: { run_id: string; why: string }[] = [];
  const groups: Record<string, { x: number[]; y: number[]; ep: number[]; em: number[]; yp: number[]; ym: number[]; id: string[]; text: string[]; sym: string[] }> = {};
  const bounds = { x: [] as number[], y: [] as number[], id: [] as string[], text: [] as string[] };

  for (const p of file.points) {
    if (p.excluded_from_hero) { unplotted.push({ run_id: p.run_id, why: p.exclusion_reason ?? "excluded" }); continue; }
    if (p.is_reburn && !o.showReburns) continue;
    const xi = xInterval(p, o.xField);
    const y = typeof p.o2_pct.value === "number" ? p.o2_pct.value : null;
    if (!xi || y === null || xi.hi === null) { unplotted.push({ run_id: p.run_id, why: p.branch === "ignition_failure" ? "ignition failure (not a limit)" : !xi || xi.hi === null ? "no flow interval" : "no usable O2" }); continue; }
    const yi = p.o2_interval;
    const hover = `<b>${p.run_id}</b> · ${BRANCH_LABEL[p.branch] ?? p.branch}${p.kind === "leading_edge" ? " (leading edge)" : ""}${p.is_reburn ? " · reburn" : ""}` +
      `<br>a = [${fmt(xi.lo)}, ${fmt(xi.hi)}] s⁻¹<br>O₂ = ${fmt(y)}%${yi ? ` (interval ${fmt(yi.lo)}–${fmt(yi.hi)})` : ""}<br><i>click for the source receipt</i>`;
    if (p.bound_below_calibration || xi.lo === null || xi.lo <= 0) {
      bounds.x.push(xi.hi); bounds.y.push(y); bounds.id.push(p.point_id); bounds.text.push(hover + "<br>flow is an upper bound only (below the lowest calibrated setting)");
      plotted.push(p.point_id);
      continue;
    }
    const mid = xi.mid ?? Math.sqrt(xi.lo * xi.hi);
    const lo = o.logX ? Math.max(xi.lo, LOG_FLOOR) : xi.lo;
    const g = (groups[p.branch] ??= { x: [], y: [], ep: [], em: [], yp: [], ym: [], id: [], text: [], sym: [] });
    g.x.push(mid); g.y.push(y); g.ep.push(xi.hi - mid); g.em.push(Math.max(0, mid - lo));
    g.yp.push(yi && yi.hi !== null ? yi.hi - y : 0); g.ym.push(yi && yi.lo !== null ? y - yi.lo : 0);
    g.id.push(p.point_id); g.text.push(hover);
    g.sym.push(p.branch === "quench" ? "circle" : p.branch === "blowoff" ? (p.kind === "leading_edge" ? "triangle-up-open" : "triangle-up") : "x-thin-open");
    plotted.push(p.point_id);
  }

  const data: Record<string, unknown>[] = [];
  const line = file.lines[0];
  if (line) {
    data.push({ type: "scatter", mode: "lines", name: line.label, x: line.points.map((q) => q.x), y: line.points.map((q) => q.y),
      line: { color: c.line, width: 2, dash: "dash" }, hoverinfo: "skip" });
  }
  for (const b of ["quench", "blowoff", "ignition_failure"]) {
    const g = groups[b];
    if (!g) continue;
    const col = (c as Record<string, string>)[b];
    data.push({ type: "scatter", mode: "markers", name: BRANCH_LABEL[b], x: g.x, y: g.y, customdata: g.id,
      text: g.text, hovertemplate: "%{text}<extra></extra>",
      marker: { color: col, size: 11, symbol: g.sym, line: { color: o.dark ? "#121821" : "#ffffff", width: 1.5 } },
      error_x: { type: "data", symmetric: false, array: g.ep, arrayminus: g.em, color: col, thickness: 1.2, width: 0 },
      error_y: { type: "data", symmetric: false, array: g.yp, arrayminus: g.ym, color: col, thickness: 1, width: 0 } });
  }
  if (bounds.x.length) {
    data.push({ type: "scatter", mode: "markers", name: "Upper bound on flow only", x: bounds.x, y: bounds.y, customdata: bounds.id,
      text: bounds.text, hovertemplate: "%{text}<extra></extra>",
      marker: { color: c.quench, size: 11, symbol: "triangle-left-open", line: { width: 2, color: c.quench } } });
  }
  const band = file.bands.find((b) => b.axis === "y");
  const aBand = file.bands.find((b) => b.axis === "x");
  const axisFont = { color: c.text, size: 12 };
  const layout: Record<string, unknown> = {
    paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)", font: axisFont,
    margin: { l: 48, r: 10, t: 8, b: 44 }, showlegend: true,
    legend: { orientation: "h", y: -0.22, font: { size: 12, color: c.text } },
    xaxis: { title: { text: `${plain(file.x_axis.name)} [${file.x_axis.unit}]` }, type: o.logX ? "log" : "linear", gridcolor: c.grid, zeroline: false,
      ...(o.logX ? { range: [Math.log10(LOG_FLOOR), Math.log10(200)], tickvals: [0.3, 1, 3, 10, 30, 100], ticktext: ["0.3", "1", "3", "10", "30", "100"] } : {}) },
    yaxis: { title: { text: `${plain(file.y_axis.name)} [${file.y_axis.unit}]` }, gridcolor: c.grid, zeroline: false },
    // TM fitted minimum: one approximate O2 value (a dotted line, no invented width) and its a = 8–12 s⁻¹ strip.
    shapes: [
      ...(aBand ? [{ type: "rect", xref: "x", x0: aBand.lo, x1: aBand.hi, yref: "paper", y0: 0, y1: 1, fillcolor: c.band, line: { width: 0 }, layer: "below" }] : []),
      ...(band ? (band.hi - band.lo < 1e-9
        ? [{ type: "line", xref: "paper", x0: 0, x1: 1, yref: "y", y0: band.lo, y1: band.lo, line: { color: "#f5a524", width: 1.5, dash: "dot" }, layer: "below" }]
        : [{ type: "rect", xref: "paper", x0: 0, x1: 1, yref: "y", y0: band.lo, y1: band.hi, fillcolor: c.band, line: { width: 0 }, layer: "below" }]) : []),
    ],
    hovermode: "closest",
  };
  return { data, layout, plotted, unplotted };
}
