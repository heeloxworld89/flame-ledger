/**
 * Cited AI summaries for the 24 investigation cards (`node --env-file=.env scripts/cache_summaries.ts`).
 *
 * Same path as POST /api/interpret (answerQuestion: tools, verbatim-quote validator, number and claim-word checks).
 * A sentence is kept only if every citation points at THIS card's own PSI record (psi://<id>), so a summary never
 * leans on another investigation or on our own analysis. At most 2 sentences per card. Cards with no surviving
 * sentence keep an empty summary (the UI then shows PSI's own text only).
 *
 * Writes data/clean/card_summaries.json; `python3 -m pipeline.run` merges it into investigations.json.
 * The key is read only from process.env and is never printed or written.
 */
import { mkdir, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { answerQuestion, emptyUsage, loadData, runtime } from "../api/interpret.ts";

const OUT = fileURLToPath(new URL("../data/clean/card_summaries.json", import.meta.url));
const MAX_SENTENCES = 2;

async function main(): Promise<void> {
  const apiKey = process.env.ANTHROPIC_API_KEY;
  if (!apiKey) {
    console.log("cache:summaries: ANTHROPIC_API_KEY is not set; nothing written.");
    return;
  }
  const data = await loadData();
  const client = runtime.makeClient(apiKey);
  const usage = emptyUsage();
  const out: Record<string, unknown> = {};
  for (const c of data.cards.cards) {
    const q = `In two plain sentences, using only its PSI record (call get_investigation with id ${c.psi_id}), summarize what ${c.psi_id} ${c.acronym ?? c.name} studied and what its record says it is for. Cite only that record.`;
    try {
      const a = await answerQuestion(q, { client, data, usage });
      if (a.kind !== "answer") { console.log(`${c.psi_id}: refusal (${a.reason_code})`); continue; }
      const own = (id: string) => id === `psi://${c.id}` || id.startsWith(`psi://${c.id}~`);
      const sentences = a.sentences.filter((s) => s.citation_ids.every(own)).slice(0, MAX_SENTENCES);
      const used = new Set(sentences.flatMap((s) => s.citation_ids));
      const citations = a.citations.filter((x) => used.has(x.id));
      if (!sentences.length) { console.log(`${c.psi_id}: no sentence cited to its own record`); continue; }
      out[c.psi_id] = { sentences, citations, model: a.model };
      console.log(`${c.psi_id}: ${sentences.length} cited sentence(s)`);
    } catch (e) {
      const status = e && typeof e === "object" && "status" in e ? String((e as { status?: unknown }).status) : "network";
      console.log(`${c.psi_id}: api error (${status})`);
    }
  }
  await mkdir(path.dirname(OUT), { recursive: true });
  await writeFile(OUT, JSON.stringify({ summaries: out }, null, 2) + "\n");
  console.log(`wrote ${path.relative(process.cwd(), OUT)}: ${Object.keys(out).length}/${data.cards.cards.length} cards; tokens in=${usage.input_tokens} out=${usage.output_tokens} cache_read=${usage.cache_read_input_tokens} cache_write=${usage.cache_creation_input_tokens} calls=${usage.calls}`);
}

main().catch((e) => {
  console.log(`cache:summaries failed: ${e instanceof Error ? e.message : "unknown error"}`);
  process.exitCode = 1;
});
