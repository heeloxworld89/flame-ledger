// Receipts built client-side from what a value already carries (prov, transform, confidence) plus the anomaly log.
// No value is computed here: we only show where each shipped number came from.
import type { Anomaly, Interval, LimitPoint, Receipt } from "../types/generated";

const fmtIv = (iv: Interval) =>
  `[${iv.lo === null ? "?" : iv.lo.toFixed(2)}, ${iv.hi === null ? "?" : iv.hi.toFixed(2)}]${iv.mid !== null ? ` (mid ${iv.mid.toFixed(2)})` : ""}`;

function ivReceipt(p: LimitPoint, field: string, iv: Interval | null, runAnoms: Anomaly[]): Receipt | null {
  if (!iv) return null;
  return { record_id: p.record_id, field, value: fmtIv(iv), unit: iv.unit, prov: iv.prov,
    transform: [iv.method, iv.transform].filter(Boolean).join(" · ") || null, confidence: iv.confidence ?? null,
    anomalies: runAnoms.filter((a) => a.field && field.includes(a.field)) };
}

/** Every receipt behind one Panel A point: O2, flow at the limit, last stable flow, stretch, and the basis quotes. */
export function pointReceipts(p: LimitPoint, anomalies: Anomaly[]): Receipt[] {
  const runAnoms = anomalies.filter((a) => a.run_id === p.run_id);
  const out: (Receipt | null)[] = [
    { record_id: p.record_id, field: "o2_pct", value: p.o2_pct.value, unit: p.o2_pct.unit ?? "%", prov: p.o2_pct.prov,
      transform: p.o2_pct.transform ?? null, confidence: p.o2_pct.confidence ?? null,
      anomalies: runAnoms.filter((a) => a.field?.startsWith("o2")) },
    ivReceipt(p, "u_at_limit_cm_s", p.u_at_limit_cm_s, runAnoms),
    ivReceipt(p, "u_last_stable_cm_s", p.u_last_stable_cm_s, runAnoms),
    ivReceipt(p, "stretch_at_limit_a_per_s", p.stretch_at_limit_a_per_s, runAnoms),
    { record_id: p.record_id, field: `outcome (${p.branch}${p.kind && p.kind !== "full" ? `, ${p.kind}` : ""})`,
      value: p.run_id, unit: null, prov: p.basis, transform: null, confidence: null,
      anomalies: runAnoms.filter((a) => !a.field || /outcome|fan|limit|tm_appendix|gmt/.test(a.field)) },
  ];
  return out.filter((r): r is Receipt => r !== null);
}

/** What these numbers do NOT tell you (pattern from ormas-monitor report/summary.py NOT_TOLD, rewritten). */
export const HONEST_LIMITS = [
  "O2 is logged only at test start and end; a limit uses the post-burn reading, with [end, start] as its interval.",
  "Flow is the fan calibration of that day and flow restrictor; below the lowest calibrated setting it is an upper bound only.",
  "This is one rebuilt dataset from NASA's own records: a candidate contribution pending expert review, not a validated or published set.",
  "Partial-gravity readouts are sensitivity views of NASA's published methods, not forecasts, and nothing here approves a material.",
];
