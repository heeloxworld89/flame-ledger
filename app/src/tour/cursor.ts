// The drawn presenter cursor: a glass delta with an accent rim and a short light trail.
// Travel time follows Fitts' law, the path is a gently bowed quadratic Bézier, and speed along it is minimum-jerk.
// A magnetic ring settles on the target with a chip naming the action; on click the ring tightens and a shockwave
// expands. Everything is driven by the film clock, so a manual (capture) clock renders it frame-exactly.
import { Clock, clamp, minJerk } from "./clock";

export type Pt = { x: number; y: number };
const ACCENT = "#f5a524";
const NS = "http://www.w3.org/2000/svg";

/** Fitts travel time in ms: T = 380 + 170·log2(1 + D/48), clamped to 420–1150. */
export function fittsMs(d: number) { return clamp(380 + 170 * Math.log2(1 + d / 48), 420, 1150); }
/** Bow of the Bézier control point, perpendicular to travel: min(12% of D, 90 px). */
export function bowPx(d: number) { return Math.min(0.12 * d, 90); }
export function bezier(p0: Pt, p1: Pt, s: number): Pt {
  const dx = p1.x - p0.x, dy = p1.y - p0.y, d = Math.hypot(dx, dy) || 1;
  const b = bowPx(d);
  const c = { x: (p0.x + p1.x) / 2 + (dy / d) * b, y: (p0.y + p1.y) / 2 - (dx / d) * b };
  const u = 1 - s;
  return { x: u * u * p0.x + 2 * u * s * c.x + s * s * p1.x, y: u * u * p0.y + 2 * u * s * c.y + s * s * p1.y };
}

function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  return e;
}

export class Cursor {
  pos: Pt;
  visible = false;
  private svg: SVGSVGElement;
  private arrow: SVGGElement;
  private trail: SVGPolylineElement;
  private ring: SVGCircleElement;
  private shock: SVGCircleElement;
  private chip: HTMLDivElement;
  private history: { t: number; p: Pt }[] = [];
  private move: { t0: number; dur: number; p0: Pt; to: () => Pt; label?: string } | null = null;
  private ringState: { at: () => Pt; label?: string; t0: number; clickT?: number; outT?: number } | null = null;
  private appearT = 0;

  constructor(layer: HTMLElement, private clock: Clock) {
    this.pos = { x: innerWidth * 0.62, y: innerHeight * 0.58 };
    this.svg = el("svg", { width: innerWidth, height: innerHeight, style: "position:fixed;inset:0;pointer-events:none;overflow:visible" }) as SVGSVGElement;
    const defs = el("defs", {});
    const grad = el("linearGradient", { id: "tour-glass", x1: 0, y1: 0, x2: 1, y2: 1 });
    grad.append(el("stop", { offset: "0", "stop-color": "#ffffff", "stop-opacity": 0.55 }), el("stop", { offset: "1", "stop-color": "#ffffff", "stop-opacity": 0.12 }));
    const shadow = el("filter", { id: "tour-shadow", x: "-50%", y: "-50%", width: "200%", height: "200%" });
    shadow.append(el("feDropShadow", { dx: 0, dy: 2, stdDeviation: 2.5, "flood-color": "#000", "flood-opacity": 0.55 }));
    defs.append(grad, shadow);
    this.trail = el("polyline", { fill: "none", stroke: ACCENT, "stroke-opacity": 0.28, "stroke-width": 3, "stroke-linecap": "round", "stroke-linejoin": "round" }) as SVGPolylineElement;
    this.ring = el("circle", { r: 0, fill: "none", stroke: ACCENT, "stroke-width": 2, opacity: 0 }) as SVGCircleElement;
    this.shock = el("circle", { r: 0, fill: "none", stroke: ACCENT, "stroke-width": 2, opacity: 0 }) as SVGCircleElement;
    this.arrow = el("g", { filter: "url(#tour-shadow)", opacity: 0 }) as SVGGElement;
    // glass delta, tip at (0,0)
    this.arrow.append(el("path", { d: "M0 0 L23 12.5 L12.2 14.6 L7.6 25.5 Z", fill: "url(#tour-glass)", stroke: ACCENT, "stroke-width": 1.6, "stroke-linejoin": "round" }));
    this.arrow.append(el("path", { d: "M2.6 4.2 L8.6 18.6", stroke: "#fff", "stroke-opacity": 0.7, "stroke-width": 1, "stroke-linecap": "round" }));
    this.svg.append(defs, this.trail, this.ring, this.shock, this.arrow);
    this.chip = document.createElement("div");
    this.chip.style.cssText = "position:fixed;left:0;top:0;pointer-events:none;opacity:0;padding:3px 9px;border-radius:999px;" +
      `font:600 15px 'IBM Plex Sans',sans-serif;color:#0b0f14;background:${ACCENT};box-shadow:0 2px 10px rgba(0,0,0,.45);white-space:nowrap`;
    layer.append(this.svg, this.chip);
    clock.onTick((t) => this.render(t));
  }

  show() { if (!this.visible) { this.visible = true; this.appearT = this.clock.t; } }
  hide() { this.visible = false; }

  /** Glide to a (live) target. Resolves on arrival. Returns the planned travel time in seconds. */
  async moveTo(to: () => Pt, label?: string): Promise<void> {
    this.show();
    const p1 = to();
    const dur = fittsMs(Math.hypot(p1.x - this.pos.x, p1.y - this.pos.y)) / 1000;
    this.move = { t0: this.clock.t, dur, p0: { ...this.pos }, to, label };
    this.ringState = { at: to, label, t0: this.clock.t + dur * 0.55 };
    await this.clock.until(this.move.t0 + dur);
    this.move = null;
    this.pos = to();
  }

  travelS(to: Pt) { return fittsMs(Math.hypot(to.x - this.pos.x, to.y - this.pos.y)) / 1000; }

  /** Follow a moving point exactly (used while dragging a slider thumb). */
  stick(p: Pt) { this.move = null; this.pos = p; if (this.ringState) this.ringState.at = () => p; }

  /** Ring tightens + shockwave. The caller dispatches the real event at the cursor tip. */
  pulse() {
    if (this.ringState) this.ringState.clickT = this.clock.t;
    else this.ringState = { at: () => this.pos, t0: this.clock.t - 1, clickT: this.clock.t };
  }

  releaseRing() { if (this.ringState) this.ringState.outT = this.clock.t; }

  private render(t: number) {
    if (this.move) {
      const m = this.move;
      const u = (t - m.t0) / m.dur;
      this.pos = bezier(m.p0, m.to(), minJerk(u));
    }
    const a = this.visible ? clamp((t - this.appearT) / 0.25, 0, 1) : 0;
    this.arrow.setAttribute("opacity", String(a));
    this.arrow.setAttribute("transform", `translate(${this.pos.x.toFixed(1)} ${this.pos.y.toFixed(1)})`);
    this.history.push({ t, p: { ...this.pos } });
    this.history = this.history.filter((h) => t - h.t <= 0.16 && t >= h.t);
    this.trail.setAttribute("points", this.visible ? this.history.map((h) => `${h.p.x.toFixed(1)},${h.p.y.toFixed(1)}`).join(" ") : "");
    const r = this.ringState;
    if (!r || !this.visible) { this.ring.setAttribute("opacity", "0"); this.shock.setAttribute("opacity", "0"); this.chip.style.opacity = "0"; return; }
    const c = r.at();
    const settle = clamp((t - r.t0) / 0.35, 0, 1);
    let radius = 40 - 18 * minJerk(settle), op = settle;
    if (r.clickT != null) {
      const k = clamp((t - r.clickT) / 0.12, 0, 1);
      radius = 22 - 8 * k;
      const s = clamp((t - r.clickT) / 0.45, 0, 1);
      this.shock.setAttribute("r", String(14 + 46 * minJerk(s)));
      this.shock.setAttribute("opacity", String(0.85 * (1 - s)));
    } else this.shock.setAttribute("opacity", "0");
    if (r.outT != null) op *= 1 - clamp((t - r.outT) / 0.25, 0, 1);
    this.ring.setAttribute("cx", c.x.toFixed(1)); this.ring.setAttribute("cy", c.y.toFixed(1));
    this.shock.setAttribute("cx", c.x.toFixed(1)); this.shock.setAttribute("cy", c.y.toFixed(1));
    this.ring.setAttribute("r", radius.toFixed(1)); this.ring.setAttribute("opacity", op.toFixed(3));
    if (r.label) {
      this.chip.textContent = r.label;
      const w = this.chip.offsetWidth;
      const x = clamp(c.x + 30, 8, innerWidth - w - 8), y = clamp(c.y - 46, 8, innerHeight - 40);
      this.chip.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
      this.chip.style.opacity = op.toFixed(3);
    } else this.chip.style.opacity = "0";
  }
}
