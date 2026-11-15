/**
 * Film voice + timing bundle.
 *   node --env-file=.env scripts/narration/voice.mjs --dry-run       # print characters and cost, call nothing
 *   node --env-file=.env scripts/narration/voice.mjs --max 1500      # generate (or reuse the cache), write the bundle
 *   node scripts/narration/voice.mjs --captions-only                 # no voice: word timings from a fixed rate
 *   node --env-file=.env scripts/narration/voice.mjs --voice <id> --only L1 --max 100   # audition: one line, one voice
 *
 * One ElevenLabs request for the whole script (consistent prosody), POST /v1/text-to-speech/{voice}/with-timestamps,
 * model eleven_v3, mp3 44.1 kHz. Per-character timestamps -> per-word. Each line is then cut from the take at its own word
 * boundaries and re-spaced with fixed gaps, so the picture can be cued to exact words. Cached by
 * sha256(text + voice + model + settings + format): a cached take costs nothing.
 *
 * Writes app/public/tour/tour.json (+ voice.mp3) and video/build/voice.wav (for the master mux).
 * The key is read from process.env only and never printed, logged or written.
 */
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { buildLines, buildTags, loadData, numbers, GAPS } from "./lines.mjs";

const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const CACHE = ROOT + "scripts/narration/cache/";
const OUT = ROOT + "app/public/tour/";
const BUILD = ROOT + "video/build/";
/** Premade voices auditioned on line 1 (docs/plan/VOICE_SPEND.md); the default is the one picked for the film. */
export const VOICES = {
  JBFqnCBsd6RMkjVDRZzb: "George (ElevenLabs premade)",
  pFZP5JQG7iQjIQuC4Bku: "Lily (ElevenLabs premade)",
  cjVigY5qzO86Huf0OWal: "Eric (ElevenLabs premade)",
};
const argv0 = process.argv.slice(2);
const voiceId = argv0.includes("--voice") ? argv0[argv0.indexOf("--voice") + 1] : "JBFqnCBsd6RMkjVDRZzb";
if (!VOICES[voiceId]) throw new Error(`unknown voice ${voiceId}`);
export const VOICE = { id: voiceId, name: VOICES[voiceId] };
export const MODEL = "eleven_multilingual_v2";
export const FORMAT = "mp3_44100_128";
export const MAX_TOTAL_S = 28.5;
/** TAIL_S holds the end card (≥ 2 s) after the last word. Gaps come from lines.mjs (silent beats are part of the script). */
const LEAD_S = 0.15, TAIL_S = 2.05, MIN_GAP_S = 0.15, CAPTION_WPS = 2.7;

const args = process.argv.slice(2);
const flag = (f) => args.includes(f);
const opt = (f, d) => (args.includes(f) ? args[args.indexOf(f) + 1] : d);
const speed = Number(opt("--speed", "1.0"));
if (speed > 1.05) throw new Error("speed is capped at 1.05 (Rokib)");
/** Documentary read: stability medium, style low (Rokib). */
const settings = { stability: 0.5, similarity_boost: 0.75, style: 0.1, speed };
const sh = (cmd, a) => execFileSync(cmd, a, { stdio: ["ignore", "pipe", "pipe"] }).toString();

function wordSpans(text, alignment, offset, nWords) {
  // character index ranges of each whitespace-separated word of `text`, which starts at `offset` in the full take
  const spans = [];
  const re = /\S+/g;
  let m;
  while ((m = re.exec(text))) spans.push([offset + m.index, offset + m.index + m[0].length - 1]);
  if (spans.length !== nWords) throw new Error("word count mismatch");
  const st = alignment.character_start_times_seconds, en = alignment.character_end_times_seconds;
  return spans.map(([a, b]) => ({ start: st[a], end: en[b] }));
}

const lineKey = (l) => createHash("sha256").update(JSON.stringify({ text: l.sayText, voice: VOICE.id, model: MODEL, settings, format: FORMAT })).digest("hex").slice(0, 16);
const PAUSE_KEEP_S = 0.14;   // a pause inside a line is shortened to this (never removed)

/** Silence intervals inside [a, b] of a wav, longer than PAUSE_KEEP_S + 0.04. */
function pauses(wav, a, b) {
  const log = execFileSync("ffmpeg", ["-v", "info", "-ss", a.toFixed(4), "-to", b.toFixed(4), "-i", wav, "-af", "silencedetect=noise=-38dB:d=0.18", "-f", "null", "-"], { stdio: ["ignore", "pipe", "pipe"] });
  const s = log.toString() + "";
  const out = [];
  const err = execFileSync("sh", ["-c", `ffmpeg -v info -ss ${a.toFixed(4)} -to ${b.toFixed(4)} -i '${wav}' -af silencedetect=noise=-38dB:d=0.18 -f null - 2>&1`]).toString();
  let st = null;
  for (const line of (s + err).split("\n")) {
    const m1 = /silence_start: ([\d.]+)/.exec(line); if (m1) st = Number(m1[1]);
    const m2 = /silence_end: ([\d.]+)/.exec(line); if (m2 && st != null) { out.push([a + st, a + Number(m2[1])]); st = null; }
  }
  // de-duplicate (both streams may report the same interval)
  return out.filter((x, i) => out.findIndex((y) => Math.abs(y[0] - x[0]) < 1e-3) === i);
}

async function main() {
  const data = loadData();
  const only = opt("--only", null);
  const lines = buildLines(data).filter((l) => !only || l.id === only);
  const chars = lines.reduce((s, l) => s + l.sayText.length, 0);
  const keys = lines.map(lineKey);
  const uncached = lines.filter((l, i) => !existsSync(CACHE + keys[i] + ".json"));
  const bill = uncached.reduce((s, l) => s + l.sayText.length, 0);
  console.log(`narration: ${lines.length} lines, ${lines.reduce((s, l) => s + l.say.length, 0)} words, ${chars} characters; voice ${VOICE.name}, ${MODEL}, speed ${speed}; one take per line, ${lines.length - uncached.length}/${lines.length} cached`);
  if (flag("--dry-run")) {
    console.log(`dry run: would bill ${bill} characters (about ${bill} credits at 1 credit per character). Nothing sent.`);
    return;
  }
  mkdirSync(OUT, { recursive: true }); mkdirSync(BUILD, { recursive: true }); mkdirSync(CACHE, { recursive: true });
  const tags = buildTags(data);
  if (flag("--captions-only") || (bill && !process.env.ELEVENLABS_API_KEY)) {
    let t = LEAD_S;
    const out = lines.map((l, i) => {
      if (i) t += GAPS[l.id] ?? 0.3;
      const words = l.say.map((w) => { const s = t; t += 1 / CAPTION_WPS; return { say: w, start: +s.toFixed(3), end: +(t - 0.05).toFixed(3) }; });
      return { id: l.id, cue: l.cue, start: words[0].start, end: words.at(-1).end, words, show: l.show, sayText: l.sayText, showText: l.showText };
    });
    return writeBundle(out, t + TAIL_S, null, tags, data);
  }
  if (bill) {
    const max = Number(opt("--max", "0"));
    if (!max || bill > max) throw new Error(`refusing to bill ${bill} characters: pass --max >= ${bill}`);
    for (const l of uncached) {
      const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${VOICE.id}/with-timestamps?output_format=${FORMAT}`, {
        method: "POST",
        headers: { "xi-api-key": process.env.ELEVENLABS_API_KEY, "content-type": "application/json" },
        body: JSON.stringify({ text: l.sayText, model_id: MODEL, voice_settings: settings }),
      });
      if (!r.ok) throw new Error(`ElevenLabs HTTP ${r.status}: ${(await r.text()).slice(0, 300).replace(/sk_[A-Za-z0-9]+/g, "[redacted]")}`);
      const j = await r.json();
      const k = lineKey(l);
      writeFileSync(CACHE + k + ".mp3", Buffer.from(j.audio_base64, "base64"));
      writeFileSync(CACHE + k + ".json", JSON.stringify({ text: l.sayText, voice: VOICE, model: MODEL, settings, format: FORMAT, alignment: j.alignment }, null, 1));
      console.log(`generated ${l.id} (${k}): ${l.sayText.length} characters billed`);
    }
  }
  if (only) {
    // Audition: report the take's length and pace, write nothing else.
    const take = JSON.parse(readFileSync(CACHE + keys[0] + ".json", "utf8"));
    const al = take.alignment, dur = al.character_end_times_seconds.at(-1) - al.character_start_times_seconds[0];
    console.log(`audition ${VOICE.name}: ${only} ${dur.toFixed(2)} s, ${(lines[0].say.length / dur).toFixed(2)} words/s, file scripts/narration/cache/${keys[0]}.mp3`);
    return;
  }
  // Per line: cut at its word boundaries, shorten inner pauses to PAUSE_KEEP_S, remap the word times.
  const cuts = lines.map((l, i) => {
    const take = JSON.parse(readFileSync(CACHE + keys[i] + ".json", "utf8"));
    if (take.alignment.characters.join("") !== l.sayText) throw new Error(`${l.id}: alignment does not match the line text`);
    const wav = BUILD + `take_${l.id}.wav`;
    sh("ffmpeg", ["-y", "-v", "error", "-i", CACHE + keys[i] + ".mp3", "-ar", "44100", "-ac", "1", wav]);
    const ws = wordSpans(l.sayText, take.alignment, 0, l.say.length);
    const a = Math.max(0, ws[0].start - 0.04), b = ws.at(-1).end + 0.12;
    const drop = pauses(wav, a, b).map(([s, e]) => [s + PAUSE_KEEP_S / 2, e - PAUSE_KEEP_S / 2]).filter(([s, e]) => e - s > 0.02);
    const removedBefore = (t) => drop.reduce((acc, [s, e]) => acc + (t >= e ? e - s : t > s ? t - s : 0), 0);
    const map = (t) => t - a - removedBefore(t);
    const f = BUILD + `line_${l.id}.wav`;
    const sel = drop.length ? `aselect='not(${drop.map(([s, e]) => `between(t,${(s - a).toFixed(4)},${(e - a).toFixed(4)})`).join("+")})',asetpts=N/SR/TB,` : "";
    sh("ffmpeg", ["-y", "-v", "error", "-ss", a.toFixed(4), "-to", b.toFixed(4), "-i", wav, "-af", `${sel}afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse`, f]);
    const dur = Number(sh("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).trim());
    return { l, ws: ws.map((w) => ({ start: map(w.start), end: map(w.end) })), dur, f, trimmed: drop.reduce((s, [x, y]) => s + y - x, 0) };
  });
  const speech = cuts.reduce((s, c) => s + c.dur, 0);
  let gaps = cuts.slice(1).map((c) => GAPS[c.l.id] ?? 0.3);
  const budget = MAX_TOTAL_S - LEAD_S - TAIL_S - speech;
  const sum = gaps.reduce((s, g) => s + g, 0);
  if (budget < sum) gaps = gaps.map((g) => Math.max(MIN_GAP_S, g * budget / sum));
  const total = LEAD_S + speech + gaps.reduce((s, g) => s + g, 0) + TAIL_S;
  console.log(`per line (s): ${cuts.map((c) => `${c.l.id} ${c.dur.toFixed(2)}${c.trimmed > 0.01 ? ` (-${c.trimmed.toFixed(2)})` : ""}`).join(", ")}`);
  console.log(`speech ${speech.toFixed(2)} s, gaps ${gaps.map((g) => g.toFixed(2)).join("/")}, total ${total.toFixed(2)} s (cap ${MAX_TOTAL_S})`);
  if (total > MAX_TOTAL_S + 1e-6) throw new Error(`film would run ${total.toFixed(2)} s > ${MAX_TOTAL_S} s`);
  const parts = [];
  const sil = (d, name) => { sh("ffmpeg", ["-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", d.toFixed(4), BUILD + name]); parts.push(BUILD + name); };
  let t = LEAD_S;
  sil(LEAD_S, "s_lead.wav");
  const out = cuts.map((c, i) => {
    if (i) { sil(gaps[i - 1], `s_${i}.wav`); t += gaps[i - 1]; }
    parts.push(c.f);
    const base = t;
    const words = c.l.say.map((w, k) => ({ say: w, start: +(base + c.ws[k].start).toFixed(3), end: +(base + c.ws[k].end).toFixed(3) }));
    t += c.dur;
    return { id: c.l.id, cue: c.l.cue, start: words[0].start, end: words.at(-1).end, words, show: c.l.show, sayText: c.l.sayText, showText: c.l.showText };
  });
  sil(TAIL_S, "s_tail.wav");
  writeFileSync(BUILD + "concat.txt", parts.map((p) => `file '${p}'`).join("\n"));
  sh("ffmpeg", ["-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", BUILD + "concat.txt", "-c:a", "pcm_s16le", BUILD + "voice.wav"]);
  sh("ffmpeg", ["-y", "-v", "error", "-i", BUILD + "voice.wav", "-c:a", "libmp3lame", "-b:a", "192k", OUT + "voice.mp3"]);
  const measured = Number(sh("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", BUILD + "voice.wav"]).trim());
  writeBundle(out, measured, { ...VOICE, model: MODEL, settings, takes: keys, file: "voice.mp3" }, tags, data);
}

function writeBundle(lines, duration, voice, tags, data) {
  const bundle = { version: 1, duration: +duration.toFixed(3), voice, numbers: numbers(data), tags, lines };
  writeFileSync(OUT + "tour.json", JSON.stringify(bundle, null, 1) + "\n");
  console.log(`wrote app/public/tour/tour.json: ${lines.length} lines, duration ${bundle.duration} s, voice ${voice ? `${voice.model}, ${voice.takes.length} takes` : "none (captions only)"}`);
}

main().catch((e) => { console.log(`voice: ${String(e.message ?? e).replace(/sk_[A-Za-z0-9]+/g, "[redacted]")}`); process.exitCode = 1; });
