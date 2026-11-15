# Flame Ledger: five 30-second film concepts (V2)

Status: **drafts for the audience-panel**. They have not been panel-tested or claims-audited yet (skill steps 2–3). Written against `.claude/skills/human-story/SKILL.md`, `docs/GUARDRAILS.md`, `docs/submission/PROJECT_PAGE.md`, `docs/pitch/JUDGING_GUIDE_2026.md` and `app/src/tour/script.ts`. `WINNER_PATTERNS.md` did not exist when this was written.

## Shared frame (all five concepts)

- **Skeleton:** 0–2 s title card "Rokib Al Dhin Raadh · Team OXIEDO" (voice starts under it at 0.3 s). 2–5 s: the challenge and why we care. 5–10 s: name card "Flame Ledger" plus the tagline. 10–20 s: the real site being used. 20–28.5 s: the future, then the fixed end card ("Flame Ledger", tagline, flame-freefall-psi.vercel.app, "Team OXIEDO") held for at least 2 s.
- **Timing model:** 0.37 s per word, 0.15 s between lines, and silent beats of 0.8 s (after the hook) and 1.0 s (after the reveal). That pace is about 2.7 words per second while speaking and about 2.1 overall. The current voice (Eric, speed 1.05) measured 3.0 words per second, so every concept has room to slow the voice down rather than speed it up.
- **Site actions used:** only the ones `script.ts` already drives: tab clicks, the preset chips (ISS cabin → Lunar habitat), the plotted O4 point opening its source panel, the U_b slider drag (35 → 17), the Interpreter's lunar-habitat preset question, a citation mark opening its source, and the refusal line.
- **Numbers counted:** spoken numbers plus numbers in captions. Numbers that are part of the product UI on screen are not counted. Mission names (Apollo 1, Artemis II) are counted as names, not numbers.

## Wording decisions that apply to every concept (for the claims-auditor)

1. **"One number nobody has measured" (the skill's suggested wording) is NOT used. It is untrue.** Hirano (1974) *measured* the flow near a spreading flame; that is where the 20 cm/s value comes from, as cited in TM §6.1.5. Takahashi *estimated* 35 cm/s. What is true is the paper's own wording: "not determined in this paper", "given the absence of a common understanding of the relevant velocity" (ICES-2025-392 p. 10). The concepts use "its own paper calls it 'not determined'".
2. **"NASA's space-station fire data" for PSI** (the required translation) is slightly loose: the Saffire tests flew on Cygnus after it left the ISS. It is acceptable as plain speech. Where the AI's sources include NTRS papers, the script says "NASA's fire data and reports".
3. **The compensation factor becomes "a published Moon-gravity adjustment".** It is a conservative 1 g to lunar-g shift in the oxygen limit (ICES-2025-392). The scripts never use "margin", "safety" or "risk" for it.
4. **"Far short of that oxygen mix"** (concept 2) compares oxygen by volume only, as the product does. Partial pressures are not compared (PROJECT_PAGE, honest limits). The word "mix" is deliberate: do not change it to "that much oxygen".
5. **Mission names in AI-generated audio.** The SI rule says generated content may not use NASA "mission identifiers" (JUDGING_GUIDE). That almost certainly means patches and insignia, not spoken names, but concepts 1 and 3 say "Apollo 1" and "Artemis II" through text-to-speech. Each has a no-name fallback line below.
6. **The tagline on the name card and end card is the fixed one ("ISS fire tests, rebuilt with receipts").** "Receipts" is on screen only, never spoken. If Rokib wants a plainer tagline, two options: "Space fire evidence you can check" or "ISS fire tests, traced to the page". This is his call; nothing in the concepts depends on it.

---

## Concept 1: "The unsettled number"

**Logline:** Moon bases will run on oxygen-rich air; the published way to adjust Earth fire tests for Moon gravity hangs on one number its own paper calls "not determined", and you drag it.

**Hook:** history (Apollo 1). **Hero moment:** the slider drag; the adjustment falls by about half.

| Time | Picture | Voice | Caption (≤7 words) |
|---|---|---|---|
| 0.0–2.0 | Title card over the dimmed Brief | (0.30) "Apollo 1 burned in oxygen-rich air." | title card |
| 2.0–5.3 | Brief: focus on the "Why it matters" line (30% or more oxygen) | (2.67) "Moon bases will likely run oxygen-rich too." | More oxygen, easier fire |
| 5.3–6.1 | Hold; slow push in. **Silence.** | — | — |
| 6.1–9.8 | Name card (6.1–8.4). Then the Rank card: click ISS cabin, then Lunar habitat; the list reorders | (6.10) "Flame Ledger ranks NASA's space-station fire data for the Moon." | name card, then: Ranked for a Moon base |
| 9.95–13.3 | Brief: zoom on the blind-spot box | (9.95) "But a published Moon-gravity adjustment hangs on one number." | It rests on one input |
| 13.4–16.4 | The p. 10 quote is highlighted; the Rebuild tab is clicked; Panel B slides in | (13.43) "Its own NASA-led paper calls it 'not determined.'" | Its own paper: "not determined" |
| 16.5–19.9 | Grab the slider and drag 35 → 17; the readout falls 1.96 → 0.95, with the printed 1.9 beside it | (16.54) "Drag it, and the adjustment falls by about half." | Our arithmetic, from the paper's formula |
| 19.9–20.9 | Hold on the moved readout and the chart dot. **Silence.** | — | — |
| 20.9–24.6 | Pull back to the Brief; focus on "no partial-gravity combustion data yet" | (20.90) "When Moon-gravity fire tests report, they could slot right in." | No Moon-gravity data in it yet |
| 24.6–28.5 | End card | — | end card |

**Words:** 6 + 7 + 10 + 9 + 8 + 9 + 10 = **59**. **Numbers:** "half" (1). **Voice ends:** 24.6 s.

**Truth check**
- "Apollo 1 burned in oxygen-rich air": CHALLENGE l.9, "the Apollo 1 crew died … when fire erupted in their oxygen-filled spacecraft". *Fallback with no mission name:* "Fire once killed a crew in an oxygen-filled spacecraft." (9 words; then cut "right" from the last line.)
- "Moon bases will likely run oxygen-rich": CHALLENGE l.58 ("will likely be 30% or greater"); l.13 (increased oxygen "is expected within the planned Moon Base").
- "ranks NASA's space-station fire data for the Moon": PROJECT_PAGE, Rank. There are 24 PSI investigations, and the lunar habitat preset comes from NTRS 20150021491. The rank measures how relevant the evidence is, not a hazard.
- "a published Moon-gravity adjustment": the ICES-2025-392 compensation factor, a conservative 1 g to lunar-g shift in the oxygen limit (PROJECT_PAGE, blind spot).
- "hangs on one number": factor = slope × assumed U_b. The slope is printed; U_b is the assumed input.
- "Its own NASA-led paper calls it 'not determined'": ICES-2025-392 p. 10, quoted verbatim. "NASA-led" is Rokib's approved wording (FILM_SCRIPT).
- "Drag it": the real Panel B slider (script.ts `d.drag`).
- "falls by about half": readout 1.96 at 35 cm/s → 0.95 at 17 cm/s, a ratio of 0.48. Values away from 35 are our arithmetic, and the caption says so. 17 cm/s is a published value from a different geometry (ICES-2017-370), not a physical range. "About half" is true to the arithmetic; it says nothing about Moon fire risk.
- "When Moon-gravity fire tests report, they could slot right in": CHALLENGE l.62 (data "will be added in the future, for example from … LUCI and … FM2"). "Could" marks a possibility. LUCI and FM2 are never named.
- Caption "No Moon-gravity data in it yet": CHALLENGE l.62 ("no partial-gravity combustion data available in PSI").
- Guardrails: no "validates" or "agrees"; no margin, safety or certification; the method is credited to its paper.

**Risk for the panel:** a viewer could hear "falls by half" as "the Moon is half as dangerous". The caption and the fact that the voice never says "danger" carry the fix. Test this exact point.

---

## Concept 2: "The gap"

**Logline:** pick a Moon base's air, and Flame Ledger shows how far NASA's best space fire evidence reaches, and where it stops.

**Hook:** the future risk (Moon-base air). **Hero moment:** the preset click; even the top match stops far short.

| Time | Picture | Voice | Caption (≤7 words) |
|---|---|---|---|
| 0.0–2.0 | Title card over the dimmed Brief | (0.30) "Moon-base air will likely be oxygen-rich." | title card |
| 2.0–4.5 | Brief: focus on the "Why it matters" line | (2.67) "Things catch fire more easily." | More oxygen, easier fire |
| 4.5–5.35 | Hold. **Silence.** | — | — |
| 5.35–9.05 | Name card (5.35–7.8), then a pull back to the whole Brief | (5.35) "Flame Ledger sorts NASA's space-station fire data for that air." | name card |
| 9.2–12.5 | Focus on "PSI holds no partial-gravity combustion data yet" | (9.20) "But none of it comes from Moon gravity yet." | No Moon-gravity data yet |
| 12.0–14.2 | Rank card: click ISS cabin (12.0), then Lunar habitat (13.6); the list reorders | (12.68) "Pick the Moon-base air." | Moon-base air, picked |
| 14.3–18.4 | Zoom on the gap line under the list (top match's recorded O₂ range vs the preset) | (14.31) "Even the best match stops far short of that oxygen mix." | Top match: far below Moon-base oxygen |
| 18.4–19.4 | Hold on the gap line. **Silence.** | — | — |
| 19.4–22.7 | Rebuild tab: the U-curve, all of its points far below Moon-base oxygen | (19.38) "When Moon-gravity fire tests report, that gap could fill." | — |
| 22.9–25.1 | Back to the Rank card | (22.86) "Until then, it shows what's missing." | It shows what's missing |
| 25.1–28.5 | End card | — | end card |

**Words:** 6 + 5 + 10 + 9 + 4 + 11 + 9 + 6 = **60**. **Numbers:** none. **Voice ends:** 25.08 s.

**Truth check**
- "Moon-base air will likely be oxygen-rich" and "Things catch fire more easily": CHALLENGE l.58 ("30% or greater … making materials much more flammable").
- "sorts NASA's space-station fire data for that air": PROJECT_PAGE, Rank (24 investigations against a mission atmosphere).
- "none of it comes from Moon gravity yet": CHALLENGE l.62 ("no partial-gravity combustion data available in PSI").
- "Pick the Moon-base air": the Lunar habitat preset chip (34% O₂ at 8.2 psia; NTRS 20150021491).
- "Even the best match stops far short of that oxygen mix": the top-ranked match is BASS-II, whose recorded O₂ tops out at 22.2 vol%, 11.8 points below the preset's 34% (PROJECT_PAGE, Rank). It is compared **by volume only**; "mix" keeps that true (see shared decision 4). "Best match" means top-ranked under weights we chose; the panel shows that.
- "When Moon-gravity fire tests report, that gap could fill": CHALLENGE l.62; "could".
- "Until then, it shows what's missing": the Brief shows the oxygen gap and the "no partial-gravity data" line.
- *U-curve picture (19.2 s):* every BASS-II limit plotted is ≤ 17% O₂ (screenshot axis), so all of them sit below 34%. Check this on the live chart before recording.

**Risk for the panel:** "best match" of what? The picture has to show the preset chip changing the list before the line lands.

---

## Concept 3: "It says so"

**Logline:** fire in space is no time for guesses, so Flame Ledger answers only from NASA's own records, opens the passage behind every sentence, and says so plainly when the records run out.

**Hook:** a recent event (the Artemis II smoke alarm). **Hero moment:** the AI declines the part it cannot source.

| Time | Picture | Voice | Caption (≤7 words) |
|---|---|---|---|
| 0.0–2.0 | Title card over the Interpreter tab (empty question box) | (0.30) "Far from home, Artemis II's smoke alarm went off." | title card |
| 2.0–5.3 | Still on the Interpreter; push toward the question box | (3.78) "No time for guesses." | Smoke alarm, far from home |
| 5.3–6.1 | Hold. **Silence.** | — | — |
| 6.1–9.8 | Name card (6.1–8.6), then the Brief's "Interpret · a cited answer" box | (6.10) "Flame Ledger answers only from NASA's fire data and reports." | name card |
| 9.9–12.5 | Click the Interpreter tab, then the lunar-habitat question chip; the answer appears with marks [1] and [2] | (9.95) "Ask about fire on a Moon base." | — |
| 12.7–16.0 | Click citation mark [1]; the source panel opens with the verbatim quote | (12.69) "Each sentence opens the exact NASA passage behind it." | Every sentence, sourced |
| 16.2–19.5 | Focus on the refused part: "Not in the PSI dataset or indexed NASA reports." | (16.17) "And where NASA's data runs out, it says so." | It doesn't guess |
| 19.5–20.5 | Hold on the refusal. **Silence.** | — | — |
| 20.5–24.6 | Pull back to the full answer | (20.50) "As Moon fire tests arrive, those blanks could start to fill." | — |
| 24.6–28.5 | End card | — | end card |

**Words:** 9 + 4 + 10 + 7 + 9 + 9 + 11 = **59**. **Numbers:** none. **Voice ends:** 24.57 s.

**Truth check**
- "Far from home, Artemis II's smoke alarm went off": CHALLENGE l.9 ("a smoke alarm that went off during the recent Artemis II mission … 80,000 miles from home"). The commander is not named. *Fallback with no mission name:* "Far from home, a spacecraft's smoke alarm went off." (9 words.)
- "No time for guesses": rhetoric; it makes no factual claim.
- "answers only from NASA's fire data and reports": PROJECT_PAGE, Interpret and honest limits. The indexed sources are the 24 PSI cards, the BASS-II records, and passages from four NASA papers plus PSI records.
- "Ask about fire on a Moon base": the lunar-habitat preset chip. The answer is cached, and the screen labels it "cached"; it passed the same quote check (PROJECT_PAGE, SI section).
- "Each sentence opens the exact NASA passage behind it": every sentence carries a citation, and the server keeps a sentence only if its quote is found verbatim. Clicking a mark opens the quote (script.ts, `citation-badge`).
- "where NASA's data runs out, it says so": the refusal string, verbatim (GUARDRAILS 8). If the live service is down, it says so instead.
- "those blanks could start to fill": CHALLENGE l.62 (lunar-gravity data expected in future); "could".

**Risk for the panel:** the risk → broken link ("no time for guesses" → "we built a careful AI") is implied, not stated. Test whether a no-context viewer knows what Flame Ledger *is* by 10 s.

---

## Concept 4: "Follow one flame"

**Logline:** in space a flame can starve or be blown out; Flame Ledger stitches NASA's space-station flame tests back together, test by test, and every point opens the exact page it came from.

**Hook:** strange physics (the U-curve's two edges). **Hero moment:** click a dot, and its NASA page opens; scored blind, about 9 in 10 right.

| Time | Picture | Voice | Caption (≤7 words) |
|---|---|---|---|
| 0.0–2.0 | Title card over the U-curve | (0.30) "In space, a flame can starve, or be blown out." | title card |
| 2.0–4.0 | Zoom on the curve's labels "too little flow: flame quenches" ← → "too much flow: blows off" | (continues) | Too little flow, or too much |
| 4.0–4.8 | Hold. **Silence.** | — | — |
| 4.8–8.1 | Name card (4.8–7.6) over the curve | (4.80) "Flame Ledger rebuilds where NASA's space-station flames went out." | name card |
| 8.3–10.9 | Rebuild tab clicked; Panel A fills the frame | (8.28) "Test by test, from separate NASA files." | Each dot: a real ISS flame limit |
| 11.0–14.7 | Click point O4; the source panel opens (TM Table A.5 and the verbatim quote) | (11.02) "Click any point: the exact NASA page it came from." | — |
| 14.7–15.7 | Hold on the source panel. **Silence.** | — | — |
| 15.9–19.9 | Zoom on the header accuracy badge | (15.87) "Scored blind on thirty tests: about nine in ten details right." | Accuracy bar set before scoring |
| 20.1–23.4 | Pull back across the whole dashboard | (20.09) "Moon-gravity fire tests could be rebuilt the same way." | — |
| 23.6–25.1 | Hold | (23.57) "Nothing taken on faith." | — |
| 25.1–28.5 | End card | — | end card |

**Words:** 10 + 9 + 7 + 10 + 11 + 9 + 4 = **60**. **Numbers:** thirty, nine in ten (2). **Voice ends:** 25.05 s.

**Truth check**
- "a flame can starve, or be blown out": the Panel A labels "too little flow: flame quenches" and "too much flow: blows off" (the BASS-II U-curve). "Starve" is plain speech for quenching at low flow. *Flag for the claims-auditor:* low-flow quenching combines slow oxygen supply with heat loss; if "starve" is judged too strong, use "a flame can fade out, or be blown out."
- "rebuilds where NASA's space-station flames went out": each mark is one flame limit from a BASS-II ISS run (17 limits from 16 runs; PROJECT_PAGE).
- "Test by test, from separate NASA files": the PSI table, the TM appendix and the fan calibration workbook, joined by run (126 of 129 matched). No "every test" is claimed.
- "Click any point: the exact NASA page it came from": every plotted point opens its source (pc.mjs). O4 shows TM Table A.5 plus the quote. Use O4, a point with a PDF locator, not a CSV-only point.
- "Scored blind on thirty tests: about nine in ten details right": 99 of 110 fields on gold-30 (90.0%). This is the skill's allowed wording, and it says nothing about who labelled the set.
- Caption "Accuracy bar set before scoring": PROJECT_PAGE, validation (the gate was set at 80% before scoring).
- "could be rebuilt the same way": CHALLENGE l.62; "could".
- "Nothing taken on faith": every number on screen is a value in a file with a source (PROJECT_PAGE, How it works 3). It sits in the future beat as an aspiration.

**Risk for the panel:** "where flames went out" needs the U-curve picture to land. Without it, the line is abstract.

---

## Concept 5: "Untuned"

**Logline:** spaceflight already made Earth's smoke detectors better; Flame Ledger rebuilds a NASA flame study from raw tables, tunes nothing, and lands on NASA's own floor: a check, not a discovery.

**Hook:** Earth benefit (smoke detectors). **Hero moment:** the untuned rebuild's lowest flame sits on NASA's published floor.

| Time | Picture | Voice | Caption (≤7 words) |
|---|---|---|---|
| 0.0–2.0 | Title card over the Brief | (0.30) "Spaceflight gave us better smoke detectors." | title card |
| 2.0–5.3 | Focus on the Brief's "On Earth:" line, then the "Why it matters" line | (2.67) "Next: Moon bases, likely in oxygen-rich air." | Next: oxygen-rich Moon bases |
| 5.3–6.1 | Hold. **Silence.** | — | — |
| 6.1–10.2 | Name card (6.1–8.6), then the Rebuild tab | (6.10) "Flame Ledger rebuilds a NASA space-station flame study from raw tables." | name card |
| 10.3–11.4 | Panel A: the U-curve fills the frame | (10.32) "Nothing was tuned." | Nothing was tuned |
| 11.6–15.7 | Zoom on O4 sitting on the dotted "TM's stated minimum ≈ 13.5% O₂" line | (11.58) "Yet its lowest-oxygen flame lands on the floor NASA's report found." | A check, not a discovery |
| 15.7–16.7 | Hold. **Silence.** | — | — |
| 16.8–19.8 | Click O4; the source panel opens | (16.80) "Click it, and the exact NASA page opens." | — |
| 19.9–23.2 | Pull back across the dashboard | (19.91) "Moon-gravity fire tests could be checked the same way." | — |
| 23.4–26.0 | Brief: the "On Earth:" line again | (23.39) "What they teach could come home too." | — |
| 26.0–28.5 | End card | — | end card |

**Words:** 6 + 7 + 11 + 3 + 11 + 8 + 9 + 7 = **62**. **Numbers:** none. **Voice ends:** 25.98 s.

**Truth check**
- "Spaceflight gave us better smoke detectors": CHALLENGE l.28 ("NASA technology has … led to improvements in terrestrial smoke detection"); l.83 (a smoke detector developed for the shuttle).
- "Moon bases, likely in oxygen-rich air": CHALLENGE l.58 and l.13.
- "rebuilds a NASA space-station flame study from raw tables": the BASS-II rebuild from the PSI-25 table, joined to the TM appendix and the fan calibration. It is one study, and the script says so.
- "Nothing was tuned": PROJECT_PAGE ("We report this value as found; it was not tuned"); GUARDRAILS 7.
- "its lowest-oxygen flame lands on the floor NASA's report found": O4 at 13.6% O₂; the TM's fitted boundary bottoms out near 13.5% (PROJECT_PAGE, The finding). The caption "A check, not a discovery" follows the page's own framing (NASA's fit comes from the same runs). O4's flow is only bounded, so the line claims the oxygen level only, not where the bottom of the U sits.
- "Click it, and the exact NASA page opens": O4 → TM Table A.5 plus the quote (script.ts).
- "could be checked the same way" and "could come home too": CHALLENGE l.62 and l.28; "could" marks both. No product claim is made about Earth use.

**Risk for the panel:** "floor" is a good picture, but the viewer has to understand why matching it is good news. "Nothing was tuned" sets that up. Test whether a viewer reads it as proof (bad) or as a check (good).

---

## Side by side

| # | Hook | Hero moment | Brief verbs shown | Words | Numbers |
|---|---|---|---|---|---|
| 1 | Apollo 1 | Drag the unsettled number; the adjustment falls by about half | rank, (interpret: no) | 59 | 1 |
| 2 | Moon-base air | Pick Moon air; the top match stops far short | rank | 60 | 0 |
| 3 | Artemis II alarm | The AI says where the data runs out | interpret | 59 | 0 |
| 4 | A flame starves or blows out | Click a dot; its NASA page opens; about 9 in 10 right | summarize/rebuild | 60 | 2 |
| 5 | Smoke detectors on Earth | The untuned rebuild lands on NASA's floor | rebuild | 62 | 0 |

**Director's bet:** concepts 1 and 3.
- **1** carries the skill's one emotional turn (a published Moon method rests on a number its own paper calls "not determined", and you watch it move). It has the most physical hero action (a drag that visibly halves the readout) and the strongest stakes.
- **3** is the easiest to follow on one watch ("it says when it doesn't know"). It puts the SI layer, which the brief requires, at the centre, and it makes the product's honesty the turn.
- If the panel says 1 hides the AI, the next revision should swap concept 1's 20.9 s line for concept 3's refusal beat and move the future into the end card.
- **Concept 2 is the runner-up** if "adjustment" fails the panel.

---

## Finalists (round 2)

The audience panel ranked round 1 as 2 > 3 > 1 > 4 > 5 and failed all five. Below are two finalists with the panel's fixes applied. Same timing model as above (0.37 s per word, 0.15 s between lines, 0.8 s and 1.0 s silences). No mission names are spoken or shown: the SI guide says generated content may not use NASA "mission identifiers".

**Checked against the data for round 2** (`app/public/data/interpreter_presets.json`, `Interpreter.tsx`):
- **The panel's line "every sentence opens the NASA page behind it" is false for the lunar answer.** All of that answer's citations point to the dashboard's own `rank.json`, with a locator and a quote (for example "source: NTRS 20150021491 (EAWG)"), not to a NASA document page. Finalist A says "every sentence opens its source". Finalist B's answer does cite paper pages (ICES-2025-392 p. 10 and Table 2, p. 11), so B can say "the page".
- **"Even the closest tests" (plural) is false.** Of the lunar top 5, PSI-20 ACME BRE's recorded O₂ range (21 to 40 vol%) includes 34%. Only the top match (BASS-II, up to 22.2 vol%) is far below; FLEX-2 (17 to 30 mol%) is 4 points short. The voice therefore says "the top match", singular.
- **"24 NASA fire experiments" is inaccurate.** Several of the 24 PSI investigations are data-analysis or modelling studies (for example PSI-60, PSI-115, PSI-117). The voice uses "studies".
- **"More flammable" has a source:** CHALLENGE l.58, "making materials much more flammable". It is kept in the challenge's own words.
- **The compensation-factor question is a real preset chip** (a cached answer written by Claude Sonnet 5.5). Its refused parts include "a Moon flammability prediction or safety margin" and "the actual lunar-gravity buoyant velocity". That gives Finalist B a true AI beat. The tour needs one new click: the preset chip matching /compensation factor/, then the citation badge `data-id="ices2025_392_txt://p10/1"`.
- **The concept 1 line "A published Moon method rests on a number its own paper calls 'not determined'" is dropped from Finalist A's end card.** At 14 words it breaks the 7-word caption limit, and the end-card text is fixed.

### Finalist A: "The gap, and it says so"

**Logline:** Moon bases will likely breathe oxygen-enriched air. Pick that air in Flame Ledger, and you see the top-ranked ISS evidence stop at a far smaller oxygen share. Ask its AI, and it cites every sentence and says plainly that Moon-gravity fire is not in its sources yet.

| Time | Picture | Voice | Caption (≤7 words) |
|---|---|---|---|
| 0.0–2.0 | Title card over the dimmed Brief | (0.30) "Moon bases will likely breathe oxygen-enriched air." | title card |
| 2.0–5.3 | Brief: focus on the "Why it matters" line | (3.04) "That makes materials much more flammable." | More oxygen, more flammable |
| 5.3–6.1 | Hold; slow push in. **Silence.** | — | — |
| 6.1–9.8 | Name card (6.1–8.4), then the Rank card; click ISS cabin (9.3) | (6.10) "Flame Ledger ranks 24 NASA fire studies for that air." | name card |
| 9.95–14.4 | Click Lunar habitat (10.3); the list reorders (the FLEX-2 tag shows #4 → #2); zoom on the line "BASS-II's recorded O₂ range tops out at 22.2 vol%: 11.8 points below this preset's 34%" | (9.95) "Pick Moon-base air: the top match tested a far smaller oxygen share." | Top match: far less O₂, by volume |
| 14.5–17.9 | Interpreter tab (14.4); lunar-habitat question chip (14.9); the answer appears with citation marks; click mark [2] (16.8); the source panel opens with its locator and quote | (14.54) "Ask its AI, and every sentence opens its source." | Saved answer, same source check |
| 18.0–21.35 | Highlight the refused line "How flammability of any material changes at 34% O2 and 8.2 psia in lunar gravity: Not in the PSI dataset or indexed NASA reports." | (18.02) "Moon-gravity fire? Not in its sources yet, it says." | Moon-gravity fire: not in its sources yet |
| 21.35–22.35 | Hold on the refusal. **Silence.** | — | — |
| 22.35–25.7 | Pull back to the Brief; focus on "PSI holds no partial-gravity combustion data yet" | (22.35) "When Moon fire tests report, that gap could fill." | — |
| 25.7–28.5 | End card (fixed text), held 2.8 s | — | end card |

**Words:** 7 + 6 + 10 + 12 + 9 + 9 + 9 = **62**. Longest line: 12 words. **Numbers:** "24" (1). "O₂" is a symbol, not a count. **Voice ends:** 25.68 s.
**Skeleton note:** the refusal beat runs to 21.35 s, 1.35 s into the future window. The future line itself starts at 22.35 s.

**Truth check (Finalist A)**
- "Moon bases will likely breathe oxygen-enriched air": CHALLENGE l.58 ("will likely be 30% or greater"); l.13 (increased oxygen "is expected within the planned Moon Base").
- "That makes materials much more flammable": CHALLENGE l.58, verbatim ("making materials much more flammable").
- "Flame Ledger ranks 24 NASA fire studies for that air": PROJECT_PAGE, Rank (24 PSI combustion investigations scored against a mission atmosphere). The rank measures how relevant the evidence is, not a hazard. The weights are ours.
- "Pick Moon-base air": the Lunar habitat chip (34% O₂ at 8.2 psia; NTRS 20150021491).
- "the top match tested a far smaller oxygen share": the top-ranked match is BASS-II, whose recorded O₂ range tops out at 22.2 vol%, 11.8 points below 34% (PROJECT_PAGE; interpreter_presets.json). **By volume only:** at about 1 atm, BASS-II's oxygen partial pressure may exceed that of 34% at 8.2 psia, and partial pressures are not compared (PROJECT_PAGE, honest limits). "Share" in the voice and "by volume" in the caption keep this true. Singular "match" on purpose: PSI-20 (5th) includes 34%.
- "Ask its AI": the preset chip shows a cached answer, labelled "cached" on screen. Caption "Saved answer, same source check": every cached answer passed the same quote check (PROJECT_PAGE, SI section).
- "every sentence opens its source": all 5 sentences carry citation marks; clicking one opens its locator and quote (Interpreter.tsx `citation-badge`). The sources here are dashboard data files (rank.json), not NASA pages; the voice does not say "NASA page".
- "Moon-gravity fire? Not in its sources yet": the answer's `not_in_sources` entry plus the exact refusal string (GUARDRAILS 8). It is *its* sources that end, not all of NASA's data. "Yet" points to CHALLENGE l.62.
- "When Moon fire tests report, that gap could fill": CHALLENGE l.62 (data "will be added in the future, for example from … LUCI and … FM2"). "Could" marks a possibility.
- No crew or emergency use is stated or implied; no detector or suppression claim (PROJECT_PAGE: "Not a basis for operational decisions").

### Finalist B: "The unsettled number" (revised)

**Logline:** Moon bases will likely breathe oxygen-enriched air. One published way to carry Earth fire tests to Moon gravity rests on an airflow speed its own paper calls "not determined". You swap in another published value, the correction shrinks, and the AI cites the page but won't forecast Moon fires.

| Time | Picture | Voice | Caption (≤7 words) |
|---|---|---|---|
| 0.0–2.0 | Title card over the dimmed Brief | (0.30) "Moon bases will likely breathe oxygen-enriched air." | title card |
| 2.0–4.9 | Brief: focus on the "Why it matters" line | (3.04) "That makes materials more flammable." | More oxygen, more flammable |
| 4.9–5.7 | Hold. **Silence.** | — | — |
| 5.7–7.9 | Name card (5.7–8.2) | (5.70) "Flame Ledger makes NASA's methods testable." | name card |
| 8.1–11.8 | Brief: zoom on the blind-spot box ("an input its own paper calls 'not determined'") | (8.07) "But one Moon-gravity correction hangs on an assumed airflow speed." | Earth fire tests → Moon gravity |
| 11.9–14.9 | Highlight the p. 10 quote; click "drag it yourself" (or the Rebuild tab at 14.5); Panel B slides in | (11.92) "Its own paper calls that speed 'not determined.'" | From a NASA-led paper |
| 15.0–18.0 | Grab the slider and drag 35 → 17 (15.6–17.6); the readout falls, with the "derived" tag and the printed 1.9 beside it | (15.03) "Swap in another published value: the correction shrinks." | 17 cm/s: different geometry |
| 18.0–19.0 | Hold on the moved readout. **Silence.** | — | Sensitivity, not a safety rating |
| 19.1–22.8 | Interpreter tab (18.9); compensation-factor chip (19.3); the answer appears; click the p. 10 badge (21.0), and the paper's p. 10 quote opens; then highlight the refused line "A Moon flammability prediction or safety margin: Not in the PSI dataset or indexed NASA reports." (22.0) | (19.14) "Its AI cites the page, and won't forecast Moon fires." | Saved answer, same source check |
| 23.0–25.95 | Pull back to the whole dashboard | (22.99) "Moon fire tests could be checked this way." | — |
| 25.95–28.5 | End card (fixed text), held 2.55 s | — | end card |

**Words:** 7 + 5 + 6 + 10 + 8 + 8 + 10 + 8 = **62**. Longest line: 10 words. **Numbers:** "17" in a caption (1). There are no spoken numbers. **Voice ends:** 25.95 s.
**Picture notes:**
- The AI beat (19.1–22.8 s) has three actions in 3.7 s. If the panel finds it rushed, drop the badge click and keep the refusal highlight.
- The two captions around the drag are split across two beats, so neither shows more than 7 words.
- The "derived: 100 × slope × U_b" tag from script.ts must stay visible during the drag, because it carries "values away from 35 cm/s are our arithmetic".

**Truth check (Finalist B)**
- "Moon bases will likely breathe oxygen-enriched air": CHALLENGE l.58 and l.13.
- "That makes materials more flammable": CHALLENGE l.58 ("much more flammable"). Dropping "much" weakens the claim; it does not overstate it.
- "Flame Ledger makes NASA's methods testable": GUARDRAILS 3 ("We make NASA's methods visible, joined and testable"). The method is credited, not claimed.
- "one Moon-gravity correction": the ICES-2025-392 compensation factor, a conservative 1 g to lunar-g shift in the oxygen limit for Earth (1 g) test data. It is "one" because a second route, ICES-2017-370's zero-stretch extrapolation, has its own input. Caption "Earth fire tests → Moon gravity" is the plain meaning.
- "hangs on an assumed airflow speed": factor = 100 × slope_95 × U_b; U_b is the assumed 1 g buoyant velocity (35 cm/s, Takahashi via ICES-2025-392 p. 10). "Airflow speed" is plain speech for the buoyancy-driven flow velocity.
- "Its own paper calls that speed 'not determined'": ICES-2025-392 p. 10, "the buoyant velocity is considered to be not determined in this paper". The quoted words are exact. Caption "From a NASA-led paper" credits it (Rokib's approved "NASA-led").
- "Swap in another published value: the correction shrinks": the slider moves from 35 to 17 cm/s, and the readout goes 1.96 → 0.95. Values away from 35 are our arithmetic, tagged "derived" on screen. The voice says "shrinks", not "halves" or any size of real swing. Caption "17 cm/s: different geometry": 17 is the rod-tip stretch equivalent from ICES-2017-370 (PROJECT_PAGE). Caption "Sensitivity, not a safety rating": GUARDRAILS 2.
- "Its AI cites the page": in the compensation-factor preset answer, a sentence cites `ices2025_392_txt://p10/1` (paper p. 10: "A major limitation to this analysis is identification of the relevant buoyant velocity…") and others cite Table 2 (p. 11). Caption "Saved answer, same source check": cached, labelled on screen, and checked by the same quote check (PROJECT_PAGE, SI section).
- "won't forecast Moon fires": the same answer's `not_in_sources` lists "a Moon flammability prediction or safety margin" with the exact refusal string. The system prompt and the pattern check also block banned claims (PROJECT_PAGE, SI section).
- "Moon fire tests could be checked this way": CHALLENGE l.62; "could". LUCI and FM2 are not named.
- No "validates" or "agrees with"; no margin, certification or Moon prediction (the voice says the opposite); no named person.

---

## Finalists (round 3)

Round 2: both failed; A was one phrase from passing. The panel's round-3 fixes are applied below. Same timing model as before, the same hard rules, and no mission names.

**Checked against sources for round 3:**
- **Live refusal text** (`data/clean/interpreter_presets.json` and `app/public/data/interpreter_presets.json` are the same): "how flammability of any material changes at 34% O2 and 8.2 psia in lunar gravity", followed by the exact refusal string. What it refuses is the **combination**: 34% O₂, 8.2 psia and lunar gravity. ICES-2025-392 does report lunar-g centrifuge limits at 8.2 psia, so neither "Moon gravity" alone nor "8.2 psia" alone is uncovered. The caption therefore names the oxygen share, which is what makes the combination new: "34% O₂ in Moon gravity: not covered". The voice attributes the refusal to the AI ("it says").
- **ICES-2025-392 p. 10** (`data/raw/ntrs/ICES_2025-392-correctedcaptions.pdf.txt` l.656–670): "The 1-g buoyant velocity was estimated by Takahashi to be 35 cm/s, but the lunar gravity velocity is not known." "…the buoyant velocity is considered to be not determined in this paper. Given this uncertainty, 35 cm/s could be considered to be a conservatively high estimate of the buoyant 1-g velocity." Therefore "estimated updraft speed" is true; this is the flame's own buoyant flow, not ventilation.
- **"Swap in a measured speed" is NOT used.**
  - The same page says that for buoyant flames the velocity "is not easily measured, particularly because the location of greatest interest is not known", and that at the flame tip it "has not been verified or measured accurately".
  - Hirano's 20 cm/s is "the buoyant flow velocity at the base of the flame" for flames spreading over a *thin* solid (TM-20210011385 §6.1.5, Ref. 32). That is a different flame and a different location.
  - We have not opened Hirano (PROJECT_PAGE: "Values used as cited inside NASA reports"), so "measured" rests only on the reference title. That makes it unverified and keeps it off screen (GUARDRAILS 9).
  - Spoken, "measured" would also imply the right speed is now known, and the paper says it is not. That is the "dunking" the panel wants to avoid.
  - Instead, the voice says "another published speed" and the caption says "20 cm/s: Hirano, a different flame".
- **Readout at 20 cm/s:** 1.12 (Panel B, "Hirano · our arithmetic"), against 1.96 at 35. "Shrinks" is true and makes no claim about size.
- **"Who it's for":** PROJECT_PAGE names "a habitat materials engineer" (which ISS fire evidence covers a candidate Moon-base atmosphere). The panel's suggested "people choosing Moon-base materials" is not used, because "choosing" implies material approval, and the page says the tool is not a basis for that. Finalist A puts "For habitat materials engineers" in a caption.
- **Plain opening, from CHALLENGE l.58** (30% or greater oxygen, at 10.2 psi or less, against Earth's 14.7): "Moon-base air: likely thinner, but more of it oxygen." It is plain, avoids "oxygen-rich", and keeps the share-versus-pressure truth.

### Finalist A (round 3): "The gap, and it says so"

**Logline:** Moon-base air will likely be thinner but more of it oxygen. Flame Ledger ranks NASA's fire studies against that air, shows the top match stopping at 22% oxygen against 34%, and its AI cites every sentence and says plainly when Moon air in Moon gravity is not in its sources.

| Time | Picture | Voice | Caption (≤7 words) |
|---|---|---|---|
| 0.0–2.0 | Title card over the dimmed Brief | (0.30) "Moon-base air: likely thinner, but more of it oxygen." | title card |
| 2.0–6.0 | Brief: focus on the "Why it matters" line | (3.78) "That makes materials much more flammable." | More oxygen share, more flammable |
| 6.0–6.8 | Hold; slow push in. **Silence.** | — | — |
| 6.8–10.1 | Name card (6.8–9.0), then the Rank card; click ISS cabin (9.6) | (6.80) "Flame Ledger ranks NASA's fire studies against that air." | name card, then: For habitat materials engineers |
| 10.3–14.4 | Click Lunar habitat (10.5); the list reorders; zoom on the gap line (BASS-II tops out at 22.2 vol%, against the preset's 34%) | (10.28) "Pick Moon-base air. The top match? A far smaller oxygen share." | 22% vs 34% oxygen, by volume |
| 14.5–17.5 | Interpreter tab (14.4); lunar-habitat question chip (14.8); the answer appears with marks; click mark [2] (16.6); the source panel opens | (14.50) "Ask its AI: every sentence opens its source." | Saved answer, same source check |
| 17.6–21.3 | Highlight the refused line "How flammability of any material changes at 34% O2 and 8.2 psia in lunar gravity: Not in the PSI dataset or indexed NASA reports." | (17.61) "Moon air, Moon gravity? Not in its sources, it says." | 34% O₂ in Moon gravity: not covered |
| 21.3–22.3 | Hold on the refusal. **Silence.** | — | — |
| 22.3–25.6 | Pull back to the Brief; focus on "PSI holds no partial-gravity combustion data yet" | (22.31) "When Moon fire tests report, that gap could fill." | — |
| 25.65–28.5 | End card (fixed text), held 2.85 s | — | end card |

**Words:** 9 + 6 + 9 + 11 + 8 + 10 + 9 = **62**. Longest line: 11 words. **Numbers:** 22% and 34%, both in captions (2 distinct; 34% appears twice). No numbers are spoken; "24" has been removed. **Voice ends:** 25.64 s.

**Truth check (Finalist A, round 3)**
- "Moon-base air: likely thinner, but more of it oxygen": CHALLENGE l.58. The oxygen concentration "will likely be 30% or greater, with a corresponding pressure of 10.2 psi or less" (Earth: 14.7 psi, l.55). "Thinner" means lower pressure; "more of it oxygen" means a higher share. It does not say more oxygen in total.
- "That makes materials much more flammable": CHALLENGE l.58, verbatim.
- "ranks NASA's fire studies against that air": the product's own wording ("ranks them against a mission atmosphere", PROJECT_PAGE). The rank measures relevance, not hazard; the weights are ours. "Studies", because some of the 24 are analysis or modelling investigations.
- Caption "For habitat materials engineers": PROJECT_PAGE, Who it's for.
- "The top match? A far smaller oxygen share" and caption "22% vs 34% oxygen, by volume": BASS-II's recorded O₂ tops out at 22.2 vol% (rounded to 22%), against the lunar preset's 34% (NTRS 20150021491). **By volume only.** Partial pressures are not compared (PROJECT_PAGE, honest limits). Singular "match": PSI-20 (5th) does include 34%.
- "Ask its AI" and caption "Saved answer, same source check": a preset chip shows a cached answer, labelled "cached" on screen, that passed the same quote check (PROJECT_PAGE, SI section).
- "every sentence opens its source": all 5 sentences carry citation marks that open a locator and a quote. The sources are rank.json entries, not NASA pages, so the voice does not say "NASA page".
- "Moon air, Moon gravity? Not in its sources, it says" and caption "34% O₂ in Moon gravity: not covered": the `not_in_sources` entry and the exact refusal string (GUARDRAILS 8). It is the combination that is refused. This is *its* sources speaking, not all of NASA's data.
- "When Moon fire tests report, that gap could fill": CHALLENGE l.62; "could".
- No crew, emergency, detector or suppression use is implied.

### Finalist B (round 3): "The unsettled number"

**Logline:** Moon-base air will likely make materials much more flammable. Flame Ledger shows what one NASA-led Earth-to-Moon adjustment leans on: an estimated updraft speed its own paper calls "not determined". Swap in another published speed and the adjustment shrinks; the AI cites the page and won't forecast.

| Time | Picture | Voice | Caption (≤7 words) |
|---|---|---|---|
| 0.0–2.0 | Title card over the dimmed Brief | (0.30) "Moon-base air will likely make materials much more flammable." | title card |
| 2.0–3.6 | Brief: focus on the "Why it matters" line | (continues) | More oxygen, more flammable |
| 3.6–4.4 | Hold. **Silence.** | — | — |
| 4.4–8.1 | Name card (4.6–6.9); then pull back to the Brief with the Summarize panel and the Rank card both in frame | (4.43) "Flame Ledger shows what one NASA-led Earth-to-Moon adjustment leans on:" | name card, then: NASA fire studies, summarized and ranked |
| 8.3–9.8 | Zoom on the blind-spot box | (8.28) "an estimated updraft speed." | The flame's own rising hot air |
| 9.9–12.9 | Rebuild tab; Panel B, with the formula line in frame | (9.91) "Gravity drives it, and Moon gravity is weaker." | (same caption held) |
| 13.0–16.0 | Highlight the p. 10 quote ("…the buoyant velocity is considered to be not determined in this paper.") | (13.02) "Its own paper calls that speed 'not determined.'" | From a NASA-led paper |
| 16.1–19.1 | Grab the slider and drag **35 → 20** (16.6–18.6); the readout goes 1.96 → 1.12, with the "derived" tag and the printed 1.9 beside it | (16.13) "Swap in another published speed: the adjustment shrinks." | 20 cm/s: Hirano, a different flame |
| 19.1–20.1 | Hold on the readout. **Silence.** | — | Paper calls 35 "a conservatively high estimate" |
| 20.1–23.1 | Interpreter tab (20.0); compensation-factor chip (20.4); click the p. 10 badge (21.4), and the paper's p. 10 quote opens; highlight "A Moon flammability prediction or safety margin: Not in the PSI dataset or indexed NASA reports." (22.4) | (20.09) "Its AI cites the page, and won't forecast." | Saved answer, same source check |
| 23.2–25.8 | Pull back to the whole dashboard | (23.20) "Moon fire tests could join the ledger." | Sensitivity, not a safety rating |
| 25.8–28.5 | End card (fixed text), held 2.7 s | — | end card |

**Words:** 9 + 10 + 4 + 8 + 8 + 8 + 8 + 7 = **62**. Longest line: 10 words. **Numbers:** 20 and 35, both in captions (2). No numbers are spoken. **Voice ends:** 25.79 s.
**Picture notes:**
- The script must drag to 20, not 17: change `ub_lo` in the narration bundle and the tour's `checkTag` from 0.95 to 1.12.
- The "derived: 100 × slope × U_b" tag must stay visible during the drag.
- The AI beat has three actions in 3 s. If the panel finds it rushed, drop the badge click.

**Truth check (Finalist B, round 3)**
- "Moon-base air will likely make materials much more flammable": CHALLENGE l.58 (30%+ oxygen, "making materials much more flammable").
- "shows what one NASA-led Earth-to-Moon adjustment leans on": the ICES-2025-392 compensation factor, a conservative 1 g to lunar-g flammability delta for Earth (1 g) data. It is "one" because ICES-2017-370's route has its own input. "NASA-led" is Rokib's approved wording. "Shows" means a sensitivity view (GUARDRAILS 2). Caption "NASA fire studies, summarized and ranked": the Summarize panel and the Rank card are on screen (PROJECT_PAGE).
- "an estimated updraft speed": p. 10, "The 1-g buoyant velocity was estimated by Takahashi to be 35 cm/s". "Updraft" is plain speech for the flame's own buoyant flow, not ventilation. Caption "The flame's own rising hot air" says so.
- "Gravity drives it, and Moon gravity is weaker": CHALLENGE l.11 (in free fall there is no buoyancy and thus no rising hot gases, so the rising flow depends on gravity). The lunar preset is 0.16 g. The voice says Moon *gravity* is weaker, which is a fact. It does not say how big the lunar updraft is, which the paper says "is not known".
- "Its own paper calls that speed 'not determined'": p. 10, quoted exactly. Caption "From a NASA-led paper".
- "Swap in another published speed: the adjustment shrinks": 20 cm/s is Hirano's value as cited in TM-20210011385 §6.1.5 ("buoyant flow velocity at the base of the flame (20 cm/s (Ref. 32))"). The readout goes 1.96 → 1.12, and the values away from 35 are our arithmetic, tagged "derived". Caption "20 cm/s: Hirano, a different flame": a thin solid, the base of the flame, not this paper's setup. "Measured" is not used (see above).
- Caption "Paper calls 35 'a conservatively high estimate'": p. 10, exact words. This is the anti-dunking line: the paper itself chose a high value on purpose.
- "Its AI cites the page": the compensation-factor preset cites `ices2025_392_txt://p10/1` (p. 10) and Table 2 (p. 11). Caption "Saved answer, same source check": cached, labelled on screen, same quote check.
- "and won't forecast": the same answer's `not_in_sources` lists "a Moon flammability prediction or safety margin" with the exact refusal string, and a pattern check blocks banned claims (PROJECT_PAGE, SI section).
- "Moon fire tests could join the ledger": CHALLENGE l.62; "could". Caption "Sensitivity, not a safety rating": GUARDRAILS 2.
- No "validates" or "agrees with", no margin, no certification, no named NASA person (Hirano and Takahashi are credited as cited authors, not as people involved), no mission names.

## Final two (round 4, for Rokib)

Round 3 fixes applied: from the panel (a89527…) and the claims-auditor (A: GO; B: GO once two captions are fixed). The changes from round 3 are listed under each script. Timings are round 3's, adjusted roughly; the voice build retimes them.

### A: "The gap, and it says so" (62 words, 2 caption numbers)
1. (0.3) "Moon-base air: likely thinner, but more of it oxygen." | title card
2. (3.8) "That makes materials much more flammable." | More oxygen share, more flammable
   - silence 6.0–6.8
3. (6.8) "Flame Ledger ranks NASA's fire studies against that air." | name card → For habitat materials engineers
4. (10.3) click Lunar habitat, list reorders: "Pick Moon-base air. The top match? A far smaller oxygen share." | 22% vs 34% oxygen, by volume
5. (14.5) Interpreter, lunar chip, **click mark [1]** (the NTRS 20150021491 sentence): "Ask its AI: every sentence opens its source." | **Cached answer, every quote checked**
6. (17.6) refusal line highlighted: "**Moon-base oxygen**, Moon gravity? Not in its sources, it says." | 34% O₂ in Moon gravity: not covered
   - silence 21.3–22.3
7. (22.3) "When **lunar-surface** fire tests report, that gap could fill."
- End card from 25.65, held 2.85 s.

**Changes from round 3:**
- **Line 6:** was "Moon air, Moon gravity". The indexed lunar-g tests already ran at 8.2 psia, so only the oxygen share is new (auditor).
- **Line 7:** was "Moon fire tests", which can be heard as the lunar-g centrifuge tests already indexed (auditor; CHALLENGE l.62).
- **Line 5:** the caption and the click (panel).

### B: "The unsettled number" (62 words, 2 caption numbers)
1. (0.3) "Moon-base air will likely make materials more flammable." | **More oxygen share, more flammable**
   - silence 3.6–4.4
2. (4.4) "Flame Ledger ranks NASA's fire studies, and unpacks one Moon-gravity correction." | name card → NASA fire studies, summarized and ranked
3. (8.6) blind-spot box: "It leans on an estimated updraft speed." | **Airflow driven by the flame's own heat**
4. (10.6) Panel B formula: "Gravity drives it; the Moon's is weaker."
5. (13.2) the p. 10 quote highlighted: "Its own paper calls that speed 'not determined.'" | From a NASA-led paper
6. (16.3) drag **35 → 20**, readout 1.96 → 1.12 (derived): "Try another published speed: the correction shrinks." | 20 cm/s: Hirano, a different flame
   - silence 19.1–21.0 | **Paper: 35 "could be considered" conservatively high**
7. (21.0) Interpreter, compensation-factor chip, p. 10 badge, refusal of "a Moon flammability prediction or safety margin": "Its AI cites the page, won't forecast." | Cached answer, every quote checked
8. (23.6) "**Lunar-surface** fire tests could join the ledger." | Sensitivity, not a safety rating
- End card from about 25.9.

**Changes from round 3:**
- **Lines 2 and 3:** the panel's B fixes. "checks" became "unpacks", because "checks" overclaims, the same way "testable" did.
- **Captions on lines 1, 3 and 6:** the auditor's blocking and recommended fixes. The caption on line 6 restores the paper's hedge "could be considered".
- **Line 8:** the auditor's fix.
- **Four words trimmed** to stay at 62: "much", "and" ×2, "the adjustment" → "it".
- **Tour change needed:** `ub_lo` = 20, and the readout check = 1.12.

**Round 4 panel:** A PASS (comprehension 8, impact 6; judge 3/3/4/5/4; engineer: no wrong words). B FAIL (5/7; judge 3/4/4/4/3). The panel's line 6 fix is applied above, but the panel expects Nadia still cannot name the product.
