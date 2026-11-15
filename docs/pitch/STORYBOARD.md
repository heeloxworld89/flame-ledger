# Storyboard: 30-second demo video (V0-SB)

**Status: hook chosen (Sun 15 Nov). Locks after the final claims re-audit (V0).** Variant matching what is live now: **main**
(BASS-II hero, H10 PASS).

Format: silent screen capture of the live URL, at 1440 × 900, with burned-in captions (≤ 12 words per caption, on screen ≥ 2 s).
No NASA logos, no voice. The URL is on screen in the last beat. Every number in a caption must be readable in the same frame,
because the frame is its receipt.

## Hook (beat 1): chosen by Rokib (Sun 15 Nov): H-C with the H-B setup

> "A Moon base may breathe 30%+ oxygen. One input to NASA's published Moon flammability method is 'not determined.' Drag it."

Shown as two captions so each stays ≤ 12 words and on screen ≥ 2 s: **0–2.5 s** "A Moon base may breathe 30%+ oxygen." (7 words) ·
**2.5–5 s** "One input to NASA's published Moon flammability method is 'not determined.' Drag it." (13 words: one over the rule; Rokib's
wording kept, flagged).

| Words | Receipt | Verdict |
|---|---|---|
| "A Moon base may breathe 30%+ oxygen" | CHALLENGE.md line 58: "The intermediate oxygen concentration used on the Moon will likely be 30% or greater" | true ("may" is weaker than "likely") |
| "NASA's published … method" | ICES-2025-392, NTRS 20250002114; NASA-led, 16 authors incl. non-NASA (e.g. Fernandez-Pello). The UI already says "NASA's published methods" (SENSITIVITY_CAPTION, audit-cleared) | acceptable; safer variant "a NASA-led" offered to Rokib |
| "Moon flammability method" | The paper estimates lunar-gravity material flammability (1g→lunar compensation factor) | exact (Rokib changed "fire" to "flammability", Sun 05:0x) |
| "'not determined'" | ICES-2025-392 p.10: "the buoyant velocity is considered to be not determined in this paper" | verbatim |
| "Drag it." | Panel B slider (U_b 17–35 cm/s), live | true |

Earlier options (kept for the record): H-A "NASA ran 129 BASS-II flame tests on the ISS. We rebuilt 126 of them, run by run."
H-B "A Moon base may breathe 30% oxygen or more. What do ISS fires tell us?" H-C "One input to a published Moon fire method is
'not determined'. Drag it."

## Beats

| Time | Screen (live URL) | Action | Caption |
|---|---|---|---|
| 0–5 s | Brief, full frame | Static; slow zoom on the hero thumbnail | The hook (H-A / H-B / H-C) |
| 5–12 s | Ranker tab | Switch preset ISS → Lunar habitat: FLEX-2 (PSI-68) moves from #4 to #2; breakdown bars change | "24 PSI investigations, ranked for a Moon habitat. Every weight visible." |
| 12–24 s | Rebuild tab: Panel A, then Panel B | (12–17 s) click O4's caret, the receipt opens with the TM page and quote. (17–24 s) drag U_b from 35 to 17 cm/s; the compensation-factor readout moves | (12–17) "Rebuilt from three NASA sources. Every point opens its receipt." (17–24) "Same method, different assumed buoyancy: the PMMA factor drops 1.96 → 0.95." (final scripts: V0_SCRIPTS.md) |
| 24–30 s | Interpreter, then the badge | Ask the lunar question (cached chip): cited sentences and the refused part; cut to the badge; URL fades in | "Cited, or it refuses." then "Blind 99/110 · adjudicated 100/110 · flame-freefall-psi.vercel.app" |

Caption numbers to re-check on the frame before recording (the frame must show them):
- **5–12 s ranks:** ISS has PSI-68 at #4 (0.717); Lunar habitat has it at #2 (0.593). Source: `rank.json`.
- **17–24 s factor:** resolved Sun 04:5x. The live readout is derived (1.96 at 35 cm/s, 0.95 at 17 cm/s; 100 × 0.00056 × U_b), with the printed 1.9 beside it. The caption says "drops 1.96 → 0.95", not "halves".
- **24–30 s badge:** read it straight off `accuracy.json` on the day: blind 99/110 (Wilson 83–94%), adjudicated 100/110 (Wilson 84–95%). The gold provenance line must be in the frame or in the caption.

## Variants

**No-Panel-B** (if Panel B is cut or fails review). Replace 17–24 s with Panel C: click the PMMA row. The receipt shows "PMMA 0.00022 0.00056 1.9" (Table 2), and the centrifuge sign shows its receipt.
Caption: "The published Moon factors, each opening its table row."

**FLEX** (if the hero swaps to FLEX). Replace 12–24 s with the FLEX droplet extinction map, and click one test to open its receipt.
Caption: "274 droplet tests from FLEX, each with its receipt." The badge beat then shows the FLEX consistency check instead of gold-30. It is labelled "consistency check (not validation)".

## Never on screen or in captions
- "agrees with" or "validates" next to the compensation factor; any Moon prediction, margin or pass/fail.
- "human-verified", or "labelled by the author" (required wording: "gold-30 labelled blind by an independent AI pass from source text, reviewed by the author").
- 16% or 15.4% called "Test 1" or "MOC"; NASA logos; any implication that NASA or a named researcher endorses this.
- "every PSI investigation" (say "24 PSI investigations").

## Before recording (V0 / V1)
claims-auditor clears the three final scripts (V0), then the UI is frozen at H30 so the video matches the product.
