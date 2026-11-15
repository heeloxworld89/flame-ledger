# BRIEF_COPY: proposed text for the first screen (header + Brief tab)

**Goal:** a reader with no background gets three things within 5 seconds: what it is (line 1), the one finding (line 2), and who it is for (the "For a …" lines). Line 3 explains why the finding matters.

**Rules kept:** oxygen shares are by volume; no prediction; "not determined" appears on the first lines, and the paper's own hedge ("could be considered") stays in the box quoting it; no named NASA person; no claim that NASA erred. Each new string is no more than the old length + 30%. Character counts are of the rendered text, counted by hand, with 24 and the run counts filled in.

Applied Sun 15 Nov (commit ccaa81f). Where the live text in Brief.tsx / contract.ts differs from this file, the live text is canonical.

---

## 1. Site header tagline (the coordinator's decision, matching the film's name and end cards)

**Files:** `app/src/App.tsx` line 51 (inside the `<span>` after "Flame Ledger ·") and `app/index.html` line 8 (`<title>Flame Ledger · …</title>`). `app/src/tour/script.ts` already uses the new tagline.

- **Old (37):** `ISS fire tests, rebuilt with receipts`
- **New (45, limit 48):** `Space fire evidence, ranked for Moon-base air`

---

## 2. What it is (`brief-does`)

**File:** `app/src/panels/Brief/Brief.tsx` line 139

- **Old (rendered 138):**
  `Flame Ledger summarizes {cards?.length ?? 24} PSI combustion investigations, ranks them against a mission atmosphere, and interprets them with cited answers.`
- **New (rendered 172, limit 179):**
  `Flame Ledger summarizes {cards?.length ?? 24} NASA combustion studies (PSI), ranks them against a mission's air (a Moon base, say), and answers questions with cited sources.`

**Why:** "mission atmosphere" and "interprets" are abstract; "a mission's air (a Moon base, say)" is concrete. All three verbs from the brief stay visible (summarizes, ranks, answers).

---

## 3. The one finding (`brief-finding` label)

**File:** `app/src/panels/Brief/Brief.tsx` line 140 (the accent `<span>` only)

- **Old (34):** `Top finding, lunar habitat preset:`
- **New (36, limit 44):** `Top-ranked for the Moon-base preset:`

The sentence after the label is unchanged. It renders as: "PSI-25 BASS-II's recorded O₂ range tops out at 22.2 vol%: 11.8 points below this preset's 34%." It already says "vol%". It comes from the `o2Gap` template (line 105), which also feeds the Rank box, so it is left alone.

**Why:** "lunar habitat preset" is UI vocabulary. "Top-ranked" says what the ranking produced without implying it is the closest evidence overall (FLEX-2, ranked second, reaches 30 mol%).

---

## 4. Why it matters

**File:** `app/src/panels/Brief/Brief.tsx` lines 141–143 (the bold "Why it matters." label stays the same)

- **Old (rendered 321, label included):**
  `Why it matters. A Moon base will likely breathe 30% or more oxygen at 10.2 psi or less, and PSI holds no partial-gravity combustion data yet (challenge text). Flame Ledger shows what ISS fire evidence exists, how far it reaches, and where a published lunar estimate leans on an input its own paper calls “not determined”.`
- **New (rendered 413, limit 417):**
  `Why it matters. Moon-base air will likely be 30% oxygen or more, making materials much more flammable, and PSI has no partial-gravity combustion data yet (challenge text). The top-ranked study stops short of the 34% preset. A published Moon-gravity estimate leans on a flame-updraft speed its own paper calls “not determined” (p. 10).`

**Why:** it says why more oxygen matters ("more flammable", from the challenge text), turns the finding into its meaning, and gives "not determined" a plain referent (a flame-updraft speed) along with the paper's own hedge. "by volume" is added to the oxygen share. The 10.2 psi figure is dropped for room; it stays on the project page.

**Sources:** challenge text (`docs/CHALLENGE.md` l.58, l.62); ICES-2025-392 p. 10: "the buoyant velocity is considered to be not determined in this paper. Given this uncertainty, 35 cm/s could be considered to be a conservatively high estimate of the buoyant 1-g velocity" (`app/public/data/passages.json`). The full paper id is already on screen in the box below (section 6).

---

## 5. Who it's for (`WHO_FOR`)

**File:** `app/src/lib/contract.ts` lines 36–37 (rendered after "For a {who}:", which stays the same)

**Habitat materials engineer**
- **Old (153):** `which ISS fire evidence covers a candidate Moon-base atmosphere, and how far a published estimate leans on an input its own paper calls “not determined”.`
- **New (about 157, limit 198):** `which space fire evidence reaches a candidate Moon-base atmosphere, and how much one published Moon-gravity estimate moves with an input its own paper did not determine.`

**PSI researcher**
- **Old (rendered 181):** `BASS-II flame tests rebuilt run by run ({joined} of {total} PSI-table runs matched to the NASA test report appendix), each plotted point opening the table cell and report page it came from.`
- **New (rendered 190, limit 235):** `NASA's BASS-II ISS flame-test data, rebuilt run by run ({joined} of {total} PSI-table runs matched to the NASA test report appendix); click any point to open the table cell and report page behind it.`

**Keep this substring exactly:** ` ({joined} of {total} PSI-table runs matched to the NASA test report appendix)`. In `Brief.tsx` line 135 (`const who`), the code strips it by exact match when the join count is missing. If it is reworded, change line 135 to match.

**Why:** "ISS fire evidence" also covers SAFFIRE, which flew on cargo vehicles, not the station, so "space fire evidence" is the accurate plain term. "flame-test data, rebuilt" makes clear that we rebuilt the data, not the tests.

---

## 6. Heading of the box that quotes the paper (on the same screen, lower right)

**File:** `app/src/panels/Brief/Brief.tsx` line 226 (`<h2>`, shown in capitals by CSS)

- **Old (61):** `The blind spot · an input its own paper calls “not determined”`
- **New (46):** `One input its own paper calls “not determined”`

**Why:** "blind spot" can read as NASA having missed something. The paper itself flags the input, so the heading says only that.

---

## The first screen read top to bottom (new)

> **Flame Ledger** · Space fire evidence, ranked for Moon-base air
> **Flame Ledger summarizes 24 NASA combustion studies (PSI), ranks them against a mission's air (a Moon base, say), and answers questions with cited sources.**
> **Top-ranked for the Moon-base preset:** PSI-25 BASS-II's recorded O₂ range tops out at 22.2 vol%: 11.8 points below this preset's 34%.
> **Why it matters.** Moon-base air will likely be 30% oxygen or more, … The top-ranked study stops short of the 34% preset. …
> For a habitat materials engineer: … · For a PSI researcher: …

**Tests to re-check after applying:** any vitest or e2e assertion on the `brief-does` text, the "Top finding" label, the "blind spot" heading, `WHO_FOR`, or the header tagline (for example `app/e2e/tour.e2e.mjs` and the Brief unit tests).
