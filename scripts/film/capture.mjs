/**
 * Film master: node scripts/film/capture.mjs [baseUrl]   (default http://localhost:4179, a `vite preview` of app/dist)
 * Plays the real page at 1920×1080 with ?tour=demo&rec=1&tourclock=manual, so film time advances only between frames:
 * every frame is exact, whatever the machine speed. Then renders the score offline (the page's own Web Audio graph),
 * mixes it under the voice, and writes video/flame-ledger-30s.mp4 (H.264, yuv420p, 1080p30), the .srt and 8 stills.
 */
import { chromium } from "playwright-core";
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const MUX_ONLY = process.argv.includes("--mux-only");
const BASE = process.argv.slice(2).find((a) => !a.startsWith("--")) ?? "http://localhost:4179";
const FPS = 30;
const FR = ROOT + "video/frames/", BUILD = ROOT + "video/build/", OUT = ROOT + "video/";
const bundle = JSON.parse(readFileSync(ROOT + "app/public/tour/tour.json", "utf8"));
const N = Math.floor(bundle.duration * FPS);
const sh = (a) => execFileSync("ffmpeg", ["-y", "-v", "error", ...a], { stdio: ["ignore", "pipe", "inherit"] });

if (!MUX_ONLY) rmSync(FR, { recursive: true, force: true });
mkdirSync(FR, { recursive: true }); mkdirSync(BUILD, { recursive: true }); mkdirSync(OUT + "stills", { recursive: true });

if (!MUX_ONLY) {
const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
const errors = [];
page.on("pageerror", (e) => errors.push(String(e)));
await page.goto(`${BASE}/?tour=demo&rec=1&mute=1&tourclock=manual`, { waitUntil: "networkidle" });
await page.waitForSelector('[data-testid="tour-start"]');
await page.click('[data-testid="tour-start"]');
await page.waitForFunction(() => typeof window.__tourAdvance === "function");
await page.waitForTimeout(300);
const t0 = Date.now();
for (let i = 0; i < N; i++) {
  await page.screenshot({ path: `${FR}${String(i).padStart(5, "0")}.jpg`, type: "jpeg", quality: 93 });
  await page.evaluate((dt) => window.__tourAdvance?.(dt), 1 / FPS);
  if (i % 150 === 0) console.log(`frame ${i}/${N} (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
}
const log = await page.evaluate(() => window.__tourLog);
const music = await page.evaluate(() => window.__tourRenderMusic());
writeFileSync(BUILD + "music.wav", Buffer.from(music, "base64"));
await browser.close();
writeFileSync(BUILD + "capture_log.json", JSON.stringify(log, null, 1));
const bad = log.filter((e) => (e.type === "click" || e.type === "tag") && !e.ok);
console.log(`captured ${N} frames; clicks ${log.filter((e) => e.type === "click").length}, failed checks ${bad.length}, page errors ${errors.length}`);
if (bad.length || errors.length) { console.log(JSON.stringify({ bad, errors }, null, 1)); process.exitCode = 1; }
}

// mix: voice (mono → stereo) + score, limiter; picture H.264 yuv420p
const dur = (N / FPS).toFixed(3);
sh(["-framerate", String(FPS), "-i", FR + "%05d.jpg", "-i", BUILD + "voice.wav", "-i", BUILD + "music.wav",
  "-filter_complex", "[1:a]aformat=channel_layouts=stereo,volume=1.0[v];[2:a]volume=0.85[m];[v][m]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100[a]",
  "-map", "0:v", "-map", "[a]", "-t", dur, "-vf", "scale=out_range=tv,format=yuv420p", "-color_range", "tv", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-r", String(FPS),
  "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart",
  // SI acknowledgement in the file metadata (Space Apps submission guide: SI audio must be acknowledged in text and metadata)
  "-metadata", "title=Flame Ledger: Space fire evidence, ranked for Moon-base air", "-metadata", "artist=Team OXIEDO (Rokib Al Dhin Raadh, Tanha Mahazabin)",
  "-metadata", "comment=Narration voice: AI-generated (ElevenLabs). Recorded from the live site https://flame-freefall-psi.vercel.app playing itself. Independent student project; not affiliated with or endorsed by NASA.",
  OUT + "flame-ledger-30s.mp4"]);
const probe = execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration:stream=codec_name,width,height,pix_fmt,r_frame_rate", "-of", "json", OUT + "flame-ledger-30s.mp4"]).toString();
writeFileSync(BUILD + "ffprobe.json", probe);
const pj = JSON.parse(probe);
console.log(`master: ${OUT}flame-ledger-30s.mp4 duration ${pj.format.duration} s; ${pj.streams.map((s) => s.codec_name + (s.width ? ` ${s.width}x${s.height} ${s.pix_fmt} ${s.r_frame_rate}` : "")).join(", ")}`);

// subtitles: one sentence per cue, the same split the overlay uses
const cues = [];
for (const l of bundle.lines) {
  let cur = [];
  for (const tok of l.show) { cur.push(tok); if (/[.?!]['’”]?$/.test(tok.text)) { cues.push({ l, toks: cur }); cur = []; } }
  if (cur.length) cues.push({ l, toks: cur });
}
const ts = (s) => { const ms = Math.round(s * 1000); const h = Math.floor(ms / 3600000), m = Math.floor(ms / 60000) % 60, ss = Math.floor(ms / 1000) % 60; return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:${String(ss).padStart(2, "0")},${String(ms % 1000).padStart(3, "0")}`; };
const srt = cues.map((c, i) => {
  const a = c.l.words[c.toks[0].from].start, b = Math.min(c.l.words[c.toks.at(-1).to].end + 0.35, cues[i + 1] ? cues[i + 1].l.words[cues[i + 1].toks[0].from].start - 0.05 : bundle.duration);
  return `${i + 1}\n${ts(a)} --> ${ts(b)}\n${c.toks.map((t) => t.text).join(" ")}\n`;
}).join("\n");
writeFileSync(OUT + "flame-ledger-30s.srt", srt);

// eight stills from the master, one per beat
const L = (id) => bundle.lines.find((l) => l.id === id);
function W(id, i, d) { return L(id).words[i].start + d; }
const at = { "1-title": 1.0, "2-why": W("L2", 3, 0.2), "3-name": W("L3", 2, 0), "4-reorder": W("L4", 2, 0.35), "5-bars": L("L4").end + 0.7,
  "6-answer": W("L5", 6, 0.3), "7-refusal": W("L6", 7, 0), "8-end": bundle.duration - 0.5 };
rmSync(OUT + "stills", { recursive: true, force: true }); mkdirSync(OUT + "stills", { recursive: true });
for (const [name, s] of Object.entries(at)) sh(["-ss", s.toFixed(3), "-i", OUT + "flame-ledger-30s.mp4", "-frames:v", "1", OUT + `stills/${name}.png`]);
console.log(`srt: ${cues.length} cues; stills: ${Object.keys(at).join(", ")}`);
