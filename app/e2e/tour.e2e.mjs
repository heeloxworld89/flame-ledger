// Tour test: node app/e2e/tour.e2e.mjs [baseUrl]   (default http://localhost:4179, a `vite preview` of app/dist)
// Runs the film at ?tourspeed=12 at 1920×1080 and 1440×900 and asserts: no page errors; every line spoken once, in
// order; every click lands on a visible control under the cursor tip; tags match the data; film duration ≤ 29.5 s;
// the page is restored after exit (also after Esc); the tour is absent on a phone and under reduced motion.
import { chromium } from "playwright-core";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { buildLines, buildTags, loadData } from "../../scripts/narration/lines.mjs";

const BASE = process.argv[2] ?? "http://localhost:4179";
const MAX_S = 29.5;
const bundle = JSON.parse(readFileSync(fileURLToPath(new URL("../public/tour/tour.json", import.meta.url)), "utf8"));
const data = loadData();
const tags = buildTags(data);
const ids = buildLines(data).map((l) => l.id);
let failures = 0;
const check = (cond, msg) => { console.log(`${cond ? "  ok  " : "  FAIL"} ${msg}`); if (!cond) failures++; };

const snapshot = (p) => p.evaluate(() => ({
  tab: document.querySelector('[role="tab"][aria-selected="true"]')?.textContent?.trim(),
  scroll: Math.round(scrollY),
  main: (document.querySelector("main")?.innerText ?? "").slice(0, 4000),
  transform: document.getElementById("root").style.transform,
  layers: document.querySelectorAll("[data-tour-layer]").length,
}));

const browser = await chromium.launch({ channel: "chrome", headless: true });
check(bundle.duration <= MAX_S, `bundle duration ${bundle.duration} s ≤ ${MAX_S} s`);

for (const [w, h] of [[1920, 1080], [1440, 900]]) {
  console.log(`\n${w}×${h}`);
  const page = await browser.newPage({ viewport: { width: w, height: h } });
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  await page.goto(`${BASE}/?tour=demo&tourspeed=12&mute=1`, { waitUntil: "networkidle" });
  await page.waitForSelector('[data-testid="tour-start"]', { timeout: 15000 });
  const before = await page.evaluate(() => ({ tab: document.querySelector('[role="tab"][aria-selected="true"]')?.textContent?.trim(), scroll: Math.round(scrollY) }));
  const wall0 = Date.now();
  await page.click('[data-testid="tour-start"]');
  const beforeFull = await snapshot(page);
  await page.waitForFunction(() => ["done", "aborted", "error"].includes(window.__tourState?.phase), null, { timeout: 30000 });
  const wall = (Date.now() - wall0) / 1000;
  await page.waitForTimeout(400);
  const log = await page.evaluate(() => window.__tourLog);
  const after = await snapshot(page);
  const end = log.find((e) => e.type === "end");
  check(errors.length === 0, `no page errors${errors.length ? ": " + errors.slice(0, 3).join(" | ") : ""}`);
  check(end?.phase === "done", `film finished (${end?.phase}${end?.error ? ": " + end.error : ""})`);
  const spoken = log.filter((e) => e.type === "line").map((e) => e.id);
  check(JSON.stringify(spoken) === JSON.stringify(ids), `every line spoken once, in order (${spoken.join(" ")})`);
  const clicks = log.filter((e) => e.type === "click");
  check(clicks.length >= 6, `${clicks.length} clicks`);
  for (const c of clicks) check(c.ok, `click "${c.label}" lands on its control (${c.hit})`);
  const missing = log.filter((e) => e.type === "missing");
  check(missing.length === 0, `no missing targets${missing.length ? ": " + missing.map((m) => m.what).join(", ") : ""}`);
  const tagLog = log.filter((e) => e.type === "tag");
  for (const g of tagLog) check(g.ok, `tag/readout ${g.id}: shown "${g.expected}", page says "${g.observed}"`);
  for (const [id, text] of Object.entries(bundle.tags)) check(tags[id] === text, `tag ${id} in the bundle matches the data ("${text}")`);
  check(end && end.filmT <= MAX_S, `film time ${end?.filmT} s ≤ ${MAX_S} s`);
  check(end && end.wall <= end.filmT / 12 + 4, `wall time ${wall.toFixed(1)} s at 12× (film ${end?.filmT} s)`);
  check(after.layers === 0 && after.transform === "", "overlays removed, zoom reset");
  check(after.tab === before.tab && after.scroll === before.scroll, `restored tab "${after.tab}" and scroll ${after.scroll}`);
  check(after.main === beforeFull.main, "page content identical to before the film");
  // abort path: Esc mid-film restores too
  await page.goto(`${BASE}/?tour=demo&tourspeed=4&mute=1`, { waitUntil: "networkidle" });
  await page.click('[data-testid="tour-start"]');
  await page.waitForFunction(() => (window.__tourState?.t ?? 0) > 12, null, { timeout: 20000 });
  await page.keyboard.press("Escape");
  await page.waitForFunction(() => window.__tourState?.phase === "aborted", null, { timeout: 5000 });
  await page.waitForTimeout(400);
  const ab = await snapshot(page);
  check(ab.layers === 0 && ab.transform === "" && ab.tab === "Brief" && ab.scroll === 0, `Esc at ${(await page.evaluate(() => window.__tourState.t)).toFixed(1)} s restores the page (tab ${ab.tab}, scroll ${ab.scroll})`);
  await page.close();
}

console.log("\nphone and reduced motion");
for (const [label, opts] of [["390×844 phone", { viewport: { width: 390, height: 844 } }], ["1920×1080 reduced motion", { viewport: { width: 1920, height: 1080 }, reducedMotion: "reduce" }]]) {
  const page = await browser.newPage(opts);
  await page.goto(`${BASE}/?tour=demo`, { waitUntil: "networkidle" });
  await page.waitForTimeout(1200);
  const st = await page.evaluate(() => ({ phase: window.__tourState?.phase, gate: !!document.querySelector('[data-testid="tour-start"]') }));
  check(!st.gate && st.phase === "unavailable", `${label}: no tour (${st.phase})`);
  await page.close();
}
await browser.close();
console.log(failures ? `\n${failures} FAILED` : "\nall tour checks passed");
process.exitCode = failures ? 1 : 0;
