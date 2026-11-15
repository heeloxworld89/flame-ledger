// node --test scripts/narration/   (no browser, no network)
// Regenerates the narration from the shipped JSON and fails if the film bundle was built from different words or
// numbers, if a timing is out of order, or if the film would run over 29.5 s.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { buildLines, buildTags, decimalWords, intWords, loadData, numbers, parse } from "./lines.mjs";

const bundle = JSON.parse(readFileSync(fileURLToPath(new URL("../../app/public/tour/tour.json", import.meta.url)), "utf8"));
const data = loadData();

test("number words", () => {
  assert.equal(intWords(99), "ninety-nine");
  assert.equal(intWords(110), "one hundred ten");
  assert.equal(intWords(24), "twenty-four");
  assert.equal(decimalWords("1.96"), "one point nine six");
  assert.equal(decimalWords("0.95"), "zero point nine five");
});

test("say/show markup keeps subtitle tokens on their spoken words", () => {
  const p = parse("Blind-scored {{ninety-nine of one hundred ten|99/110}}. Every number here opens its source.");
  assert.equal(p.sayText, "Blind-scored ninety-nine of one hundred ten. Every number here opens its source.");
  assert.equal(p.showText, "Blind-scored 99/110. Every number here opens its source.");
  assert.deepEqual(p.show[1], { text: "99/110.", from: 1, to: 5 });
});

test("the bundle was built from today's data: same words, same numbers, same tags", () => {
  const lines = buildLines(data);
  assert.equal(bundle.lines.length, lines.length);
  lines.forEach((l, i) => {
    const b = bundle.lines[i];
    assert.equal(b.id, l.id);
    assert.equal(b.sayText, l.sayText, `${l.id} spoken words differ`);
    assert.equal(b.showText, l.showText, `${l.id} subtitle differs`);
    assert.deepEqual(b.show, l.show, `${l.id} subtitle-to-word mapping differs`);
    assert.deepEqual(b.words.map((w) => w.say), l.say, `${l.id} word list differs`);
  });
  assert.deepEqual(bundle.numbers, numbers(data));
  assert.deepEqual(bundle.tags, buildTags(data));
});

test("script A: 55–62 words, ≤ 12 per line, at most 2 numbers, all on screen and from the data", () => {
  const lines = buildLines(data);
  const words = lines.reduce((s, l) => s + l.say.length, 0);
  assert.ok(words >= 55 && words <= 62, `${words} words`);
  for (const l of lines) assert.ok(l.say.length <= 12, `${l.id}: ${l.say.length} words`);
  const spoken = lines.map((l) => l.sayText).join(" ");
  assert.doesNotMatch(spoken, /\d/, "no digits in the voice");
  const g = numbers(data).lunar;
  assert.deepEqual([g.id, g.preset, g.hi], ["PSI-25", 34, 22.2]);
  const nums = new Set(Object.values(buildTags(data)).join(" ").match(/\d+(\.\d+)?/g));
  assert.deepEqual([...nums].sort(), ["22", "34"], "only 22 and 34 appear on screen as numbers");
  assert.match(buildTags(data).gap, /by volume/, "the oxygen comparison must say by volume");
  assert.ok(Object.values(buildTags(data)).every((c) => c.split(/\s+/).length <= 7), "captions ≤ 7 words");
});

test("never-on-screen words are absent", () => {
  const all = bundle.lines.map((l) => `${l.sayText} ${l.showText}`).join(" ") + " " + Object.values(bundle.tags).join(" ");
  for (const bad of [/agrees with/i, /validat/i, /human-verified/i, /hand-checked/i, /expert/i, /labelled by/i, /\bTest 1\b/, /\bMOC\b/, /every PSI investigation/i, /every BASS-II test/i, /predict/i, /margin/i, /certif/i, /receipt/i, /safe\b/i, /Moon air,/])
    assert.doesNotMatch(all, bad);
  for (const keep of [/\blikely\b/, /\bUntil tests fill that gap\b/, /by volume/, /its sources/]) assert.match(all, keep, `hedge ${keep} must stay`);
});

test("timings are ordered and the film runs ≤ 29.5 s (target ≤ 28.5 s)", () => {
  let last = 0;
  for (const l of bundle.lines) for (const w of l.words) {
    assert.ok(w.start >= last - 1e-6 && w.end >= w.start, `${l.id} "${w.say}" out of order`);
    last = w.start;
  }
  assert.ok(bundle.duration <= 29.5, `duration ${bundle.duration} s`);
  assert.ok(bundle.duration <= 28.5, `duration ${bundle.duration} s over Rokib's 28.5 s target`);
  assert.ok(bundle.lines.at(-1).end < bundle.duration);
});
