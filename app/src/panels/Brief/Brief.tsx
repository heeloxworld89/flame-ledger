import type { AccuracyReport, AnswerOk, Card, PresetAnswersFile, RankFile, SensitivityFile, UCurveFile } from "../../types/generated";
import { PlaceholderBanner } from "../../components/PlaceholderBanner";
import { COMPONENT_ORDER, isNoEvidence } from "../Ranker/Ranker";
import { useRef, useState } from "react";
import { useFlipList } from "../../lib/flip";
import { EARTH_TRANSFER, NOT_SUPPORTED, REFUSAL as NOT_IN, WHO_FOR } from "../../lib/contract";
import { citationGroups } from "../../lib/interpReceipts";

export { COMPONENT_LABEL } from "../../lib/labels";
import { COMPONENT_LABEL } from "../../lib/labels";

const BRIEF_SENTENCES = 2;   // the rest is one click away; keeps all three sections above the fold at 1280×720
const box = "rounded-md border border-[var(--color-line)] bg-[var(--color-panel)] p-3";
const h2 = "mb-1 text-xs font-semibold tracking-wide text-[var(--color-mute)] uppercase";

/** Static mini of Panel A: real run points, NASA's Eq. 6.1 fit (dashed, labelled as NASA's), NASA's reported band shaded. Pure SVG, no Plotly. */
export function HeroThumb({ ucurve }: { ucurve: UCurveFile }) {
  const W = 440, H = 190, L = 40, R = 8, T = 8, B = 34;
  const pts = ucurve.points.filter((p) => !p.excluded_from_hero && p.stretch_at_limit_a_per_s?.hi != null && typeof p.o2_pct.value === "number");
  const xs = [0.3, 200], ys = [13, 17.5];
  const X = (a: number) => L + ((Math.log10(Math.max(a, xs[0])) - Math.log10(xs[0])) / (Math.log10(xs[1]) - Math.log10(xs[0]))) * (W - L - R);
  const Y = (o: number) => T + (1 - (o - ys[0]) / (ys[1] - ys[0])) * (H - T - B);
  const band = ucurve.bands.find((b) => b.axis === "y");
  const aBand = ucurve.bands.find((b) => b.axis === "x");
  const fit = ucurve.lines.find((l) => l.line_id === "tm_eq61");
  const fitPath = fit?.points?.length ? "M" + fit.points.map((q) => `${X(q.x).toFixed(1)},${Y(q.y).toFixed(1)}`).join(" L") : null;
  const ink = "var(--color-text, #e6e6e6)", amber = "#f5a524";
  return (
    <svg viewBox={`0 0 ${W} ${H}`} role="img" data-testid="brief-thumb-svg" className="h-auto w-full"
      aria-label={`${pts.length} rebuilt ISS flame-test limits: oxygen at the limit against flow stretch`}>
      {aBand && <rect x={X(aBand.lo)} width={X(aBand.hi) - X(aBand.lo)} y={T} height={H - T - B} fill="rgba(245,165,36,0.18)" />}
      {band && <line x1={L} x2={W - R} y1={Y(band.lo)} y2={Y(band.lo)} stroke={amber} strokeWidth={1.5} strokeDasharray="2 3" />}
      {band && <text x={W - R - 2} y={Y(band.lo) + 11} fontSize={8.5} textAnchor="end" fill={amber}>NASA report's stated minimum ≈ {band.lo}% O₂</text>}
      {fitPath && <path d={fitPath} fill="none" stroke="var(--color-mute)" strokeWidth={1.2} strokeDasharray="5 3" data-testid="brief-thumb-fit"><title>{fit!.label}</title></path>}
      <text x={L + 4} y={T + 9} fontSize={9} fill="var(--color-mute)">← too little flow: flame quenches</text>
      <text x={W - R - 2} y={T + 9} fontSize={9} textAnchor="end" fill="var(--color-mute)">too much flow: blows off →</text>
      {[14, 15, 16, 17].map((o) => <g key={o}><line x1={L} x2={W - R} y1={Y(o)} y2={Y(o)} stroke="var(--color-line)" strokeWidth={0.6} />
        <text x={L - 4} y={Y(o) + 3} fontSize={9} textAnchor="end" fill="var(--color-mute)">{o}</text></g>)}
      {[1, 10, 100].map((a) => <text key={a} x={X(a)} y={H - B + 12} fontSize={9} textAnchor="middle" fill="var(--color-mute)">{a}</text>)}
      {pts.map((p) => {
        const iv = p.stretch_at_limit_a_per_s!, y = Y(p.o2_pct.value as number);
        const bound = p.bound_below_calibration || iv.lo == null || iv.lo <= 0;
        const col = p.branch === "blowoff" ? amber : ink;
        if (bound) { const x = X(iv.hi!); return <path key={p.point_id} d={`M${x},${y} l7,-4.5 v9 z`} fill="none" stroke={col} strokeWidth={1.5}><title>{p.run_id}: upper bound on flow</title></path>; }
        const x = X(iv.mid ?? Math.sqrt(iv.lo! * iv.hi!));
        return p.branch === "blowoff"
          ? <path key={p.point_id} d={`M${x},${y - 5} l4.5,8 h-9 z`} fill={col}><title>{p.run_id}: blowoff</title></path>
          : <circle key={p.point_id} cx={x} cy={y} r={4} fill={col}><title>{p.run_id}</title></circle>;
      })}
      <text x={(L + W - R) / 2} y={H - 4} fontSize={10} textAnchor="middle" fill="var(--color-text, currentColor)">Flow stretch on the flame (1/s, log scale)</text>
      <text transform={`translate(11 ${(T + H - B) / 2}) rotate(-90)`} fontSize={10} textAnchor="middle" fill="var(--color-text, currentColor)">Oxygen at the limit (%)</text>
    </svg>
  );
}

type Param = { name: string; value: number; unit?: string | null; method?: string | null; quote?: string | null; source?: string | null };

/** The blind spot in one box: Panel B's three published U_b marks and the paper's own status of that input. Reads the
 *  pipeline's parameters by name; computes nothing. */
export function BlindSpot({ sensitivity, onOpenHero }: { sensitivity?: SensitivityFile; onOpenHero?: () => void }) {
  const route = (sensitivity?.routes as unknown as { route_id: string; variants: { parameters: Param[] }[] }[] | undefined)
    ?.find((r) => r.route_id === "compensation_factor");
  const ps = route?.variants?.[0]?.parameters ?? [];
  const printed = ps.find((p) => p.method === "printed" && /as printed/.test(p.name));
  const status = ps.find((p) => /^U_b, assumed/.test(p.name));
  const at = (ub: number) => ps.find((p) => p.method === "derived" && p.name.includes(`U_b = ${ub} cm/s`));
  const rows: [number, string, number | undefined, string][] = [
    [17, "rod-tip stretch equivalent (other geometry)", at(17)?.value, "our arithmetic"],
    [20, "Hirano (thin solid, other geometry)", at(20)?.value, "our arithmetic"],
    [35, "Takahashi, used by the paper", printed?.value, "printed, Table 2"],
  ];
  if (!printed || rows.some((r) => r[2] == null)) return <p className="text-xs text-[var(--color-mute)]">Sensitivity not loaded.</p>;
  const max = Math.max(...rows.map((r) => r[2]!));
  return (
    <div className="text-xs">
      {status?.quote && <p className="mb-0.5 text-xs leading-snug">ICES-2025-392 (Urban et al.), p. 10: <q className="italic">{status.quote}</q></p>}
      <p className="mb-0.5 text-[11px] text-[var(--color-mute)]">Yet that input (the assumed 1 g buoyant velocity, U_b) sets the PMMA 1 g → lunar compensation factor (O₂ percentage points):</p>
      <ul className="space-y-0" data-testid="brief-blindspot-rows">
        {rows.map(([ub, who, v, how]) => (
          <li key={ub} className="grid grid-cols-[5.6rem_minmax(0,1fr)_2.4rem] items-center gap-2">
            <span className="num whitespace-nowrap">U_b {ub} cm/s</span>
            <span className="flex min-w-0 items-center gap-1"><span className="h-2.5 shrink-0 rounded-sm bg-[var(--color-accent)]" style={{ width: `${(v! / max) * 45}%` }} />
              <span className="truncate text-[11px] text-[var(--color-mute)]">{who} · {how}</span></span>
            <span className="num text-right">{v!.toFixed(2).replace(/0$/, "")}</span>
          </li>))}
      </ul>
      <p className="mt-1 text-[11px] text-[var(--color-mute)]">The paper says 35 cm/s “could be considered to be a conservatively high estimate” (p. 10): a smaller U_b gives a smaller, less conservative correction. For PMMA, its lunar-g
        centrifuge limit was found “to be less than the extrapolated value (for any assumed buoyant velocity)” (p. 9).</p>
      <p className="mt-0.5 text-[11px] text-[var(--color-mute)]">How much a published method leans on an undetermined input. Not a prediction, not a margin.{" "}
        <button className="text-xs underline text-[var(--color-accent)]" onClick={onOpenHero}>drag it yourself, with receipts</button></p>
    </div>
  );
}

/**
 * Brief: the DEFAULT landing view (Gate 1: a judge names summarize, rank and interpret in 15 s at 1280×720).
 * Pure component over published files; computes no science. Every placeholder says so.
 */
/** The top row's O2 gap, from the ranker's own reason string (rank.json); null when the string does not match. */
export function o2Gap(reason: string | null | undefined, who: string): string | null {
  const m = /preset ([\d.]+)% O2 is ([\d.]+) pts outside card range ([\d.]+)-([\d.]+) ([^\s;,]+)/.exec(reason ?? "");
  if (m) {
    const [, x, gap, lo, hi, unit] = m;
    return Number(x) > Number(hi)
      ? `${who}'s recorded O₂ range tops out at ${hi} ${unit}: ${gap} points below this preset's ${x}%.`
      : `${who}'s recorded O₂ range starts at ${lo} ${unit}: ${gap} points above this preset's ${x}%.`;
  }
  const n = /preset ([\d.]+)% O2 is inside card range ([\d.]+)-([\d.]+) ([^\s;,]+)/.exec(reason ?? "");
  return n ? `This preset's ${n[1]}% O₂ is inside ${who}'s recorded range (${n[2]}–${n[3]} ${n[4]}).` : null;
}

export function Brief({ rank, presets, ucurve, cards, sensitivity, joined, onOpenHero, onOpenRanker, onOpenExplorer, onOpenInterpreter }: {
  rank: RankFile; presets: PresetAnswersFile; ucurve: UCurveFile; accuracy?: AccuracyReport; cards?: Card[]; sensitivity?: SensitivityFile;
  joined?: { joined: number; total: number };
  onOpenHero?: () => void; onOpenRanker?: () => void; onOpenExplorer?: (role?: string) => void; onOpenInterpreter?: () => void;
}) {
  const [presetId, setPresetId] = useState("lunar");
  const lunar = rank.presets.find((p) => p.id === presetId);
  const rows = (rank.rankings.find((r) => r.preset_id === presetId)?.rows ?? []).slice(0, 5);
  const listRef = useRef<HTMLOListElement>(null);
  useFlipList(listRef, rows.map((r) => r.investigation_id).join(","));
  const name = (id: string) => { const c = cards?.find((k) => k.psi_id === id); return c ? (c.acronym ?? c.name) : ""; };
  const answer = presets.answers.find((a): a is AnswerOk => a.kind === "answer" && a.cached);
  const refusal = presets.answers.find((a) => a.kind === "refusal");
  // Limits drawn = non-excluded points with a flow interval (ignition failures are not limits and are not drawn).
  const hasDot = ucurve.points.some((p) => !p.excluded_from_hero && p.branch === "quench" && !p.bound_below_calibration);
  const runs = new Set(ucurve.points.filter((p) => !p.excluded_from_hero && p.branch !== "ignition_failure" && p.stretch_at_limit_a_per_s?.hi != null).map((p) => p.run_id)).size;
  const plotted = ucurve.points.filter((p) => !p.excluded_from_hero && p.branch !== "ignition_failure" && p.stretch_at_limit_a_per_s?.hi != null).length;
  const link = "text-xs underline text-[var(--color-accent)]";
  const top = rows[0];
  const gap = top ? o2Gap(top.components.find((c) => c.name === "o2_fraction_overlap")?.reason, `${top.investigation_id} ${name(top.investigation_id)}`.trim()) : null;
  const lunarTop = rank.rankings.find((r) => r.preset_id === "lunar")?.rows[0];
  const lunarGap = lunarTop ? o2Gap(lunarTop.components.find((c) => c.name === "o2_fraction_overlap")?.reason, `${lunarTop.investigation_id} ${name(lunarTop.investigation_id)}`.trim()) : null;
  const lowest = (ucurve.minimum.lowest_limit_o2 as { value?: unknown } | null | undefined)?.value;
  const who = WHO_FOR.map((w) => ({ ...w, what: joined ? w.what.replace("{joined}", String(joined.joined)).replace("{total}", String(joined.total)) : w.what.replace(" ({joined} of {total} PSI-table runs matched to the NASA test report appendix)", "") }));
  return (
    <div data-testid="brief" className="grid gap-3 lg:grid-cols-[1.05fr_1fr]">
      <section data-testid="brief-why" className="lg:col-span-2 text-sm leading-snug">
        <p data-testid="brief-does" className="text-[15px] font-semibold">Flame Ledger summarizes {cards?.length ?? 24} NASA combustion studies (PSI), ranks them against a mission's air (a Moon base, say), and answers questions with cited sources.</p>
        {lunarGap && <p data-testid="brief-finding"><span className="font-semibold text-[var(--color-accent)]">Top-ranked for the Moon-base preset:</span> {lunarGap}</p>}
        <p><span className="font-semibold">Why it matters.</span> Moon-base air will likely be 30% oxygen or more, making materials much more flammable, and PSI
          has no partial-gravity combustion data yet (challenge text).</p>
        <p><span className="font-semibold">Where the evidence stops.</span> No solid-fuel card with a recorded O₂ range (BASS-II, SAFFIRE-I, -II) reaches the 34% preset;
          four gas and droplet cards do (ACME BRE, ACME Flame Design, FLEX (PSI-69, not FLEX-2), CFI-G).</p>
        <p><span className="font-semibold">One input to watch.</span> A published Moon-gravity estimate leans on a flame-updraft speed its own paper calls “not determined” (p. 10).</p>
        <ul className="mt-1 grid gap-x-4 text-xs text-[var(--color-mute)] lg:grid-cols-2" data-testid="brief-who">
          {who.map((w) => <li key={w.who}><span className="text-[var(--color-text,inherit)]">For a {w.who}:</span> {w.what}</li>)}
        </ul>
      </section>
      <div className="flex flex-col gap-3">
      <section data-testid="brief-hero-thumb" className={box}>
        <h2 className={h2}>Summarize · NASA's BASS-II flame tests, rebuilt run by run</h2>
        <PlaceholderBanner meta={ucurve.meta} />
        <p className="mb-1 text-xs">
          {cards?.length ?? 24} PSI combustion investigations, summarized from NASA's own records. One of them, BASS-II, is rebuilt from
          three NASA sources (the PSI table, the test report appendix and the fan calibration): {plotted} flame limits from {runs} ISS runs, each with its receipt.
        </p>
        <button onClick={onOpenHero} className="block w-full text-left" aria-label="Open the full rebuilt chart"><HeroThumb ucurve={ucurve} /></button>
        <p className="text-xs" data-testid="brief-chart-takeaway">Each mark is one flame limit from an ISS run; NASA's fitted boundary (dashed) bottoms out near 13.5% O₂.
          {lowest != null && ucurve.minimum.lowest_limit_run_id ? <> Lowest rebuilt limit: {String(lowest)}% O₂ (final chamber reading) at run {ucurve.minimum.lowest_limit_run_id}, reported as found, not tuned; its flow is only bounded, so it does not place the bottom of the U.</> : null}</p>
        <details className="mt-0.5 text-[11px] text-[var(--color-mute)]">
          <summary className="cursor-pointer underline">details: NASA's fit, the stretch bound, the legend</summary>
          <p className="text-xs text-[var(--color-text,inherit)]">{ucurve.minimum.finding ?? "Lowest limit not computed yet."}</p>
          <p>{hasDot ? "● extinction at low flow · " : ""}▲ blowoff · ◁ low-flow extinction, flow only bounded · dashed: TM Eq. 6.1 boundary fit (NASA's, not ours) · dotted: NASA report's stated minimum, ≈13.5% O₂; strip: a = 8–12 s⁻¹</p>
        </details>
        <p className="mt-1 text-[11px]"><button className={link} onClick={onOpenHero}>open the full chart and receipts</button> · <button className={link} onClick={() => onOpenExplorer?.()}>all 24 investigations</button></p>
      </section>
      <p data-testid="brief-not-supported" className="text-[11px] text-[var(--color-mute)]">{NOT_SUPPORTED}</p>
      <section data-testid="brief-earth" className="text-xs text-[var(--color-mute)]">
        <span className="text-[var(--color-text,inherit)]">{EARTH_TRANSFER.short}</span> (challenge text){" "}
        <details className="inline"><summary className="inline cursor-pointer underline">quote</summary>
          <span className="block">“{EARTH_TRANSFER.quote}” · {EARTH_TRANSFER.locator}</span></details>
        {" · "}Related PSI records, not the source of those technologies:{" "}
        <button className={link} onClick={() => onOpenExplorer?.("suppression")}>suppression (FLEX)</button> ·{" "}
        <button className={link} onClick={() => onOpenExplorer?.("detection")}>smoke detection (SAME, SAME-R)</button>
      </section>
      </div>

      <div className="flex flex-col gap-3">
        <section data-testid="brief-top5" className={box}>
          <h2 className={h2}>Rank · evidence most relevant to a mission atmosphere</h2>
          <PlaceholderBanner meta={rank.meta} />
          <div className="mb-1 flex flex-wrap gap-1" role="group" aria-label="Mission preset" data-testid="brief-preset-chips">
            {rank.presets.map((p) => (
              <button key={p.id} aria-pressed={p.id === presetId} onClick={() => setPresetId(p.id)}
                className={`rounded border px-1.5 text-[11px] ${p.id === presetId ? "border-[var(--color-accent)] text-[var(--color-accent)]" : "border-[var(--color-line)] text-[var(--color-mute)]"}`}>
                {p.label.replace(/ \(.*\)$/, "")}{p.status === "assumed" ? " [assumed]" : ""}</button>))}
          </div>
          {lunar && <p className="num mb-1 text-[11px] text-[var(--color-mute)]">{lunar.o2_pct}% O₂ at {lunar.pressure_psia} psia, {lunar.g} g · source: {lunar.source}</p>}
          {rows.length === 0 ? <p className="text-sm text-[var(--color-mute)]">No ranking yet.</p> : (
            <ol ref={listRef} className="space-y-1">
              {rows.map((r) => (
                <li key={r.investigation_id} data-flip-key={r.investigation_id} data-testid="brief-rank-row" className="relative -mx-1 grid grid-cols-[1fr_7rem_2.6rem] items-center gap-2 rounded px-1 text-xs">
                  <span className="truncate"><span className="num">{r.rank}. {r.investigation_id}</span> {name(r.investigation_id)}</span>
                  <span className="flex h-2.5 overflow-hidden rounded-sm bg-[var(--color-line)]" aria-hidden>
                    {COMPONENT_ORDER.map((k) => { const c = r.components.find((x) => x.name === k);
                      return c && !isNoEvidence(c) && c.contribution > 0
                        ? <span key={k} title={`${COMPONENT_LABEL[k]}: ${c.contribution.toFixed(3)}`} className="border-r-2 border-[var(--color-panel)] last:border-r-0" style={{ width: `${c.contribution * 100}%`, background: "var(--color-accent)" }} /> : null; })}
                  </span>
                  <span className="num text-right" data-testid="brief-rank-score">{r.score.toFixed(2)}</span>
                </li>))}
            </ol>)}
          {gap && <p className="mt-1 text-xs" data-testid="brief-gap">{gap}{top?.investigation_id === "PSI-25" && lunar ? <span className="text-[var(--color-mute)]"> O₂ by volume only: the BASS-II report computes at 1 atm (TM p. 11); this preset is {lunar.pressure_psia} psia.</span> : null}</p>}
          <p className="mt-1 text-[11px] text-[var(--color-mute)]">Score = Σ weight × raw evidence match; weights are our choice and adjustable. Relevance of evidence, not a hazard rating.{" "}
            <button className={link} onClick={onOpenRanker}>breakdown and other missions</button></p>
        </section>

        <section data-testid="brief-answer" className={box}>
          <h2 className={h2}>Interpret · a cited answer</h2>
          <PlaceholderBanner meta={presets.meta} />
          {answer ? (
            <div className="text-xs">
              <div className="text-[11px] text-[var(--color-mute)]">{answer.question} · cached</div>
              {answer.sentences.slice(0, BRIEF_SENTENCES).map((s, i) => (
                <span key={i}>{s.text} {citationGroups(answer).marks(s.citation_ids).map((c) => <sup key={c} className="num text-[var(--color-accent)]">[{citationGroups(answer).num(c)}]</sup>)} </span>))}
              {(answer.not_in_sources ?? []).map((x) => <span key={x} data-testid="brief-not-in" className="block text-[var(--color-mute)]">{x[0].toUpperCase() + x.slice(1)}: {NOT_IN}</span>)}
              <button className={`${link} mt-1 block`} onClick={onOpenInterpreter}>
                {answer.sentences.length > BRIEF_SENTENCES ? `full answer (${answer.sentences.length} cited sentences), sources and receipts` : "sources and receipts"}; ask your own question</button>
            </div>
          ) : (
            <p className="text-xs text-[var(--color-mute)]" data-testid="brief-answer-pending">
              {refusal && "text" in refusal ? <span className="block">What it says when the sources are silent: <q className="text-[var(--color-text,inherit)]">{String(refusal.text)}</q></span> : null}
              Pending: the interpreter is not live yet. When it is, every sentence it writes carries a citation to an indexed NASA source, or it refuses.
            </p>)}
        </section>

        <section data-testid="brief-blindspot" className={box}>
          <h2 className={h2}>One input its own paper calls “not determined”</h2>
          <BlindSpot sensitivity={sensitivity} onOpenHero={onOpenHero} />
        </section>
      </div>

    </div>
  );
}
