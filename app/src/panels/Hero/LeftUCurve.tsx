import { lazy, Suspense, useMemo, useState } from "react";
import { buildUCurve, type XField } from "./ucurveTraces";
import type { GeometryClass, UCurveFile } from "../../types/generated";
import { Panel } from "../../components/Panel";

const Plot = lazy(() => import("../../charts/Plot"));

/** Display labels for geometry classes (07_data_plan §1.2). Raw enum values never render. */
export const GEOMETRY_LABEL: Record<GeometryClass, string> = {
  rod_concurrent_stagnation: "PMMA rods, concurrent/stagnation flow (Olson)",
  rod_opposed: "PMMA rods, opposed flow",
  film_opposed: "PMMA films, opposed flow",
  slab_opposed: "PMMA slabs, opposed flow",
  fabric_concurrent: "SIBAL fabric, concurrent flow",
  sphere_section: "PMMA spherical sections",
  nomex_fabric: "Nomex fabric",
  candle: "Candle",
  droplet: "Fuel droplets (FLEX)",
};

const prefersDark = () => {
  // The app is dark unless data-theme="light" is set (index.css); follow the app, not the OS preference.
  try { return document.documentElement.dataset.theme !== "light"; }
  catch { return true; }
};

/**
 * Panel A: BASS-II rods rebuilt run by run, in TM stretch coordinates (or the FLEX hero after the H10 swap).
 * Every dot is a real run id; lines are labelled analytic equations; bands are cited (GUARDRAILS #4, #6).
 * One geometry per panel; excluded points are listed, never plotted. Upper-bound-only flows are carets.
 * Ignition failures are their own layer and never set the minimum readout. The minimum is reported as found.
 */
export function LeftUCurve({ file, onSelect }: { file: UCurveFile; onSelect?: (pointId: string) => void }) {
  const [logX, setLogX] = useState(true);
  const [showReburns, setShowReburns] = useState(true);
  const [xField, setXField] = useState<XField>("at_limit");
  const built = useMemo(() => buildUCurve(file, { logX, showReburns, xField, dark: prefersDark() }), [file, logX, showReburns, xField]);
  const m = file.minimum;
  const toggle = "rounded border border-[var(--color-line)] px-2 py-0.5 text-[11px]";
  return (
    <Panel testId="panel-ucurve" title="A · Rebuilt ISS flame tests" meta={file.meta}
      empty={file.points.length === 0} emptyText="No rebuilt limit points yet.">
      <div className="mb-2 flex flex-wrap gap-2" role="group" aria-label="Panel A view options">
        <button className={toggle} aria-pressed={logX} onClick={() => setLogX(!logX)}>x: {logX ? "log" : "linear"}</button>
        <button className={toggle} aria-pressed={showReburns} onClick={() => setShowReburns(!showReburns)}>reburns: {showReburns ? "shown" : "hidden"}</button>
        <button className={toggle} aria-pressed={xField === "last_stable"} onClick={() => setXField(xField === "at_limit" ? "last_stable" : "at_limit")}>
          flow: {xField === "at_limit" ? "at the limit" : "last stable"}</button>
      </div>
      <Suspense fallback={<p className="text-sm text-[var(--color-mute)]">Loading chart…</p>}>
        <Plot data={built.data} layout={built.layout} onPointClick={(id) => onSelect?.(String(id))} />
      </Suspense>
      <p data-testid="ucurve-minimum" className="mt-2 text-xs">
        {m.finding ?? <span className="text-[var(--color-mute)]">Lowest rebuilt limit: not computed yet.</span>}
        {m.ignition_failure_note && <span data-testid="ucurve-ign-note" className="text-[var(--color-mute)]"> {m.ignition_failure_note}</span>}
        {m.lowest_ignition_failure_run_id && typeof m.lowest_ignition_failure_o2?.value === "number" &&
          <span className="text-[var(--color-mute)]"> {m.ignition_failure_note ? "Next lowest, as classified" : "Lowest ignition failure (not a limit)"}: {m.lowest_ignition_failure_o2.value.toFixed(1)}% at {m.lowest_ignition_failure_run_id}.</span>}
      </p>
      {(() => {
        const q = file.points.filter((p) => !p.excluded_from_hero && p.branch === "quench");
        const b = q.filter((p) => p.bound_below_calibration).length;
        return q.length > 0 && b > 0 ? (
          <p data-testid="ucurve-quench-bounds" className="mt-1 text-xs text-[var(--color-mute)]">
            {b} of {q.length} quench points have flow below the calibrated range, so they are drawn as upper bounds (◁) on stretch.
            {b === q.length ? " The low-flow arm of the curve is therefore NASA's fit; these runs bound it but cannot place it." : ""}
          </p>) : null;
      })()}
      <p className="num mt-1 text-[10px] text-[var(--color-mute)]">
        {GEOMETRY_LABEL[file.geometry]} · x: {file.x_axis.name} [{file.x_axis.unit}] · y: {file.y_axis.name} [{file.y_axis.unit}] ·
        dashed line: {file.lines[0]?.source ?? "—"} · dotted line and shaded strip: {file.bands.map((b) => b.label).join("; ") || "—"} ({file.bands[0]?.source ?? "—"})
      </p>
      {built.unplotted.length > 0 &&
        <details className="mt-1 text-[10px] text-[var(--color-mute)]"><summary>{built.unplotted.length} run(s) not plotted, and why</summary>
          <ul>{built.unplotted.map((u) => <li key={u.run_id}>{u.run_id}: {u.why}</li>)}</ul></details>}
    </Panel>
  );
}
