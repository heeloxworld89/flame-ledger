import { Fragment, useMemo, useState } from "react";
import type { Card, RankFile, RankRow, Receipt, ScoreComponent } from "../../types/generated";
import { Panel } from "../../components/Panel";
import { rangeReceipt } from "../../lib/cardReceipts";
import { COMPONENT_LABEL } from "../../lib/labels";

/**
 * Rank: deterministic mission ranking with the score breakdown visible (M-UI-RANKER).
 * The pipeline (pipeline/ranker/rank.py) computes every `raw` value; this panel only re-multiplies weight x raw when
 * the user moves a slider and re-sorts. It never recomputes raw. Components whose reason starts with NO_EVIDENCE are
 * shown as "no evidence" (the card has nothing to score), not as a measured zero. O2 fraction and total pressure are
 * separate components; pO2 is a derived display value only.
 */

/** Mirrors pipeline/ranker/rank.py NO_EVIDENCE: the reason prefix for a null card field (scored 0, not imputed). */
export const NO_EVIDENCE = "No evidence on the card";

export const COMPONENT_ORDER: ScoreComponent["name"][] = [
  "o2_fraction_overlap", "total_pressure_overlap", "fuel_class_match", "flow_regime_match", "fire_safety_role", "gravity_relevance",
];

export const BAR_COLOR: Record<ScoreComponent["name"], string> = {
  o2_fraction_overlap: "#e69f00", total_pressure_overlap: "#56b4e9", fuel_class_match: "#009e73",
  flow_regime_match: "#cc79a7", fire_safety_role: "#0072b2", gravity_relevance: "#d55e00",
};

export const isNoEvidence = (c: ScoreComponent) => c.reason.startsWith(NO_EVIDENCE);

const psiNum = (id: string) => Number(id.split("-")[1] ?? 0);

export type Reranked = { row: RankRow; rank: number; score: number; contributions: Record<string, number> };

/** Re-score with user weights: contribution = weight x published raw, score = sum, ties by PSI number. Pure. */
export function rerank(rows: RankRow[], weights: Record<string, number>): Reranked[] {
  const out = rows.map((row) => {
    const contributions: Record<string, number> = {};
    let score = 0;
    for (const c of row.components) {
      const v = (weights[c.name] ?? 0) * c.raw;
      contributions[c.name] = v;
      score += v;
    }
    return { row, rank: 0, score, contributions };
  });
  out.sort((a, b) => (Math.abs(b.score - a.score) > 1e-12 ? b.score - a.score : psiNum(a.row.investigation_id) - psiNum(b.row.investigation_id)));
  out.forEach((r, i) => { r.rank = i + 1; });
  return out;
}

/** Receipts for every card field one component read. Card conditions carry Provenance; the curated fields
 * (fuel_phase, fire_safety_role) carry their basis locator + quote in card.flags, shown verbatim. */
export function componentReceipts(card: Card, c: ScoreComponent): Receipt[] {
  const out: Receipt[] = [];
  const flagReceipt = (field: string, prefix: string, value: string) => {
    const f = card.flags.find((x) => x.startsWith(prefix));
    if (f) out.push({ record_id: card.id, field, value, unit: null, prov: [], transform: `card flag: ${f}`, confidence: null, anomalies: [] });
  };
  for (const field of c.card_fields) {
    const m = /^conditions\.(o2|pressure|airflow|gravity)$/.exec(field);
    if (m) {
      const k = m[1] as keyof Card["conditions"];
      out.push(rangeReceipt(card, field, card.conditions[k]));
      continue;
    }
    const fm = /^flags\[(.+)\]$/.exec(field);
    if (fm) {
      const key = fm[1];
      flagReceipt(field, key.includes(":") ? key : `${key}:`, key);
      continue;
    }
    if (field === "fuel_phase") out.push({ record_id: card.id, field, value: card.fuel_phase, unit: null, prov: [], transform: null, confidence: null, anomalies: [] });
    if (field === "fire_safety_role") out.push({ record_id: card.id, field, value: card.fire_safety_role.join(", ") || "none recorded", unit: null, prov: [], transform: null, confidence: null, anomalies: [] });
  }
  return out;
}

type Props = { file: RankFile; cards?: Card[]; onSelect?: (title: string, receipts: Receipt[]) => void };

export function Ranker({ file, cards, onSelect }: Props) {
  const [presetId, setPresetId] = useState(file.presets[0]?.id ?? "iss");
  const [weights, setWeights] = useState<Record<string, number>>({ ...file.default_weights });
  const [open, setOpen] = useState<string | null>(null);
  const preset = file.presets.find((p) => p.id === presetId);
  const ranking = file.rankings.find((r) => r.preset_id === presetId);
  // Presets whose ranking is identical (same order, same scores) say so: nothing in PSI separates them.
  const sig = (id: string) => JSON.stringify(file.rankings.find((r) => r.preset_id === id)?.rows.map((x) => [x.investigation_id, x.score.toFixed(4)]));
  const twinPresets = file.presets.filter((p) => p.id !== presetId && sig(p.id) === sig(presetId));
  const twins = twinPresets.map((p) => p.label);
  const gs = [...new Set([file.presets.find((p) => p.id === presetId)?.g, ...twinPresets.map((p) => p.g)].filter((g) => g != null))].sort();
  const rows = useMemo(() => rerank(ranking?.rows ?? [], weights), [ranking, weights]);
  const byId = useMemo(() => new Map((cards ?? []).map((c) => [c.psi_id, c])), [cards]);
  const maxScore = Math.max(1e-9, ...rows.map((r) => r.score));
  const weightSum = Object.values(weights).reduce((a, b) => a + b, 0);
  const isDefault = COMPONENT_ORDER.every((k) => Math.abs((weights[k] ?? 0) - (file.default_weights[k] ?? 0)) < 1e-12);
  const nullCount = (ranking?.rows ?? []).reduce((n, r) => n + r.components.filter(isNoEvidence).length, 0);

  return (
    <Panel testId="panel-ranker" title="Ranker · evidence relevance to a mission" meta={file.meta} empty={false} emptyText=""
      footer={<p className="mt-2 text-[10px] text-[var(--color-mute)]">
        Ranks how relevant each investigation's evidence is to the chosen crew environment. It is not a hazard rating and
        says nothing about whether a material is acceptable. Score = Σ weight × raw; raw values come from the pipeline
        (pipeline/ranker/rank.py), each reading named card fields. Ties: {ranking?.tie_break ?? "score desc, then PSI number asc"}.
      </p>}>
      <div className="mb-2 flex flex-wrap gap-1" role="tablist" aria-label="Mission preset">
        {file.presets.map((p) => (
          <button key={p.id} role="tab" aria-selected={p.id === presetId} onClick={() => { setPresetId(p.id); setOpen(null); }}
            className={`rounded border px-2 py-0.5 text-xs ${p.id === presetId ? "border-[var(--color-accent)] text-[var(--color-accent)]" : "border-[var(--color-line)]"}`}>
            {p.label}{p.status !== "sourced" ? ` [${p.status === "assumed" ? "assumed" : "source pending"}]` : ""}
          </button>
        ))}
      </div>
      {preset && (
        <div className="mb-2 text-xs">
          <p className="num text-[var(--color-mute)]">
            {preset.o2_pct}% O2 · {preset.pressure_psia} psia total · pO2 {preset.po2_psia_derived} psia (derived, not scored) ·{" "}
            {preset.g === 0 ? `µg, ${preset.microgravity_flow === "forced_flow" ? "forced flow" : "quiescent"}` : `${preset.g} g`}
          </p>
          <p data-testid="preset-source" className={preset.status === "sourced" ? "text-[var(--color-mute)]" : "text-[var(--color-warn)]"}>
            {preset.status === "sourced" ? "Sourced: " : preset.status === "assumed" ? "Assumed, not sourced: " : "Source pending: "}
            {preset.source}{preset.note ? ` · ${preset.note}` : ""}
          </p>
          {twins.length > 0 && <p data-testid="preset-twins" className="text-[var(--color-mute)]">
            Ranks identically to {twins.join(" and ")}: the atmospheres match{gs.length > 1 ? ` and PSI holds no partial-gravity flame data, so ${gs.join(" g and ")} g cannot be told apart here` : " and so does the gravity level"}.</p>}
        </div>
      )}

      <fieldset className="mb-3 rounded border border-[var(--color-line)] p-2" data-testid="weights">
        <legend className="px-1 text-[10px] uppercase text-[var(--color-mute)]">Weights · our choice, adjustable</legend>
        <div className="grid gap-x-4 gap-y-1 sm:grid-cols-2 lg:grid-cols-3">
          {COMPONENT_ORDER.map((k) => (
            <label key={k} className="flex items-center gap-2 text-xs">
              <span className="inline-block h-2 w-2 shrink-0 rounded-sm" style={{ background: BAR_COLOR[k] }} />
              <span className="w-28 shrink-0">{COMPONENT_LABEL[k]}</span>
              <input type="range" min={0} max={1} step={0.05} value={weights[k] ?? 0} aria-label={`weight ${COMPONENT_LABEL[k]}`}
                onChange={(e) => setWeights((w) => ({ ...w, [k]: Number(e.target.value) }))} className="min-w-0 flex-1" />
              <span className="num w-9 text-right">{(weights[k] ?? 0).toFixed(2)}</span>
            </label>
          ))}
        </div>
        <div className="mt-1 flex flex-wrap items-center gap-2 text-[10px] text-[var(--color-mute)]">
          <span className="num">Σ weights = {weightSum.toFixed(2)}</span>
          <span>{isDefault ? "Default: equal shares (O2 and pressure split the atmosphere share). A design choice, not a sourced value." : "Custom weights (raw values unchanged)."}</span>
          {!isDefault && <button className="underline" onClick={() => setWeights({ ...file.default_weights })}>reset</button>}
        </div>
      </fieldset>

      {rows.length === 0 ? (
        <p className="text-sm text-[var(--color-mute)]">No ranking yet.</p>
      ) : (
        <>
          <p className="mb-1 text-[10px] text-[var(--color-mute)]">
            Hatched cells = no evidence on the card ({nullCount} of {(ranking?.rows.length ?? 0) * COMPONENT_ORDER.length} terms
            for this preset): scored 0, never imputed, and not a sign of low risk. Click a row for its breakdown and sources.
          </p>
          <table className="w-full text-xs" data-testid="rank-table">
            <thead className="text-left text-[10px] uppercase text-[var(--color-mute)]">
              <tr><th className="w-8">#</th><th>Investigation</th><th className="w-[40%]">Contributions (weight × raw)</th><th className="w-14 text-right">Score</th></tr>
            </thead>
            <tbody>
              {rows.map((r) => {
                const card = byId.get(r.row.investigation_id);
                const isOpen = open === r.row.investigation_id;
                return (
                  <Fragment key={r.row.investigation_id}>
                    <tr data-testid="rank-row" data-id={r.row.investigation_id} className="cursor-pointer border-t border-[var(--color-line)] hover:bg-white/5"
                      onClick={() => setOpen(isOpen ? null : r.row.investigation_id)} aria-expanded={isOpen}>
                      <td className="num py-1">{r.rank}</td>
                      <td className="py-1"><span className="num">{r.row.investigation_id}</span>{card ? ` · ${card.acronym ?? card.name}` : ""}</td>
                      <td className="py-1">
                        <div className="flex h-3 w-full overflow-hidden rounded-sm bg-[var(--color-line)]/40" aria-hidden>
                          {COMPONENT_ORDER.map((k) => {
                            const v = r.contributions[k] ?? 0;
                            return v > 0 ? <div key={k} style={{ width: `${(100 * v) / maxScore}%`, background: BAR_COLOR[k] }} title={`${COMPONENT_LABEL[k]} ${v.toFixed(3)}`} /> : null;
                          })}
                        </div>
                      </td>
                      <td className="num py-1 text-right" data-testid="rank-score">{r.score.toFixed(2)}</td>
                    </tr>
                    {isOpen && (
                      <tr><td /><td colSpan={3} className="pb-2">
                        <table className="w-full text-[11px]" data-testid="breakdown">
                          <thead className="text-left text-[10px] text-[var(--color-mute)]">
                            <tr><th>Term</th><th className="text-right">raw</th><th className="text-right">× weight</th><th className="text-right">= contribution</th><th className="pl-2">Why (card fields)</th></tr>
                          </thead>
                          <tbody>
                            {COMPONENT_ORDER.map((k) => {
                              const c = r.row.components.find((x) => x.name === k);
                              if (!c) return null;
                              const ne = isNoEvidence(c);
                              const receipts = card ? componentReceipts(card, c) : [];
                              const rawText = ne ? "no evidence" : c.raw.toFixed(3);
                              return (
                                <tr key={k} className="border-t border-[var(--color-line)]/50 align-top">
                                  <td className="py-0.5"><span className="mr-1 inline-block h-2 w-2 rounded-sm" style={{ background: BAR_COLOR[k] }} />{COMPONENT_LABEL[k]}</td>
                                  <td className={`num text-right ${ne ? "text-[var(--color-mute)] italic" : ""}`}
                                    style={ne ? { backgroundImage: "repeating-linear-gradient(45deg, transparent 0 3px, rgba(138,151,168,0.18) 3px 6px)" } : undefined}>
                                    {onSelect && receipts.length > 0 ? (
                                      <button className="underline" data-testid="raw-source" onClick={(e) => { e.stopPropagation(); onSelect(`${r.row.investigation_id} · ${COMPONENT_LABEL[k]}`, receipts); }}>{rawText}</button>
                                    ) : rawText}
                                  </td>
                                  <td className="num text-right">{(weights[k] ?? 0).toFixed(2)}</td>
                                  <td className="num text-right">{(r.contributions[k] ?? 0).toFixed(3)}</td>
                                  <td className="pl-2 text-[var(--color-mute)]">{c.reason} <span className="num">[{c.card_fields.join(", ")}]</span></td>
                                </tr>
                              );
                            })}
                          </tbody>
                        </table>
                        {card && <a className="mt-1 inline-block text-[10px] underline" href={card.source_url} target="_blank" rel="noreferrer">PSI record ↗</a>}
                      </td></tr>
                    )}
                  </Fragment>
                );
              })}
            </tbody>
          </table>
        </>
      )}
    </Panel>
  );
}
