// One clock for the whole film. Film time `t` is in seconds.
// Live: advanced by requestAnimationFrame (× speed), or slaved to the voice element when it plays at 1×.
// Manual (capture): advanced only by advance(dt), so every recorded frame is deterministic.
// A hidden tab pauses it.

type Waiter = { at: number; resolve: () => void; reject: (e: unknown) => void };
export class Aborted extends Error { constructor() { super("tour aborted"); } }

export class Clock {
  t = 0;
  speed: number;
  paused = false;
  aborted = false;
  readonly manual: boolean;
  private last = 0;
  private raf = 0;
  private waiters: Waiter[] = [];
  private ticks = new Set<(t: number) => void>();
  private audio: HTMLAudioElement | null = null;
  private onVis = () => { if (document.hidden) this.pause(); };

  constructor(opts: { speed?: number; manual?: boolean } = {}) {
    this.speed = opts.speed ?? 1;
    this.manual = !!opts.manual;
    document.addEventListener("visibilitychange", this.onVis);
  }

  /** Slave the clock to an audio element while it plays at 1× (keeps picture and voice locked). */
  follow(audio: HTMLAudioElement | null) { this.audio = audio; }

  onTick(fn: (t: number) => void) { this.ticks.add(fn); return () => this.ticks.delete(fn); }

  start() {
    this.last = performance.now();
    if (!this.manual) this.raf = requestAnimationFrame(this.loop);
    this.emit();
  }

  private loop = (now: number) => {
    if (this.aborted) return;
    const dt = Math.min(0.1, (now - this.last) / 1000);
    this.last = now;
    if (!this.paused) {
      const a = this.audio;
      if (a && !a.paused && this.speed === 1 && Math.abs(a.currentTime - this.t) < 0.5) this.t = a.currentTime;
      else this.t += dt * this.speed;
      this.emit();
    }
    this.raf = requestAnimationFrame(this.loop);
  };

  /** Manual mode only: move film time forward by dt seconds and run every tick synchronously. */
  advance(dt: number) {
    if (!this.manual || this.aborted) return;
    this.t += dt;
    this.emit();
  }

  private emit() {
    for (const fn of this.ticks) fn(this.t);
    const due = this.waiters.filter((w) => w.at <= this.t + 1e-9);
    this.waiters = this.waiters.filter((w) => w.at > this.t + 1e-9);
    for (const w of due) w.resolve();
  }

  /** Resolves when film time reaches `at` (immediately if already past). Rejects with Aborted on abort. */
  until(at: number): Promise<void> {
    if (this.aborted) return Promise.reject(new Aborted());
    if (at <= this.t) return Promise.resolve();
    return new Promise((resolve, reject) => this.waiters.push({ at, resolve, reject }));
  }

  pause() {
    if (this.paused || this.aborted) return;
    this.paused = true;
    this.audio?.pause();
  }

  resume() {
    if (!this.paused || this.aborted) return;
    this.paused = false;
    this.last = performance.now();
    if (this.audio && this.speed === 1) { this.audio.currentTime = this.t; void this.audio.play().catch(() => {}); }
  }

  abort() {
    if (this.aborted) return;
    this.aborted = true;
    cancelAnimationFrame(this.raf);
    this.audio?.pause();
    document.removeEventListener("visibilitychange", this.onVis);
    for (const w of this.waiters) w.reject(new Aborted());
    this.waiters = [];
  }

  dispose() {
    cancelAnimationFrame(this.raf);
    document.removeEventListener("visibilitychange", this.onVis);
    this.ticks.clear();
  }
}

export const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));
/** Minimum-jerk position profile on [0, 1]. */
export const minJerk = (u: number) => { const x = clamp(u, 0, 1); return x * x * x * (10 - 15 * x + 6 * x * x); };
export const easeInOut = (u: number) => { const x = clamp(u, 0, 1); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
