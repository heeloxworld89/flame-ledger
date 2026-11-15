// Presentation mode. ?tour=demo shows a click-to-start gate; the click unlocks audio and starts the film.
// &rec=1 clean frame (no hint, no progress) · &mute=1 · &tourspeed=N · &tourclock=manual (capture: frames advance only
// through window.__tourAdvance). Desktop ≥ 1240 px only; phones and reduced-motion users never get the tour.
// While it runs, an input shield blocks the viewer's pointer (click = pause, Esc = stop). However it ends, the page
// is put back: overlays removed, zoom reset, the starting tab re-opened (which also resets its state) and the scroll
// restored. Test hooks: window.__tourLog (events) and window.__tourState (live state).
import { Aborted, Clock, clamp, easeInOut } from "./clock";
import { Camera } from "./camera";
import { Cursor, type Pt } from "./cursor";
import { score, renderMusicWav, type MusicPlan } from "./music";
import { Overlay, type TourBundle, type TourLine } from "./overlay";
import { film } from "./script";

type LogEntry = Record<string, unknown> & { type: string; t: number };
declare global {
  interface Window {
    __tourLog?: LogEntry[];
    __tourState?: Record<string, unknown>;
    __tourAdvance?: (dt: number) => Promise<void>;
    __tourRenderMusic?: () => Promise<string>;
    __tourMusicPlan?: MusicPlan;
  }
}

export const MIN_WIDTH = 1240;
const frame = () => new Promise<void>((r) => requestAnimationFrame(() => r()));

export function tourAllowed(params: URLSearchParams) {
  if (!params.get("tour")) return false;
  if (innerWidth < MIN_WIDTH) return false;
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return false;
  return true;
}

export function musicPlan(b: TourBundle): MusicPlan {
  // the riser builds to the bars reveal ("The top match?"), the impact lands on the end card
  const gap = b.lines.find((l) => l.cue === "gap")!, fut = b.lines.find((l) => l.cue === "future")!;
  return { duration: b.duration, riserEnd: gap.words[Math.min(3, gap.words.length - 1)].start, impactAt: fut.end - 0.2, speech: b.lines.map((l) => [l.start, l.end]) };
}

export class Director {
  clock: Clock;
  overlay: Overlay;
  camera: Camera;
  cursor: Cursor;
  log: LogEntry[] = [];
  private shield: HTMLDivElement;
  private spoken = new Set<string>();
  private wall0 = 0;
  private saved = { scroll: 0, tab: "", overflowX: "" };
  private hover: (() => void) | null = null;
  private audio: HTMLAudioElement | null = null;
  private ctx: AudioContext | null = null;
  private finished = false;

  constructor(public bundle: TourBundle, private opts: { speed: number; manual: boolean; mute: boolean; rec: boolean }) {
    this.clock = new Clock({ speed: opts.speed, manual: opts.manual });
    this.shield = document.createElement("div");
    this.shield.dataset.tourLayer = "shield";
    this.shield.style.cssText = "position:fixed;inset:0;z-index:2147482999;cursor:none;background:transparent";
    this.overlay = new Overlay(this.clock, bundle);
    this.cursor = new Cursor(this.overlay.root, this.clock);
    this.camera = new Camera(this.clock, document.getElementById("root")!);
    window.__tourLog = this.log;
    this.clock.onTick((t) => this.tick(t));
  }

  t() { return this.clock.t; }
  px(n: number) { return `${(n * innerHeight / 1080).toFixed(1)}px`; }
  until(at: number) { return this.clock.until(at); }
  line(id: string): TourLine { const l = this.bundle.lines.find((x) => x.id === id); if (!l) throw new Error(`no line ${id}`); return l; }
  word(id: string, i: number) { const l = this.line(id); return l.words[clamp(i, 0, l.words.length - 1)]; }
  private push(e: Omit<LogEntry, "t">) { this.log.push({ ...e, t: +this.clock.t.toFixed(3) } as LogEntry); }

  private flipSeen = new Map<Animation, number>();
  private tick(t: number) {
    // Capture: page animations made for the film (ids "fl-…", see lib/flip.ts) follow the film clock, not wall time.
    if (this.opts.manual && typeof document.getAnimations === "function") {
      for (const a of document.getAnimations()) {
        if (!String(a.id).startsWith("fl-")) continue;
        if (!this.flipSeen.has(a)) { this.flipSeen.set(a, t); a.pause(); }
        a.currentTime = (t - this.flipSeen.get(a)!) * 1000;
      }
    }
    for (const l of this.bundle.lines) if (t >= l.start && !this.spoken.has(l.id)) { this.spoken.add(l.id); this.push({ type: "line", id: l.id }); }
    this.hover?.();
    const cur = this.bundle.lines.find((l) => t >= l.start && t <= l.end + 0.3);
    window.__tourState = { phase: this.clock.paused ? "paused" : "playing", t: +t.toFixed(3), line: cur?.id ?? null, duration: this.bundle.duration, speed: this.opts.speed };
  }

  /** The element under a point, ignoring the tour's own layers. */
  hitAt(p: Pt): Element | null {
    const prev = this.shield.style.pointerEvents;
    this.shield.style.pointerEvents = "none";
    const e = document.elementFromPoint(p.x, p.y);
    this.shield.style.pointerEvents = prev;
    return e;
  }

  private dispatch(hit: Element, p: Pt, types: string[]) {
    const base = { bubbles: true, cancelable: true, composed: true, clientX: p.x, clientY: p.y, screenX: p.x, screenY: p.y, button: 0, view: window };
    for (const type of types) {
      const down = /down|move/.test(type) && type !== "mousemove";
      const init = { ...base, buttons: down ? 1 : 0 };
      hit.dispatchEvent(type.startsWith("pointer") ? new PointerEvent(type, { ...init, pointerId: 1, pointerType: "mouse", isPrimary: true }) : new MouseEvent(type, init));
    }
  }

  /** Wait (in real time, up to 4 s) for a control to exist; the page renders on its own schedule, not the film's. */
  private async need<T>(get: () => T | null, what: string): Promise<T | null> {
    const t0 = performance.now();
    for (;;) {
      const v = get();
      if (v) return v;
      if (this.clock.aborted) throw new Aborted();
      if (performance.now() - t0 > 4000) { this.push({ type: "missing", what }); return null; }
      await new Promise((r) => setTimeout(r, 25));
    }
  }

  /** Glide to a control and click it through real events at the cursor tip, landing on `at` when possible. */
  async click(get: () => Element | null, label: string, o: { at: number; point?: () => Pt; hover?: boolean }) {
    const centre = () => { const r = get()?.getBoundingClientRect(); return r ? { x: r.left + r.width / 2, y: r.top + r.height / 2 } : this.cursor.pos; };
    const pt = o.point ?? centre;
    const travel = get() ? this.cursor.travelS(pt()) : 0.95;
    await this.until(Math.max(this.clock.t, o.at - travel));
    const target = await this.need(get, label);
    if (o.hover) this.hover = () => { const h = this.hitAt(this.cursor.pos); if (h) this.dispatch(h, this.cursor.pos, ["pointermove", "mousemove"]); };
    await this.cursor.moveTo(pt, label);
    await this.until(Math.max(this.clock.t, o.at));
    this.hover = null;
    const p = { ...this.cursor.pos };
    const hit = this.hitAt(p);
    const ok = !!(target && hit && (hit === target || target.contains(hit)));
    this.cursor.pulse();
    if (hit && o.hover) {
      // Plotly reads the point from its (throttled) hover state: settle the hover in real time, then click
      this.dispatch(hit, p, ["pointermove", "mousemove"]);
      await new Promise((r) => setTimeout(r, 90));
    }
    if (hit) this.dispatch(hit, p, ["pointermove", "mousemove", "pointerdown", "mousedown", "pointerup", "mouseup", "click"]);
    this.push({ type: "click", label, ok, x: Math.round(p.x), y: Math.round(p.y), target: describe(target), hit: describe(hit) });
    await this.until(this.clock.t + 0.18);
    this.cursor.releaseRing();
  }

  private thumb(input: HTMLInputElement, v: number): Pt {
    const r = input.getBoundingClientRect(), s = r.width / (input.offsetWidth || r.width), tw = 16 * s;
    const lo = Number(input.min || 0), hi = Number(input.max || 100);
    return { x: r.left + tw / 2 + ((v - lo) / (hi - lo)) * (r.width - tw), y: r.top + r.height / 2 };
  }

  /** Put the cursor on the slider thumb and take hold of it. */
  async grab(get: () => HTMLInputElement | null, label: string, at: number) {
    const input = await this.need(get, label);
    if (!input) return;
    const pt = () => this.thumb(input, Number(input.value));
    await this.until(Math.max(this.clock.t, at - this.cursor.travelS(pt())));
    await this.cursor.moveTo(pt, label);
    await this.until(Math.max(this.clock.t, at));
    const hit = this.hitAt(this.cursor.pos);
    this.cursor.pulse();
    this.push({ type: "click", label, ok: hit === input, x: Math.round(this.cursor.pos.x), y: Math.round(this.cursor.pos.y), target: describe(input), hit: describe(hit) });
  }

  /** Drag the range input from one value to another between t0 and t1 (film time), through its own input events. */
  async drag(get: () => HTMLInputElement | null, from: number, to: number, t0: number, t1: number) {
    const input = get();
    if (!input) { this.push({ type: "missing", what: "slider" }); return; }
    const set = (v: number) => {
      if (Number(input.value) === v) return;
      Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")!.set!.call(input, String(v));
      input.dispatchEvent(new Event("input", { bubbles: true }));
      input.dispatchEvent(new Event("change", { bubbles: true }));
    };
    await this.until(t0);
    const off = this.clock.onTick((t) => {
      const v = Math.round(from + (to - from) * easeInOut((t - t0) / (t1 - t0)));
      set(v);
      this.cursor.stick(this.thumb(input, Number(input.value)));
    });
    await this.until(t1);
    off();
    set(to);
    this.cursor.stick(this.thumb(input, to));
    this.push({ type: "drag", from, to, value: Number(input.value) });
    await this.until(this.clock.t + 0.15);
    this.cursor.releaseRing();
  }

  /** Pixel position of a Plotly point whose customdata contains `key`. */
  plotPoint(key: string): Pt {
    const gd = document.querySelector('[data-testid="panel-ucurve"] .js-plotly-plot') as (HTMLElement & { _fullData?: { customdata?: unknown[]; x: number[]; y: number[] }[]; _fullLayout?: { xaxis: { _offset: number; d2p: (v: number) => number }; yaxis: { _offset: number; d2p: (v: number) => number } } }) | null;
    if (!gd?._fullData || !gd._fullLayout) return this.cursor.pos;
    const r = gd.getBoundingClientRect(), s = r.width / (gd.offsetWidth || r.width);
    for (const tr of gd._fullData) {
      const i = (tr.customdata ?? []).findIndex((c) => String(c).includes(key));
      if (i >= 0) { const xa = gd._fullLayout.xaxis, ya = gd._fullLayout.yaxis; return { x: r.left + s * (xa._offset + xa.d2p(tr.x[i])), y: r.top + s * (ya._offset + ya.d2p(tr.y[i])) }; }
    }
    return this.cursor.pos;
  }

  checkTag(id: string, expected: string, observed: string) { this.push({ type: "tag", id, expected, observed, ok: expected === observed }); }

  // ---- lifecycle ----
  async start() {
    this.saved = { scroll: scrollY, tab: activeTab(), overflowX: document.documentElement.style.overflowX };
    document.documentElement.style.overflowX = "hidden";
    document.body.append(this.shield, this.overlay.root);
    this.shield.addEventListener("click", () => (this.clock.paused ? this.resume() : this.pause()));
    addEventListener("keydown", this.onKey);
    const plan = musicPlan(this.bundle);
    window.__tourMusicPlan = plan;
    window.__tourRenderMusic = () => renderMusicWav(plan);
    const sound = !this.opts.mute && !this.opts.manual && this.opts.speed === 1;
    if (sound) {
      try {
        this.ctx = new AudioContext();
        await this.ctx.resume();
        score(this.ctx, this.ctx.destination, plan, this.ctx.currentTime + 0.02);
      } catch { this.ctx = null; }
      if (this.bundle.voice) {
        this.audio = new Audio(`/tour/${this.bundle.voice.file}`);
        try { await this.audio.play(); } catch { this.audio = null; }
        this.clock.follow(this.audio);
      }
    }
    if (this.opts.manual) window.__tourAdvance = async (dt: number) => { this.clock.advance(dt); await frame(); };
    this.wall0 = performance.now();
    this.push({ type: "start", speed: this.opts.speed, duration: this.bundle.duration });
    this.clock.start();
    try {
      await film(this);
      this.finish("done");
    } catch (e) {
      this.finish(e instanceof Aborted ? "aborted" : "error", e);
    }
  }

  private onKey = (e: KeyboardEvent) => {
    if (e.key === "Escape") { e.preventDefault(); this.clock.abort(); }
    else if (e.key === " ") { e.preventDefault(); if (this.clock.paused) this.resume(); else this.pause(); }
  };
  pause() { this.clock.pause(); void this.ctx?.suspend(); }
  resume() { this.clock.resume(); void this.ctx?.resume(); }

  private finish(phase: "done" | "aborted" | "error", err?: unknown) {
    if (this.finished) return;
    this.finished = true;
    const filmT = this.clock.t;
    this.clock.abort();
    this.clock.dispose();
    removeEventListener("keydown", this.onKey);
    this.audio?.pause();
    void this.ctx?.close();
    this.overlay.remove();
    this.shield.remove();
    this.camera.restore();
    document.documentElement.style.overflowX = this.saved.overflowX;
    // Re-open the starting tab through its own control; switching away and back remounts it with its default state.
    const tabs = [...document.querySelectorAll<HTMLButtonElement>('[role="tab"]')];
    const start = tabs.find((b) => b.textContent?.trim() === this.saved.tab);
    tabs.find((b) => b !== start)?.click();
    start?.click();
    requestAnimationFrame(() => requestAnimationFrame(() => window.scrollTo(0, this.saved.scroll)));
    const wall = (performance.now() - this.wall0) / 1000;
    this.push({ type: "end", phase, filmT: +filmT.toFixed(3), wall: +wall.toFixed(3), error: err ? String(err) : undefined });
    window.__tourState = { phase, t: +filmT.toFixed(3), duration: this.bundle.duration, speed: this.opts.speed };
    delete window.__tourAdvance;
  }
}

function activeTab() { return document.querySelector('[role="tab"][aria-selected="true"]')?.textContent?.trim() ?? ""; }
function describe(e: Element | null | undefined) {
  if (!e) return null;
  const id = (e as HTMLElement).dataset?.testid;
  return `${e.tagName.toLowerCase()}${id ? `[${id}]` : ""}${e.classList.length ? "." + [...e.classList].slice(0, 2).join(".") : ""}:${(e.textContent ?? "").trim().slice(0, 32)}`;
}

/** Entry point (called from main.tsx only when the URL asks for the tour). */
export async function boot() {
  const params = new URLSearchParams(location.search);
  if (!tourAllowed(params)) { window.__tourState = { phase: "unavailable" }; return; }
  // wait for the Brief (data + fonts) so the first frame is the real page
  for (let i = 0; i < 200 && !document.querySelector('[data-testid="brief-blindspot"] li'); i++) await new Promise((r) => setTimeout(r, 50));
  const bundle: TourBundle = await (await fetch("/tour/tour.json")).json();
  const opts = { speed: Math.max(0.25, Number(params.get("tourspeed") ?? 1) || 1), manual: params.get("tourclock") === "manual", mute: params.get("mute") === "1", rec: params.get("rec") === "1" };
  const gate = document.createElement("div");
  gate.dataset.tourLayer = "gate";
  gate.style.cssText = "position:fixed;inset:0;z-index:2147483001;display:grid;place-items:center;background:rgba(6,9,13,.72)";
  gate.innerHTML = `<div style="display:grid;gap:12px;justify-items:center;font-family:'IBM Plex Sans',sans-serif;color:#e6edf3">
    <button data-testid="tour-start" style="font:600 22px 'IBM Plex Sans',sans-serif;padding:14px 26px;border-radius:12px;border:1.5px solid #f5a524;background:#f5a524;color:#0b0f14;cursor:pointer">▶ Play the 30-second film</button>
    ${opts.rec ? "" : `<div style="font-size:14px;color:#9aa7b4">It drives the real page. Click to pause · Esc to stop · the page is restored after.</div>`}
  </div>`;
  document.body.append(gate);
  window.__tourState = { phase: "gate" };
  gate.querySelector("button")!.addEventListener("click", () => {
    gate.remove();
    void new Director(bundle, opts).start();
  }, { once: true });
}
