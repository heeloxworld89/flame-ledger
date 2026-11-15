import { useEffect, useState } from "react";
import { DATA_FILES, NOT_SUPPORTED, REFUSAL } from "./lib/contract";
import { CARD_LIMITS } from "./lib/cardReceipts";
import { SENSITIVITY_LIMITS } from "./lib/heroReceipts";
import { useData } from "./lib/data";
import { WithData } from "./components/Panel";
import type {
  AccuracyReport, AnomaliesFile, CardsFile, CompensationFile, PresetAnswersFile, RankFile, Receipt as ReceiptT, SensitivityFile, UCurveFile,
} from "./types/generated";
import { AccuracyBadge, GOLD_PROVENANCE } from "./panels/AccuracyBadge/AccuracyBadge";
import { Brief } from "./panels/Brief/Brief";
import { Hero } from "./panels/Hero/Hero";
import { Explorer } from "./panels/Explorer/Explorer";
import { Ranker } from "./panels/Ranker/Ranker";
import { Interpreter } from "./panels/Interpreter/Interpreter";
import { INTERP_LIMITS } from "./lib/interpReceipts";
import { Receipt } from "./panels/Receipt/Receipt";
import { pointReceipts } from "./lib/receipts";

// Brief is the default landing view (DECISION.md MVP, Gate 1).
const TABS = ["Brief", "Rebuild", "Explorer", "Ranker", "Interpreter"] as const;
type Tab = (typeof TABS)[number];

export default function App() {
  const [tab, setTab] = useState<Tab>("Brief");
  const [explorerRole, setExplorerRole] = useState<string | null>(null);
  // Paint the text-heavy Brief once the self-hosted fonts are in, so a font swap cannot re-wrap it on screen (CLS).
  // fonts.status reads "loaded" before any face is requested, so load the Brief's faces explicitly (1.5 s fallback).
  const [fontsReady, setFontsReady] = useState(() => typeof document === "undefined" || !document.fonts?.load);
  useEffect(() => {
    if (fontsReady) return;
    const faces = ['400 16px "IBM Plex Sans"', '600 16px "IBM Plex Sans"', '400 16px "IBM Plex Mono"'];
    const done = () => setFontsReady(true);
    const timer = setTimeout(done, 1500);
    void Promise.all(faces.map((f) => document.fonts.load(f))).then(done, done).finally(() => clearTimeout(timer));
  }, [fontsReady]);
  const [receipts, setReceipts] = useState<{ title: string; items: ReceiptT[]; limits?: string[] } | null>(null);
  const anomalies = useData<AnomaliesFile>(DATA_FILES.anomalies);
  const accuracy = useData<AccuracyReport>(DATA_FILES.accuracy);
  const ucurve = useData<UCurveFile>(DATA_FILES.ucurve);
  const sensitivity = useData<SensitivityFile>(DATA_FILES.sensitivity);
  const compensation = useData<CompensationFile>(DATA_FILES.compensation);
  const cards = useData<CardsFile>(DATA_FILES.investigations);
  const rank = useData<RankFile>(DATA_FILES.rank);
  const presets = useData<PresetAnswersFile>(DATA_FILES.presets);

  return (
    <div className="mx-auto max-w-[1400px] px-4 py-3 min-[1700px]:max-w-[1640px]">
      <header className="mb-3 flex flex-wrap items-start justify-between gap-2 border-b border-[var(--color-line)] pb-2 xl:flex-nowrap">
        <div className="min-w-0 xl:max-w-[34rem]">
          <h1 className="text-lg font-semibold leading-tight">Flame Ledger <span className="text-sm font-normal text-[var(--color-mute)]">· Space fire evidence, ranked for Moon-base air</span></h1>
          <div className="text-xs text-[var(--color-mute)]">Data: NASA Physical Sciences Informatics (PSI). Independent student project; not affiliated with or endorsed by NASA.</div>
        </div>
        {/* Reserve the badge's height so the page does not jump when accuracy.json arrives (CLS). */}
        <div className="min-h-[96px] w-full sm:min-h-[66px] lg:min-h-[52px] xl:min-h-[52px] min-[1700px]:min-h-[60px] xl:w-auto">
          <WithData value={accuracy}>{(a) => <AccuracyBadge report={a} />}</WithData></div>
      </header>
      <nav className="mb-3 flex flex-wrap gap-1" role="tablist" aria-label="Sections">
        {TABS.map((t) => (
          <button key={t} role="tab" aria-selected={t === tab} onClick={() => { setTab(t); setReceipts(null); }}
            className={`rounded px-3 py-1 text-sm ${t === tab ? "bg-[var(--color-accent)] text-black" : "border border-[var(--color-line)]"}`}>{t}</button>
        ))}
      </nav>
      <div className={`grid gap-3 ${tab === "Brief" ? "" : "lg:grid-cols-[1fr_320px]"}`}>
        {/* Reserve a screen of height so blocks below (downloads) never sit in view while data loads (CLS). */}
        <main className="min-h-[100vh]">
          {tab === "Brief" && fontsReady && (
            <WithData value={rank}>{(r) => (
              <WithData value={presets}>{(p) => (
                <WithData value={ucurve}>{(u) => (
                  <WithData value={accuracy}>{(a) => (<WithData value={sensitivity}>{() => (<WithData value={cards}>{() => (
                    <Brief rank={r} presets={p} ucurve={u} accuracy={a} joined={a.join?.joined != null ? { joined: a.join.joined, total: a.join.joined + (a.join.unmatched?.length ?? 0) } : undefined} cards={cards.state === "ready" ? cards.data.cards : undefined}
                      sensitivity={sensitivity.state === "ready" ? sensitivity.data : undefined}
                      onOpenHero={() => setTab("Rebuild")} onOpenRanker={() => setTab("Ranker")} onOpenExplorer={(r?: string) => { setExplorerRole(r ?? null); setTab("Explorer"); }}
                      onOpenInterpreter={() => setTab("Interpreter")} />
                  )}</WithData>)}</WithData>)}</WithData>
                )}</WithData>
              )}</WithData>
            )}</WithData>
          )}
          {tab === "Rebuild" && (
            <WithData value={ucurve}>{(u) => (
              <WithData value={sensitivity}>{(s) => (
                <WithData value={compensation}>{(c) => <Hero ucurve={u} sensitivity={s} compensation={c} onSelect={(id) => {
                  const p = u.points.find((q) => q.point_id === id);
                  if (p) setReceipts({ title: p.run_id, items: pointReceipts(p, anomalies.state === "ready" ? anomalies.data.anomalies : []) });
                }} onReceipts={(title, items) => setReceipts({ title, items, limits: SENSITIVITY_LIMITS })} />}</WithData>
              )}</WithData>
            )}</WithData>
          )}
          {tab === "Explorer" && <WithData value={cards}>{(f) => <Explorer key={explorerRole ?? "all"} initialRole={explorerRole} file={f} onSelect={(title, items) => setReceipts({ title, items, limits: CARD_LIMITS })} />}</WithData>}
          {tab === "Ranker" && <WithData value={rank}>{(f) => <Ranker file={f} cards={cards.state === "ready" ? cards.data.cards : undefined} onSelect={(title, items) => setReceipts({ title, items })} />}</WithData>}
          {tab === "Interpreter" && <WithData value={presets}>{(f) => <Interpreter presets={f} onSelect={(title, items) => setReceipts({ title, items, limits: INTERP_LIMITS })} />}</WithData>}
        </main>
        {tab !== "Brief" && <Receipt receipts={receipts?.items ?? []} title={receipts?.title} limits={receipts?.limits} onClose={() => setReceipts(null)} />}
      </div>
      {tab !== "Brief" && <footer data-testid="not-supported" className="mt-4 border-t border-[var(--color-line)] pt-2 text-[11px] text-[var(--color-mute)]">{NOT_SUPPORTED}</footer>}
      <p data-testid="downloads" className="mt-2 text-[11px] text-[var(--color-mute)]">
        Data: {[["records.json", "BASS-II rebuilt records"], ["anomalies.json", "anomaly log"], ["accuracy.json", "accuracy report"], ["investigations.json", "24 investigation cards"]]
          .map(([f, label], i) => <span key={f}>{i ? " · " : ""}<a className="underline" href={`/data/${f}`} download>{label}</a></span>)}
        {accuracy.state === "ready" && accuracy.data.meta.placeholder ? " · gold-30 labels: published once locked" : (
          <> · <a className="underline" href="/data/gold/gold30_blind_v1.csv" download>reference labels (CSV)</a>{" "}
            <a className="underline" href="/data/gold/adjudication.json" download>and adjudication</a>
            <span> ({GOLD_PROVENANCE})</span></>)}
      </p>
      <details data-testid="about" className="mt-1 text-[11px] text-[var(--color-mute)]">
        <summary className="cursor-pointer underline">About and credits</summary>
        <div className="mt-1 max-w-[110ch] space-y-1">
          <p>Built by Rokib Al Dhin Raadh (Dhaka) for NASA Space Apps 2026, challenge “Flame in Freefall”. Independent student project; not affiliated with or endorsed by NASA.</p>
          <p>Product AI: Claude writes the Interpreter's answers (Claude Sonnet 5.5 live; cached answers name their model) and the 24 card summaries (Claude Opus 5.5). A sentence stays only if every quote it cites is found verbatim in its source; what the sources cannot answer gets “{REFUSAL}”</p>
          <p data-testid="si-disclosure">SI disclosure: code written with AI coding assistance; the 30-run reference labels were drafted by AI from source text and reviewed by the author; the film's narration voice is AI-generated (ElevenLabs).</p>
          <p>Prior work: the provenance hash chain is derived from the author's ormas-monitor (Apache-2.0; see NOTICE). Open source: React, Vite, Tailwind CSS, Plotly.js, MiniSearch (MIT); IBM Plex (OFL-1.1); Anthropic TypeScript SDK (Apache-2.0).</p>
          <p>Data: NASA Physical Sciences Informatics (psi.nasa.gov) and NASA Technical Reports Server papers, each cited where it is used.</p>
        </div>
      </details>
    </div>
  );
}
