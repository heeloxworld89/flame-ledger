// Film overlays, all drawn above the real page and all driven by the film clock:
// word-lit subtitles (one sentence at a time), short leader-line tags that follow their elements, the title and end
// cards, and a focus that dims and desaturates everything except one element (no blur). Nothing here freezes the
// page: cards sit over a page that keeps moving.
import { Clock, clamp, easeInOut, minJerk } from "./clock";

export type ShowToken = { text: string; from: number; to: number };
export type Word = { say: string; start: number; end: number };
export type TourLine = { id: string; cue: string; start: number; end: number; words: Word[]; show: ShowToken[]; sayText: string; showText: string };
export type TourBundle = { version: number; duration: number; voice: null | { file: string; model: string }; numbers: Record<string, unknown>; tags: Record<string, string>; lines: TourLine[] };

const ACCENT = "#f5a524";
const INK = "#e6edf3";
const px = (n: number) => `${(n * innerHeight / 1080).toFixed(1)}px`;
const fade = (t: number, a: number, b: number, d = 0.3) => clamp((t - a) / d, 0, 1) * (1 - clamp((t - (b - d)) / d, 0, 1));

type Sentence = { line: TourLine; tokens: ShowToken[]; start: number; end: number };

export function sentences(lines: TourLine[]): Sentence[] {
  const out: Sentence[] = [];
  for (const line of lines) {
    let cur: ShowToken[] = [];
    for (const tok of line.show) {
      cur.push(tok);
      if (/[.?!]['’”]?$/.test(tok.text)) { out.push({ line, tokens: cur, start: 0, end: 0 }); cur = []; }
    }
    if (cur.length) out.push({ line, tokens: cur, start: 0, end: 0 });
  }
  out.forEach((s, i) => {
    s.start = s.line.words[s.tokens[0].from].start - 0.12;
    const own = s.line.words[s.tokens.at(-1)!.to].end + 0.45;
    const next = out[i + 1] ? out[i + 1].line.words[out[i + 1].tokens[0].from].start - 0.14 : Infinity;
    s.end = Math.min(own, next);
  });
  return out;
}

export class Overlay {
  readonly root: HTMLDivElement;
  private sub: HTMLDivElement;
  private subs: Sentence[];
  private shown: Sentence | null = null;
  private spans: HTMLSpanElement[] = [];
  private tags: { id: string; text: string; target: () => Element | null; from: number; to: number; side: "left" | "right" | "above" | "below"; box: HTMLDivElement; line: SVGLineElement; dot: SVGCircleElement }[] = [];
  private tagSvg: SVGSVGElement;
  private cards: { el: HTMLDivElement; from: number; to: number; drift?: boolean }[] = [];
  private focusEls: HTMLDivElement[] = [];
  private focusRing: HTMLDivElement;
  private focus: { target: () => Element | null; from: number; to: number; pad: number } | null = null;
  private captions: { el: HTMLDivElement; from: number; to: number }[] = [];
  private barsCards: { el: HTMLDivElement; from: number; to: number; a: HTMLDivElement; b: HTMLDivElement; gap: HTMLDivElement; va: number; vb: number; max: number; h: number }[] = [];

  constructor(clock: Clock, bundle: TourBundle) {
    this.root = document.createElement("div");
    this.root.dataset.tourLayer = "overlay";
    this.root.style.cssText = "position:fixed;inset:0;z-index:2147483000;pointer-events:none";
    for (let i = 0; i < 4; i++) {
      const d = document.createElement("div");
      d.style.cssText = "position:fixed;left:0;top:0;width:0;height:0;background:rgba(6,9,13,.52);backdrop-filter:saturate(.2) brightness(.8);-webkit-backdrop-filter:saturate(.2) brightness(.8);opacity:0";
      this.focusEls.push(d);
    }
    this.focusRing = document.createElement("div");
    this.focusRing.style.cssText = `position:fixed;left:0;top:0;border:1.5px solid ${ACCENT};border-radius:8px;opacity:0;box-shadow:0 0 0 1px rgba(0,0,0,.4)`;
    this.tagSvg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    this.tagSvg.setAttribute("width", String(innerWidth)); this.tagSvg.setAttribute("height", String(innerHeight));
    this.tagSvg.style.cssText = "position:fixed;inset:0;overflow:visible";
    this.sub = document.createElement("div");
    this.sub.dataset.testid = "tour-subtitle";
    this.sub.style.cssText = `position:fixed;left:50%;bottom:${px(64)};transform:translateX(-50%);max-width:78vw;padding:${px(12)} ${px(26)};` +
      `border-radius:${px(14)};background:rgba(8,11,16,.84);box-shadow:0 6px 30px rgba(0,0,0,.5);font:600 ${px(44)}/1.25 'IBM Plex Sans',sans-serif;` +
      "letter-spacing:-.005em;text-align:center;opacity:0;white-space:nowrap";
    this.root.append(...this.focusEls, this.focusRing, this.tagSvg, this.sub);
    this.subs = sentences(bundle.lines);
    clock.onTick((t) => this.render(t));
  }

  /** Dim + desaturate everything except `target` between from and to. */
  setFocus(target: () => Element | null, from: number, to: number, pad = 10) { this.focus = { target, from, to, pad }; }

  tag(id: string, text: string, target: () => Element | null, from: number, to: number, side: "left" | "right" | "above" | "below" = "right") {
    const box = document.createElement("div");
    box.dataset.tourTag = id;
    box.textContent = text;
    box.style.cssText = `position:fixed;left:0;top:0;opacity:0;padding:${px(6)} ${px(12)};border-radius:${px(8)};background:rgba(8,11,16,.92);` +
      `border:1.5px solid ${ACCENT};color:${INK};font:600 ${px(21)}/1.2 'IBM Plex Mono',monospace;white-space:nowrap;box-shadow:0 4px 18px rgba(0,0,0,.5)`;
    const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
    line.setAttribute("stroke", ACCENT); line.setAttribute("stroke-width", "1.6");
    const dot = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    dot.setAttribute("r", "4"); dot.setAttribute("fill", ACCENT);
    this.tagSvg.append(line, dot);
    this.root.append(box);
    this.tags.push({ id, text, target, from, to, side, box, line, dot });
  }

  /** A card is HTML over the live page; `drift` adds a slow scale so the frame never freezes under text. */
  card(html: string, from: number, to: number, style: string, testid: string, drift = true) {
    const el = document.createElement("div");
    el.dataset.testid = testid;
    el.innerHTML = html;
    el.style.cssText = `position:fixed;opacity:0;${style}`;
    this.root.append(el);
    this.cards.push({ el, from, to, drift });
  }

  /** A large on-screen caption (≥ 42 px at 1080p), top centre, for one beat. */
  caption(text: string, from: number, to: number, testid = "tour-caption") {
    const el = document.createElement("div");
    el.dataset.testid = testid;
    el.textContent = text;
    el.style.cssText = `position:fixed;left:50%;top:${px(34)};translate:-50% 0;opacity:0;padding:${px(10)} ${px(24)};border-radius:${px(12)};` +
      `background:rgba(8,11,16,.92);border:2px solid ${ACCENT};color:${INK};font:600 ${px(42)}/1.15 'IBM Plex Sans',sans-serif;white-space:nowrap;box-shadow:0 6px 30px rgba(0,0,0,.55)`;
    this.root.append(el);
    this.captions.push({ el, from, to });
  }

  /**
   * Two big bars side by side (values from the data), drawn on the film clock: they grow along a minimum-jerk curve,
   * then the gap between them lights up.
   */
  bars(o: { a: { label: string; value: number }; b: { label: string; value: number }; note: string; gapLabel: string }, from: number, to: number) {
    const H = 430 * innerHeight / 1080, max = Math.max(o.a.value, o.b.value) * 1.12;
    const el = document.createElement("div");
    el.dataset.testid = "tour-bars";
    el.style.cssText = "position:fixed;inset:0;opacity:0;display:grid;place-items:center;background:rgba(6,9,13,.8)";
    const panel = document.createElement("div");
    panel.style.cssText = `translate:0 3%;padding:${px(30)} ${px(64)} ${px(26)};border-radius:${px(18)};` +
      `background:rgba(10,14,20,.98);border:1.5px solid rgba(230,237,243,.18);box-shadow:0 20px 60px rgba(0,0,0,.6);display:grid;justify-items:center;gap:${px(14)}`;
    el.append(panel);
    const col = (label: string, value: number, colour: string) => {
      const c = document.createElement("div");
      c.style.cssText = `display:grid;justify-items:center;align-content:end;gap:${px(10)};width:${px(300)};height:${(H + 150 * innerHeight / 1080).toFixed(0)}px`;
      const bar = document.createElement("div");
      bar.style.cssText = `width:${px(190)};height:0;border-radius:${px(10)} ${px(10)} ${px(4)} ${px(4)};background:${colour};position:relative`;
      const v = document.createElement("div");
      v.textContent = `${value}%`;
      v.dataset.barValue = "";
      v.style.cssText = `position:absolute;left:0;right:0;top:${px(14)};text-align:center;opacity:0;font:700 ${px(62)}/1 'IBM Plex Mono',monospace;color:${colour === ACCENT ? "#14100a" : "#0b0f14"}`;
      bar.append(v);
      const l = document.createElement("div");
      l.textContent = label;
      l.style.cssText = `font:600 ${px(30)}/1.2 'IBM Plex Sans',sans-serif;color:${INK};text-align:center;white-space:nowrap`;
      c.append(bar, l);
      return { c, bar };
    };
    const A = col(o.a.label, o.a.value, "#7d8b99"), B = col(o.b.label, o.b.value, ACCENT);
    const row = document.createElement("div");
    row.style.cssText = `display:flex;gap:${px(70)};align-items:end`;
    row.append(A.c, B.c);
    const gap = document.createElement("div");
    gap.style.cssText = `position:absolute;left:-${px(8)};right:-${px(8)};bottom:100%;height:0;opacity:0;border:2.5px dashed ${ACCENT};border-bottom:none;` +
      `border-radius:${px(10)} ${px(10)} 0 0;background:repeating-linear-gradient(135deg,rgba(245,165,36,.28) 0 ${px(10)},rgba(245,165,36,.06) ${px(10)} ${px(20)})`;
    const gl = document.createElement("div");
    gl.textContent = o.gapLabel;
    gl.style.cssText = `position:absolute;left:50%;top:50%;translate:-50% -50%;font:700 ${px(28)}/1 'IBM Plex Sans',sans-serif;color:${ACCENT};white-space:nowrap;background:rgba(8,11,16,.85);padding:${px(4)} ${px(10)};border-radius:${px(6)}`;
    gap.append(gl);
    A.bar.append(gap);
    const note = document.createElement("div");
    note.textContent = o.note;
    note.style.cssText = `font:500 ${px(26)}/1.2 'IBM Plex Sans',sans-serif;color:#9aa7b4`;
    panel.append(row, note);
    this.root.append(el);
    this.barsCards.push({ el, from, to, a: A.bar, b: B.bar, gap, va: o.a.value, vb: o.b.value, max, h: H });
  }

  private render(t: number) {
    // focus
    const f = this.focus;
    const fo = f ? fade(t, f.from, f.to, 0.35) : 0;
    const tr = f && fo > 0 ? f.target()?.getBoundingClientRect() : null;
    if (tr && fo > 0) {
      const p = f!.pad, L = tr.left - p, T = tr.top - p, R = tr.right + p, B = tr.bottom + p, W = innerWidth, H = innerHeight;
      const rects = [[0, 0, W, Math.max(0, T)], [0, Math.max(0, B), W, Math.max(0, H - B)], [0, Math.max(0, T), Math.max(0, L), Math.max(0, B - T)], [Math.min(W, R), Math.max(0, T), Math.max(0, W - R), Math.max(0, B - T)]];
      rects.forEach(([x, y, w, h], i) => Object.assign(this.focusEls[i].style, { left: `${x}px`, top: `${y}px`, width: `${w}px`, height: `${h}px`, opacity: String(easeInOut(fo)) }));
      Object.assign(this.focusRing.style, { left: `${L}px`, top: `${T}px`, width: `${R - L}px`, height: `${B - T}px`, opacity: String(easeInOut(fo)) });
    } else {
      this.focusEls.forEach((d) => (d.style.opacity = "0"));
      this.focusRing.style.opacity = "0";
    }
    // subtitles
    const s = this.subs.find((x) => t >= x.start && t < x.end) ?? null;
    if (s !== this.shown) {
      this.shown = s;
      this.sub.replaceChildren();
      this.spans = [];
      if (s) s.tokens.forEach((tok, i) => {
        const sp = document.createElement("span");
        sp.textContent = (i ? " " : "") + tok.text;
        this.spans.push(sp);
        this.sub.append(sp);
      });
      if (s) this.sub.dataset.line = s.line.id;
    }
    if (s) {
      this.sub.style.opacity = String(fade(t, s.start, s.end, 0.12));
      s.tokens.forEach((tok, i) => {
        const w0 = s.line.words[tok.from], w1 = s.line.words[tok.to];
        const lit = t >= w0.start - 0.03, current = lit && t < w1.end + 0.06;
        this.spans[i].style.color = current ? ACCENT : lit ? INK : "rgba(230,237,243,.36)";
        this.spans[i].style.transition = "none";
      });
    } else this.sub.style.opacity = "0";
    // tags
    for (const g of this.tags) {
      const o = fade(t, g.from, g.to, 0.25);
      const r = o > 0 ? g.target()?.getBoundingClientRect() : null;
      if (!r || o <= 0) { g.box.style.opacity = "0"; g.line.setAttribute("opacity", "0"); g.dot.setAttribute("opacity", "0"); continue; }
      const bw = g.box.offsetWidth, bh = g.box.offsetHeight, gap = 46 * innerHeight / 1080;
      let bx = 0, by = 0, ax = 0, ay = 0;
      if (g.side === "right") { ax = r.right; ay = r.top + r.height / 2; bx = ax + gap; by = ay - bh / 2 - gap * 0.6; }
      if (g.side === "left") { ax = r.left; ay = r.top + r.height / 2; bx = ax - gap - bw; by = ay - bh / 2 - gap * 0.6; }
      if (g.side === "above") { ax = r.left + r.width / 2; ay = r.top; bx = ax - bw / 2 + gap; by = ay - gap - bh; }
      if (g.side === "below") { ax = r.left + r.width / 2; ay = r.bottom; bx = ax - bw / 2 + gap; by = ay + gap; }
      bx = clamp(bx, 10, innerWidth - bw - 10); by = clamp(by, 10, innerHeight - bh - 10);
      const lx = clamp(ax, bx, bx + bw), ly = clamp(ay, by, by + bh);
      g.box.style.transform = `translate(${bx.toFixed(1)}px, ${by.toFixed(1)}px)`;
      g.box.style.opacity = o.toFixed(3);
      g.line.setAttribute("x1", ax.toFixed(1)); g.line.setAttribute("y1", ay.toFixed(1));
      g.line.setAttribute("x2", lx.toFixed(1)); g.line.setAttribute("y2", ly.toFixed(1));
      g.line.setAttribute("opacity", o.toFixed(3)); g.dot.setAttribute("opacity", o.toFixed(3));
      g.dot.setAttribute("cx", ax.toFixed(1)); g.dot.setAttribute("cy", ay.toFixed(1));
    }
    // captions
    for (const c of this.captions) c.el.style.opacity = fade(t, c.from, c.to, 0.2).toFixed(3);
    // bars: grow 0.65 s (minimum jerk), then the gap lights up
    for (const g of this.barsCards) {
      const o = fade(t, g.from, g.to, 0.3);
      g.el.style.opacity = o.toFixed(3);
      if (o <= 0) continue;
      const k = minJerk(clamp((t - g.from - 0.15) / 0.65, 0, 1));
      g.a.style.height = `${(g.h * g.va / g.max * k).toFixed(1)}px`;
      g.b.style.height = `${(g.h * g.vb / g.max * k).toFixed(1)}px`;
      const q = minJerk(clamp((t - g.from - 0.85) / 0.45, 0, 1));
      g.gap.style.height = `${(g.h * (g.vb - g.va) / g.max * q).toFixed(1)}px`;
      g.gap.style.opacity = q.toFixed(3);
      for (const v of g.el.querySelectorAll<HTMLElement>("[data-bar-value]")) v.style.opacity = clamp((k - 0.7) / 0.3, 0, 1).toFixed(3);
    }
    // cards
    for (const c of this.cards) {
      const o = fade(t, c.from, c.to, 0.3);
      c.el.style.opacity = o.toFixed(3);
      if (c.drift) c.el.style.scale = String(1 + 0.012 * clamp((t - c.from) / Math.max(0.1, c.to - c.from), 0, 1));
    }
  }

  /** Visible tags right now, for the test log. */
  visibleTags(t: number) { return this.tags.filter((g) => t >= g.from && t < g.to).map((g) => ({ id: g.id, text: g.text })); }

  remove() { this.root.remove(); }
}
