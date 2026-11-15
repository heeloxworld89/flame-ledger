// Camera: a CSS-transform zoom on the app root (#root, never <body>) plus smooth page scroll.
// The zoom is a scale ≥ 1 about an anchor point inside the viewport. Scaling about an interior point only grows the
// covered area, so the page edges can never come into frame (the clamp: s ∈ [1, 1.3], anchor inside the viewport).
import { Clock, clamp, easeInOut } from "./clock";
import type { Pt } from "./cursor";

type Key = { t0: number; dur: number; s0: number; s1: number; a0: Pt; a1: () => Pt };

export class Camera {
  s = 1;
  a: Pt = { x: innerWidth / 2, y: innerHeight / 2 };
  private zoom: Key | null = null;
  private scroll: { t0: number; dur: number; y0: number; y1: number } | null = null;
  private saved: { transform: string; origin: string; willChange: string };

  constructor(private clock: Clock, private el: HTMLElement) {
    this.saved = { transform: el.style.transform, origin: el.style.transformOrigin, willChange: el.style.willChange };
    el.style.willChange = "transform";
    clock.onTick((t) => this.render(t));
  }

  /** Where an element's centre sits with the camera at rest (undoes the current zoom). */
  restingCenter(target: Element | null): Pt {
    if (!target) return { x: innerWidth / 2, y: innerHeight / 2 };
    const r = target.getBoundingClientRect();
    const p = { x: r.left + r.width / 2, y: r.top + r.height / 2 };
    return { x: this.a.x + (p.x - this.a.x) / this.s, y: this.a.y + (p.y - this.a.y) / this.s };
  }

  /** Ease to scale s1 about the (live) centre of target, over dur seconds, starting now. */
  zoomTo(target: (() => Element | null) | null, s1: number, dur: number) {
    const a1 = () => {
      const p = target ? this.restingCenter(target()) : { x: innerWidth / 2, y: innerHeight / 2 };
      return { x: clamp(p.x, 0, innerWidth), y: clamp(p.y, 0, innerHeight) };
    };
    this.zoom = { t0: this.clock.t, dur, s0: this.s, s1: clamp(s1, 1, 1.3), a0: { ...this.a }, a1 };
  }

  scrollTo(y: number, dur: number) {
    const max = document.documentElement.scrollHeight - innerHeight;
    this.scroll = { t0: this.clock.t, dur, y0: scrollY, y1: clamp(y, 0, Math.max(0, max)) };
  }

  private render(t: number) {
    if (this.scroll) {
      const k = easeInOut((t - this.scroll.t0) / this.scroll.dur);
      window.scrollTo(0, Math.round(this.scroll.y0 + (this.scroll.y1 - this.scroll.y0) * k));
      if (k >= 1) this.scroll = null;
    }
    if (this.zoom) {
      const z = this.zoom, k = easeInOut((t - z.t0) / z.dur), a1 = z.a1();
      this.s = z.s0 + (z.s1 - z.s0) * k;
      this.a = { x: z.a0.x + (a1.x - z.a0.x) * k, y: z.a0.y + (a1.y - z.a0.y) * k };
    }
    const ox = this.a.x + scrollX - this.el.offsetLeft, oy = this.a.y + scrollY - this.el.offsetTop;
    this.el.style.transformOrigin = `${ox.toFixed(1)}px ${oy.toFixed(1)}px`;
    this.el.style.transform = this.s === 1 ? "" : `scale(${this.s.toFixed(4)})`;
  }

  restore() {
    Object.assign(this.el.style, { transform: this.saved.transform, transformOrigin: this.saved.origin, willChange: this.saved.willChange });
  }
}
