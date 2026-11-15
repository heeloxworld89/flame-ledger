// One render test per panel, fed with the REAL placeholder JSON in public/data (written by `python3 -m pipeline.run`).
import { describe, expect, it } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import type {
  AccuracyReport, CardsFile, CompensationFile, PresetAnswersFile, RankFile, Receipt as ReceiptT, SensitivityFile, UCurveFile,
} from "../types/generated";
import accuracyJson from "../../public/data/accuracy.json";
import cardsJson from "../../public/data/investigations.json";
import rankJson from "../../public/data/rank.json";
import ucurveJson from "../../public/data/hero_ucurve.json";
import sensitivityJson from "../../public/data/sensitivity.json";
import compensationJson from "../../public/data/compensation.json";
import presetsJson from "../../public/data/interpreter_presets.json";
import { Explorer } from "../panels/Explorer/Explorer";
import { NO_EVIDENCE, Ranker, rerank } from "../panels/Ranker/Ranker";
import { LeftUCurve } from "../panels/Hero/LeftUCurve";
import { buildUCurve, LOG_FLOOR } from "../panels/Hero/ucurveTraces";
import { RightSensitivity } from "../panels/Hero/RightSensitivity";
import { CentrifugeOverlay } from "../panels/Hero/CentrifugeOverlay";
import { Hero } from "../panels/Hero/Hero";
import { Interpreter } from "../panels/Interpreter/Interpreter";
import { Receipt } from "../panels/Receipt/Receipt";
import { AccuracyBadge } from "../panels/AccuracyBadge/AccuracyBadge";
import { Brief, o2Gap } from "../panels/Brief/Brief";
import { CF_TARGET_CONDITION, EARTH_TRANSFER, REFUSAL, SENSITIVITY_CAPTION, ZS_TARGET_CONDITION } from "../lib/contract";

const accuracy = accuracyJson as unknown as AccuracyReport;
const cards = cardsJson as unknown as CardsFile;
const rank = rankJson as unknown as RankFile;
const ucurve = ucurveJson as unknown as UCurveFile;
const sensitivity = sensitivityJson as unknown as SensitivityFile;
const compensation = compensationJson as unknown as CompensationFile;
const presets = presetsJson as unknown as PresetAnswersFile;

function expectBannerIfPlaceholder(container: HTMLElement, placeholder: boolean) {
  expect(container.querySelector("[data-testid=placeholder-banner]") !== null).toBe(placeholder);
}

describe("panels render from public/data", () => {
  it("Explorer", () => {
    const { container } = render(<Explorer file={cards} />);
    expect(screen.getByTestId("panel-explorer")).toBeTruthy();
    expectBannerIfPlaceholder(container, cards.meta.placeholder);
  });

  it("Ranker shows every preset and labels non-sourced ones", () => {
    const { container } = render(<Ranker file={rank} />);
    expect(screen.getAllByRole("tab")).toHaveLength(rank.presets.length);
    expect(screen.getByText(/Mars habitat \(assumed\)/)).toBeTruthy();
    expectBannerIfPlaceholder(container, rank.meta.placeholder);
  });

  it("Hero/LeftUCurve (Panel A)", () => {
    const { container } = render(<LeftUCurve file={ucurve} />);
    expect(screen.getByTestId("panel-ucurve")).toBeTruthy();
    expectBannerIfPlaceholder(container, ucurve.meta.placeholder);
  });

  it("Hero/RightSensitivity (Panel B) always shows the not-a-prediction caption", () => {
    render(<RightSensitivity file={sensitivity} />);
    expect(screen.getByText(SENSITIVITY_CAPTION)).toBeTruthy();
  });

  it("Panel B: two separate routes, each with its own input and target condition", () => {
    render(<RightSensitivity file={sensitivity} />);
    expect(screen.getByText("B · Two published routes, separate inputs")).toBeTruthy();
    expect(screen.queryByText(/Route sensitivity to U_b/)).toBeNull();
    const cf = screen.getByTestId("route-cf");
    const zs = screen.getByTestId("route-zero-stretch");
    expect(cf.textContent).toContain(CF_TARGET_CONDITION);
    expect(cf.textContent).toContain("U_b slider");
    expect(zs.textContent).toContain(ZS_TARGET_CONDITION);
    expect(zs.textContent).toContain("not the slider");
    expect(zs.querySelector("input[type=range]")).toBeNull();
  });

  it("Hero/CentrifugeOverlay (Panel C) always shows the coincidence disclaimer", () => {
    render(<CentrifugeOverlay file={compensation} />);
    expect(screen.getByText(/coincidental/)).toBeTruthy();
  });

  it("Hero keeps three separate panels", () => {
    render(<Hero ucurve={ucurve} sensitivity={sensitivity} compensation={compensation} />);
    for (const id of ["panel-ucurve", "panel-sensitivity", "panel-compensation"]) expect(screen.getByTestId(id)).toBeTruthy();
  });

  it("Interpreter renders cached presets (placeholder refusal is the exact string)", () => {
    render(<Interpreter presets={presets} />);
    expect(screen.getByTestId("panel-interpreter")).toBeTruthy();
    if (presets.meta.placeholder) expect(screen.getByText(REFUSAL)).toBeTruthy();
  });

  it("Brief (default landing view) renders top 5, cached answer, hero thumbnail and accuracy badge", () => {
    const { container } = render(<Brief rank={rank} presets={presets} ucurve={ucurve} accuracy={accuracy} />);
    for (const id of ["brief", "brief-top5", "brief-answer", "brief-hero-thumb", "brief-blindspot"]) {
      expect(screen.getByTestId(id)).toBeTruthy();
    }
    expect(screen.getByTestId("brief-top5").textContent).toMatch(/lunar/i);
    if (presets.meta.placeholder) expect(screen.getByText(REFUSAL)).toBeTruthy();
    expectBannerIfPlaceholder(container, rank.meta.placeholder || presets.meta.placeholder || ucurve.meta.placeholder);
  });

  it("AccuracyBadge shows Wilson CI, n and the blind score once scored", () => {
    // TEST FIXTURE ONLY (not shipped, not science): exercises the scored layout.
    const scored: AccuracyReport = {
      ...accuracy, n_runs: 30, n_scored: 10, n: 10, micro_accuracy: 0.5, adjudicated_accuracy: 0.5,
      blind_accuracy: 0.4, wilson_ci_low: 0.2, wilson_ci_high: 0.8,
      blind_correct: 4, adjudicated_correct: 5, blind_wilson_ci_low: 0.17, blind_wilson_ci_high: 0.69,
    };
    render(<AccuracyBadge report={scored} />);
    const detail = screen.getByTestId("accuracy-detail").textContent ?? "";
    expect(detail).toContain("n = 10 fields");
    expect(detail).toContain("blind 4/10 = 40% (Wilson 95% CI 17%–69%)");
    expect(detail).toContain("adjudicated 5/10 = 50% (Wilson 95% CI 20%–80%)");
    const badge = screen.getByTestId("accuracy-badge").textContent ?? "";
    expect(badge).toContain("Scored blind on a 30-run reference set: 4 of 10 fields correct");
    expect(detail).toContain("reference labels drafted by AI from source text, reviewed by the author");
    expect(badge).not.toMatch(/independent AI pass|human-verified|hand-checked|expert-labelled/i);
  });

  it("Receipt empty and filled", () => {
    const { rerender } = render(<Receipt receipt={null} />);
    expect(screen.getByText(/Select any value/)).toBeTruthy();
    // TEST FIXTURE ONLY (not shipped, not science): exercises the layout.
    const r: ReceiptT = {
      record_id: "bass2:TEST", field: "o2_end_pct", value: "test-value", unit: "vol%", transform: null, confidence: null, anomalies: [],
      prov: [{ source_id: "test", source_file: "test.csv", sha256: "0".repeat(64), locator: "csv:row=0;col=test", quote: "test quote" }],
    };
    rerender(<Receipt receipt={r} />);
    expect(screen.getByText(/test quote/)).toBeTruthy();
  });

  it("AccuracyBadge says 'not yet scored' until a real score exists, and carries the status label", () => {
    render(<AccuracyBadge report={accuracy} />);
    if (accuracy.micro_accuracy == null) expect(screen.getByText(/not yet scored/)).toBeTruthy();
    expect(screen.getByText("candidate contribution pending expert review")).toBeTruthy();
  });
});

describe("Wave 2 (defined, not built)", () => {
  it("M-UI-HERO: Panel A plots one dot per real run id with x/y intervals; upper bounds never hit log(0)", () => {
    // Synthetic TEST fixture (never shipped): one quench, one upper-bound-only quench, one blowoff, one excluded.
    const iv = (lo: number | null, hi: number | null, mid: number | null = null) => ({ lo, hi, mid, unit: "1/s", method: "derived", prov: [], transform: null, confidence: null });
    const pt = (id: string, branch: string, x: ReturnType<typeof iv>, extra: Record<string, unknown> = {}) => ({
      point_id: id, record_id: `bass2:${id}`, run_id: id, adapter: "bass2", branch, kind: "full", geometry_class: "rod_concurrent_stagnation",
      u_last_stable_cm_s: null, u_at_limit_cm_s: null, stretch_last_stable_a_per_s: null, stretch_at_limit_a_per_s: x, stretch_r: null,
      x_value: null, bound_below_calibration: false, o2_pct: { value: 14.0, unit: "%", prov: [], transform: null, confidence: null, null_reason: null },
      o2_interval: iv(14.0, 14.8), is_reburn: false, excluded_from_hero: false, exclusion_reason: null, basis: [], ...extra });
    const file = { ...ucurve, points: [
      pt("Q1", "quench", iv(2, 6, 4)), pt("Q2", "quench", iv(0, 7), { bound_below_calibration: true }),
      pt("B1", "blowoff", iv(80, 90, 85)), pt("X1", "quench", iv(1, 2, 1.5), { excluded_from_hero: true, exclusion_reason: "geometry rod_opposed" }),
    ] } as unknown as UCurveFile;
    const b = buildUCurve(file, { logX: true, showReburns: true, xField: "at_limit", dark: true });
    expect(new Set(b.plotted)).toEqual(new Set(["Q1", "Q2", "B1"]));
    expect(b.unplotted.map((u) => u.run_id)).toEqual(["X1"]);
    const markers = b.data.filter((t) => (t as { mode?: string }).mode === "markers") as { x: number[]; customdata: string[]; error_x?: { arrayminus: number[] } }[];
    for (const t of markers) t.x.forEach((x, i) => { expect(x - (t.error_x?.arrayminus[i] ?? 0)).toBeGreaterThanOrEqual(LOG_FLOOR); });
    const bound = markers.find((t) => t.customdata.includes("Q2"))!;
    expect(bound.x[bound.customdata.indexOf("Q2")]).toBe(7);         // caret at the upper bound, not a dot
  });
  it("M-UI-HERO: Panel B slider at 17 / 35 cm/s reads PMMA 0.95 / 1.96 points, labelled derived (Table 2 prints 1.9) (compensation-factor route only)", async () => {
    const { readFileSync } = await import("node:fs");
    const { resolve } = await import("node:path");
    const file = JSON.parse(readFileSync(resolve(process.cwd(), "public/data/sensitivity.json"), "utf8")) as SensitivityFile;
    const picked: string[] = [];
    render(<RightSensitivity file={file} onSelect={(t) => picked.push(t)} />);
    const cf = screen.getByTestId("route-cf");
    const slider = cf.querySelector("input[type=range]") as HTMLInputElement;
    expect(slider).toBeTruthy();
    expect(screen.getAllByRole("slider")).toHaveLength(1);                     // one control, on the CF route only
    fireEvent.change(slider, { target: { value: "17" } });
    expect(screen.getByTestId("cf-readout").textContent).toBe("0.95");
    fireEvent.change(slider, { target: { value: "35" } });
    expect(screen.getByTestId("cf-readout").textContent).toBe("1.96");
    expect(screen.getByTestId("cf-readout-label").textContent).toBe("derived by this project (100 × slope × U_b)");
    const printed = screen.getByTestId("cf-printed");
    expect(screen.getByTestId("cf-printed-value").textContent).toBe("1.9");
    expect(printed.textContent).toContain("printed in Table 2");
    expect(screen.getByTestId("ub-not-determined").textContent).toContain(
      "Consequently, given the absence of a common understanding of the relevant velocity, the buoyant velocity is considered to be not determined in this paper.");
    fireEvent.click(screen.getByTestId("cf-printed-value"));
    expect(picked).toEqual(["PMMA compensation factor, ICES-2025-392 Table 2"]);
    expect(cf.textContent).not.toMatch(new RegExp(["predict", "forecast", "\\bsafe\\b", "cert" + "ified"].join("|"), "i"));
  });
  it("M-UI-HERO: moving the U_b slider leaves every zero-stretch K-variant readout unchanged", () => {
    render(<RightSensitivity file={sensitivity} />);
    const zs = screen.getByTestId("route-zero-stretch");
    const read = () => screen.getByTestId("zs-readout").textContent;
    const before = read();
    fireEvent.change(screen.getByRole("slider"), { target: { value: "17" } });
    expect(read()).toBe(before);
    fireEvent.click(screen.getByTestId("k-chip-0.82"));
    expect(read()).toBe("13.98");
    fireEvent.click(screen.getByTestId("k-chip-1.44"));
    expect(read()).toBe("13.40");
    expect(zs.textContent).toContain("13.5");                                // observed band shown for comparison
  });
  it("M-UI-HERO: K = 1.44 chip shows 'K calibrated on this µg boundary; not independent'", () => {
    render(<RightSensitivity file={sensitivity} />);
    expect(screen.getByTestId("k-chip-1.44").textContent).toContain("K calibrated on this µg boundary; not independent");
    const k082 = screen.getByTestId("k-chip-0.82").textContent ?? "";
    expect(k082).toContain("derived by this project from Olson & T'ien 2000 Table 1");
    expect(k082).toContain("0.80–0.84");
  });
  it("M-UI-HERO: Panel B marks read '17: rod-tip stretch equivalent (ICES-2017-370)', '20: Hirano', '35: Takahashi via ICES-2025-392'", () => {
    render(<RightSensitivity file={sensitivity} />);
    const marks = screen.getByTestId("ub-marks").textContent ?? "";
    for (const m of ["17: rod-tip stretch equivalent (ICES-2017-370)", "20: Hirano", "35: Takahashi via ICES-2025-392"]) expect(marks).toContain(m);
  });
  it("M-UI-HERO: Panel C table shows 6 materials, the disclaimer, and an unknown smolder sign; every value opens a receipt", async () => {
    const { readFileSync } = await import("node:fs");
    const { resolve } = await import("node:path");
    const file = JSON.parse(readFileSync(resolve(process.cwd(), "public/data/compensation.json"), "utf8")) as CompensationFile;
    const got: { title: string; n: number; quotes: string[] }[] = [];
    render(<CentrifugeOverlay file={file} onSelect={(title, rs) => got.push({ title, n: rs.length, quotes: rs.flatMap((r) => r.prov.map((p) => p.quote)) })} />);
    const rows = screen.getAllByTestId("compensation-row");
    expect(rows).toHaveLength(6);
    expect(screen.getByTestId("coincidence-disclaimer").textContent).toContain("coincidental");
    const smolder = rows.find((r) => r.textContent?.includes("Beefy-T (smolder)"))!;
    expect(smolder.textContent).toMatch(/Unknown: not stated in an opened source/);
    expect(smolder.textContent).not.toMatch(/unknown_|lunar_limit/);              // raw enums never render
    fireEvent.click(screen.getAllByRole("button", { name: "1.9" })[0]);
    expect(got.at(-1)!.quotes).toContain("PMMA 0.00022 0.00056 1.9");
    fireEvent.click(rows[0].querySelector("[data-testid=sign-cell] button") as HTMLElement);
    expect(got.at(-1)!.quotes.length).toBeGreaterThan(0);
    expect(document.body.textContent).not.toContain(["1.9", "1.9"].join(" = "));
  });
  it.todo("M-UI-HERO: Panel A log scale clips interval lo = 0 to the axis floor (no point dropped, none plotted at log(0))");
  it.todo("M-UI-HERO: Panel A draws bound_below_calibration points as upper-bound glyphs, not dots with error bars");
  it.todo("M-UI-HERO: Panel A minimum readout never names an ignition_failure point");
  it("M-UI-BRIEF: lunar top 5 from the real rank file, scores equal the sum of contributions; all five elements present", async () => {
    const { readFileSync } = await import("node:fs");
    const { resolve } = await import("node:path");
    const { Brief } = await import("../panels/Brief/Brief");
    const load = (f: string) => JSON.parse(readFileSync(resolve(process.cwd(), "public/data", f), "utf8"));
    const rk = load("rank.json"), uc = load("hero_ucurve.json"), pr = load("interpreter_presets.json"), ac = load("accuracy.json");
    render(<Brief rank={rk} presets={pr} ucurve={uc} accuracy={ac} cards={load("investigations.json").cards} sensitivity={load("sensitivity.json")} />);
    const rows = rk.rankings.find((r: { preset_id: string }) => r.preset_id === "lunar").rows.slice(0, 5);
    expect(screen.getAllByTestId("brief-rank-row")).toHaveLength(5);
    for (const r of rows) {
      const sum = r.components.reduce((a: number, c: { contribution: number }) => a + c.contribution, 0);
      expect(Math.abs(sum - r.score)).toBeLessThan(1e-6);
    }
    expect(screen.getAllByTestId("brief-rank-score").map((e) => e.textContent)).toEqual(rows.map((r: { score: number }) => r.score.toFixed(2)));
    expect(screen.getByTestId("brief-blindspot-rows").textContent).toMatch(/U_b 17 cm\/s.*0\.95.*U_b 20 cm\/s.*1\.12.*U_b 35 cm\/s.*1\.9/);
    for (const id of ["brief-hero-thumb", "brief-top5", "brief-answer", "brief-blindspot", "brief-not-supported", "brief-thumb-svg"])
      expect(screen.getByTestId(id)).toBeTruthy();
  });
  it.todo("M-UI-BRIEF: cached answer citation badge opens the receipt");
  it("M-UI-RANKER: changing weights re-sorts using published raw values only", () => {
    // Synthetic TEST fixture (never shipped): A is strong on fuel class, B on O2 fraction; B's pressure has no evidence.
    const comp = (name: string, raw: number, w: number, reason = "fixture reason") =>
      ({ name, raw, weight: w, contribution: raw * w, reason, card_fields: ["conditions.o2"] });
    const w0 = { o2_fraction_overlap: 0.1, total_pressure_overlap: 0.1, fuel_class_match: 0.2, flow_regime_match: 0.2, fire_safety_role: 0.2, gravity_relevance: 0.2 };
    const mk = (id: string, raws: Record<string, number>, rank: number) => {
      const components = Object.keys(w0).map((k) => comp(k, raws[k] ?? 0, w0[k as keyof typeof w0],
        k === "total_pressure_overlap" && id === "PSI-2" ? `${NO_EVIDENCE} for total pressure: fixture` : "fixture reason"));
      return { investigation_id: id, rank, score: components.reduce((a, c) => a + c.contribution, 0), components, reasons: [] };
    };
    const rows = [mk("PSI-1", { fuel_class_match: 1, o2_fraction_overlap: 0.2 }, 1), mk("PSI-2", { o2_fraction_overlap: 1, fuel_class_match: 0.25 }, 2)];
    const file = { ...rank, presets: rank.presets.slice(0, 1), default_weights: w0,
      rankings: [{ preset_id: rank.presets[0].id, weights: w0, rows, tie_break: "score desc, then PSI number asc" }] } as unknown as RankFile;
    const before = JSON.stringify(rows);
    render(<Ranker file={file} />);
    const order = () => screen.getAllByTestId("rank-row").map((r) => r.getAttribute("data-id"));
    expect(order()).toEqual(["PSI-1", "PSI-2"]);
    expect(screen.getByText(/our choice, adjustable/)).toBeTruthy();
    fireEvent.change(screen.getByLabelText("weight Fuel class"), { target: { value: "0" } });
    fireEvent.change(screen.getByLabelText("weight O2 fraction"), { target: { value: "1" } });
    expect(order()).toEqual(["PSI-2", "PSI-1"]);
    expect(screen.getAllByTestId("rank-score").map((e) => e.textContent)).toEqual(["1.00", "0.20"]);   // 1 x raw only
    expect(JSON.stringify(rows)).toBe(before);                                                          // raw untouched
    fireEvent.click(screen.getAllByTestId("rank-row")[0]);
    expect(screen.getByTestId("breakdown").textContent).toContain("no evidence");
    const r = rerank(rows as unknown as RankFile["rankings"][number]["rows"], { ...w0, fuel_class_match: 0, o2_fraction_overlap: 1 });
    expect(r.map((x) => [x.row.investigation_id, x.rank])).toEqual([["PSI-2", 1], ["PSI-1", 2]]);
  });
  it("M-UI-EXPLORER: real cards each have a source link; search finds BASS-II", async () => {
    const { readFileSync } = await import("node:fs");
    const { resolve } = await import("node:path");
    const { buildIndex, searchCards } = await import("../panels/Explorer/Explorer");
    const file = JSON.parse(readFileSync(resolve(process.cwd(), "public/data/investigations.json"), "utf8"));
    expect(file.cards.length).toBe(24);
    for (const c of file.cards) expect(c.source_url).toMatch(/^https:\/\/psi\.nasa\.gov\//);
    const ms = buildIndex(file.cards);
    expect(searchCards(ms, file.cards, "BASS-II").map((c: { psi_id: string }) => c.psi_id)).toContain("PSI-25");
    expect(searchCards(ms, file.cards, "").length).toBe(24);
  });
  it("Explorer: a mechanism chip links investigations across fuel phases; its tag opens the verbatim PSI sentence", () => {
    const got: { title: string; items: ReceiptT[] }[] = [];
    render(<Explorer file={cards} onSelect={(title, items) => got.push({ title, items })} />);
    const chipBtn = screen.getAllByRole("button").find((b) => b.textContent?.startsWith("radiation") && b.getAttribute("aria-pressed") !== null)!;
    fireEvent.click(chipBtn);
    expect(screen.getByTestId("explorer-mech-link").textContent).toMatch(/radiation links \d+ investigations across [3-9] fuel phases/);
    const tag = screen.getAllByTestId("card-mechanisms")[0].querySelector("button")!;
    fireEvent.click(tag);
    expect(got[0].items[0].prov[0].quote.length).toBeGreaterThan(0);
  });

  it("M-UI-EXPLORER: AI summaries cite only their own card, and each mark opens its quote", () => {
    const got: { items: ReceiptT[] }[] = [];
    render(<Explorer file={cards} onSelect={(_t, items) => got.push({ items })} />);
    const blocks = screen.getAllByTestId("card-summary");
    expect(blocks.length).toBeGreaterThan(0);
    expect(blocks[0].textContent).toMatch(/AI summary · Claude, cited only to this PSI record/);
    for (const c of cards.cards) for (const s of c.summary ?? []) for (const id of s.citation_ids) expect(id.startsWith(`psi://${c.id}`)).toBe(true);
    fireEvent.click(screen.getAllByTestId("summary-cite")[0]);
    expect(got[0].items[0].prov[0].quote.length).toBeGreaterThan(0);
  });

  it("M-UI-INTERP: a service error is not shown as the refusal string", async () => {
    const orig = globalThis.fetch;
    globalThis.fetch = (async () => new Response(JSON.stringify({ kind: "refusal", question: "q", text: REFUSAL, reason_code: "api_error", cached: false }), { status: 200 })) as typeof fetch;
    try {
      render(<Interpreter presets={presets} />);
      fireEvent.change(screen.getByRole("textbox"), { target: { value: "What did PSI-26 study?" } });
      fireEvent.click(screen.getByRole("button", { name: /^ask/i }));
      expect(await screen.findByText(/Live answers are unavailable right now \(service error\)/)).toBeTruthy();
      expect(screen.queryByTestId("answer-refusal")).toBeNull();
    } finally { globalThis.fetch = orig; }
  });

  it("M-UI-BRIEF: why/who strip, chart takeaway, preset chips re-rank, O2 gap from rank.json, Earth note verbatim", () => {
    const opened: (string | undefined)[] = [];
    render(<Brief rank={rank} presets={presets} ucurve={ucurve} accuracy={accuracy} cards={cards.cards} sensitivity={sensitivity}
      joined={{ joined: 126, total: 129 }} onOpenExplorer={(r) => opened.push(r)} />);
    expect(screen.getByTestId("brief-why").textContent).toMatch(/30% oxygen or more, making materials much more flammable/);
    expect(screen.getByTestId("brief-who").textContent).toMatch(/126 of 129 PSI-table runs matched to the NASA test report appendix/);
    expect(screen.getByTestId("brief-who").textContent).not.toMatch(/every/i);
    expect(screen.getByTestId("brief-chart-takeaway").textContent).toMatch(/13\.6% O₂ \(final chamber reading\) at run O4, reported as found, not tuned; its flow is only bounded/);
    expect(screen.getByTestId("brief-thumb-fit")).toBeTruthy();
    const firstLunar = screen.getAllByTestId("brief-rank-row")[0].textContent;
    expect(screen.getByTestId("brief-gap").textContent).toMatch(/tops out at 22\.2 vol%: 11\.8 points below this preset's 34%/);
    fireEvent.click(screen.getByRole("button", { name: /^ISS cabin \[assumed\]/ }));
    expect(screen.getAllByTestId("brief-rank-row")[0].textContent).not.toBe(firstLunar);
    expect(screen.getByTestId("brief-earth").textContent).toContain(EARTH_TRANSFER.quote);
    fireEvent.click(screen.getByRole("button", { name: /suppression \(FLEX\)/ }));
    expect(opened).toEqual(["suppression"]);
  });

  it("o2Gap reads the ranker's reason string and returns null when it does not match", () => {
    expect(o2Gap("preset 21% O2 is inside card range 13.6-22.2 vol%; raw = 1", "PSI-25 BASS-II")).toBe("This preset's 21% O₂ is inside PSI-25 BASS-II's recorded range (13.6–22.2 vol%).");
    expect(o2Gap("No evidence on the card", "X")).toBeNull();
  });

  it("M-UI-INTERP: unanswered parts print with the exact refusal string", () => {
    // Synthetic TEST fixture (never shipped).
    const answer = { kind: "answer", question: "TEST FIXTURE mixed?", model: "claude-opus-5-5", cached: true, receipt_digest: null,
      sentences: [{ text: "Fixture sentence.", citation_ids: ["a"] }], citations: [{ id: "a", title: "A", source_id: "tm", locator: null, cited_text: "TEST" }],
      not_in_sources: ["how PMMA flammability changes at 34% O2"] };
    render(<Interpreter presets={{ ...presets, answers: [answer] } as unknown as PresetAnswersFile} />);
    expect(screen.getByTestId("not-in-sources").textContent).toBe(`How PMMA flammability changes at 34% O2: ${REFUSAL}`);
  });
  it("M-UI-INTERP: citation badge opens the receipt for its id", async () => {
    // Synthetic TEST fixture (never shipped): one cached answer with two citations.
    const answer = { kind: "answer", question: "TEST FIXTURE question?", model: "claude-opus-5-5", cached: true, receipt_digest: null,
      sentences: [{ text: "First fixture sentence.", citation_ids: ["bass2://run/O4"] }, { text: "Second fixture sentence.", citation_ids: ["tm://p75/1"] }],
      citations: [
        { id: "bass2://run/O4", title: "BASS2 run O4", source_id: "tm", locator: "pdf:page=119;row=O4", cited_text: "TEST FIXTURE quote one" },
        { id: "tm://p75/1", title: "TM p. 75", source_id: "tm_txt", locator: "txt:printed_page=75", cited_text: "TEST FIXTURE quote two" }] };
    const file = { ...presets, answers: [answer] } as unknown as PresetAnswersFile;
    const got: { title: string; items: ReceiptT[] }[] = [];
    render(<Interpreter presets={file} onSelect={(title, items) => got.push({ title, items })} />);
    expect(screen.getByTestId("cached-label").textContent).toBe("cached");
    expect(screen.getAllByTestId("preset-chip")).toHaveLength(1);
    const badges = screen.getAllByTestId("citation-badge");
    expect(badges.map((b) => b.getAttribute("data-id"))).toEqual(["bass2://run/O4", "tm://p75/1"]);
    fireEvent.click(badges[1]);
    expect(got).toHaveLength(1);
    expect(got[0].title).toBe("TM p. 75");
    expect(got[0].items).toHaveLength(1);
    expect(got[0].items[0]).toMatchObject({ record_id: "tm://p75/1", prov: [{ source_id: "tm_txt", locator: "txt:printed_page=75", quote: "TEST FIXTURE quote two" }] });
    render(<Receipt receipts={got[0].items} title={got[0].title} />);
    expect(screen.getByText(/TEST FIXTURE quote two/)).toBeTruthy();

    // Live question out of scope -> exactly the refusal string; 500-char cap on the input.
    const { vi } = await import("vitest");
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ kind: "refusal", question: "biryani?", text: REFUSAL, reason_code: "out_of_scope", cached: false }))));
    const input = screen.getByLabelText("Question") as HTMLInputElement;
    expect(input.maxLength).toBe(500);
    fireEvent.change(input, { target: { value: "x".repeat(600) } });
    expect(input.value).toHaveLength(500);
    fireEvent.change(input, { target: { value: "biryani?" } });
    fireEvent.click(screen.getByRole("button", { name: "Ask" }));
    expect(await screen.findByText(REFUSAL)).toBeTruthy();
    expect(screen.getByTestId("answer-refusal").querySelector("p")?.textContent).toBe(REFUSAL);
    vi.unstubAllGlobals();
  });
});
