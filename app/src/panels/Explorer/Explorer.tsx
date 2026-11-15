import { useMemo, useState } from "react";
import MiniSearch from "minisearch";
import type { Card, CardsFile, RangeValue, Receipt } from "../../types/generated";
import { Panel } from "../../components/Panel";
import { cardReceipts, excerptReceipt, fmtRange, rangeReceipt } from "../../lib/cardReceipts";
import { citationReceipt } from "../../lib/interpReceipts";

const COND: [keyof Card["conditions"], string][] = [["o2", "O₂"], ["pressure", "Pressure"], ["airflow", "Airflow"], ["gravity", "Gravity"]];
/** Mechanisms the PSI record names in its own words (keyword match; the sentence is the evidence). */
export const MECH_LABEL: Record<string, string> = {
  radiative_loss: "radiation", buoyancy: "buoyancy", low_velocity_flow: "forced / low-velocity flow", extinction: "extinction",
  soot: "soot", cool_flames: "cool flames", strain_residence: "strain / residence time",
};
const PHASE_LABEL: Record<string, string> = { solid: "solid", droplet: "droplet", aerosol: "aerosol", gas: "gas", gas_emulator: "gas emulator", unknown: "unclassified" };

/** Search index over the card text the PSI record itself supplies (no generated text is indexed). */
export function buildIndex(cards: Card[]) {
  const ms = new MiniSearch<{ id: string; title: string; body: string }>({
    fields: ["title", "body"], storeFields: ["id"],
    searchOptions: { prefix: true, fuzzy: 0.15, boost: { title: 3 }, combineWith: "AND" },
  });
  ms.addAll(cards.map((c) => ({
    id: c.id,
    title: `${c.psi_id} ${c.acronym ?? ""} ${c.name}`,
    body: [c.hardware, c.platform, c.sub_area, ...(c.fuels ?? []), c.fuel_phase, ...(c.fire_safety_role ?? []),
      c.objectives?.text, c.approach?.text, c.hypothesis?.text].filter(Boolean).join(" "),
  })));
  return ms;
}

export function searchCards(ms: ReturnType<typeof buildIndex>, cards: Card[], q: string): Card[] {
  if (!q.trim()) return cards;
  const hit = new Set(ms.search(q).map((r) => String(r.id)));
  return cards.filter((c) => hit.has(c.id));
}

const fuelList = (c: Card, n = 4) => {
  const f = c.fuels ?? [];
  return f.length <= n ? f.join(", ") : `${f.slice(0, n).join(", ")} +${f.length - n} more`;
};

function CondCell({ card, k, r, onSelect }: { card: Card; k: string; r: RangeValue; onSelect?: Props["onSelect"] }) {
  // PSI states "Microgravity Investigation"; the card normalises that to 0 g. Show it as µg, not as a measured 0.
  const v = k === "gravity" && r?.lo === 0 && (r.hi ?? 0) === 0 ? "µg" : fmtRange(r);
  if (!v) return <span className="text-[var(--color-mute)]" title={r?.null_reason ?? "not stated"}>—</span>;
  return <button className="num underline decoration-dotted underline-offset-2" title="show source"
    onClick={() => onSelect?.(`${card.psi_id} · ${k}`, [rangeReceipt(card, k, r)])}>{v}</button>;
}

type Props = { file: CardsFile; onSelect?: (title: string, receipts: Receipt[]) => void; initialRole?: string | null };

/**
 * Summarize: the PSI combustion investigation cards. Search and filters run over PSI's own text; every condition
 * value opens its source cell; null values say why. No AI-written summary is shown until one exists with citations.
 */
export function Explorer({ file, onSelect, initialRole = null }: Props) {
  const [q, setQ] = useState("");
  const [role, setRole] = useState<string | null>(initialRole);
  const [phase, setPhase] = useState<string | null>(null);
  const [mech, setMech] = useState<string | null>(null);
  const [cmp, setCmp] = useState<string[]>([]);
  const ms = useMemo(() => buildIndex(file.cards), [file.cards]);
  const roles = useMemo(() => [...new Set(file.cards.flatMap((c) => c.fire_safety_role ?? []))].sort(), [file.cards]);
  const phases = useMemo(() => [...new Set(file.cards.map((c) => c.fuel_phase))].sort(), [file.cards]);
  // mechanism -> the fuel phases of the investigations whose PSI text names it (the cross-phase link, Gate 2)
  const mechs = useMemo(() => Object.keys(MECH_LABEL).map((k) => {
    const cs = file.cards.filter((c) => (c.mechanisms ?? []).some((m) => m.mechanism === k));
    return { k, n: cs.length, phases: [...new Set(cs.map((c) => c.fuel_phase))].filter((p) => p !== "unknown").sort() };
  }).filter((m) => m.n > 0), [file.cards]);
  const shown = searchCards(ms, file.cards, q).filter((c) =>
    (!role || (c.fire_safety_role ?? []).includes(role as never)) && (!phase || c.fuel_phase === phase) &&
    (!mech || (c.mechanisms ?? []).some((m) => m.mechanism === mech)));
  const compared = cmp.map((id) => file.cards.find((c) => c.id === id)).filter((c): c is Card => !!c);
  const chip = (on: boolean) => `rounded border px-2 py-0.5 text-[11px] ${on ? "border-[var(--color-accent)] text-[var(--color-accent)]" : "border-[var(--color-line)]"}`;

  return (
    <Panel testId="panel-explorer" title={`Explorer · ${file.cards.length} PSI combustion investigations`} meta={file.meta}
      empty={file.cards.length === 0} emptyText="No investigation cards yet.">
      <div className="mb-2 flex flex-wrap items-center gap-2">
        <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search: BASS-II, droplet, PMMA, smoke…"
          aria-label="Search investigations"
          className="w-full rounded border border-[var(--color-line)] bg-transparent px-2 py-1 text-sm sm:w-72" />
        <span className="text-[11px] text-[var(--color-mute)]">role:</span>
        {roles.map((r) => <button key={r} className={chip(role === r)} aria-pressed={role === r} onClick={() => setRole(role === r ? null : r)}>{r}</button>)}
        <span className="text-[11px] text-[var(--color-mute)]">fuel:</span>
        {phases.map((p) => <button key={p} className={chip(phase === p)} aria-pressed={phase === p} onClick={() => setPhase(phase === p ? null : p)}>{PHASE_LABEL[p] ?? p}</button>)}
      </div>
      <div className="mb-2 flex flex-wrap items-center gap-2" data-testid="explorer-mechanisms">
        <span className="text-[11px] text-[var(--color-mute)]">mechanisms mentioned in PSI's own words:</span>
        {mechs.map((m) => (
          <button key={m.k} className={chip(mech === m.k)} aria-pressed={mech === m.k} onClick={() => setMech(mech === m.k ? null : m.k)}
            title={`${m.n} investigations across ${m.phases.map((p) => PHASE_LABEL[p] ?? p).join(", ")} fuels`}>
            {MECH_LABEL[m.k]} <span className="num text-[var(--color-mute)]">{m.n}</span></button>))}
      </div>
      {mech && (() => { const m = mechs.find((x) => x.k === mech)!; return (
        <p className="mb-2 text-[11px]" data-testid="explorer-mech-link">
          <span className="font-medium">{MECH_LABEL[mech]}</span> links {m.n} investigations across {m.phases.length} fuel phase{m.phases.length === 1 ? "" : "s"} ({m.phases.map((p) => PHASE_LABEL[p] ?? p).join(", ")}).
          {" "}Each card shows the sentence where its PSI record names it. A keyword match on PSI text, not a regime classification.</p>); })()}
      <p className="mb-2 text-[11px] text-[var(--color-mute)]" data-testid="explorer-count">
        {shown.length} of {file.cards.length} shown · roles are stated by the challenge text or PSI's own wording; blank means neither states one · tick up to 3 to compare
      </p>

      {compared.length > 0 && (
        <div className="mb-3 overflow-x-auto rounded border border-[var(--color-line)] p-2" data-testid="explorer-compare">
          <table className="w-full text-xs">
            <thead><tr><th className="text-left text-[var(--color-mute)]">Compare</th>
              {compared.map((c) => <th key={c.id} className="text-left">{c.acronym ?? c.psi_id}</th>)}</tr></thead>
            <tbody>
              <tr><td className="text-[var(--color-mute)]">Platform</td>{compared.map((c) => <td key={c.id}>{c.platform ?? "—"}</td>)}</tr>
              <tr><td className="text-[var(--color-mute)]">Fuels</td>{compared.map((c) => <td key={c.id}>{fuelList(c, 6) || "—"}</td>)}</tr>
              {COND.map(([k, label]) => (
                <tr key={k}><td className="text-[var(--color-mute)]">{label}</td>
                  {compared.map((c) => <td key={c.id}><CondCell card={c} k={k} r={c.conditions[k]} onSelect={onSelect} /></td>)}</tr>))}
              <tr><td className="text-[var(--color-mute)]">Table rows</td>{compared.map((c) => <td key={c.id} className="num">{c.n_tests ?? "—"}</td>)}</tr>
            </tbody>
          </table>
        </div>
      )}

      <ul className="grid gap-2 sm:grid-cols-2 xl:grid-cols-3">
        {shown.map((c) => {
          const nulls = (c.flags ?? []).filter((f) => f.startsWith("null:"));
          return (
            <li key={c.id} data-testid="card" className="flex flex-col gap-1 rounded border border-[var(--color-line)] p-2 text-sm">
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <div className="num text-[11px] text-[var(--color-mute)]">{c.psi_id} · {c.platform ?? "platform not stated"}</div>
                  <div className="font-medium">{c.acronym ?? c.name}</div>
                  {c.acronym && <div className="text-[11px] text-[var(--color-mute)]">{c.name}</div>}
                </div>
                <label className="shrink-0 text-[10px] text-[var(--color-mute)]">
                  <input type="checkbox" checked={cmp.includes(c.id)} disabled={!cmp.includes(c.id) && cmp.length >= 3}
                    onChange={() => setCmp(cmp.includes(c.id) ? cmp.filter((x) => x !== c.id) : [...cmp, c.id])} /> compare</label>
              </div>
              <div className="text-[11px]">{c.sub_area ?? ""}{(c.fuels ?? []).length ? ` · ${fuelList(c)}` : ""}
                {c.fire_safety_role?.length ? <span className="text-[var(--color-accent)]"> · {c.fire_safety_role.join(", ")}</span> : null}</div>
              <dl className="grid grid-cols-[auto_1fr] gap-x-2 text-[11px]">
                {COND.map(([k, label]) => (
                  <div key={k} className="contents"><dt className="text-[var(--color-mute)]">{label}</dt>
                    <dd><CondCell card={c} k={k} r={c.conditions[k]} onSelect={onSelect} /></dd></div>))}
                <dt className="text-[var(--color-mute)]">Table rows</dt><dd className="num">{c.n_tests ?? <span className="text-[var(--color-mute)]">—</span>}</dd>
              </dl>
              {(c.mechanisms ?? []).length > 0 && (
                <div className="flex flex-wrap gap-1 text-[10px]" data-testid="card-mechanisms">
                  {c.mechanisms!.map((m) => (
                    <button key={m.mechanism} title={`“${m.quote.text}”`}
                      className={`rounded border px-1 ${mech === m.mechanism ? "border-[var(--color-accent)] text-[var(--color-accent)]" : "border-[var(--color-line)] text-[var(--color-mute)]"}`}
                      onClick={() => onSelect?.(`${c.psi_id} · names ${MECH_LABEL[m.mechanism] ?? m.mechanism}`, [excerptReceipt(c, `mechanism: ${MECH_LABEL[m.mechanism] ?? m.mechanism} (${m.field})`, m.quote)])}>
                      {MECH_LABEL[m.mechanism] ?? m.mechanism}</button>))}
                </div>)}
              {(c.summary ?? []).length > 0 && (
                <div className="rounded border border-dashed border-[var(--color-line)] p-1.5 text-[11px]" data-testid="card-summary">
                  <div className="mb-0.5 text-[10px] text-[var(--color-mute)]">AI summary · Claude, cited only to this PSI record (each mark opens its quote)</div>
                  {c.summary!.map((s, i) => (
                    <span key={i}>{s.text}{s.citation_ids.map((id) => {
                      const n = (c.summary_citations ?? []).findIndex((x) => x.id === id);
                      const cit = (c.summary_citations ?? [])[n];
                      return cit ? <button key={id} data-testid="summary-cite" className="num ml-0.5 align-super text-[9px] text-[var(--color-accent)] underline"
                        title={`“${cit.cited_text ?? ""}”`}
                        onClick={() => onSelect?.(`${c.psi_id} · AI summary citation ${n + 1}`, [citationReceipt(cit)])}>{n + 1}</button> : null;
                    })}{" "}</span>))}
                </div>)}
              {c.objectives && (
                <p className="line-clamp-3 text-[11px] text-[var(--color-mute)]">
                  “{c.objectives.text}” <button className="underline" onClick={() => onSelect?.(`${c.psi_id} · objectives`, [excerptReceipt(c, "objectives", c.objectives!)])}>source</button>
                </p>)}
              <div className="mt-auto flex flex-wrap gap-x-3 text-[11px]">
                <a href={c.source_url} target="_blank" rel="noreferrer" className="underline">PSI record ↗</a>
                {c.doi && <a href={`https://doi.org/${c.doi}`} target="_blank" rel="noreferrer" className="underline">data DOI ↗</a>}
                <button className="underline" onClick={() => onSelect?.(`${c.psi_id} · all sources`, cardReceipts(c))}>all sources</button>
                {nulls.length > 0 && <details className="w-full text-[10px] text-[var(--color-mute)]"><summary>{nulls.length} empty field(s), and why</summary>
                  <ul>{nulls.map((f) => <li key={f}>{f.replace(/^null:/, "")}</li>)}</ul></details>}
              </div>
            </li>
          );
        })}
      </ul>
      {shown.length === 0 && <p className="text-sm text-[var(--color-mute)]">No investigation matches. Clear the search or filters.</p>}
    </Panel>
  );
}
