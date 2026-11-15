// Receipts for investigation-card values. Nothing is computed: each receipt shows the card value, its verbatim
// source quote(s) and locator, and the raw cell text the card builder recorded.
import type { Card, Excerpt, RangeValue, Receipt } from "../types/generated";

const sig = (v: number) => String(Number(v.toPrecision(4)));

export function fmtRange(r: RangeValue | null | undefined): string | null {
  if (!r || r.lo === null || r.lo === undefined) return null;
  const hi = r.hi ?? r.lo;
  return `${sig(r.lo)}${hi !== r.lo ? `–${sig(hi)}` : ""}${r.unit ? ` ${r.unit}` : ""}`;
}

export function rangeReceipt(card: Card, field: string, r: RangeValue): Receipt {
  return { record_id: card.id, field, value: fmtRange(r) ?? "null", unit: null, prov: r.prov ?? [],
    transform: r.raw ?? r.null_reason ?? null, confidence: null, anomalies: [] };
}

export function excerptReceipt(card: Card, field: string, e: Excerpt): Receipt {
  return { record_id: card.id, field, value: `${e.text.length} chars, verbatim`, unit: null, prov: e.prov,
    transform: null, confidence: null, anomalies: [] };
}

/** Every sourced value on one card, for the "all sources" view. */
export function cardReceipts(card: Card): Receipt[] {
  const out: Receipt[] = [];
  for (const [k, r] of Object.entries(card.conditions) as [string, RangeValue][]) if (r && r.prov?.length) out.push(rangeReceipt(card, k, r));
  for (const k of ["objectives", "hypothesis", "approach", "impacts", "key_result"] as const) {
    const e = card[k];
    if (e) out.push(excerptReceipt(card, k, e));
  }
  return out;
}

/** What a card value does NOT tell you (shown under card receipts instead of the BASS-II list). */
export const CARD_LIMITS = [
  "A card range spans the PSI table cells (unit-converted, or calibrated by this project where its receipt says so); it is not the condition of any single test.",
  "A dash means the PSI record or its table does not state the value, not that it was zero.",
  "Fire-safety roles are listed only where the challenge text or PSI's own wording states one.",
  "Quoted excerpts are PSI's own words, verbatim. Only the dashed 'AI summary' box is written by Claude, and each of its marks opens the PSI quote it rests on.",
];
