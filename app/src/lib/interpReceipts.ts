// Receipts for interpreter citations. Nothing is computed: each receipt shows the cited source, its locator and the
// quote the server checked verbatim against the tool result before the sentence was allowed on screen.
import type { AnswerOk, Citation, Receipt } from "../types/generated";

export function citationReceipt(c: Citation): Receipt {
  return {
    record_id: c.id, field: c.title, value: "quoted", unit: null,
    prov: [{ source_id: c.source_id, source_file: c.id, sha256: "", locator: c.locator ?? c.id, quote: c.cited_text ?? "" }],
    transform: "quote checked verbatim (whitespace collapsed) against the tool result before display",
    confidence: null, anomalies: [],
  };
}

/** Receipts for one badge: the citation with that id. */
export function citationReceipts(answer: AnswerOk, id: string): Receipt[] {
  return answer.citations.filter((c) => c.id === id).map(citationReceipt);
}

/** What an interpreter answer does NOT tell you (shown under its receipts). */
export const INTERP_LIMITS = [
  "The interpreter may quote only text its tools returned from this dashboard's published files; a quote not found verbatim is deleted before display.",
  "A quote shows where a sentence's fact came from. Read the source before relying on the sentence's wording.",
  "Answers summarize recorded evidence. They are not forecasts, and nothing here approves a material.",
];

/** One numbered mark per cited source: ids "x", "x~2", "x~3" are quotes from the same source "x". Every quote stays
 *  in that mark's receipt; only the repeated numbering is collapsed. */
export function citationGroups(answer: AnswerOk) {
  const base = (id: string) => id.split("~")[0];
  const order: string[] = [];
  for (const c of answer.citations) if (!order.includes(base(c.id))) order.push(base(c.id));
  const num = (id: string) => order.indexOf(base(id)) + 1;
  const groups = order.map((b) => ({ base: b, citations: answer.citations.filter((c) => base(c.id) === b) }));
  /** The sentence's marks: first cited id of each source, in order of first appearance. */
  const marks = (ids: string[]) => ids.filter((id, i) => ids.findIndex((x) => base(x) === base(id)) === i);
  const receipts = (id: string) => answer.citations.filter((c) => base(c.id) === base(id)).map(citationReceipt);
  return { num, groups, marks, receipts };
}
