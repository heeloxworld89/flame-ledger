import { useState, type ReactNode } from "react";
import type { CompensationFactorRoute, CurvePoint, KVariant1, Receipt, SensitivityFile, ZeroStretchRoute } from "../../types/generated";
import { Panel } from "../../components/Panel";
import { CF_TARGET_CONDITION, SENSITIVITY_CAPTION, ZS_TARGET_CONDITION } from "../../lib/contract";
import { paramReceipt } from "../../lib/heroReceipts";

type OnSelect = (title: string, receipts: Receipt[]) => void;

/**
 * Panel B: NASA's two published 1g->low-g routes, kept apart. Each has its own input and its own target condition.
 * - Compensation factor (ICES-2025-392): the U_b slider drives ONLY this route. Marks are labelled by origin
 *   (17 rod-tip stretch equivalent M17, 20 Hirano, 35 Takahashi via ICES-2025-392): a literature-value sweep.
 *   The readout is read from the shipped curve points (derived by the pipeline); Table 2's printed 1.9 sits beside it.
 * - Zero-stretch extrapolation (ICES-2017-370 / Marcum 2016): discrete K variants, never the slider. K = 1.44 shows
 *   its independence_label ("not independent"); the line basis (TM Eq. 6.1, not digitized 1 g data) is printed.
 * Analytic lines only, one chart per route, no shared axis or control. Never merged with Panel A or C (GUARDRAILS #1, #2).
 */
export function RightSensitivity({ file, onSelect }: { file: SensitivityFile; onSelect?: OnSelect }) {
  const cf = file.routes.find((r): r is CompensationFactorRoute => r.route_id === "compensation_factor");
  const zs = file.routes.find((r): r is ZeroStretchRoute => r.route_id === "zero_stretch_extrapolation");
  return (
    <Panel testId="panel-sensitivity" title="B · Two published routes, separate inputs" meta={file.meta}
      empty={false} emptyText=""
      footer={<p className="mt-2 text-xs italic text-[var(--color-mute)]">{cf?.caption ?? zs?.caption ?? SENSITIVITY_CAPTION}</p>}>
      <div className="grid gap-2">
        <section data-testid="route-cf" aria-label="Compensation-factor route" className="min-w-0 rounded border border-[var(--color-line)] p-2">
          <h3 className="text-xs font-semibold">Compensation factor · input: U_b slider</h3>
          <p className="text-[10px] text-[var(--color-mute)]">Target: {cf?.target_condition ?? CF_TARGET_CONDITION}</p>
          {cf ? <CfRoute route={cf} onSelect={onSelect} /> : <p className="text-sm text-[var(--color-mute)]">No compensation-factor route yet.</p>}
        </section>
        <section data-testid="route-zero-stretch" aria-label="Zero-stretch route" className="min-w-0 rounded border border-[var(--color-line)] p-2">
          <h3 className="text-xs font-semibold">Zero-stretch extrapolation · input: discrete K variants (not the slider)</h3>
          <p className="text-[10px] text-[var(--color-mute)]">Target: {zs?.target_condition ?? ZS_TARGET_CONDITION}</p>
          {zs ? <ZsRoute route={zs} onSelect={onSelect} /> : <p className="text-sm text-[var(--color-mute)]">No zero-stretch route yet.</p>}
        </section>
      </div>
    </Panel>
  );
}

const linkBtn = "num underline decoration-dotted underline-offset-2 hover:text-[var(--color-accent)]";
const fmt = (v: number, dp = 2) => v.toFixed(dp);

/** A value that opens its receipt(s) when a handler is wired; plain text otherwise. */
function Val({ children, title, receipts, onSelect, testId }: {
  children: ReactNode; title: string; receipts: Receipt[]; onSelect?: OnSelect; testId?: string;
}) {
  if (!onSelect || receipts.length === 0) return <span data-testid={testId} className="num">{children}</span>;
  return <button type="button" data-testid={testId} className={linkBtn} onClick={() => onSelect(title, receipts)}>{children}</button>;
}

// ------------------------------------------------------------------------------------------ compensation factor

function CfRoute({ route, onSelect }: { route: CompensationFactorRoute; onSelect?: OnSelect }) {
  const variant = route.variants[0];
  const params = variant?.parameters ?? [];
  const points = variant?.points ?? [];
  const [lo, hi] = route.input_range as [number, number];
  const [ub, setUb] = useState<number>(hi);
  const slope = params.find((p) => p.method === "printed" && /slope/i.test(p.name));
  const ubParam = params.find((p) => p.method === "printed" && p.name.startsWith("U_b,"));
  const printedCf = params.find((p) => p.method === "printed" && /as printed in ICES-2025-392 Table 2/.test(p.name));
  const derivedAt = params.find((p) => p.method === "derived" && p.value != null && p.name.includes(`U_b = ${ub} cm/s`));
  const pt = points.find((p) => p.x === ub);
  const markParam = (v: number) => params.find((p) => p.method === "printed" && p.name.startsWith("U_b") && p.value === v);

  const readoutReceipts: Receipt[] = [
    ...(derivedAt ? [paramReceipt("sensitivity:compensation_factor", derivedAt)] : pt ? [{
      record_id: "sensitivity:compensation_factor", field: `compensation factor at U_b = ${ub} cm/s [derived]`, value: pt.y,
      unit: route.output.unit, prov: [], confidence: null, anomalies: [],
      transform: `curve point x = ${ub} cm/s from ${route.reproduced_by}: ${route.output.formula ?? route.equation}`,
    } satisfies Receipt] : []),
    ...(slope ? [paramReceipt("sensitivity:compensation_factor", slope)] : []),
    ...(ubParam ? [paramReceipt("sensitivity:compensation_factor", ubParam)] : []),
  ];

  return (
    <div className="mt-1 grid gap-2">
      <p className="text-xs">{route.label}</p>
      <p className="num break-words text-[11px]">{route.equation}</p>
      <p className="text-[10px] text-[var(--color-mute)]">{route.equation_source}</p>
      {slope && (
        <p className="text-[11px]">slope_95 = <Val title="PMMA slope_95 (ICES-2025-392 Table 2)" receipts={[paramReceipt("sensitivity:compensation_factor", slope)]} onSelect={onSelect}>
          {slope.value} {slope.unit}</Val> <span className="text-[var(--color-mute)]">· printed in Table 2</span></p>
      )}

      {ubParam?.quote && (
        <blockquote data-testid="ub-not-determined" className="border-l-2 border-[var(--color-accent)] pl-2 text-[11px]">
          “{ubParam.quote}”{" "}
          <Val title="U_b status (ICES-2025-392 §III.A)" receipts={[paramReceipt("sensitivity:compensation_factor", ubParam)]} onSelect={onSelect}>
            <span className="text-[10px]">ICES-2025-392 p. 10</span></Val>
        </blockquote>
      )}

      <label className="grid gap-1 text-[11px]">
        <span>{route.input.name}: <span className="num font-semibold">{ub} {route.input.unit}</span>
          {pt && <span data-testid="cf-inline" className="ml-2 text-[var(--color-accent)]">→ PMMA ΔO2 <span className="num text-sm font-semibold">{fmt(pt.y)}</span> {route.output.unit} <span className="text-[var(--color-mute)]">(derived{printedCf ? `; Table 2 prints ${printedCf.value} at 35` : ""})</span></span>}</span>
        <input type="range" min={lo} max={hi} step={1} value={ub} aria-label={`${route.input.name} [${route.input.unit}]`}
          list="ub-marks" onChange={(e) => setUb(Number(e.target.value))} className="w-full accent-[var(--color-accent)]" />
        <datalist id="ub-marks">{route.input_marks.map((m) => <option key={m.value} value={m.value} />)}</datalist>
      </label>
      <ul data-testid="ub-marks" className="flex flex-wrap gap-1 text-[10px]">
        {route.input_marks.map((m) => {
          const p = markParam(m.value);
          return (
            <li key={m.value} className="flex items-center gap-1 rounded border border-[var(--color-line)] px-1.5 py-0.5">
              <button type="button" aria-pressed={ub === m.value} onClick={() => setUb(m.value)}
                className={ub === m.value ? "font-semibold text-[var(--color-accent)]" : ""}>{m.label}</button>
              {p && onSelect && <button type="button" aria-label={`source for ${m.label}`} className="text-[var(--color-mute)] underline"
                onClick={() => onSelect(`U_b mark ${m.value} cm/s`, [paramReceipt("sensitivity:compensation_factor", p)])}>src</button>}
            </li>
          );
        })}
      </ul>
      <p className="text-[10px] text-[var(--color-mute)]">{route.sweep_note}</p>

      <div className="grid gap-2 sm:grid-cols-2">
        <div className="rounded border border-[var(--color-line)] p-2">
          <div className="text-[10px] uppercase text-[var(--color-mute)]">PMMA ΔO2 at U_b = {ub} cm/s</div>
          <div className="text-lg">
            {pt ? <Val testId="cf-readout" title={`PMMA compensation factor at U_b = ${ub} cm/s (derived)`} receipts={readoutReceipts} onSelect={onSelect}>
              {fmt(pt.y)}</Val> : <span data-testid="cf-readout" className="text-[var(--color-mute)]">no curve point</span>}
            <span className="ml-1 text-[11px]">{route.output.unit}</span>
          </div>
          <div data-testid="cf-readout-label" className="text-[10px] text-[var(--color-mute)]">derived by this project (100 × slope × U_b)</div>
        </div>
        {printedCf && (
          <div data-testid="cf-printed" className="rounded border border-[var(--color-line)] p-2">
            <div className="text-[10px] uppercase text-[var(--color-mute)]">PMMA ΔO2 at 35 cm/s</div>
            <div className="text-lg">
              <Val testId="cf-printed-value" title="PMMA compensation factor, ICES-2025-392 Table 2" receipts={[paramReceipt("sensitivity:compensation_factor", printedCf)]} onSelect={onSelect}>
                {printedCf.value}</Val>
              <span className="ml-1 text-[11px]">{printedCf.unit}</span>
            </div>
            <div className="text-[10px] text-[var(--color-mute)]">printed in Table 2 (the paper's value)</div>
          </div>
        )}
      </div>

      <MiniLine points={points} xLabel={`${route.input.name.split(" ")[0]} [${route.input.unit}]`} yLabel={`ΔO2 [${route.output.unit}]`}
        xDomain={[lo - 1, hi + 1]} yDomain={[0, Math.ceil(Math.max(...points.map((p) => p.y), 0) * 1.1 * 2) / 2 || 1]}
        vlines={route.input_marks.map((m) => ({ x: m.value, label: String(m.value) }))}
        markers={pt ? [{ x: pt.x, y: pt.y, filled: true, label: `${fmt(pt.y)} (derived)` }] : []}
        ariaLabel="Compensation-factor analytic line: PMMA ΔO2 against U_b" />
    </div>
  );
}

// ------------------------------------------------------------------------------------------ zero-stretch

const kSpread = (v: KVariant1) => {
  const lo = v.parameters.find((p) => p.method === "derived" && /^K, lowest/.test(p.name));
  const hi = v.parameters.find((p) => p.method === "derived" && /^K, highest/.test(p.name));
  return lo && hi ? { lo, hi } : null;
};
const shiftOf = (v: KVariant1) => v.parameters.find((p) => p.name.startsWith("Buoyant shift"));
const derivedEstimate = (v: KVariant1) => v.parameters.find((p) => p.method === "derived" && p.name.startsWith(`Zero-stretch estimate, K = ${v.k} `));

function ZsRoute({ route, onSelect }: { route: ZeroStretchRoute; onSelect?: OnSelect }) {
  const [sel, setSel] = useState(0);
  const v = route.k_variants[sel];
  const obs = route.observed;
  const rid = "sensitivity:zero_stretch";
  const est = v ? derivedEstimate(v) : undefined;
  const spread = v ? kSpread(v) : null;
  const spreadEst = v ? v.parameters.filter((p) => p.method === "derived" && p.name.startsWith("Zero-stretch estimate") && p !== est) : [];
  const ys = route.line_points.map((p) => p.y).concat(route.k_variants.flatMap((k) => (k.estimate_o2_pct == null ? [] : [k.estimate_o2_pct])), obs ? [obs.value] : []);

  return (
    <div className="mt-1 grid gap-2">
      <p className="text-xs">{route.label}</p>
      <p className="num break-words text-[11px]">{route.equation}</p>
      <p className="text-[10px] text-[var(--color-mute)]">{route.equation_source}</p>
      <div role="group" aria-label="K variant" className="grid gap-1 sm:grid-cols-2">
        {route.k_variants.map((k, i) => {
          const sp = kSpread(k);
          return (
            <button key={k.k} type="button" data-testid={`k-chip-${k.k}`} aria-pressed={i === sel} onClick={() => setSel(i)}
              className={`rounded border p-2 text-left text-[11px] ${i === sel ? "border-[var(--color-accent)]" : "border-[var(--color-line)]"}`}>
              <span className="num font-semibold">K = {k.k}</span>
              <span className="block text-[10px]">{k.label}</span>
              {!k.independent && k.independence_label && <span className="block text-[10px] text-[var(--color-warn)]">{k.independence_label}</span>}
              {sp && <span className="num block text-[10px] text-[var(--color-mute)]">Table 1 spread: K {fmt(sp.lo.value)}–{fmt(sp.hi.value)} (derived)</span>}
            </button>
          );
        })}
      </div>
      {v && (
        <div className="grid gap-2 sm:grid-cols-2">
          <div className="rounded border border-[var(--color-line)] p-2">
            <div className="text-[10px] uppercase text-[var(--color-mute)]">Zero-stretch estimate, K = {v.k}</div>
            <div className="text-lg">
              <Val testId="zs-readout" title={`Zero-stretch estimate, K = ${v.k}`} receipts={v.parameters.map((p) => paramReceipt(rid, p))} onSelect={onSelect}>
                {v.estimate_o2_pct == null ? "—" : fmt(v.estimate_o2_pct)}</Val>
              <span className="ml-1 text-[11px]">{route.output.unit}</span>
            </div>
            <div className="text-[10px] text-[var(--color-mute)]">{est ? "derived by this project" : ""}{!v.independent ? " · not independent" : ""}</div>
            {spread && spreadEst.length > 0 && (
              <div className="num text-[10px] text-[var(--color-mute)]">
                over K {fmt(spread.lo.value)}–{fmt(spread.hi.value)}: {fmt(Math.min(...spreadEst.map((p) => p.value)))}–{fmt(Math.max(...spreadEst.map((p) => p.value)))} {route.output.unit}
              </div>
            )}
            {est?.note && <div className="mt-1 text-[10px] text-[var(--color-mute)]">{est.note}</div>}
          </div>
          {obs && (
            <div data-testid="zs-observed" className="rounded border border-[var(--color-line)] p-2">
              <div className="text-[10px] uppercase text-[var(--color-mute)]">For comparison</div>
              <div className="text-lg">
                <Val title={obs.name} receipts={[paramReceipt(rid, obs)]} onSelect={onSelect}>≈{obs.value}</Val>
                <span className="ml-1 text-[11px]">{obs.unit}</span>
              </div>
              <div className="text-[10px] text-[var(--color-mute)]">{obs.name}</div>
            </div>
          )}
        </div>
      )}
      <MiniLine points={route.line_points} xLabel="a_o, forced stretch [1/s]" yLabel={`O2 [${route.output.unit}]`}
        xDomain={[Math.min(...route.line_points.map((p) => p.x)) - 5, Math.max(...route.line_points.map((p) => p.x)) + 5]}
        yDomain={[Math.min(...ys) - 0.15, Math.max(...ys) + 0.15]}
        hline={obs ? { y: obs.value, label: `observed ≈${obs.value}` } : undefined}
        markers={route.k_variants.flatMap((k, i) => {
          const s = shiftOf(k);
          return s && k.estimate_o2_pct != null ? [{ x: -s.value, y: k.estimate_o2_pct, filled: i === sel, label: `K = ${k.k}` }] : [];
        })}
        ariaLabel="Zero-stretch analytic line: implied 1 g line from TM Eq. 6.1, with each K variant at zero total stretch" />
      <p className="text-[10px] text-[var(--color-mute)]">{route.line_basis} Each K sits at a_o = −K·√(g0/r0), where total stretch is zero.</p>
    </div>
  );
}

// ------------------------------------------------------------------------------------------ analytic line chart

/** A small single-series SVG line for one route's analytic equation. One chart per route; axes carry units. */
function MiniLine({ points, xLabel, yLabel, xDomain, yDomain, vlines = [], hline, markers, ariaLabel }: {
  points: CurvePoint[]; xLabel: string; yLabel: string; xDomain: [number, number]; yDomain: [number, number];
  vlines?: { x: number; label: string }[]; hline?: { y: number; label: string };
  markers: { x: number; y: number; filled: boolean; label: string }[]; ariaLabel: string;
}) {
  if (points.length < 2) return null;
  const W = 320, H = 150, L = 40, R = 8, T = 10, B = 30;
  const sx = (x: number) => L + ((x - xDomain[0]) / (xDomain[1] - xDomain[0])) * (W - L - R);
  const sy = (y: number) => H - B - ((y - yDomain[0]) / (yDomain[1] - yDomain[0])) * (H - T - B);
  const d = points.map((p, i) => `${i ? "L" : "M"}${sx(p.x).toFixed(1)},${sy(p.y).toFixed(1)}`).join("");
  const yt = [yDomain[0], (yDomain[0] + yDomain[1]) / 2, yDomain[1]];
  const xt = [points[0].x, points[Math.floor(points.length / 2)].x, points[points.length - 1].x];
  return (
    <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={ariaLabel} className="h-auto w-full max-w-[480px] text-[var(--color-mute)]">
      <line x1={L} y1={H - B} x2={W - R} y2={H - B} stroke="var(--color-line)" />
      <line x1={L} y1={T} x2={L} y2={H - B} stroke="var(--color-line)" />
      {yt.map((y) => <text key={y} x={L - 4} y={sy(y) + 3} textAnchor="end" fontSize="8" fill="currentColor" className="num">{Number(y.toFixed(2))}</text>)}
      {xt.map((x) => <text key={x} x={sx(x)} y={H - B + 10} textAnchor="middle" fontSize="8" fill="currentColor" className="num">{x}</text>)}
      <text x={(L + W - R) / 2} y={H - 4} textAnchor="middle" fontSize="8" fill="currentColor">{xLabel}</text>
      <text x={8} y={(T + H - B) / 2} textAnchor="middle" fontSize="8" fill="currentColor" transform={`rotate(-90 8 ${(T + H - B) / 2})`}>{yLabel}</text>
      {vlines.map((v) => <line key={v.x} x1={sx(v.x)} x2={sx(v.x)} y1={T} y2={H - B} stroke="var(--color-line)" strokeDasharray="2 2" />)}
      {hline && <g>
        <line x1={L} x2={W - R} y1={sy(hline.y)} y2={sy(hline.y)} stroke="currentColor" strokeDasharray="4 3" />
        <text x={W - R - 2} y={sy(hline.y) + 10} textAnchor="end" fontSize="8" fill="currentColor">{hline.label}</text>
      </g>}
      <path d={d} fill="none" stroke="var(--color-accent)" strokeWidth={2} strokeLinejoin="round" />
      {markers.map((m) => (
        <g key={m.label}>
          <circle cx={sx(m.x)} cy={sy(m.y)} r={4.5} stroke="var(--color-accent)" strokeWidth={2}
            fill={m.filled ? "var(--color-accent)" : "var(--color-panel)"}><title>{m.label}: {m.y.toFixed(2)}</title></circle>
          <text x={sx(m.x) > W * 0.7 ? sx(m.x) - 7 : sx(m.x) + 7} y={sy(m.y) - 7} textAnchor={sx(m.x) > W * 0.7 ? "end" : "start"}
            fontSize="8" fill="var(--color-text)" className="num">{m.label}</text>
        </g>
      ))}
    </svg>
  );
}

