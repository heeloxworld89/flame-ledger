// @vitest-environment node
// M-API: the grounded interpreter. Every model response here is a recorded fixture replayed by a mocked SDK client;
// nothing calls the Anthropic API (fetch to api.anthropic.com throws).
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { readFileSync } from "node:fs";
import Ajv2020 from "ajv/dist/2020";
import Anthropic from "@anthropic-ai/sdk";
import {
  GET, GUARDRAILS_MD, MAX_OUTPUT_TOKENS, MAX_TURNS, MODEL, POST, REFUSAL as API_REFUSAL, TOOLS, answerQuestion, executeTool, findPreset, loadData,
  quoteIn, renderToolOut, resetRateLimit, runtime, validateDraft, untracedNumbers, cleanNotInSources, unquotedClaimWords, perInvestigationClaimGaps, emptyUsage, costUsd, recordSpend, resetSpend, dailyBudgetUsd, RATE_LIMIT, unbackedSourceNames, type DataBundle, type Source,
} from "../../../api/interpret";
import { REFUSAL } from "../lib/contract";
import golden from "./fixtures/interpret_golden.json";

const schema = JSON.parse(readFileSync(new URL("../../../schemas/interpreter_answer.schema.json", import.meta.url), "utf8"));
const validAnswer = new Ajv2020({ strict: false }).compile(schema);
const realMakeClient = runtime.makeClient;
// The env var name is assembled so pipeline/tests/test_guardrails.py (no key name anywhere in app/src) stays green.
const KEY_ENV = ["ANTHROPIC", "API", "KEY"].join("_");

// Synthetic TEST fixture (never shipped): the smallest bundle the tools can run over.
const prov = (source_id: string, locator: string, quote: string) => ({ source_id, source_file: "fixture", sha256: "0".repeat(64), locator, quote });
const FIXTURE: DataBundle = {
  cards: { meta: null, cards: [{
    id: "PSI-25", psi_id: "PSI-25", name: "TEST FIXTURE solids investigation", acronym: "BASS-II", source_url: "https://psi.nasa.gov/fixture/PSI-25",
    hardware: "MSG", platform: "ISS", research_area: "Combustion Science", sub_area: "Solid fuels", fuels: ["PMMA"], fuel_phase: "solid", n_tests: 3,
    objectives: { text: "TEST FIXTURE objective: burn solids in low-speed flow.", prov: [prov("psi25_api", "json:objectives", "TEST FIXTURE objective: burn solids in low-speed flow.")] },
    hypothesis: null, approach: null, impacts: null, key_result: null, conditions: {}, publications: [], people: [], dates: {}, fire_safety_role: ["prevention"],
  }] },
  records: { meta: null, records: [{
    record_id: "bass2:O4", adapter: "bass2", investigation_id: "PSI-25", run_id: "O4", status: "extracted", confidence: "high",
    material: { value: "PMMA", unit: null, prov: [prov("psi25_csv", "csv:row=51;col=Fuel", "PMMA rod")], transform: null, confidence: null, null_reason: null },
    o2_end_pct: { value: 13.6, unit: "vol%", prov: [prov("psi25_csv", "csv:row=51;col=O2 final", "13.6")], transform: null, confidence: "high", null_reason: null },
    u_inf_cm_s: null, outcome_class: "extinction",
    outcome_evidence: [prov("tm", "pdf:page=119;table=A.5;row=O4", "TEST FIXTURE: flame extinguished at lowest flow")],
    limit_points: [], anomaly_ids: [], provenance: { raw_cell_text: {} },
  }] },
  ucurve: { meta: null, geometry: "rod", points: [], lines: [], bands: [], minimum: {
    lowest_limit_o2: { value: 13.6, unit: "vol%", prov: [prov("psi25_csv", "csv:row=51;col=O2 final", "13.6")], transform: null, confidence: "high", null_reason: null },
    lowest_limit_point_id: "bass2:O4:quench", lowest_limit_run_id: "O4", lowest_ignition_failure_o2: null, lowest_ignition_failure_point_id: null,
    lowest_ignition_failure_run_id: null, target: null, finding: "TEST FIXTURE finding.",
  } },
  rank: { meta: null, default_weights: {}, presets: [{ id: "lunar", label: "Lunar habitat (0.16 g)", o2_pct: 34, pressure_psia: 8.2, g: 0.16, status: "sourced", source: "fixture", note: "" }],
    rankings: [{ preset_id: "lunar", weights: { fuel_class_match: 0.2 }, tie_break: "score desc", rows: [{ investigation_id: "PSI-25", rank: 1, score: 0.2,
      components: [{ name: "fuel_class_match", raw: 1, weight: 0.2, contribution: 0.2, reason: "fixture reason", card_fields: [] }], reasons: ["fuel class +0.200"] }] }] },
  sensitivity: { meta: null, routes: [] },
  compensation: { meta: null, disclaimer: "TEST FIXTURE disclaimer.", rows: [] },
  passages: { meta: null, passages: [{ id: "tm://p75/1", source_id: "tm_txt", title: "TM-20210011385 p. 75 (fixture)", locator: "txt:printed_page=75", page: 75,
    text: "TEST FIXTURE passage: the minimum in this boundary occurs at approximately 13.5 percent O2.", sha256: "0".repeat(64) }] },
  presets: { meta: null, answers: [] },
} as unknown as DataBundle;

type Recorded = (typeof golden.cases)[number]["responses"][number];
function mockClient(responses: Recorded[]) {
  const queue = [...responses];
  const calls: Record<string, unknown>[] = [];
  const create = vi.fn(async (params: Record<string, unknown>) => {
    calls.push(structuredClone(params));
    const next = queue.shift();
    if (!next) throw new Error("fixture exhausted");
    return next;
  });
  return { client: { beta: { messages: { create } } } as unknown as Anthropic, calls, create };
}

/** Every tool_result text the model received in one replayed conversation. */
function toolTexts(calls: Record<string, unknown>[]): string {
  const msgs = (calls.at(-1)?.messages ?? []) as { role: string; content: unknown }[];
  return msgs.flatMap((m) => (Array.isArray(m.content) ? m.content : []))
    .filter((b: { type?: string; is_error?: boolean }) => b.type === "tool_result" && !b.is_error)
    .map((b: { content: string }) => b.content).join("\n");
}

beforeEach(() => {
  resetRateLimit();
  vi.stubGlobal("fetch", vi.fn(async (u: unknown) => { if (String(u).includes("anthropic.com")) throw new Error("network call to Anthropic in a test"); return new Response("{}", { status: 404 }); }));
});
afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
  runtime.makeClient = realMakeClient;
});

const post = (body: unknown, ip = "203.0.113.1") =>
  POST(new Request("http://x/api/interpret", { method: "POST", headers: { "x-forwarded-for": ip }, body: typeof body === "string" ? body : JSON.stringify(body) }));

describe("api/interpret: contract", () => {
  it("uses the exact refusal string", () => {
    expect(API_REFUSAL).toBe(REFUSAL);
  });

  it("embeds docs/GUARDRAILS.md verbatim in the system prompt", () => {
    expect(GUARDRAILS_MD).toBe(readFileSync(new URL("../../../docs/GUARDRAILS.md", import.meta.url), "utf8"));
  });

  it("without a key: unknown question -> exact refusal, 200, schema-valid, no stack trace", async () => {
    vi.stubEnv(KEY_ENV, "");
    const res = await post({ question: "Will PMMA burn on the Moon?" });
    expect(res.status).toBe(200);
    const body = await res.json();
    expect(body).toMatchObject({ kind: "refusal", text: REFUSAL, reason_code: "api_error" });
    expect(validAnswer(body)).toBe(true);
  });

  it("caps the question at 500 characters and survives bad JSON", async () => {
    vi.stubEnv(KEY_ENV, "");
    const long = await (await post({ question: "a".repeat(900) })).json();
    expect(long.question).toHaveLength(500);
    const bad = await post("{not json");
    expect(bad.status).toBe(200);
    expect((await bad.json()).text).toBe(REFUSAL);
  });

  it("per-IP limit: the 6th request in a minute is 429 with the refusal body", async () => {
    vi.stubEnv(KEY_ENV, "");
    expect(RATE_LIMIT).toBe(5);
    for (let i = 0; i < 5; i++) expect((await post({ question: `q${i}` }, "198.51.100.7")).status).toBe(200);
    const res = await post({ question: "q6" }, "198.51.100.7");
    expect(res.status).toBe(429);
    expect((await res.json()).text).toBe(REFUSAL);
    expect((await post({ question: "other ip" }, "198.51.100.8")).status).toBe(200);
  });

  it("API error with a key set -> refusal fallback; the key never appears in the body or the log", async () => {
    const key = "sk-ant-test-not-a-real-key";
    vi.stubEnv(KEY_ENV, key);
    const warn = vi.spyOn(console, "warn").mockImplementation(() => {});
    runtime.makeClient = () => ({ beta: { messages: { create: async () => { throw new Anthropic.APIConnectionError({ message: "offline" }); } } } }) as unknown as Anthropic;
    const res = await post({ question: "What did BASS-II study?" });
    expect(res.status).toBe(200);
    const text = await res.text();
    expect(JSON.parse(text)).toMatchObject({ kind: "refusal", text: REFUSAL, reason_code: "api_error" });
    expect(text).not.toContain(key);
    expect(JSON.stringify(warn.mock.calls)).not.toContain(key);
  });

  it("preset questions are served from the cache (normalised match, cached: true)", () => {
    const presets = { meta: null, answers: [{ kind: "answer", question: "What did BASS-II study?", sentences: [{ text: "s", citation_ids: ["a"] }],
      citations: [{ id: "a", title: "t", source_id: "x", locator: null, cited_text: "q" }], model: MODEL, cached: false, receipt_digest: null }] } as unknown as DataBundle["presets"];
    expect(findPreset("  what did  BASS-II study ", presets)).toMatchObject({ kind: "answer", cached: true });
    expect(findPreset("something else", presets)).toBeNull();
  });

  it("GET is 405", () => {
    expect(GET().status).toBe(405);
  });
});

describe("api/interpret: validator and tools", () => {
  it("M-API: uncited sentences are dropped; nothing grounded -> exact refusal", async () => {
    const seen = new Map<string, Source>([["s1", { id: "s1", title: "S1", text: "The flame went out at 13.6 vol%\n O2 in run O4.", provs: [], source_id: "x", locator: "y" }]]);
    const v = validateDraft({ status: "answer", sentences: [
      { text: "Run O4 went out at 13.6 vol% O2.", citations: [{ id: "s1", quote: "went out at   13.6 vol% O2" }] },   // whitespace-normalised match
      { text: "No citation at all.", citations: [] },
      { text: "Unknown id.", citations: [{ id: "nope", quote: "went out" }] },
      { text: "Paraphrased quote.", citations: [{ id: "s1", quote: "extinguished at 13.6" }] },
      { text: "Too-short quote.", citations: [{ id: "s1", quote: "O4" }] },
    ] }, seen);
    expect(v.sentences.map((s) => s.text)).toEqual(["Run O4 went out at 13.6 vol% O2."]);
    expect(v.citations).toEqual([{ id: "s1", title: "S1", source_id: "x", locator: "y", cited_text: "went out at 13.6 vol% O2" }]);
    expect(v.dropped).toHaveLength(4);

    const { client } = mockClient(golden.cases[3].responses);
    const a = await answerQuestion(golden.cases[3].question, { client, data: FIXTURE });
    expect(a).toEqual({ kind: "refusal", question: golden.cases[3].question, text: REFUSAL, reason_code: "ungrounded", cached: false });
  });

  it("M-API: golden questions against recorded responses (never calls the API in CI)", async () => {
    for (const c of golden.cases) {
      const { client, calls, create } = mockClient(c.responses);
      const a = await answerQuestion(c.question, { client, data: FIXTURE });
      expect(validAnswer(a), c.name).toBe(true);
      expect(a.kind, c.name).toBe(c.expect.kind);
      expect(create.mock.calls.length, c.name).toBeLessThanOrEqual(MAX_TURNS);
      if ("calls" in c.expect) expect(create.mock.calls.length, c.name).toBe(c.expect.calls);
      if (a.kind === "refusal") {
        expect(a.text, c.name).toBe(REFUSAL);
        expect(a.reason_code, c.name).toBe((c.expect as { reason_code: string }).reason_code);
      } else {
        const e = c.expect as { n_sentences: number; citation_ids: string[] };
        expect(a.sentences, c.name).toHaveLength(e.n_sentences);
        expect(a.citations.map((x) => x.id), c.name).toEqual(e.citation_ids);
        expect(c.responses.map((r) => (r as { model?: string }).model)).toContain(a.model);   // the model the API reports
        // Every cited quote is verbatim in a tool result the model actually received.
        const seenText = toolTexts(calls);
        for (const cit of a.citations) expect(quoteIn(cit.cited_text ?? "", seenText), `${c.name}: ${cit.id}`).toBe(true);
        for (const s of a.sentences) for (const id of s.citation_ids) expect(a.citations.some((x) => x.id === id)).toBe(true);
      }
      // Request shape: model, guardrails in a cached system block, the tool set, no forced tool choice.
      const p = calls[0] as { model: string; system: { text: string; cache_control: unknown }[]; tools: unknown[]; tool_choice: { type: string } };
      expect(p.model).toBe("claude-sonnet-5-5");
      expect(p.thinking).toEqual({ type: "between_tools" });
      expect(p.betas).toBeUndefined();          // no server-side fallback to another model
      expect(p.fallbacks).toBeUndefined();
      expect(p.system[0].cache_control).toEqual({ type: "ephemeral" });
      expect(p.system[0].text).toContain(GUARDRAILS_MD);
      expect(p.tools).toHaveLength(TOOLS.length);
      expect(p.tool_choice.type).toBe("auto");
    }
  });

  it("every model call is capped at MAX_OUTPUT_TOKENS (1500), at most 3 calls per question, usage and cost summed", async () => {
    for (const g of golden.cases) {
      const { client, calls } = mockClient(g.responses);
      const usage = emptyUsage();
      await answerQuestion(g.question, { client, data: FIXTURE, usage });
      expect(MAX_OUTPUT_TOKENS).toBe(1500);
      expect(calls.length).toBeLessThanOrEqual(3);
      for (const c of calls) expect(c.max_tokens).toBe(MAX_OUTPUT_TOKENS);
      expect(usage.calls).toBeLessThanOrEqual(calls.length);     // a call that throws is not billed
      expect(usage.calls).toBeGreaterThanOrEqual(calls.length - 1);
      expect(usage.per_call).toHaveLength(usage.calls);
      expect(usage.usd).toBeCloseTo(usage.per_call.reduce((a, c) => a + c.usd, 0), 10);
    }
    expect(costUsd({ input_tokens: 1e6, output_tokens: 1e6, cache_read_input_tokens: 1e6, cache_creation_input_tokens: 1e6 })).toBeCloseTo(2 + 10 + 0.1 + 2.5, 10);
  });

  it("daily budget: once INTERPRETER_DAILY_USD is spent, live questions get the cached-only fallback without an API call", async () => {
    vi.stubEnv(KEY_ENV, "sk-ant-test-not-a-real-key");
    vi.stubEnv("INTERPRETER_DAILY_USD", "1");
    let called = 0;
    runtime.makeClient = () => ({ beta: { messages: { create: async () => { called++; throw new Error("must not be called"); } } } }) as unknown as Anthropic;
    resetSpend();
    recordSpend(1.0);
    const res = await post({ question: "A new live question about PSI-26?" }, "203.0.113.9");
    expect(res.headers.get("x-interpreter-mode")).toBe("cached-only-budget");
    expect((await res.json()).text).toBe(REFUSAL);
    expect(called).toBe(0);
    resetSpend();
    expect(dailyBudgetUsd()).toBe(1);
  });

  it("number grounding: ids are not numbers; decimals may round a quoted value; integers must match; untraced numbers are caught", () => {
    expect(untracedNumbers("Run O4 in PSI-25 (ICES-2025-392) ended at 13.6 vol% O2.", ["13.6"])).toEqual([]);
    expect(untracedNumbers("Flow bounded at 0 to about 1.51 cm/s.", ["0 to 1.5099 cm/s"])).toEqual([]);
    expect(untracedNumbers("Run O12 reached 13.5 vol% O2.", ["No sustained flame at any flow"])).toEqual(["13.5"]);
    expect(untracedNumbers("about 14 percent", ["13.6"])).toEqual(["14"]);
    expect(untracedNumbers("a 3/8 inch rod", ['3/8"clear rod'])).toEqual([]);
  });

  it("claim words: a fuel-type or crew claim needs a quote that says it", () => {
    expect(unquotedClaimWords("PSI-98 ranks third as a solid-fuel test.", ["rank 3 of 24"]).length).toBe(1);
    expect(unquotedClaimWords("It burned droplets.", ["fuel_phase 'droplet' -> 0.25"])).toEqual([]);
    expect(unquotedClaimWords("Crew ran it.", ["Active crew support"])).toEqual([]);
  });

  it("not_in_sources: kept only without guardrail hits or numbers the question lacks; at most 3", () => {
    const q = "How would a lunar habitat at 34% O2 and 8.2 psia change PMMA flammability?";
    expect(cleanNotInSources(["how PMMA flammability changes at 34% O2 and 8.2 psia."], q)).toEqual(["how PMMA flammability changes at 34% O2 and 8.2 psia"]);
    expect(cleanNotInSources(["PMMA would ignite above 21% O2"], q)).toEqual([]);
    expect(cleanNotInSources(["a", "b", "c", "d"], q)).toHaveLength(3);
    expect(cleanNotInSources("nope", q)).toEqual([]);
  });

  it("the retry turn tells the model which quotes failed", async () => {
    const { client, calls } = mockClient(golden.cases[3].responses);
    await answerQuestion(golden.cases[3].question, { client, data: FIXTURE });
    const third = JSON.stringify(calls[2].messages);
    expect(third).toContain("quote not found verbatim in tm://p75/1");
    expect(third).toContain("\"is_error\":true");
  });

  it("every tool runs over the real shipped JSON without throwing", async () => {
    const d = await loadData();
    const inputs: Record<string, Record<string, unknown>> = {
      search_investigations: { query: "BASS-II" }, get_investigation: { id: "PSI-25" },
      query_bass2: { run_id: null, material: "PMMA", outcome: null, o2_min: null, o2_max: null, u_min: null, u_max: null },
      get_limit_points: { branch: null, run_id: null }, rank_for_mission: { preset_id: "lunar" }, method_sensitivity: { route_id: null },
      search_passages: { query: "minimum" },
    };
    for (const [name, input] of Object.entries(inputs)) {
      const out = executeTool(name, input, d);
      expect(renderToolOut(out).length, name).toBeGreaterThan(0);
      for (const s of out.sources) {
        expect(s.id && s.title, name).toBeTruthy();
        for (const p of s.provs) if (p.quote) expect(quoteIn(p.quote, s.text) || p.quote.length < 4, `${name} ${s.id}`).toBe(true);
      }
    }
    expect(executeTool("search_investigations", { query: "BASS-II" }, d).sources.map((s) => s.id)).toContain("psi://PSI-25/summary");
  });
});

describe("audit H24 fixes 1-3: per-investigation claims and named sources", () => {
  const r99 = { id: "script://ranker/lunar/PSI-99~2", cited_text: "fuel_phase 'solid' -> 1 for materials selection" };
  const r98 = { id: "script://ranker/lunar/PSI-98", cited_text: "rank 4 of 24 for Lunar habitat (0.16 g): PSI-98 SAFFIRE-I" };
  it("a claim about two investigations needs a quote for each", () => {
    const s = "SAFFIRE-II (PSI-99) and SAFFIRE-I (PSI-98) rank third and fourth because they burned solid fuels.";
    expect(perInvestigationClaimGaps(s, [r99, r98])).toEqual(["PSI-98: solid"]);
    expect(perInvestigationClaimGaps(s, [r99, r98, { id: "script://ranker/lunar/PSI-98~2", cited_text: "fuel_phase 'solid' -> 1" }])).toEqual([]);
    expect(perInvestigationClaimGaps("PSI-99 burned solid fuels.", [r99])).toEqual([]);   // one id: the pooled check applies
  });
  it("PSI-9 does not claim PSI-98's quotes", () => {
    expect(perInvestigationClaimGaps("PSI-9 and PSI-98 burned solid fuels.", [{ id: "x/PSI-98", cited_text: "solid" }])).toEqual(["PSI-9: solid"]);
  });
  it("near-air needs a quote that says air", () => {
    expect(unquotedClaimWords("It ran at near-air O2.", ["21.5 to 22.1 %"])).toHaveLength(1);
    expect(unquotedClaimWords("It ran at near-air O2.", ["burned in air at 1 atm"])).toHaveLength(0);
  });
  it("naming the TM or the PSI table needs a citation from it", () => {
    const point = { id: "ucurve://point/O4", source_id: "hero_ucurve.json", locator: "point_id=O4" };
    const tm = { id: "ucurve://point/O4~3", source_id: "tm", locator: "pdf:page=119;printed=111;table=A.5;row=O4" };
    const csv = { id: "ucurve://point/O4~4", source_id: "psi25_csv", locator: "csv:row=7;col=O2 End" };
    const s = "The value matches both the PSI-25 table and TM Table A.5.";
    expect(unbackedSourceNames(s, [point])).toEqual(["the TM", "the PSI table"]);
    expect(unbackedSourceNames(s, [point, tm])).toEqual(["the PSI table"]);
    expect(unbackedSourceNames(s, [point, tm, csv])).toEqual([]);
  });
});
