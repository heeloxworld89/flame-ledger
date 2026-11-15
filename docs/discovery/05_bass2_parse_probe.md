# 05 · BASS-II parse probe + prior-art check (kill questions 1 and 2)

**Date:** 2026-11-14. **Status:** discovery probe only. This is not product code.
**Script:** `docs/discovery/scripts/bass2_parse_probe.py` (run with `python3 -I`, from the project root). It writes `docs/discovery/scripts/out/bass2_probe.json`. Helper: `scripts/dump_office.py` (stdlib .docx/.xlsx dumper).
**Inputs:**
- `data/raw/psi_experimental_tables/PSI-25_Experimental table_BASS-II.csv` (129 rows)
- New downloads in `data/raw/psi_bass2_docs/`: the ReadMe, the fan calibration workbook, Test.Matrices.xlsx, the Ops procedure and the SRD.
- Opened online, not saved: NASA/TM-20210011385 (*BASS-II Summary Report*, NTRS full text), and Olson & Ferkul, USNCM 2015 (NTRS 20150008961).

---

## TL;DR

1. **The PSI CSV is a stripped copy of the real log.**
   - It has **no outcome column**. Only 28 of 129 rows state an outcome anywhere: 17 extinguished, 7 blowoff, 2 no-ignition, and 2 "off", which is ambiguous. The other **101 rows say nothing** about how the test ended.
   - The outcomes are in the *"Test observations and anomalies"* column of the Summary Report, Appendix A (Tables A.1–A.6). PSI dropped that column.
   - Any C2 build must therefore join **CSV + Summary Report Appendix A + fan calibration**. Three sources, not one.
2. **Rule-based parsing gets the numbers but not their meaning.**
   - Only **37 of 129** rows parse with no flow or O2 issue. Only **1 of 129** (P8) has both a clean parse and an explicit outcome.
   - The hard part is semantic: deciding which unit each number is in, which number marks the limit, setpoint vs reading, and "leading-edge" vs full blowoff.
3. **"Air display" is in cm/s directly.**
   - ReadMe: *"flow speed measured in the duct in cm/s"*. The calibration sheet gives *"U = 1.0066 (AIR)"*. Resolution is about ±0.5 cm/s and response time about 1 min.
   - **Pot and fan-display values are not cm/s.** They must go through the fan calibration for that day and that restrictor count, which drifts by up to about 2× between days.
   - **Every quench point sits at pot 0.26–0.36. That is below the calibrated range** (lowest calibrated point: pot 0.5, which reads 0–3.75 cm/s depending on the day). So the table plus the calibration can only bound quench flows as "≲1–3 cm/s".
4. **The U-shaped boundary does appear for the PMMA rods.**
   - Quench at near-zero flow from 13.6 to 20.9 % O2. Blowoff at about 11–27 cm/s for 14.3–16.7 % O2. Lowest sustained burning at **13.6 % O2** final (O4). No sustained ignition at 13.6 % (O12) or 14.5 % (O16).
   - **But NASA has already published this boundary:** Olson & Ferkul, NTRS 20150008961; Summary Report §6.1; *Combust. Flame* 180 (2017). It gives a minimum test point of 13.6 % O2 and a linear blowoff fit with intercept 13.3 % O2.
   - Our probe **reproduces NASA's 13.6 % minimum**. That makes it a validation target, not a discovery.
5. **Prior art:**
   - (a) BASS-II step parsing exists in crude form: ALPINE_IBEX, Krypton-N, MicroFire, FlameAtlas and ManmathX. None of them converts pot or fan values to cm/s with the per-day calibration, and none has rod quench or blowoff limit points.
   - (b) A µg boundary from PSI data has already been plotted, **for SIBAL** (FlameAtlas, ManmathX). We found no rod boundary.
   - (c) **Compensation factors: nobody uses them.** ICES-2025-392 is cited once, qualitatively (Mehedi752). **UHOI: nobody.**

---

## PART A: Parse probe

### A.1 What the ReadMe says (verbatim)

- **Flow restrictor:** "perforated plates that could be attached to the inlet screen to increase the flow restriction and thus reduce the flow range. 0 is highest flow, lowest restriction; and 2 is lowest flow, highest restriction."
- **Fan display:** "instantaneous fan voltagex10 on the video display. Maximum was 122, or 12.2 volts. Also listed sometimes are pot settings on the control box. 10 is max."
- **Air display:** "flow speed measured in the duct in cm/s on the video display. Response time is very slow (~ 1 min), so reading is only steady for long times at the same flow setting."
- **O2:** "The O2 sensor was out of calibration, so the MCA ISS reading was used to correct the initial ISS 'air' reading of the sensor for the day via a constant offset."
- **Date:** "Video display is one day later than actual date due to a leap year the on-board computer did not account for."

### A.2 Fan calibration (`PSI-25_Reference Data_Fan calibration data.xlsx`)

- The sheet has 25 calibration days (GMT 043–216). Each day records (pot, fan display, air display) blocks for 0, 1 and 2 restrictors.
- Sheet notes: *"U cm/s = 1.0066(AIR)"*, *"Based on SPICE fan calibration data at 56 mm downstream, 36 mm from bottom (centerline)"*, and *"the fan turns off at a finite voltage (above 3.8 volts), so it is recommended to not use the 3.8 volts zero flow value."*
- **Pot → fan display is fixed:** 0→38, 0.5→42, 1→46.5, 2→55, 4→72, 6→88.5, 8→105, 10→122.
- **Pot → cm/s drifts.** With 2 restrictors, pot 10 reads 18 cm/s (GMT 043), 31 (049), 40 (202) and 22 (209). The sheet labels soot cleanings and a door repair. The same pot can mean flows up to about 2× apart.
- **The low end is barely calibrated.** With 2 restrictors, pot 0.5 reads 0, 0.5, 1, 2, 3 or 3.75 cm/s depending on the day. Nothing below pot 0.5 is calibrated. Yet **every rod quench happens at pot 0.26–0.36**, where the fan display reads 40.5–41 (O13a pairs pot 0.36/0.32/0.31 with fan 41/41/40.5).
  - The Summary Report §6.1 quotes ~1 cm/s flows and a "2- to 1.5-cm/s flow change" for the lowest-O2 quench test. So NASA used a finer conversion than the public sheet allows. **[U: which conversion NASA used]**
- **Consistency check:** where a row gives both a pot and an air reading, our interpolation agrees to within about 1 cm/s in most cases:
  - P5: pot 1.5 → 5.0 cm/s; the row says "(5cm/s)".
  - O5a: pot 2.7 → 10.2; the air display reads 10.
  - O17: pot 4.0 → 11.1; the air display reads 11.
  - O18 is worse: pot 4.0 → 8.1 against an air reading of 11. That was GMT 209, a degraded-calibration day.

### A.3 Results of the rule-based parse (129 rows)

| Category | Count | Why |
|---|---|---|
| Outcome stated in CSV (any form) | **28** | 17 extinguished ("ext", "out", "extinguished"), 7 blowoff, 2 no-ignition, 2 "off" (fan off or flame off?) |
| Outcome **not stated** | **101** | The CSV has no outcome column. All of T'ien's SIBAL rows, most of Miller's, and all of Ferkul's say nothing. |
| No flow/O2 parsing issue | 37 | Mostly single-value rows (e.g. T1 "80 / 10"). Clean, but no outcome. |
| Clean **and** explicit outcome | **1** (P8) | |

**Ambiguity types** (one row can have several):

| Issue | Rows | Example (test ID) |
|---|---|---|
| Qualitative step ("down to ext", "low", "incr to", "etc", "<1", "?") | 46 | O14 "5 down to ext"; P18 "2 0 2 0 etc"; O13b "4?" |
| Air and pot sequences differ in length, so steps cannot be aligned | 46 | O15b: 11 pots vs 2 air readings |
| Pot below the calibrated range: flow can only be bounded | 45 | O6 pots .36→.275 |
| Fan cell mixes pots and fan displays (the parenthetical is the other unit) | 39 | O10 "49 44 41 122 (1.3 0.7 0.4 0.36 0.32 10)" |
| Parenthetical in the *Air* cell holding fan displays, not cm/s | 11 | O13a "49 44 42 41 41 40.5 (5 2 0)": the units are swapped between the columns |
| Leading "5" in the Fan cell is 5 cm/s (ignition flow), not pot 5 | 10 | O4, O6–O9, O11, P22a/b, P25. Read as pot 5, it would be about 17–19 cm/s, a 3–4× error. |
| Pots written in the Air column | 7 | P4 "5 pots 0.4 0.36 …" |
| Impossible fan value | 3 | T15 "80122" (= "80, 122" merged); P17 "233" (max is 122); P5 "(5cm/s)" read as a number |
| Corrupt O2 | 5 | B2 22.2→1.6; P22a 20.8→0.6; P22b 20→39.1; T28a 20.7→0.9; T28b 20.7→40.4 |
| Date contradicts GMT | 2 (+1) | T9, T10, T18 dated 2018 with GMT 2014-175; O10 dated 7/22 (GMT 203) but GMT column says 213 |

**Setpoint vs reading (the decisive trap).**
- CSV, O8b: "blowoff fan pot 6.0". Summary Report, Table A.5: "Blowoff fan 78".
- Pot 6 is fan 88.5, about 23 cm/s. Fan 78 is pot about 4.7, about 18 cm/s.
- Olson 2015 defines blowoff flow as "the fan voltage reading at the moment the stagnation region opened up". So **the CSV's number is the wrong one** for the limit, by about 5 cm/s, and a regex has no way to know that.
- The same applies to O10 and O17. Both record a **leading-edge** blowoff at one fan reading, then full blowoff later ("LE blew out at fan 81, 25 s for rest of flame to blowoff at maximum flow").

**Two different flame geometries in the "PMMA rod" rows.**
- The ReadMe: Olson ignited "the upstream end for a stagnation flame / concurrent flow geometry"; Fernandez-Pello ignited "the downstream end for an opposed flow flame spread geometry".
- The two series **must not be pooled onto one boundary**. NASA's published rod boundary uses Olson's concurrent tests only ("Twenty-four concurrent-flow tests").

### A.4 Extracted PMMA-rod points

Notes on the columns:
- O2 is the calibrated initial→final value from the CSV. NASA's boundary uses the **post-burn (final)** value (Olson 2015: "along with the post-burn oxygen reading").
- "Flow" is converted with the day's calibration for that restrictor count, through `pot_to_cms` / `disp_to_pot` in the script.
- SR = Summary Report Table A.5/A.3 observation, quoted.
- R = number of flow restrictors.

**Quench (extinction at low flow), Olson concurrent/stagnation series**

| Test | Rod | O2 init→final | Last flow before extinction | Source of outcome |
|---|---|---|---|---|
| O4 | 3/8" clear | 14.8→**13.6** | pot 0.36 (≲1 cm/s; GMT 189 cal: pot 0.5 = 1.0 cm/s) | CSV "0.36 ext"; SR "extinguished at 0.36" |
| O13a | 1/2" clear | 15.9→14.6 | pot 0.31 (fan 40.5) | SR "flame self-extinguished after 3+ min at pot 0.31" (CSV silent) |
| O19 | 1/4" clear, R1 | 15.3→14.6 | pot 0.288 | SR "quenching pot 0.288" (CSV: "5 down to ext") |
| O8a | 1/4" clear | 15.7→15.3 | pot 0.31 | CSV "extinguished"; SR "Quench at pot 0.31" |
| O14 | 1/4" black, R1 | 16.3→15.3 | pot 0.28 | SR "quenching pot 0.28" (CSV: "down to ext") |
| O15b | 3/8" clear (reburn) | 16.7→15.6 | pot 0.27 | SR "extinction at 0.27 pot, much lower than previous; rod heatup effect?" (CSV silent) |
| O6 | 1/4" clear | 16.7→16.0 | pot 0.275 | CSV "out .275" |
| O15a | 3/8" clear | 17.1→16.7 | pot 0.32 | SR "extinction at 0.32 pot, from 0.35 pot" (CSV silent) |

**Quench, Fernandez-Pello opposed-flow series** (different geometry; context only)

| Test | Rod | O2 init→final | Extinction at |
|---|---|---|---|
| P10 | 1/4" black | 17.0→16.4 | pot 0.30 |
| P9 | 1/2" black | 17.6→17.1 | pot 0.28 |
| P5 | 1/2" black | 19.3→17.6 | survived pot 0.28; "0 ext" = went out only at fan zero |
| P13a | 1/2" black | 20.7→19.1 | survived pot 0.26; out at fan zero |
| P13b | 1/2" black | 20.6→20.2 | pot 0.32 |
| P25 | 3/8" clear | 20.9→20.2 | pot 0.31 |
| P22a/b | 3/8" black | 20.8→? / 20→? (final O2 corrupt) | pot 0.32 / 0.31 |

**Blowoff (high flow), Olson series, 2 restrictors unless noted**

| Test | Rod | O2 init→final | Fan reading at blowoff (SR) | ≈ cm/s (day cal) | CSV says |
|---|---|---|---|---|---|
| O17 | 1/4" clear | 15.1→14.3 | LE blowoff fan 72 | ≈11.1 (GMT 203) | "72 decr" (no outcome) |
| O9 | 1/4" clear | 15.0→14.8 | fan 68 | ≈13.4 (GMT 177) | "blowoff pt 4.0" (pot 4 = ≈15.1) |
| O11 | 1/4" black | 15.4→14.8 | "blowoff at pot of 6.0, fan slightly higher than O8b" | ≈18–20 | "blowoff 6.0" |
| O8b | 1/4" clear | 15.5→15.2 | fan 78 | ≈18.0 (GMT 177) | "blowoff fan pot 6.0" (≈23.2) |
| O7 | 1/4" clear | 16.0→15.5 | fan 97 | ≈26.8 (GMT 177) | "blowoff fan max 10" (≈37) |
| O10 | 1/4" clear | 16.7→16.1 | LE fan 81; full blowoff at max | LE ≈14.4; full ≈32 (GMT 203) | "122" in sequence (no outcome) |
| O22 | 1/2" clear, R0, 2016 | 15.4→14.9 | "blowoff pot 5, out at fan 87"; air "incr to 26.5" | air 26.5 (no 2016 calibration in the sheet) | blowoff |

**No sustained ignition**

| Test | Rod | O2 | Flows tried |
|---|---|---|---|
| O12 | 3/8" clear | 13.6→13.5 | pots 0.7–3 (≈2–10 cm/s). SR: "flame with igniter but died immediately upon igniter removal" |
| O5b | 1/2" clear | 14.2→14.1 | 5 cm/s. SR: "Would not sustain a flame without igniter on" |
| O16 | 3/8" clear | 14.5 | ≈4–5 cm/s. SR: "no joy on sustained flame" |
| O13b | 1/2" clear | 14.6→14.4 | lit <1 min at pot 0.9 |
| P8 | 3/8" black (opposed) | 16.4→16.3 | 5, 10, 15 cm/s: "would not stay lit". Consistent with Olson 2015: "flame spread was not observed below 16.4 % O2" (opposed rods) |

### A.5 Does a U-shaped boundary appear?

**Yes, qualitatively, for Olson's concurrent rods.** The three parts:

- **Quench branch.** Extinction at the lowest flows (pot 0.27–0.36, i.e. ≲1–3 cm/s) across final O2 13.6–16.7 %. In pot units the branch is nearly vertical. That matches Olson 2015: "This boundary is very steep when plotted on a linear x axis".
- **Blowoff branch.** Blowoff flow rises with O2 within one day's calibration (GMT 177):
  - 14.8–15.0 % → ≈13 cm/s
  - 15.2–15.5 % → ≈18 cm/s
  - 15.5–16.0 % → ≈27 cm/s

  This is the linear "Yox ~ a" branch NASA reports.
- **Minimum.** Sustained burning down to **13.6 % O2** (O4, final) at the ignition flow of about 5 cm/s, then quench. Ignition fails at 13.6 % (O12) and 14.5 % (O16), so near the minimum, ignition is also stochastic.
  - Olson 2015: "Using the y-intercept of the linear fit (13.3 % O2 in the Figure 4 fit, versus the minimum test point of 13.6 % O2) would add a slight level of conservatism."
  - **Our hand extraction reproduces NASA's 13.6 % minimum test point. That is a validation success, not a new result.**

**What breaks across days:**
- O10 (GMT 203): LE blowoff ≈14 cm/s at 16.1–16.7 %. That is lower than O7's ≈27 cm/s at 15.5–16 % (GMT 177).
- Two explanations: (i) calibration drift, the GMT 203 sheet sits about 15 % below 177; (ii) LE blowoff vs full blowoff, since O10's full blowoff came at max flow (≈32 cm/s).
- **The boundary is only coherent if blowoff is defined consistently and each day's calibration is used.**

**O2 range:**
- The rods were tested at 13.6–22.2 % initial O2 overall.
- The boundary itself lives in **13.6–17 % final O2**.
- Above about 17 %, Olson rods burned at every flow tried until quench near zero flow. The exception is O3a at 18 %, which went out on a turn-down "overshoot" (SR).

### A.6 What this means for C2 ("AI parses the flight logs")

- **Is an LLM needed?** Not for the numbers. A regex plus a calibration table handles the arithmetic. The LLM's real job is narrower:
  1. Read the Summary Report observation sentence, which is where the outcomes are ("self-extinguished after 3+ min at pot 0.31", "LE blew out at fan 81, 25 s for rest of flame to blowoff at maximum flow").
  2. Classify each number's role: setpoint vs reading vs cm/s, and LE vs full blowoff.
  3. Flag reburns and pre-heated rods.

  These need domain reading, and a regex gets them silently wrong (O8b: about 5 cm/s off).
- **Scale is small.** 129 rows, about 55 of them rods. A careful human can hand-label everything in about 3–4 hours. An "LLM extraction" pitch at n=129 is not technically impressive. It is defensible only as **LLM-drafted, human-verified, with a measured accuracy** (an accuracy score per field vs our hand labels), and as a pattern reusable across the other PSI tables.
- **The calibration step is the moat, and it is fragile.** No public calibration covers pot <0.5, so quench flows can only be bounded. MicroFire V2 explicitly refuses the conversion (see Prior art). We can do better, with honest error bars: per-day, per-restrictor interpolation, the ±0.5 cm/s display resolution, and "≲ pot 0.5 bound" for quench.
- **Branding risk.** "First open machine-readable µg flammability boundary" is **false as a novelty claim for the science**: NASA published the rod boundary in 2015/2017, and SIBAL boundaries already exist in rival repos. What remains defensible:
  - "the first open, per-test-step, calibration-converted, source-linked dataset of the BASS-II rod limits"
  - "reproduces NASA's published boundary from the raw logs (13.6 % minimum)". That reproduction is the validation check.

---

## Prior art

**Method:**
- GitHub repo search (unauthenticated, rate-limited) and GitHub code search (authenticated `gh api search/code`) on 2026-11-14.
- READMEs fetched raw.
- Code search only indexes default branches, so absence is "not found", not proof.

### Named competitors

**FlameAtlas**, https://github.com/MahmudulHasanJoy/FlameAtlas
> "a logistic quenching boundary (oxygen and 1/airflow) fitted to 47 measured SIBAL microgravity tests predicts the flame-spread regime"
> "logistic regression on measured SIBAL tests (BASS-II Table 7.1 and Saffire I-IV)"
> "**Research-gap response** — materials NASA tested but whose outcomes are not in the dataset yet (PMMA, Nomex) return no prediction and say why"
> "NASA's SIBAL tests cover the low-flow (quenching) side of the flammability boundary only, and the plot says so"

Verdict:
- (a) Partly: SIBAL only, from the Summary Report table, not from flow-sequence parsing.
- (b) **Yes, for SIBAL.**
- (c) No.
- It has explicitly **not** done PMMA rods.

**z1xO, "Flame in Freefall"**, https://github.com/z1xO/flame-in-freefall
> "Test values come from the text and Table 2.1 of the BASS-II Summary Report, NASA/TM-20210011385. They are published values, not raw measurements from the NASA PSI files."
> FFR-1: "de Ris thin/thick spread rate with blowoff (Damköhler) and radiative-loss corrections … Calibrated on one 1 g record (SDSU-1G-100). Not validated."

Verdict:
- (a) No.
- (b) A model map (spread rate over O2 × flow), not an extracted boundary. Table 2.1 is the thin-PMMA extinction-velocity comparison.
- (c) No.

**MicroFire Atlas**, https://github.com/A-K-M-Asifuzzaman/MicroFire-Atlas (site: https://microfire-atlas.vercel.app)
> "BASS-II Summary Report, NASA/TM-20210011385 | 56 test records transcribed from Tables 7.1, A.1, A.2"
> "PMMA rods in concurrent flow (20150008961), SIBAL fabric (20150008962) | Quenching and blowoff findings"
> "AI Model Lab … on 41 BASS-II tests (SIBAL fabric and PMMA). It predicts only whether a flame was established after ignition, because most 'went out' labels record the fan-down procedure, not the material."

Its successor MicroFire V2 (https://github.com/A-K-M-Asifuzzaman/MicroFire-V2, `docs/LEGACY_CALIBRATION_AUDIT.md`):
> "Convert fan potentiometer values (pot 0.4, 0.5 or 6.0) to velocities | No reviewed calibration supports that conversion; retain raw notation instead"

Verdict:
- (a) Partly. Tables A.1 (Bhattacharjee) and A.2 (Ferkul) plus SIBAL; **not A.5 (Olson rods) or A.3 (Fernandez-Pello)**. It deliberately refuses pot→cm/s.
- (b) It shows an "evidence space" scatter, not a boundary.
- (c) No. It uses rod findings as quoted text.
- Their insight that "went out = fan-down procedure, not material" is correct and matches ours.

**Emberfall**, https://github.com/0xdevabir/runtime-terrors
> "1,334 NASA NTRS reports… 58 open contradictions found"; "`BASS` / `BASS-II` (8 each)"

Verdict:
- Literature RAG only. No table parsing.
- (a) No. (b) No. (c) No.

### Found by search: the closest to (a)

**ALPINE_IBEX**, https://github.com/SoyebuzamanNaim/ALPINE_IBEX (`data/processed/experiments.csv`, created 2026-10-05)
- It has 158 BASS-II per-step rows, including Olson and Fernandez-Pello rods. They are keyed `BASS2_<test>_<flow>`, with outcomes "hand-assigned from NTRS 20210011385 observations per docs/LABELING_PROTOCOL.md".
- **Weaknesses:**
  - It uses only the Air-display numbers, so pot steps are dropped.
  - Initial O2 only.
  - **No blowoff tests (O7, O8b, O9 are absent).** No quench limit points: nearly all rod steps are labelled "spread" at 2–5 cm/s.
- This is (a) **done crudely**, without the boundary.

**Krypton-N/NASA-SPACE-APPS**, `scripts/cleaning/solids.py`:
> `_flow_history`: "Historial de flujo de BASS-II ('5 4 3 2 1', '10 max', '5 down to ext', '<1') -> números en cm/s."
- It sets per-test `extinguished` and `blowoff` flags by regex.
- It discards the parentheticals and does no pot conversion.
- Per-test flags, not per-step limits.

**ManmathX/NasaProject2026**, `web/app/spread/page.tsx`:
> "A flammability-boundary model for SIBAL cotton-fiberglass fabric in concurrent flow, trained on 23 ISS tests (36 labelled points) from NASA's BASS-II appendix… The quenching branch at low flow is resolved; the blowoff branch rests on one test."
- (b) **Yes, for SIBAL.**

**laila2005/FlameLens**, `scripts/build_bass2_airflow.py`:
> "Documents the exact SPICE/BASS-II MSG flow-duct fan calibration curves across 0, 1, and 2 flow restrictors plus NASA's centerline calibration relation U (cm/s) = 1.0066 * Air_Display"
- It extracts **only the first calibration day (GMT 2014-043)**, as 20 points.
- It does not apply them per test. The README lists `bass2_airflow.csv | 20 | BASS-II fan calibration points`.

**ShuvroShimuL/FlameScope**, `data/evidence/bass-ii-tables.provenance.json`:
> "Transcribed by Claude Code from the report's text layer… Fan and air values are instrument display readings. The report gives no airflow velocity for these tests, so they are never used as cm/s."
- Covers the SIBAL Table 7.1, Ferkul's A.2, and Table 2.1.

Other BASS-II CSV parsers carry the Fan/Air columns as raw text: rahat664/gravifire (`scripts/psi/normalizers/normalize-bass-ii.ts`, `outcome: "UNKNOWN"`), marjan-ahmed/flame-freefall (`adapters/solid.py`: "control-panel reading; not a velocity in cm/s"), anik804/Firewise-X, FarhanS7/IGNIS.

### (c) ICES-2025-392 compensation factors, WSTF UHOI

- **Mehedi752/Flame-in-Freefall**, `lib/engine.ts`: this is the only code hit for "ICES-2025-392" or "20250002114". It cites the paper as a qualitative card:
  > `id: 'ICES2025-LUNAR' … o2: null … result: 'Broader flammability near lunar g flagged as an HLS risk'`, cite: `"Solid Fuel Ignition Testing for Lunar Applications," ICES-2025-392, NTRS 20250002114`

  The file contains **0** occurrences of "compensation". The Table 2 ΔO2 values are not used.
- Code search hits for "UHOI flammability": 10, **all irrelevant** (Mindustry, scraped job lists). Hits for "compensation factor" lunar: Apollo AGC source only.
- Consistent with `03_landscape.md` §3.2 (0/70 READMEs mention "compensation factor"; 1 mentions WSTF).

### Prior-art verdict

| Question | Answer |
|---|---|
| (a) BASS-II flow sequences → (O2, flow, outcome) points | **Partly done, badly.** ALPINE_IBEX has per-step rows (Air display only, no blowoff/quench limits). Krypton-N has per-test flags. MicroFire, FlameAtlas and ManmathX did SIBAL/A.1/A.2 from the report. **Nobody converts pot/fan readings with the per-day calibration, and nobody has the Olson-rod limit points.** |
| (b) µg flammability boundary plotted from PSI data | **Yes, for SIBAL** (FlameAtlas; ManmathX). **Not for PMMA rods.** NASA itself published the rod boundary (NTRS 20150008961; TM-20210011385 §6.1). |
| (c) ICES-2025-392 compensation factors / WSTF UHOI | **Not used by anyone found.** One qualitative citation of ICES-2025-392 (Mehedi752), no factors. UHOI: none. |

**Net for L1:**
- The C2 data pipeline alone is **not unique enough**: rivals have SIBAL boundaries, and NASA has the rod boundary.
- Its value is as the validated substrate. It reproduces NASA's rod boundary from raw logs with calibration-aware error bars, and puts that boundary on the same axes as the C3 bridge: WSTF 1g UHOI blowoff, ICES-2025-392 lunar compensation factors, and BASS-II µg.
- **C3 is the unoccupied ground; C2 is how we earn the right to stand on it.** Olson's own work bridges the two: the linear blowoff boundary's extrapolation to zero stretch, which became the UHOI concept (NTRS 20160012691, 20170006615).
