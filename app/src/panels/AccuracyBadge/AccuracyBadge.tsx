import type { AccuracyReport } from "../../types/generated";

const pct = (x: number) => `${(x * 100).toFixed(0)}%`;
const ci = (lo?: number | null, hi?: number | null) => (lo != null && hi != null ? ` (Wilson 95% CI ${pct(lo)}–${pct(hi)})` : "");

/** SI disclosure for the reference labels (Space Apps guide: data made with SI must say so in descriptive text). Never "human-verified". */
export const GOLD_PROVENANCE = "reference labels drafted by AI from source text, reviewed by the author";
export const ACCURACY_HEADLINE = (correct: number, n: number, runs: number) => `Scored blind on a ${runs}-run reference set: ${correct} of ${n} fields correct`;

/**
 * Persistent badge (header + Brief). Reads ONLY accuracy.json (= results/<adapter>_accuracy.json).
 * Headline = the adjudicated score when adjudication has run, else the BLIND score (labels made before any parser
 * output was seen). The blind score always stays visible, so adjudication can never hide a weak blind score.
 * The Wilson 95% interval and n are on the headline score. "not yet scored" until a real score exists.
 */
export function AccuracyBadge({ report }: { report: AccuracyReport }) {
  const adj = report.adjudicated_accuracy;
  const blind = report.blind_accuracy;
  const head = adj ?? blind;
  const scored = head != null && report.n_scored > 0;
  const text = scored
    ? `Rebuild accuracy: ${pct(head!)} of ${report.n} checked fields on ${report.n_runs} gold-30 runs${adj == null ? " (blind)" : " (adjudicated)"}`
    : "Rebuild accuracy: not yet scored";
  const rules = report.baseline?.rules_only;
  const tip = (scored ? `Blind = scored against a ${report.n_runs}-run reference set labelled from the NASA source text without seeing parser output (${GOLD_PROVENANCE}). `
    : "Not scored yet: gold-30 will be labelled blind from the raw NASA text, without seeing parser output. ") +
    "Adjudicated = after reviewing disagreements, each change with a written reason. Each score shows its own Wilson 95% interval over the same n fields.";
  const frac = (c: number | null | undefined, x: number) => `${c != null ? `${c}/${report.n} ` : ""}(${pct(x)})`;
  return (
    <div data-testid="accuracy-badge" className="flex flex-col items-end text-xs" title={tip}>
      <span className={`num rounded border px-2 py-0.5 ${scored ? "border-[var(--color-accent)] text-[var(--color-accent)]" : "border-[var(--color-line)] text-[var(--color-mute)]"}`}>
        {scored && report.blind_correct != null ? ACCURACY_HEADLINE(report.blind_correct, report.n ?? report.n_scored, report.n_runs) : scored ? <>Blind {frac(report.blind_correct, blind!)} fields</> : text}
        {report.meta.placeholder ? " (placeholder)" : ""}
      </span>
      {scored && <span data-testid="gold-provenance" className="mt-0.5 text-right text-[10px] text-[var(--color-mute)]">{report.label}</span>}
      {!scored && <span className="mt-0.5 text-[10px] text-[var(--color-mute)]">{report.label}</span>}
      {scored && (
        <details className="text-right text-[10px] text-[var(--color-mute)]">
          <summary className="cursor-pointer underline">details</summary>
          <span data-testid="accuracy-detail" className="num">
            {text} · {GOLD_PROVENANCE} · n = {report.n ?? "?"} fields{" · "}blind {blind != null ? <>{report.blind_correct != null ? `${report.blind_correct}/${report.n} = ` : ""}{pct(blind)}{ci(report.blind_wilson_ci_low, report.blind_wilson_ci_high)}</> : "not recorded"}
            {adj != null && <>{" · "}adjudicated {report.adjudicated_correct != null ? `${report.adjudicated_correct}/${report.n} = ` : ""}{pct(adj)}{ci(report.wilson_ci_low, report.wilson_ci_high)}</>}
            {rules != null && <>{" · "}rules-only baseline {pct(rules)}</>}
            {" · "}<a className="underline" href="/data/accuracy.json" download>accuracy.json</a>
          </span>
        </details>
      )}
    </div>
  );
}
