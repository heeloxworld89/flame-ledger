// The film (script A, "The gap, and it says so"), beat by beat. Each beat waits on a spoken word from tour.json, so the
// voice drives the picture. All clicks go through real controls (preset chips, tabs, the question chip, a citation mark).
import type { Director } from "./director";

const SITE = "flame-freefall-psi.vercel.app";
export const CREDIT = "Rokib Al Dhin Raadh · Team OXIEDO";
export const TAGLINE = "Space fire evidence, ranked for Moon-base air";

export async function film(d: Director) {
  const { overlay: o, camera: cam, bundle } = d;
  const L = (id: string) => d.line(id);
  const W = (id: string, i: number) => d.word(id, i);
  const tags = bundle.tags;
  const gap = bundle.numbers.lunar as { id: string; preset: number; hi: number };
  const q = (sel: string) => () => document.querySelector(sel);
  const end = bundle.duration;
  const tab = (name: string) => () => [...document.querySelectorAll('[role="tab"]')].find((b) => b.textContent?.trim() === name) ?? null;

  // 0:00 title card (name + team) over the Brief while line 1 plays; then "why": the challenge's own sentence in focus
  o.card(`<div style="display:grid;gap:${d.px(12)};justify-items:center"><div style="font:600 ${d.px(84)} 'IBM Plex Sans',sans-serif;color:#e6edf3;letter-spacing:-.02em">Flame Ledger</div>` +
    `<div style="font:500 ${d.px(34)} 'IBM Plex Sans',sans-serif;color:#9aa7b4">${CREDIT}</div>` +
    `<div style="font:400 ${d.px(26)} 'IBM Plex Sans',sans-serif;color:#9aa7b4">NASA Space Apps 2026 · Flame in Freefall</div></div>`,
    0, 1.6, "inset:0;display:grid;place-items:center;background:rgba(6,9,13,.93)", "tour-title");
  cam.zoomTo(q('[data-testid="brief-why"]'), 1.08, 3.2);
  o.setFocus(q('[data-testid="brief-why"]'), 1.8, L("L3").start - 0.1, 8);
  o.caption(tags.air, 1.55, W("L2", 0).start - 0.12);
  o.caption(tags.why, W("L2", 0).start, L("L2").end + 0.35);

  // 0:06 name + tagline, then who it's for; the Rank card comes into frame and ISS cabin is picked (set-up for the reorder)
  await d.until(L("L3").start - 0.25);
  o.card(`<div style="display:grid;gap:${d.px(10)};justify-items:center"><div style="font:600 ${d.px(64)} 'IBM Plex Sans',sans-serif;color:#e6edf3;letter-spacing:-.02em">Flame Ledger</div>` +
    `<div style="font:400 ${d.px(34)} 'IBM Plex Sans',sans-serif;color:#e6edf3">${TAGLINE}</div></div>`,
    L("L3").start - 0.25, W("L3", 5).end + 0.1,
    `left:50%;top:50%;translate:-50% -50%;padding:${d.px(26)} ${d.px(48)};border-radius:${d.px(16)};background:rgba(8,11,16,.94);border:2px solid #f5a524`, "tour-name");
  cam.zoomTo(q('[data-testid="brief-top5"]'), 1.12, 1.2);
  o.setFocus(q('[data-testid="brief-top5"]'), W("L3", 5).end, L("L5").start - 0.4, 8);
  o.caption(tags.who, W("L3", 5).end + 0.1, L("L4").start + 0.4);
  d.cursor.show();
  const chip = (re: RegExp) => () => [...document.querySelectorAll('[data-testid="brief-preset-chips"] button')].find((b) => re.test(b.textContent ?? "")) ?? null;
  const topRow = () => document.querySelector('[data-testid="brief-rank-row"]');
  await d.click(chip(/^ISS cabin/), "ISS cabin", { at: W("L3", 7).start });

  // 0:10 "Pick Moon-base air": the list reorders (animated), the top card lights up, the camera pushes in
  await d.click(chip(/^Lunar habitat/), "Lunar habitat", { at: W("L4", 1).start });
  cam.zoomTo(q('[data-testid="brief-top5"]'), 1.3, 0.9);
  await d.until(d.t() + 0.75);
  d.checkTag("top", gap.id, (topRow()?.textContent ?? "").includes(gap.id) ? gap.id : `top row: ${topRow()?.textContent?.slice(0, 40)}`);

  // 0:11 the wow frame: 22% vs 34%, two big bars, the gap lit, held in silence after the line
  const barsFrom = W("L4", 3).start;
  d.cursor.hide();
  o.bars({ a: { label: "BASS-II (ISS), ranked first", value: Math.round(gap.hi) }, b: { label: "Moon-base air", value: Math.round(gap.preset) },
    note: "Oxygen share by volume; pressures differ", gapLabel: "the gap" }, barsFrom, L("L5").start + 0.05);
  o.caption(tags.gap, barsFrom + 0.3, L("L5").start);
  d.checkTag("gap", tags.gap, `Ranked first: ${Math.round(gap.hi)}% vs ${Math.round(gap.preset)}%, by volume`);

  // 0:15 interpret: the lunar question, cited sentences; a citation mark opens its source
  await d.until(L("L5").start - 0.6);
  cam.zoomTo(null, 1, 0.5);
  d.cursor.show();
  await d.click(tab("Interpreter"), "Interpreter", { at: L("L5").start - 0.05 });
  const lunarChip = () => [...document.querySelectorAll('[data-testid="preset-chip"]')].find((b) => /lunar habitat/i.test(b.textContent ?? "")) ?? null;
  await d.click(lunarChip, "ask: lunar habitat", { at: W("L5", 2).start });
  o.setFocus(q('[data-testid="answer-ok"]'), d.t() + 0.1, L("L6").start - 0.1, 8);
  o.caption(tags.cached, d.t() + 0.15, L("L6").start - 0.1);
  const cite = () => document.querySelectorAll('[data-testid="citation-badge"]')[0] ?? null;
  await d.click(cite, "open source [1]", { at: W("L5", 5).start });
  await d.until(d.t() + 0.25);
  d.checkTag("receipt", "receipt open", document.querySelector('[data-testid="panel-receipt"]')?.textContent?.trim() ? "receipt open" : "no receipt");

  // 0:18 the refusal: this exact air in Moon gravity is not in its sources, and it says so
  const refused = q('[data-testid="not-in-sources"]');
  await d.until(L("L6").start - 0.15);
  d.cursor.hide();
  cam.zoomTo(refused, 1.18, 0.8);
  o.setFocus(refused, L("L6").start, L("L7").start - 0.1, 10);
  o.caption(tags.refusal, W("L6", 3).start, L("L7").start - 0.15);
  d.checkTag("refusal", tags.refusal, /34% O2 and 8\.2 psia in lunar gravity: Not in the PSI dataset or indexed NASA reports\./i.test(refused()?.textContent ?? "") ? tags.refusal : `refusal: ${refused()?.textContent?.slice(0, 80)}`);

  // 0:22 the future: back to the Brief, the challenge's "no partial-gravity data yet"
  await d.until(L("L7").start - 0.5);
  cam.zoomTo(null, 1, 0.45);
  d.cursor.show();
  await d.click(tab("Brief"), "Brief", { at: L("L7").start - 0.05 });
  d.cursor.hide();
  cam.zoomTo(q('[data-testid="brief-why"]'), 1.08, 2.0);
  o.setFocus(q('[data-testid="brief-why"]'), L("L7").start + 0.2, L("L7").end, 8);

  // 0:26 end card, held to the end (≥ 2 s); the page keeps moving underneath
  const cardAt = L("L7").end - 0.2;
  await d.until(cardAt - 0.1);
  cam.zoomTo(null, 1.04, end - d.t());
  o.card(`<div style="display:grid;gap:${d.px(16)};justify-items:center;text-align:center">
      <div style="font:600 ${d.px(84)} 'IBM Plex Sans',sans-serif;color:#e6edf3;letter-spacing:-.02em">Flame Ledger</div>
      <div style="font:400 ${d.px(38)} 'IBM Plex Sans',sans-serif;color:#e6edf3">${TAGLINE}</div>
      <div style="font:600 ${d.px(40)} 'IBM Plex Mono',monospace;color:#f5a524">${SITE}</div>
      <div style="font:500 ${d.px(32)} 'IBM Plex Sans',sans-serif;color:#e6edf3;margin-top:${d.px(8)}">Team OXIEDO</div>
      <div style="font:400 ${d.px(20)} 'IBM Plex Sans',sans-serif;color:#9aa7b4">Independent student project; not affiliated with or endorsed by NASA</div>
    </div>`, cardAt, end + 5, "inset:0;display:grid;place-items:center;background:rgba(6,9,13,.9)", "tour-end", false);
  await d.until(end);
}
