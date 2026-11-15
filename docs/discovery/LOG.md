# Discovery log

Each loop runs FETCH → READ → THINK → HYPOTHESIZE → TRY TO KILL IT → REFINE. Sources live in the per-topic notes, and this log records decisions.

**Starting state (2026-11-14):** Rokib's answers to the open questions (PSI login, API key, start time, judging criteria) arrived as an unfilled placeholder. Working assumptions: no PSI login; data access is verified by us; API key and timing are open.

**Priors going in (from `docs/CONTEXT_DIGEST.md`):**
- **H0 (R1):** a partial-g flammability bound plus a harmonized atlas.
- **Ideas A–E** from `START_HERE.md` §5.
- **Biggest known risk:** whether PSI holds any usable numeric flammability data.

---

## Loop 1: wide fetch

Five parallel research agents:
- **a)** PSI data inventory → `02_data_inventory.md`
- **b)** NASA's stated problems → `03_nasa_problems.md`
- **c)** industry pain → `03_industry_pain.md`
- **d)** landscape plus judging criteria → `03_landscape.md`
- **e)** Earth transfer → `03_earth.md`

Sources and quotes are in each note.

### What I read myself

- `data/raw/psi_experimental_tables/PSI-25_Experimental table_BASS-II.csv` (129 rows).
- `PSI-99 …SAFFIRE-2.csv`.
- §2 and §8 of `03_nasa_problems.md`.

### What we learned

**1. The data is real, open and small.**
- PSI needs no login. All 24 combustion entries expose a JSON API (`psi.nasa.gov/geode-py/ws/repo/...`) with anonymous S3 downloads under a CC0 licence.
- There are 22 experimental-table CSVs (2,915 rows in total), now in `data/raw/` with SHA-256 hashes.
- The bulk video and raw files (GB–TB) are out of reach in 48 hours. The tables are not.

**2. BASS-II is the unparsed 0g flammability map.**
- Each row gives material, geometry, O2 at start and end, CO/CO2, and a free-text sequence of flow steps in cm/s ending in `ext`, `blowoff` or `no ign at any flow`.
- Example, O6: 1/4" rod, 16.7→16.0% O2, fan "5 .36 .32 .31 .305 out .275".
- Nobody has turned this into (material, O2, u, outcome) triples. That is a genuine LLM-plus-hand-check extraction job.

**3. Saffire-II is a direct 1g-vs-µg comparison.**
- Its table pairs µg burn length with 1g burn length for 9 samples.
- Silicone burns completely in 1g but shows ~0 in µg; SIBAL burns in both. So **µg is not uniformly worse.**

**4. NASA states the gap in its own words.**
- Test 1 "may not be conservative for flammability in space" (TM-20210011385).
- Partial g is "questionable or ineffective", and "no terrestrial facility" exists to test it (2020 roadmap, NTRS 20205000063).
- NESC 2026 (TM-20260003925): the data are "essentially all … from 1-g testing"; 70% of life-support subsystems need material changes at 8.2 psia / 34%; and "limited material flammability data above this O2 limit".
- "Fire Safety for Habitation" ranks 10 of 187 in NASA's 2024 shortfall list.

**5. NASA proposes a method that nobody has built as a tool.**
- TM-20210011385: "Extrapolation of the normal-gravity blowoff boundary to zero stretch may be a viable method to estimate this enhanced flammability if a buoyant stretch can be included."
- The 2001 workshop (NTRS 20030053425) asked for "theoretical predictions or scaling analysis, from microgravity data" for partial g.

**6. Industry pain.**
- Test 1 is "pass-fail and is only valid at the atmosphere tested" (ICES-2014-179).
- JAXA: changing O2 forces retesting, which "takes cost and time".
- At least five certification atmospheres are live at once.
- NASA-STD-6016C exception (f) is a written rule for reusing a pass at another atmosphere.
- MAPTIS is closed and paid.
- No public cost figures exist [U].

**7. Earth applications.** The only strong data-backed transfers are SAME (smoke vs dust nuisance alarms; mining) and SPICE (smoke point and radiation). Water mist and firefighter gear are hardware heritage, not PSI data. ASTM prohibits AI use of its standards text.

### Claims ledger

| # | Result |
|---|---|
| 1 | Verified at source wording (16% vs 13.6%, NTRS 20160000593). The 2021 refinement gives 15.4% vs 13.5%. The flow speeds are [U]. In the PSI table, 13.6% is the *final* O2 of 3/8" rod O4 (initial 14.8). |
| 4 | Misread: those values are spread rates in mm/s. |
| 8 | 1.1 Hz, not 0.4 Hz. |
| 2, 5 | Refuted. |
| 6, 11, 17 | Verified. |
| 23 | Corrected to 0.4 × 0.94 m. |
| 16 / 33 | NASA-stated hypothesis, evidence "very limited". |

### Hypotheses after Loop 1

| Hypothesis | Status | Why |
|---|---|---|
| **H0 (R1, partial-g bound via u_eff)** | Lives, refined to **H0'** | NASA's own literature frames this in stretch rate (a = 1.5U/r for rods, plus a buoyant stretch) and proposes the extrapolation. Using NASA's coordinate is more defensible than an invented u_eff mixing law. |
| **Killer test for H0'** | Open | Can the BASS-II triples reproduce a U-shaped boundary with a minimum near 13.5–14% O2? |
| **H1 (evidence-coverage map)** | New | Which atmosphere × gravity × flow × material cells have evidence, and where they don't. This directly answers the NESC "limited data above 30% O2" finding and the five-atmosphere pain. |
| **H2 (detection-latency angle)** | New | Saffire VI alarm at 981 s after most gas release; Kapton/Teflon non-alarms. Is there data? (SAME-R table: 109 rows.) |
| **Idea A (vision flame monitor)** | Weakened | Video is bulk (GB–TB), and lead time was never shown in his prior work. |

### Landscape agent (d) results

**Timing and rules.** Submission closes **Nov 15, 23:59 local**. The demo is a 30-second video or ≤7 slides. SI must not be used "to come up with your idea", so the final choice must be Rokib's and the SI use must be disclosed.

**The judging criteria are verbatim in `03_landscape.md` §1.3:** Impact, Creativity, Validity, Relevance, Presentation, each scored 1–5.

**This killed H0 (R1) as a novelty claim:**
- **Prior work.** Liao (CWRU) holds the PSI grant "Predicting Material Flammability in Partial Gravity using Microgravity and Ground Data". NASA's ICES-2025-392 already publishes 1g→lunar Flammability Compensation Factors: PMMA 1.9, polycarbonate 2.3 (worst case), Nomex Velcro 0.32 …
- **Contested physics.** ICES-2025-392 reports both a lunar-g anomaly ("contrary to expected behavior") and possibly *reduced* lunar-g flammability for high-pyrolysis-temperature materials. So "0g and 1g bound partial g" is contested.
- **Crowded field.** About 88 rival repos make cited RAG, mission ranking and gap maps commodity features.

**What survives:**
- R1's *method insight* (read outcomes off the measured map).
- The partial-g *gap* as the target. We cross-check NASA's method; we don't claim to invent it.

## Loop 2: diverge

- Wrote `04_candidates.md`: 12 fresh candidates, then the R1 cross-check and 5 merged leaders.
- **L1 = BASS-II map rebuilt from flight logs + compensation-factor bridge + provenance.**
- **Killed:** C9 (DAFT data too thin) and C10 (Lur'e moonshot: correctness risk, weak prompt fidelity).
- **Demoted:**
  - C1 and C7 (commodity).
  - C6 (narrow user).
  - C12 (certification-language risk; folded into L1 as a feature).

## Loop 3: kill round (in progress)

Four parallel agents:
- **Fire-safety reviewer** → `05_review_fire_safety.md`
- **Space Apps judge** → returns its scores in its reply
- **Combustion theorist:** stretch coordinate, compensation-factor meaning, O2 drawdown → `05_physics_check.md`
- **Parse and prior-art probe:** can BASS-II logs become (O2, u, outcome)? Has a rival already done it? → `05_bass2_parse_probe.md`

A 5-hour usage limit hit three agents mid-run. They were resumed at 07:30.

### Judge results (`05_review_judge.md`)

**Ranking:** L1 (18/25) > L2 (17) > L5 = L3 (16) > L4 (14).

**L1 is weakest on Presentation and Validity.** The fixes:
- one hero screen, with a ranking strip above it
- a hand-labelled accuracy score on ~30 log lines
- O2 shown as brackets
- compensation factors on a separate panel

**Overclaims to avoid:**
- "first open map" (FlameAtlas fitted a SIBAL quench boundary)
- the name "Goldilocks"
- any solid-fuel statement at 34% O2

### Fire-safety reviewer results (`05_review_fire_safety.md`)

**Ranking:** L1 > L5 > L2 > L3 > L4. **Kill L4** (it reads as certification).

**Hard corrections to L1:**
1. **ICES compensation factor ≠ BASS-II shift.** The compensation factor is (upper-95% slope of the 1g WSTF blowoff fit) × an *assumed* 35 cm/s, i.e. an extrapolation measured on 0.8 mm flat PMMA at 8.2 psia. The BASS-II shift is a *measured* µg minimum on cast rods at about 1 atm. **Their 1.9 = 1.9 match is a coincidence. Never present it as agreement.**
2. **16% and 15.4% are not Test 1 or MOC values.** They are 1g limits for the same rod geometry.
3. **O2 must be shown as an interval** [final, initial]. Vitiation accumulates across tests: CO up to >1000 ppm, CO2 up to ~2%.
4. **The Air display is unreliable on the quench branch** (it reads 0 or <1, with a ~1 min lag). Use the fan calibration .xlsx.
5. **One panel per geometry and flow direction.** a = 1.5U/r applies to the rod-tip stagnation flame only.
6. **Keep three outcome classes:** ignition failure, extinction and blowoff. O12's "no ign" at 13.6% is not O4's survival at 13.6%.
7. **Reproduce the Marcum/Olson/Ferkul 2016 1g/µg blowoff check** (estimated 13.4% vs observed 13.6%) and show it in the product.

### Physics agent, partial

TM-20210011385 defines stretch as a = (3/2)(U/r)(r/r0)^½, **not** 1.5U/r.

### Main session check of the reviewer's CO lead

**Question:** do near-limit µg flames make more CO per unit CO2? Script: `scripts/bass2_co_ratio.py`. 84 of 129 rows were usable after removing artefacts.

**Pooled result:** median ΔCO/ΔCO2 is 0.054 at initial O2 <17% (n = 20) vs 0.032 at ≥20% (n = 30).

**Split by investigator series, the trend is confounded:**

| Series | ΔCO/ΔCO2 |
|---|---|
| Olson, clear rods | ~0.013–0.016 at 22.2%, rising to ~0.05–0.06 at 15–16% (n = 20). A clear trend within the series. |
| Fernandez-Pello, black rods | ~0.002–0.04 at 16–21%, with no trend and much lower values at the *same* O2 |
| Miller, slabs | flat at ~0.03–0.05 |

**Verdict: the lead is weakened.** Protocol, series or sensor history dominates. It is **not a headline**. At most it is a "data caveat / open question" card. It also shows why the product must keep the investigator series visible.

### Physics check (`05_physics_check.md`)

**Coordinate.** Use per-geometry maps.
- For rods in concurrent stagnation flow, stretch is a = (3/2)(U/r)(r/r0)^½ with r0 = 0.318 cm. NASA's fit is X = 6e^(−0.5a) + 0.0167a + 13.4.
- Films, slabs, SIBAL and opposed-flow P-series rods each get their own panel.

**Compensation factors.** They equal the upper-95% slope × an assumed 35 cm/s. All six are reproduced. For PMMA the factor is 0.95 at 17 cm/s and 1.12 at 20 cm/s.

**Zero-stretch extrapolation.** It was already done by NASA (ICES-2017-370: 13.4% vs 13.6% observed). The open part is the buoyant stretch: 13.40% with K = 1.44 vs 13.98% with K = 0.82.

**Lunar read-out.** The rod map gives 13.7–13.9%, which conflicts with the thin-fuel finding that lunar g is "nearly the most flammable". It can only be shown as a read-out next to that conflict.

### Parse probe (`05_bass2_parse_probe.md`)

**The CSV has no outcome column** (28 of 129 rows state one). The outcomes are in TM Appendix A, which I opened: wide tables with wrapped observation text such as "extinguished at pot 0.35".

**Flow.** Readings need the per-day calibration, which drifts about 2×. Quench happens below the lowest calibrated point, so those flows are only bounded (≲1–3 cm/s).

**Olson's rods do show the U-curve.**
- Quench near zero flow at 13.6–16.7%.
- Blowoff rises with O2: about 13 cm/s at 15%, about 27 cm/s at 16%.
- Lowest sustained burn: 13.6% (O4). This matches NASA's published 13.6%.

**Prior art.**
- SIBAL boundaries have been plotted by rivals (FlameAtlas, ManmathX).
- No rival uses calibrated rod limits, the compensation factors or UHOI.
- MicroFire states that "No reviewed calibration supports that conversion".

**An LLM is not needed for the numbers.** It is needed to reconcile the CSV cells with the appendix prose. Accuracy can be scored against hand labels.

## Loop 3 conclusion (`05_kill_round.md`)

**L1 survives, reframed.**

**Killed:**
- "first open map"
- 1.9 = 1.9 shown as agreement
- a single cross-geometry axis
- point O2 values
- partial-g read-out as a prediction
- L4 (atmosphere-transfer checker)

**Sharpened:** both NASA 1g→low-g routes depend on a buoyant velocity or stretch that NASA calls "not determined" (ICES-2025-392). The hero becomes a *route-sensitivity* view with NASA's anchors and NASA's contrary centrifuge signs.

**Runner-up:** L5 (FLEX).

## Loop 4: deepen and stress-test the survivor

**What I read.** TM-20210011385 Appendix A (local text copy, lines 3857–4690). Tables A.1–A.6 are present, and each row has a "Test observations and anomalies" column (e.g., B10: "Multiple velocities for steady spread, extinguished at pot 0.35"). That makes the CSV ↔ appendix reconciliation a real, scorable extraction task.

**Attack: is it just a re-plot of NASA's figure?**
Partly yes, which is why the claim is narrowed to a test-level reconstruction. The new parts are:
- calibrated flow intervals
- three outcome classes
- the provenance trail
- a measured extraction accuracy
- the route-sensitivity view no rival or NASA doc shows in one place

**The view survives.**

**Attack: do the numbers hold?**
- Compensation factors 0.95–1.96 come from `scripts/physics_check_numbers.py`, which reproduces Table 2.
- 13.40 / 13.98 come from the same script.
- The "not determined" quote was verified in the ICES text.

**Survives.**

**Attack: Gate 1 (prompt fidelity).**
Mitigated by putting the cards and ranking strip on the landing page. It still needs re-checking at Tier 1.

**Attack: utility for a habitat engineer.**
It gives an argument, not a number. That's acceptable: the challenge asks to "interpret", and NESC says numbers won't exist in time.

**Leader holds. → `docs/PROPOSAL.md` written.**
