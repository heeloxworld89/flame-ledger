/**
 * I1-3: cache the preset interpreter answers (`npm run cache:presets`).
 *
 * Runs the SAME code path as POST /api/interpret (answerQuestion: tool loop, verbatim-quote validator, exact refusal)
 * for each preset question and writes data/clean/interpreter_presets.json. `python3 -m pipeline.run` then publishes it
 * to app/public/data/, where the app and the function serve it with no API key.
 *
 * Without ANTHROPIC_API_KEY it prints a message and exits 0, leaving every file untouched.
 * `--only 2,3` re-asks those preset indexes (0-based) and keeps the other cached answers unchanged.
 * The key is read only from process.env and is never printed or written.
 */
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { answerQuestion, emptyUsage, loadData, refusal, runtime } from "../api/interpret.ts";
import type { InterpreterAnswer } from "../app/src/types/generated";

/** Entry 1 is the lunar-preset question the Brief shows (BRIEF-ANS). Order is stable. */
export const PRESET_QUESTIONS = [
  "Which PSI investigations are most relevant to a lunar habitat atmosphere of 34% O2 at 8.2 psia, and why?",
  "What is the lowest oxygen level at which a flammability limit appears in the rebuilt BASS-II data, and which run sets it?",
  "How does the ICES-2025-392 compensation factor for PMMA depend on the assumed buoyant velocity?",
  "Why is the 1.9-point PMMA compensation factor a different quantity from the BASS-II microgravity low-flow minimum?",
  "What did the BASS-II investigation set out to study, according to its PSI record?",
] as const;

const OUT = fileURLToPath(new URL("../data/clean/interpreter_presets.json", import.meta.url));

async function main(): Promise<void> {
  const apiKey = process.env.ANTHROPIC_API_KEY;
  if (!apiKey) {
    console.log("cache:presets: ANTHROPIC_API_KEY is not set, so nothing was cached and no file was changed. Set it in your shell and re-run.");
    return;
  }
  const data = await loadData();
  const client = runtime.makeClient(apiKey);
  const at = process.argv.indexOf("--only");
  const only = at > 0 ? new Set(process.argv[at + 1].split(",").map(Number)) : null;
  const prior: InterpreterAnswer[] = only ? JSON.parse(await readFile(OUT, "utf8")).answers : [];
  const answers: InterpreterAnswer[] = [];
  for (const [i, q] of PRESET_QUESTIONS.entries()) {
    if (only && !only.has(i) && prior[i]?.question === q) { answers.push(prior[i]); continue; }
    try {
      const usage = emptyUsage();
      const a = await answerQuestion(q, { client, data, usage }).finally(() => {
        // One line per API call, for docs/plan/API_SPEND.md (token counts and cost only; never content or the key).
        usage.per_call.forEach((c, n) => console.log(`  call ${n + 1}: ${c.model} in=${c.input_tokens} out=${c.output_tokens} cache_read=${c.cache_read_input_tokens} cache_write=${c.cache_creation_input_tokens} usd=${c.usd.toFixed(4)}`));
      });
      answers.push({ ...a, cached: true });
      console.log(`${a.kind === "answer" ? `answer, ${a.sentences.length} cited sentence(s)` : `refusal (${a.reason_code})`}: ${q}`);
    } catch (e) {
      const status = e && typeof e === "object" && "status" in e ? String((e as { status?: unknown }).status) : "network";
      const msg = e instanceof Error ? e.message.replace(/sk-ant[\w-]*/g, "[redacted]").slice(0, 300) : "";
      console.log(`api error (${status}), stored the refusal: ${q}${msg ? `\n  ${msg}` : ""}`);
      answers.push(refusal(q, "api_error", true));
    }
  }
  await mkdir(path.dirname(OUT), { recursive: true });
  await writeFile(OUT, JSON.stringify({ answers }, null, 2) + "\n");
  console.log(`wrote ${path.relative(process.cwd(), OUT)} (${answers.filter((a) => a.kind === "answer").length}/${answers.length} cited answers). Run \`npm run pipeline\` to publish it.`);
}

main().catch((e) => {
  console.log(`cache:presets failed: ${e instanceof Error ? e.message : "unknown error"}`);
  process.exitCode = 1;
});
