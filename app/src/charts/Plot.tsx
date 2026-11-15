// Minimal Plotly wrapper over plotly.js-basic-dist-min (scatter/bar/pie). Lazy-loaded on the hero only.
// We do not use react-plotly.js: its peer dependency pulls the full plotly.js (~99 MB) into node_modules.
// TODO(M-UI-HERO): Wave 2 builds traces (points with error bars, analytic lines, bands) and wires onPointClick.
import { useEffect, useRef } from "react";
import Plotly from "plotly.js-basic-dist-min";

// Same families as the page (index.css): Plex Sans for labels, Plex Mono for tick numbers.
export const PLOT_SANS = '"IBM Plex Sans", ui-sans-serif, system-ui, sans-serif';
export const PLOT_MONO = '"IBM Plex Mono", ui-monospace, Menlo, monospace';

type L = Record<string, unknown>;
/** Layout with the page fonts filled in wherever the caller did not set a family. */
export function withFonts(layout: L = {}): L {
  const out: L = { ...layout, font: { family: PLOT_SANS, ...(layout.font as L | undefined) } };
  for (const k of Object.keys(layout).filter((k) => /^[xy]axis\d*$/.test(k))) {
    const ax = layout[k] as L;
    out[k] = { ...ax, tickfont: { family: PLOT_MONO, ...(ax.tickfont as L | undefined) } };
  }
  return out;
}

export interface PlotProps {
  data: unknown[];
  layout?: Record<string, unknown>;
  onPointClick?: (customdata: unknown) => void;
}

export default function Plot({ data, layout, onPointClick }: PlotProps) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    let live = true;
    // Draw once the web fonts are in, so Plotly measures labels in the font it will show (no reflow after swap).
    const plotEl = el as HTMLDivElement & { on?: (event: string, cb: (ev: { points: { customdata: unknown }[] }) => void) => void;
      removeAllListeners?: (event: string) => void };
    const draw = async () => {
      if (!live) return;
      await Plotly.react(el, data, { autosize: true, ...withFonts(layout) }, { displaylogo: false, responsive: true, displayModeBar: false });
      plotEl.removeAllListeners?.("plotly_click");
      if (live && onPointClick) plotEl.on?.("plotly_click", (ev) => onPointClick(ev.points[0]?.customdata));
    };
    (document.fonts?.ready ?? Promise.resolve()).then(draw, draw);
    return () => { live = false; Plotly.purge(el); };
  }, [data, layout, onPointClick]);
  return <div ref={ref} className="h-80 w-full" />;
}
