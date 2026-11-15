# V0: final 30-second video scripts (Flame Ledger)

Status: **draft for the final claims re-audit.** The UI freezes at H28/H30, then TAKE0 is recorded from the live URL.
Format (from STORYBOARD.md): silent screen capture of https://flame-freefall-psi.vercel.app at **1440 × 900**, burned-in captions,
≤ 12 words per caption (one flagged exception: Rokib's hook line 2), each on screen ≥ 2 s. No NASA logos, no voice. Every number in a caption is
readable in the same frame.

## Main script (BASS-II hero; what is live now)

| Time | Screen and action | Caption (burned in) | Receipt in frame |
|---|---|---|---|
| 0–2.5 s | Brief, full frame, still | **A Moon base may breathe 30%+ oxygen.** | The "Why it matters" line ("30% or more oxygen at 10.2 psi or less … (challenge text)") is on screen. Source: CHALLENGE.md line 58. |
| 2.5–5 s | Brief; slow zoom onto the blind-spot box | **One input to NASA's published Moon flammability method is 'not determined.' Drag it.** | Blind-spot box shows the ICES-2025-392 p.10 quote "…the buoyant velocity is considered to be not determined in this paper." |
| 5–12 s | Brief, Rank card: click **ISS cabin [assumed]**, then **Lunar habitat**. FLEX-2 (PSI-68) moves #4 → #2; the O₂ gap line appears | **24 PSI investigations, re-ranked for a Moon habitat atmosphere.** | Rows and scores on screen (ISS: PSI-68 #4, 0.72; Lunar: PSI-68 #2, 0.59; rank.json). Gap line: "PSI-25 BASS-II's recorded O₂ range tops out at 22.2 vol%: 11.8 points below this preset's 34%." |
| 12–17 s | **Rebuild** tab, Panel A: click run O4's mark; the receipt opens with the TM page and quote | **Rebuilt from three NASA sources. Every point opens its receipt.** | Receipt panel: TM Table A.5 locator and the verbatim quote for O4. |
| 17–24 s | Rebuild tab, Panel B: drag U_b from 35 to 17 cm/s; the compensation-factor readout moves | **Same method, different assumed buoyancy: the PMMA factor drops 1.96 → 0.95.** | Live readout (checked Sun 04:5x): 1.96 at 35 cm/s and 0.95 at 17 cm/s, both labelled "derived by this project (100 × slope × U_b)"; the printed Table 2 value 1.9 sits beside it. "Halves" is not used: 0.95 / 1.96 = 0.48, and the frame shows both numbers. |
| 24–28 s | Interpreter: click the cached lunar question chip; the cited sentences and the refused part show | **Cited, or it refuses.** | Citation marks visible; the refused part ends with "Not in the PSI dataset or indexed NASA reports." |
| 28–30 s | Cut to the header badge; URL fades in | **Flame Ledger · blind 99/110 · adjudicated 100/110 · flame-freefall-psi.vercel.app** | Badge chip and the provenance line "gold-30 labelled blind by an independent AI pass from source text, reviewed by the author" in frame. Numbers re-read from accuracy.json on the day. |

## No-Panel-B variant (if Panel B is cut or fails review)
Replace 17–24 s: Rebuild tab, Panel C, click the PMMA row; the receipt shows "PMMA 0.00022 0.00056 1.9" (ICES-2025-392 Table 2).
Caption: **The published Moon factors, each opening its table row.**

## FLEX variant (only if the hero had swapped to FLEX; it has not, H10 PASS)
Replace 12–24 s with the FLEX droplet extinction map and one test's receipt. Caption: **274 droplet tests from FLEX, each with its receipt.**
The badge beat then shows the FLEX consistency check, labelled "consistency check (not validation)". **Not in use**: the 274 count is
unverified for this build; it must be re-checked before any use.

## Never on screen or in captions
- "agrees with" or "validates" next to the compensation factor; any Moon prediction, margin or pass/fail.
- "human-verified", "hand-checked" or "labelled by the author" for gold-30.
- 16% or 15.4% called "Test 1" or "MOC"; NASA logos; any implication that NASA or a named researcher endorses this.
- "every PSI investigation" or "every BASS-II test" (126 of 129 are joined).

## Word check (main script)
| Caption | Words | Verdict |
|---|---|---|
| A Moon base may breathe 30%+ oxygen. | 7 | true: CHALLENGE.md l.58 "will likely be 30% or greater" |
| One input to NASA's published Moon flammability method is 'not determined.' Drag it. | 13 | quote verbatim (p.10); "NASA's" = NASA-led paper on NTRS, multi-institution authors; "flammability method" exact (Rokib's fix) |
| 24 PSI investigations, re-ranked for a Moon habitat atmosphere. | 9 | 24 cards; the preset is the EAWG lunar habitat atmosphere (NTRS 20150021491) |
| Rebuilt from three NASA sources. Every point opens its receipt. | 10 | PSI-25 table + TM Appendix A + fan calibration; every plotted point opens a receipt (pc.mjs/click checks) |
| Same method, different assumed buoyancy: the PMMA factor drops 1.96 → 0.95. | 11 | both numbers are the live readout, labelled derived (our arithmetic) |
| Cited, or it refuses. | 4 | interpreter contract (INTERPRETER_TEST.md) |
| Flame Ledger · blind 99/110 · adjudicated 100/110 · URL | 9 + URL | accuracy.json |
