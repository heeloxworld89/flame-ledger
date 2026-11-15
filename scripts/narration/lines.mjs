/**
 * Film narration, built from the shipped JSON (app/public/data). Markup: {{say|show}}. The voice speaks the "say" part and
 * the subtitle shows the "show" part, so the voice says "ninety-nine of one hundred ten" while the subtitle shows "99/110".
 * Every number comes from a data file (or, for 30%, from the challenge text); the receipts are listed in docs/pitch/FILM_SCRIPT.md.
 * Pure: buildLines(data) never touches the network. scripts/narration/voice.mjs and the narration test both call it.
 */
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const read = (p) => JSON.parse(readFileSync(ROOT + p, "utf8"));

export function loadData() {
  return {
    accuracy: read("app/public/data/accuracy.json"),
    sensitivity: read("app/public/data/sensitivity.json"),
    rank: read("app/public/data/rank.json"),
    cards: read("app/public/data/investigations.json"),
    ucurve: read("app/public/data/hero_ucurve.json"),
    challenge: readFileSync(ROOT + "docs/CHALLENGE.md", "utf8"),
  };
}

const ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
  "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"];
const TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"];

/** Integers 0–999 as English words ("one hundred ten", "ninety-nine"). */
export function intWords(n) {
  if (!Number.isInteger(n) || n < 0 || n > 999) throw new Error(`intWords: ${n}`);
  if (n < 20) return ONES[n];
  if (n < 100) return TENS[Math.floor(n / 10)] + (n % 10 ? "-" + ONES[n % 10] : "");
  return ONES[Math.floor(n / 100)] + " hundred" + (n % 100 ? " " + intWords(n % 100) : "");
}

/** A decimal read digit by digit after the point: 1.96 -> "one point nine six". */
export function decimalWords(s) {
  const [i, f = ""] = String(s).split(".");
  return [intWords(Number(i)), ...(f ? ["point", ...[...f].map((d) => ONES[Number(d)])] : [])].join(" ");
}

const cap = (s) => s[0].toUpperCase() + s.slice(1);

export function numbers(data) {
  const route = data.sensitivity.routes.find((r) => r.route_id === "compensation_factor");
  const ps = route.variants[0].parameters;
  const derived = (ub) => ps.find((p) => p.method === "derived" && p.name.includes(`U_b = ${ub} cm/s`)).value;
  const printed = ps.find((p) => p.method === "printed" && /as printed/.test(p.name)).value;
  const pos = (preset, id) => data.rank.rankings.find((r) => r.preset_id === preset).rows.findIndex((x) => x.investigation_id === id) + 1;
  const flex2 = data.cards.cards.find((c) => c.psi_id === "PSI-68");
  if (!/will likely be 30% or greater/.test(data.challenge)) throw new Error("challenge text no longer says 30% or greater");
  const tm = data.ucurve.minimum.lowest_limit_o2.prov.find((p) => p.source_id === "tm").locator;
  return {
    o2_floor_pct: 30,
    n_cards: data.cards.cards.length,
    flex2: { acronym: flex2.acronym, iss: pos("iss", "PSI-68"), lunar: pos("lunar", "PSI-68") },
    cf_hi: derived(35).toFixed(2), cf_lo: derived(17).toFixed(2), cf_printed: String(printed),
    ub_hi: 35, ub_lo: 17,
    blind: data.accuracy.blind_correct, n: data.accuracy.n_scored,
    blind_ci: [Math.round(data.accuracy.blind_wilson_ci_low * 100), Math.round(data.accuracy.blind_wilson_ci_high * 100)],
    run: data.ucurve.minimum.lowest_limit_run_id,
    tm_table: /table=([^;]+)/.exec(tm)[1],
    lunar: lunarGap(data),
  };
}

/** Lunar preset O₂ vs the top-ranked study's recorded range, read from the ranker's own reason string (rank.json). */
export function lunarGap(data) {
  const top = data.rank.rankings.find((r) => r.preset_id === "lunar").rows[0];
  const reason = top.components.find((c) => c.name === "o2_fraction_overlap").reason;
  const m = /preset ([\d.]+)% O2 is ([\d.]+) pts outside card range ([\d.]+)-([\d.]+) vol%/.exec(reason);
  if (!m) throw new Error(`lunar top row reason changed: ${reason}`);
  const [, preset, gap, lo, hi] = m.map(Number);
  if (!(preset > hi)) throw new Error("lunar top row no longer tops out below the preset");
  return { id: top.investigation_id, preset, hi, lo, gap };
}

/** Script A ("The gap, and it says so"), panel PASS round 4, in order. `cue` names the picture beat (app/src/tour/script.ts). */
export function buildLines(data) {
  if (!/will likely be 30% or greater/.test(data.challenge) || !/much more flammable/.test(data.challenge)) throw new Error("challenge text changed");
  const raw = [
    ["L1", "title", "Moon-base air: likely thinner, but more of it oxygen."],
    ["L2", "why", "That makes materials much more flammable."],
    ["L3", "name", "Flame Ledger ranks NASA's fire studies against that air."],
    ["L4", "gap", "Pick Moon-base air. Ranked first? A far smaller oxygen share."],
    ["L5", "interpret", "Ask its AI: every sentence cites its source."],
    ["L6", "refusal", "Moon-base oxygen, Moon gravity? Not in its sources, it says."],
    ["L7", "future", "Until tests fill that gap, see where evidence ends."],
  ];
  return raw.map(([id, cue, markup]) => ({ id, cue, markup, ...parse(markup) }));
}

/** Silence before each line, in seconds (silent beats after the hook, the reveal and the refusal). */
export const GAPS = { L2: 0.15, L3: 0.45, L4: 0.17, L5: 1.5, L6: 0.15, L7: 0.4 };

/** On-screen captions (≤7 words), built from the same data the UI shows. */
export function buildTags(data) {
  const g = lunarGap(data);
  return {
    air: "Thinner air, bigger oxygen share",
    why: "More oxygen share, more flammable",
    who: "Summarize, rank, interpret: for habitat engineers",
    gap: `Ranked first: ${Math.round(g.hi)}% vs ${Math.round(g.preset)}%, by volume`,
    cached: "Cached answer, every quote checked",
    refusal: "This air, Moon gravity: not in sources",
  };
}

/**
 * Parse markup into spoken words and subtitle tokens. Each subtitle token covers a range of spoken words, so the
 * subtitle lights "99/110" for exactly as long as "ninety-nine of one hundred ten" is being said.
 */
export function parse(markup) {
  const say = [];
  const show = [];
  const re = /\{\{([^|}]+)\|([^}]+)\}\}|(\S+)/g;
  // Tokenize while keeping punctuation glued to the preceding token.
  let m;
  const parts = [];
  while ((m = re.exec(markup))) parts.push(m);
  for (const p of parts) {
    if (p[1] != null) {
      const sw = p[1].split(/\s+/);
      // trailing punctuation directly after the }} belongs to both forms
      const tail = /^[.,:;!?']+/.exec(markup.slice(p.index + p[0].length))?.[0] ?? "";
      const from = say.length;
      sw.forEach((w, i) => say.push(i === sw.length - 1 ? w + tail : w));
      show.push({ text: p[2] + tail, from, to: say.length - 1 });
    } else {
      const w = p[3];
      if (/^[.,:;!?']+$/.test(w)) continue; // punctuation already attached
      const clean = w.replace(/\{\{.*$/, "");
      say.push(clean);
      show.push({ text: clean, from: say.length - 1, to: say.length - 1 });
    }
  }
  return { say, show, sayText: say.join(" "), showText: show.map((s) => s.text).join(" ") };
}
