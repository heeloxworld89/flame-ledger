// Receipts for Panel B (route parameters) and Panel C (ICES-2025-392 Table 2 rows + centrifuge signs).
// Nothing is computed here: each receipt carries the value as shipped, its source locator, the verbatim quote,
// and (for values this project derives) the transform the pipeline recorded.
import type { CentrifugeSign, CompensationFactorRow, Parameter, Provenance, Receipt, SourcedValue } from "../types/generated";

/**
 * Split a Parameter.source string ("<citation> (<source_id>), <locator>; key <quote key>") into receipt parts.
 * Falls back to the whole string as the locator when it does not match that shape.
 */
export function parseSource(source: string): { label: string; source_id: string; locator: string } {
  const m = source.match(/^(.*)\(([A-Za-z0-9_]+)\),\s*(.+)$/);
  if (!m) return { label: source, source_id: "source", locator: source };
  return { label: m[1].trim(), source_id: m[2], locator: m[3].trim() };
}

/** One route parameter as a receipt. Printed values carry their quote; derived values carry their transform. */
export function paramReceipt(recordId: string, p: Parameter): Receipt {
  const printed = p.method === "printed" && p.quote;
  const src = parseSource(p.source);
  const prov: Provenance[] = printed
    ? [{ source_id: src.source_id, source_file: src.label, sha256: "", locator: src.locator, quote: p.quote as string }]
    : [];
  const parts = [
    printed ? null : `${p.method}: ${p.source}`,
    p.transform,
    p.note ? `note: ${p.note}` : null,
  ].filter(Boolean);
  return { record_id: recordId, field: `${p.name} [${p.method}]`, value: p.value, unit: p.unit, prov,
    transform: parts.length ? parts.join(" · ") : null, confidence: null, anomalies: [] };
}

/** A Table 2 cell (or the row's pressure) as a receipt, straight from its prov. */
export function sourcedReceipt(recordId: string, field: string, v: SourcedValue): Receipt {
  return { record_id: recordId, field, value: v.value, unit: v.unit ?? null, prov: v.prov ?? [],
    transform: v.transform ?? v.null_reason ?? null, confidence: v.confidence ?? null, anomalies: [] };
}

/** The centrifuge sign for one material: the quoted evidence, or an explicit "not stated" when there is none. */
export function signReceipt(row: CompensationFactorRow, label: string): Receipt {
  const none = row.centrifuge_evidence.length === 0;
  return { record_id: `ices2025_392:${row.material}`, field: "centrifuge_sign", value: label, unit: null,
    prov: row.centrifuge_evidence,
    transform: none ? "No centrifuge statement for this material was found in an opened source." : `source: ${row.citation}`,
    confidence: null, anomalies: [] };
}

/** Every receipt behind one Panel C row. */
export function rowReceipts(row: CompensationFactorRow, signLabel: Record<CentrifugeSign, string>): Receipt[] {
  const id = `ices2025_392:${row.material}`;
  return [
    sourcedReceipt(id, "compensation_factor_pts (at 35 cm/s, Table 2)", row.compensation_factor_pts),
    sourcedReceipt(id, "slope_95", row.slope_95),
    sourcedReceipt(id, "assumed_u_b_cm_s", row.assumed_u_b_cm_s),
    sourcedReceipt(id, "pressure_psia", row.pressure_psia),
    signReceipt(row, signLabel[row.centrifuge_sign]),
  ];
}

/** What a Panel B or C number does NOT tell you (shown instead of the BASS-II list). */
export const SENSITIVITY_LIMITS = [
  "These are NASA's published methods evaluated at literature inputs; the buoyant velocity itself is not determined.",
  "Values marked derived are this project's arithmetic on printed coefficients; printed values are quoted as printed.",
  "Compensation factors come from 5.2 cm by 14.0 cm samples at 8.2 psia; they are not carried to rods or other geometries.",
  "Sensitivity views, not forecasts: nothing here approves a material or sets a lunar oxygen limit.",
];
