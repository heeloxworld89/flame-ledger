# PROPOSAL: Flame in Freefall

**What this is:** a research proposal for Rokib to decide on. It is **not** `DECISION.md`. Space Apps rules say SI must not be used "to come up with your idea" (`docs/discovery/03_landscape.md` §1.4). This document gives evidence and a recommendation; the choice and the name are Rokib's.

**Status (2026-11-14, ~08:00 Dhaka):** submission closes Nov 15 at 23:59 local, so about 40 hours remain.

**How it was made:** four discovery loops, logged in `docs/discovery/LOG.md`. Every claim cites a source; [U] marks anything unverified.

**Working name:** *1g→Moon Evidence Bridge*. This is a placeholder. (Final name, Sun 15 Nov: *Flame Ledger*.)

---

## 1. THIS IS WHAT WE HAVE

### Rokib's real assets
Verified in `docs/CONTEXT_DIGEST.md` and `legacy research/04_findings_what_is_true/registers/F2_PAPER_CLAIMS.md` Part H.

- **A track record of honest, bounded claims that get accepted.** The DeepMath 2026 poster was accepted. The ormas-monitor study (published on PyPI) found that 292 VGG-19-BN channels are exactly zero on 10,000 ImageNetV2 images, and that removing them changes 0 of 10,000 predictions, with a random-channel control. His overclaiming papers (AAAI-27 and AI4GOOD) were rejected. The lesson is built into this plan.
- **Reusable code.**
  - `legacy codebase/ormas-monitor_published_tool/src/ormas_monitor/record/chain.py`: a SHA-256 hash-chained provenance log, stdlib only, 112 lines.
  - "Unknown, not guessed" reporting (`report/facts.py`).
  - OXIMO's proposer/critic loop and its fail-closed validator (`oximo_router/debate.py:65`, `validators/final_validator.py:316`).
  - **No legacy code** extracts data with citations or does ranking. That is built fresh.
- **Skills.** Stability and bound thinking; agents; and fast React/Vite/Vercel shipping. **Combustion is not his field**, so every physics statement here comes from a source or a reproduced script.
- **What does *not* transfer:** ORMAS theorems as guarantees about flames. The Proposition 1 bound is textbook and vacuous, and ORMAS bounds loss gradients, not a function's slope.

### The PSI data that actually exists
From `docs/discovery/02_data_inventory.md`.

- **No login.** PSI's JSON API (`https://psi.nasa.gov/geode-py/ws/repo/investigations/PSI-x`) lists files, and anonymous S3 downloads work. The licence is CC0.
- **24 combustion investigations, 22 experimental-table CSVs, 2,915 rows.** All are downloaded to `data/raw/psi_experimental_tables/`, with SHA-256 hashes in `MANIFEST.csv`. Video and raw archives (GB to TB) are out of scope.
- **BASS-II (PSI-25, 129 tests) is the richest flammability table, and it is messy.**
  - The flow cells mix fan counts, pot settings and cm/s readings.
  - Only initial and final O2 are recorded.
  - There is no outcome column: only 28 of 129 rows state an outcome.
  - The outcomes and observations are in NASA/TM-20210011385, Appendix A (an open PDF).
  - Per-day fan calibration is in `data/raw/psi_bass2_docs/` (`05_bass2_parse_probe.md`, `05_review_fire_safety.md` §0).
- **The highest O2 for solid fuels in PSI is 22.2%** (the BASS-II table; the 39–40% entries are spreadsheet artefacts). **No PSI solid-fuel data sits near the 34% habitat atmosphere, and PSI has no partial-gravity data** (`docs/CHALLENGE.md`).

## 2. THIS IS WHAT THE INDUSTRY SUFFERS FROM

All quotes were opened in primary sources (`03_nasa_problems.md`, `03_industry_pain.md`, `03_landscape.md`).

1. **The materials data is from the wrong gravity and the wrong atmosphere.**
   - *"Essentially all existing test data for flammability of flight materials are from 1-g testing … definitive data will not be available to affect the HLS Program."* (NESC, NASA/TM-20260003925, May 2026, §7.1.3.2)
   - *"NASA has data for many materials in a 30% O2 environment, but limited material flammability data above this O2 limit … a required change of materials in … 70% of the assessed subsystems for the 8.2 psia/34% O2 environment."* (same report, executive summary)
2. **The screening test may not be conservative in space.**
   - The upward 1g test *"may not be conservative for flammability in space"* (BASS-II Summary Report, NASA/TM-20210011385).
   - Test 1 and shutting off ventilation are *"questionable or ineffective in partial-gravity … there is no testing capability currently available"* (NASA fire safety roadmap, 2020, NTRS 20205000063).
3. **The way across from 1g to the Moon is unsettled, by NASA's own account.**
   - NASA has *"initiated a program to develop a new test method that provides an estimate of the flammability enhancement expected in lunar gravity"*.
   - It *"develops a Damköhler-number based estimate of the blow-off flammability limit"*, but *"the buoyant velocity is considered to be not determined in this paper"*.
   - *"the lunar-g buoyant limit was found to be less than the extrapolated value … contrary to expected behavior … Further study of this unexplained behavior is warranted."*
   - *"increased flammability at lunar conditions may not be a universal issue."*
   - Source: Urban et al., ICES-2025-392, NTRS 20250002114.
   - Standards *"do not yet exist for … partial gravity compensation factors"* (ICES-2026-324, NTRS 20260002050).
4. **Every new atmosphere means re-testing.**
   - *"It is pass-fail and is only valid at the atmosphere tested."* (ICES-2014-179, NTRS 20150004099)
   - JAXA: *"If environmental conditions … are changed, the tests shall be performed again … Takes cost and time."* (FLARE, AMS 2018)
   - Almost no off-the-shelf textiles pass at 37%/8.2 psia (ICES-2026-301).
5. **Priority.** NASA's 2024 Civil Space Shortfall Ranking puts "Fire Safety for Habitation" at **rank 10 of 187**.
6. **And PSI itself is raw.** The 2023 decadal survey describes it as a repository *"contains most of the original data (including images and videos)"*. No cross-investigation interpreter was found (`03_landscape.md` §2).

Public cost or lead-time figures for flammability testing were **not found** [U]. We make no cost claims.

## 3. THIS IS WHAT WE CAN BUILD

**Concept (one sentence):** a PSI dashboard that summarizes and ranks every combustion investigation for a chosen crew environment, then interprets the hardest open question (how a 1g flammability result translates to the Moon), by rebuilding NASA's own ISS flame data from the raw logs and showing how far each published 1g→low-g route moves across the one input NASA calls "not determined".

### MVP in about 40 hours

Tiers, each deployable on its own:

**Tier 1 (must ship): summarize and rank.**
- **Cards.** 24 investigation cards, auto-built from the PSI API plus the 22 tables, using the challenge's own schema: objectives; fuel and geometry; O2, pressure and flow ranges; what varied; sensors.
- **Mission ranking.** Choose ISS 21%/14.7, lunar habitat 34%/8.2 at 0.16g, the alternate 28.5%/9.6, a rover, or Mars (labelled "assumed"). Investigations are ranked by deterministic, visible features (fuel phase, O2 and pressure overlap, flow regime, gravity). An LLM then writes a one-line, cited reason for each.
- **Coverage badge.** "Closest PSI solid-fuel test to this atmosphere: 22.2% O2."

**Tier 1 (must ship): the evidence layer.**
- **BASS-II rod reconstruction.** An LLM reconciles each PSI CSV row with its Appendix A observation text and the per-day fan calibration. The output is test-level records carrying material, geometry, O2 interval, flow (calibrated, with error) and outcome class (ignition failure, extinction or blowoff). Every field has a verbatim source quote.
- **Measured accuracy.** Human hand-labels of at least 30 tests are compared with the LLM output, and the score is shown in the product.
- **The data is downloadable.**

**Tier 1 (must ship): the hero view, Panel A.**
- The concurrent-flow rod stagnation map in TM coordinates: stretch a = (3/2)(U/r)(r/r₀)^½, with r₀ = 0.318 cm.
- Our reconstructed points are drawn as intervals, with NASA's published fit overlaid (X = 6e^(−0.5a) + 0.0167a + 13.4).
- An on-screen check: does the reconstruction reach the published 13.5–13.6% minimum? (`05_physics_check.md`)

**Tier 2: the bridge, Panels B and C.**
- **Panel B, route sensitivity.** Both NASA routes are plotted against the undetermined buoyant input:
  - (i) the zero-stretch extrapolation (ICES-2017-370 / Marcum 2016): 13.40% with K = 1.44 vs 13.98% with K = 0.82, against 13.6% observed;
  - (ii) the ICES-2025-392 compensation factor, which equals slope × U_b. For PMMA it is 1.96 points at 35 cm/s and 0.95 at 17 cm/s, reproduced from Table 2.
- **Panel C.** The six compensation-factor materials (0.32–2.3 points), next to the sign of NASA's own centrifuge result: below the extrapolation for PMMA, P213 and cotton; no enhancement for polycarbonate and Nomex Velcro.
- **Panels are never merged.**
- **The grounded interpreter.** Claude with tools: `search_investigations`, `rank_for_mission`, `get_tests`, `route_sensitivity`, `get_source`. A critic pass rejects any sentence without a source. Out-of-data questions get a refusal. Every answer is hash-chained (reused `chain.py`).

**Tier 3 (stretch).**
- A "contradictions" card set, each pair placed in shared terms:
  - silicone in Saffire-II vs PMMA in BASS-II;
  - 16% (2014) vs 15.4% (2021) as the 1g reference;
  - the rod-map lunar read-out vs NASA's thin-fuel "lunar is nearly the most flammable" finding.
- A sealed-vessel panel (BASS-II ΔCO/ΔCO2 per burn, with the investigator-series confound shown).
- A FLEX post-extinguishment view.

### What it becomes after the hackathon
- An **open, versioned, test-level BASS-II rod dataset** with provenance.
- The bridge view, **updated when FM2, LUCI or the 2024 FSJ centrifuge data become public**.
- The same pipeline applied to Saffire, FLEX and CFI-G tables.

## 4. THIS IS WHAT THEY WANT

| Challenge text (`docs/CHALLENGE.md`) | Where we answer it |
|---|---|
| "SI-powered, web-based dashboard that summarizes, ranks, and interprets combustion science investigations" | Cards (summarize), mission ranking with cited reasons (rank), the bridge view and the grounded interpreter (interpret). SI does real work: reconciling messy logs, measured accuracy, cited answers. |
| "Identify investigations most relevant to … spacecraft, space stations, bases on the lunar and Martian surfaces, and pressurized rovers" | Mission presets with visible ranking features. Each atmosphere is sourced: 34%/8.2 (NTRS 20150021491 and NESC); 28.5%/9.6 (ICES-2026-324); Mars labelled "assumed". |
| "Extract data that supports predictive modeling of flammability" | A downloadable test-level BASS-II dataset with calibrated flows, O2 intervals and outcome classes, with extraction accuracy published. |
| "Highlight research that informs … next-generation fire safety controls" | The bridge view targets the 1g→lunar screening method NASA is building (ICES-2025-392), plus ventilation: the µg minimum sits at near-surface flows of a few cm/s. |
| Attributes to show: objectives, fuels and geometry, O2 and airflow, variables, sensors, similarities and differences | The card schema, field for field. |
| "Microgravity and normal-gravity results could bound what occurs at intermediate gravity levels" | Answered honestly. We show *how* NASA's 0g and 1g data are bridged, how sensitive the bridge is, and that NASA's own centrifuge data say the sign depends on the material. |
| "no partial-gravity combustion data available in PSI … LUCI … FM2" | Lunar-g evidence is pulled from NTRS and labelled "outside PSI". |
| "E-FIELD … mimicked partial gravity" | Card text keeps the word "mimicked". It is never used as partial-g data. |
| Judging: Validity, Relevance (NASA data "integral") | The PSI tables are the core; accuracy and consistency checks are on screen. |

**NASA's stated needs, matched:**
- NESC: "minimal flammability data … in partial-gravity environments (O-4)".
- ICES-2025-392: buoyant velocity "not determined"; the anomaly "warranted" further study.
- The 2001 workshop: "theoretical predictions or scaling analysis, from microgravity data" (NTRS 20030053425).

## 5. THIS IS WHAT THEY CANNOT IGNORE

**The screen:** the PMMA bridge.

- **Left (Panel A):** NASA's ISS flame tests, rebuilt point by point from the PSI logs. They reach the published 13.5–13.6% O2 minimum, below the 15.4% 1g upward limit.
- **Right (Panel B):** both of NASA's published 1g→low-g routes, drawn against the one input NASA calls undetermined.
  - The compensation factor for PMMA moves from **0.95 to 1.96 points** of O2 as the assumed buoyant velocity goes from 17 to 35 cm/s.
  - The zero-stretch estimate moves from **13.40% to 13.98%** between the two published buoyant-stretch constants.
- **Beside both:** NASA's centrifuge results, which say the lunar shift has a different sign for different materials.

> **Correction (Wave 1 gate review).** K = 1.44 was fitted on the BASS-II µg boundary, so its 13.40% is not an independent check. Only the a-priori K = 0.82 (13.98% vs 13.6% observed) tests the method. The U_b slider drives only the compensation-factor route; the zero-stretch route uses discrete K variants. See `docs/DECISION.md`, which supersedes this section.

**Why it's true:**
- Every number is reproduced by a script from the cited sources (`docs/discovery/scripts/physics_check_numbers.py`, `05_physics_check.md`).
- The "not determined" wording is NASA's own (ICES-2025-392).
- We claim no prediction, no margin and no certification. The screen makes visible a dependency that today sits spread across three ICES papers and a TM.

**Why a Glenn scientist stops:**
- It is their data, placed correctly in their coordinates.
- It quantifies the open question they named.
- It would take them hours to assemble by hand.

**What it must never say** (from `05_physics_check.md` §6 and `05_review_fire_safety.md` §6):
- Never merge, or subtract between, the BASS-II shift and a compensation factor (the 1.9 = 1.9 match is a coincidence).
- Never present a partial-g read-out as a prediction.
- Never call 16% or 15.4% a Test 1 or MOC value.
- Never claim the method is new.
- Never carry rod results over to fabrics.

## 6. WHY THIS CAN CHANGE YOUR CAREER

This is realistic, not a promise.

1. **An open dataset with a data note.** A versioned, test-level BASS-II rod record (CC0 data, Apache code) with provenance and a measured extraction accuracy is a real, citable contribution.
   - It is suitable for a data paper (e.g., *Data in Brief* [U: venue fit]) or a student/AIAA/ICES submission.
   - **It needs a combustion co-author or reviewer before submission. Don't submit physics alone.**
2. **A tool that tracks a live NASA effort.**
   - The lunar compensation-factor method is being developed now: NESC-supported, with FM2 to fly one Phase-3 material at 8.2 psia (NTRS 20260001966).
   - When FM2 or LUCI data land, the bridge view updates. That gives a concrete reason for a respectful note to the PSI team through PSI's official contact channel. Never claim involvement before it exists.
3. **The same story as your best work.** "Name the dead channels with proof; refuse to claim what you can't prove" becomes "rebuild the flight data with proof; show where the answer is undetermined". The judge/witness essay, ormas-monitor and this project form one consistent body of work. That matters for applications (Cosmos, EF, universities) more than another ML benchmark does.
4. **What it will not do:** make you a combustion scientist, or produce a NASA endorsement. Use no NASA branding (Space Apps rules; `03_landscape.md` §1.4).

---

## Runner-up: FLEX post-extinguishment map (L5)

**What it is:** 274 FLEX droplet tests (PSI-69), with extinction diameter against O2, He, CO2 and pressure. The hot-to-cool-flame region for alkanes is framed as "extinguished ≠ safe" for post-fire monitoring, validated against the PSI-117 CSVs.

**Why it's the runner-up:**
- The data is clean, and a suppression researcher would use it.
- But the space is crowded (30 of 70 rival READMEs mention FLEX), and droplets are only an analog of cabin-solid suppression.

**Fallback trigger:** by hour ~10, BASS-II reconstruction accuracy on the hand-labelled sample is below ~80%, or the Appendix A join fails. Then switch the hero view to FLEX and keep Tier 1 cards and ranking unchanged.

## Rejected ideas, with reasons

| Idea | Why rejected | Source |
|---|---|---|
| R1 partial-g bound as a novelty claim | NASA already publishes 1g→lunar compensation factors (ICES-2025-392). Liao (CWRU) holds a PSI grant on exactly this. The field contests "0g and 1g bound partial g". **Kept:** "bound the cause, read the effect off the measured map", now in NASA's coordinates. | `03_landscape.md` §5.1 |
| Lur'e / ISS flame-stability moonshot | High correctness risk, weak fit to the brief. Global certificates don't hold with NTC chemistry (ledger T4). | `04_candidates.md` C10 |
| Atmosphere-transfer checker (NASA-STD-6016C) | Reads as a certification determination; the standard's text was not opened. | `05_review_fire_safety.md` §4 |
| Evidence-coverage atlas or cited RAG chat as the product | Commodity: 23–31 of 70 rival READMEs have them. MicroFire Atlas does them well. | `03_landscape.md` §3.2 |
| Smoke-vs-dust discriminator | DAFT has only 2–3 table rows. | `02_data_inventory.md` |
| Vision flame monitor (Idea A) | Video is GB–TB. The prior ORMAS alarm never showed lead time. | `CONTEXT_DIGEST.md` §2 |
| Detection lag vs hazard as the product | The strongest blind spot, but the core data (Saffire VI) is not in PSI. Kept as a stretch panel. | `05_review_fire_safety.md` §3 |
| "Near-limit µg flames are dirtier" (CO/CO2) | Confounded by investigator series. | `LOG.md` Loop 3 |

## Top risks and fallbacks

| Risk | Fallback |
|---|---|
| The CSV + Appendix A + calibration join is slower or less accurate than planned | Limit it to Olson's concurrent-flow rods (~30 tests), all hand-checked. If accuracy stays below ~80% by hour 10, switch to the FLEX runner-up. |
| A physics misstatement on screen | The fixed "must never say" list (§5). A claims-auditor and fire-safety reviewer pass at the end of each tier. Every number links to a script or a quote. |
| Gate 1 / Presentation: the hero is too dense for 30 s | Ranking strip and cards on the landing screen. The 30-s script uses the hero only: dots build → slider moves U_b → the answer moves → accuracy N/M. Cut 3D, the chat demo and the shell tour. |
| Anthropic API key or budget unknown | Run extraction at build time and cache it. Ship pre-computed interpreter answers for preset questions, with the live chat optional. |
| The undocumented PSI API changes | All files are already cached with SHA-256 hashes and source URLs. |
| The partial-g read-out is misread as a prediction | Ship Panel B only as route sensitivity. No lunar "answer" number in large type. The read-out appears only beside NASA's contrary evidence. |
| The SI-use rule | Rokib makes and records the decision. The project page carries an honest SI-use disclosure (code and extraction were AI-assisted; judgment and choices are his). |
| The 2024 FSJ centrifuge paper is paywalled | Don't use its numbers. Cite it only as existing work. |

## ⚠️ Eligibility: Universal Event (verified 2026-11-14 13:00 Dhaka)

**Source:** the official Judging & Awards Guide, https://www.spaceappschallenge.org/resources/judging-awards-guide/

- **Team size.** "Local Event teams must have at least one (1) person and Universal Event teams must have at least two (2) people to be eligible for global judging." Also: "Teams will not be able to add new members after project submission has closed."
- **Deadline.** The submission guide says: "If your team is registered for the Universal Event, Project Submission … closes Sunday, November 15 at 11:59 p.m. in accordance with the local time of your Team Owner's area of residence." For Rokib in Dhaka, that is **Nov 15, 23:59 (+06)**.
- **Who judges.** Universal projects "will be evaluated by a team of subject matter experts (SMEs)". That favours a science-heavy, correct build.

## Open questions for Rokib (they decide the build)

1. **Anthropic API key and budget:** yes or no?
2. **Time zone of your local event:** is the deadline 23:59 Dhaka time?
3. **Do you approve the leader, the runner-up, or neither?** And what name?

## Sources

**Discovery notes:**
- `docs/discovery/02_data_inventory.md`
- `03_nasa_problems.md`
- `03_industry_pain.md`
- `03_landscape.md`
- `03_earth.md`
- `04_candidates.md`
- `05_kill_round.md`
- `05_review_judge.md`
- `05_review_fire_safety.md`
- `05_physics_check.md`
- `05_bass2_parse_probe.md`
- `LOG.md`

**Key primary sources:**
- NASA/TM-20210011385, BASS-II Summary Report: https://ntrs.nasa.gov/citations/20210011385
- ICES-2025-392: https://ntrs.nasa.gov/citations/20250002114
- ICES-2017-370: https://ntrs.nasa.gov/citations/20170006615
- Marcum 2016: https://ntrs.nasa.gov/citations/20160012691
- NESC NASA/TM-20260003925: https://ntrs.nasa.gov/citations/20260003925
- 2020 roadmap: NTRS 20205000063
- ICES-2026-324: NTRS 20260002050
- ICES-2026-301: NTRS 20260003042
- ICES-2014-179: NTRS 20150004099
- FM2/LPSC 2026: NTRS 20260000646, NTRS 20260001966
- BASS-II 2014 poster: NTRS 20160000593
- Civil Space Shortfall Ranking (2024): https://www.nasa.gov/wp-content/uploads/2024/07/civil-space-shortfall-ranking-july-2024.pdf
- PSI API: https://psi.nasa.gov/geode-py/ws/repo/investigations/PSI-25
- Space Apps challenge page: https://www.spaceappschallenge.org/2026/challenges/flame-in-freefall/
- Space Apps judging guide: https://www.spaceappschallenge.org/resources/judging-awards-guide
