# 05 · Physics check of leader L1 (C2 + C3 + C11)

**Date:** 2026-11-14. **Scope:** whether L1's core physics holds up: the coordinates, buoyant stretch, the ICES-2025-392 compensation factors, the zero-stretch extrapolation and how O2 is assigned to each point. **Status:** discovery input. This is not a decision.

**Numbers:** every number below comes either from a source opened in this pass (quoted with its location) or from `docs/discovery/scripts/physics_check_numbers.py` (run it with `python3 -I`; sections A–G of its output are cited as [S-A] … [S-G]).

## Sources opened in this pass

| Tag | Source | What it contributes |
|---|---|---|
| [TM] | NASA/TM-20210011385, *BASS-II Summary Report* (2021), §6.1 (Olson), §2 (Bhattacharjee), §5 (Miller), §7 (T'ien), Appendix A | Definition of stretch, Eq. 6.1 boundary, the 13.5% minimum, O2 handling, test matrices with observation notes |
| [M17] | Marcum, Ferkul, Olson, *Mixed convection blowoff limits … PMMA rods of various sizes*, ICES-2017-370, NTRS 20170006615 | 1g blowoff data on BASS-II rod geometry; a_b = 80 s⁻¹; K = 1.44; **zero-stretch extrapolation already done: 13.4% vs 13.6%** |
| [M16] | Marcum, Olson, Ferkul, Central States 2016, NTRS 20160012691 | Earlier version: a_b = 78 s⁻¹, K ≈ 1.4, 16.5 cm/s |
| [OT00] | Olson & T'ien, *Buoyant low-stretch diffusion flames beneath cylindrical PMMA samples*, Combust. Flame 121 (2000), NTRS 20000004509 | Buoyant stretch a_b = [((ρe−ρ*)/ρe)(g/R)]^½; quadrature mixing citing Foutch & T'ien (1987) |
| [I25] | Urban et al., *Solid Fuel Ignition Testing for Lunar Applications*, ICES-2025-392, NTRS 20250002114 (corrected-captions PDF) | Table 2 "Flammability Compensation Factors" and how they were derived |
| [FAQ] | PSI-25 `BASS-II data FAQ.docx` | Column meanings, O2 calibration method, PI → geometry map |
| [FAN] | PSI-25 `Reference Data_Fan calibration data.xlsx` | Daily pot → flow calibration |
| [PSI] | `data/raw/psi_experimental_tables/PSI-25_Experimental table_BASS-II.csv` | 129 test rows |

Not opened (paywalled): Olson et al., *Partial gravity flammability of cast PMMA rods in concurrent axial stagnation flow*, Fire Safety J. 150 (2024) 104267. This is the direct drop-tower centrifuge test of PMMA rods at partial g. It is cited on p. 19 of the Ferkul 2026 slides (NTRS 20260001966). **Any lunar-g read-out L1 shows for rods is untested against this paper.**

---

## Q1. Which coordinate puts rods, flat films and SIBAL on a flammability map?

### Correction: the TM's stretch is not 1.5U/r

[TM] Symbols list and §6.1.4.4 define:

> a = (3/2)(U/r)(r/r₀)^½, r₀ = 0.318 cm. "The square root modifying factor is used to correct for the different rod sizes … All a are normalized to the base rod radius (r₀ = 0.318 cm) using the ratio of these ℓs" (ℓ = (α/a)^½).

[M17] Eq. 4 adds a blockage factor B = A_tube/(A_tube − A_r) for the 7.6 cm 1g tube (B = 1.007 to 1.029 for the three BASS-II radii). The bare form a = 1.5U/r is the *physical* forced stretch at the rod tip (potential stagnation flow on a hemisphere). **Plotting BASS-II rods of different radii against bare 1.5U/r will not collapse them onto the published boundary.**

- `04_candidates.md` kill question 3 ("a = 1.5U/r for rods") must be corrected to the normalized form.
- With the normalized form, Eq. 6.1 [TM] holds across all three radii:
  `X_O2 = 6 exp(−0.5 a) + 0.0167 a + 13.4` (vol%, a in s⁻¹).
- The minimum is at a = 8–12 s⁻¹ ([TM]; the script gives 13.61–13.64% from the fit over that range [S-A]).

### Rod sizes and who burned what (from [FAQ], [TM] Table A)

- **Olson (O-tests):** clear rods, upstream end ignited. Stagnation / **concurrent** flow. r = 0.318, 0.476, 0.635 cm (1/4", 3/8", 1/2" diameter).
- **Fernandez-Pello (P-tests):** mostly black rods, downstream end ignited. **Opposed-flow** spread.
- **Bhattacharjee (B):** thin PMMA films, 0.1–0.4 mm, **opposed** flow.
- **Miller (M):** thick PMMA slabs, 1–5 mm, one- or two-sided, **opposed** flow.
- **T'ien (T):** SIBAL cotton/fiberglass fabric, **concurrent** flow. Also 2 tests on a 4 cm PMMA spherical section.
- **Ferkul (F):** Nomex III and a candle.

The P-tests use the **same rods as the O-tests but in the opposite flow configuration.** Rod diameter does not imply stretch geometry.

### The coordinate each PI's own analysis uses

| Geometry (PI) | x-axis in the PI's analysis | Physics of the limit |
|---|---|---|
| Rod tip, concurrent / stagnation (Olson) | Normalized stretch a, s⁻¹ [TM §6.1.4.4]; also U/U_D with U_D = 2 cm/s [TM Fig. 6.22] | Critical Damköhler number: residence-time limited on the blowoff branch, diffusion-time limited at the bottom, surface radiation on the quench branch [TM §6.1.6] |
| Thin film, opposed (Bhattacharjee) | Opposed-flow velocity V_g; residence time t_res ≈ α_g/V_g² [TM §2.2] | Radiative extinction at V_g ≈ 1 cm/s (100–300 µm), ≈ 1.5 cm/s (400 µm) [TM §2.1.2.1] |
| Thick slab, opposed (Miller) | O2 vs flow velocity at extinction [TM §5.1] | — |
| Flat fabric, concurrent (T'ien) | Flow speed U₀ [TM Fig. 7.7] | Quench at 1–5 cm/s, higher at lower O2; the flat bottom is "not determined accurately by this velocity-varying procedure" [TM §7] |

### Verdict on Q1

- **Within rods in concurrent / stagnation flow (O-tests):** one map with normalized stretch a is legitimate and published ([TM] Eq. 6.1; [M17] Fig. 8 adds the 1g data).
- **Flat films, slabs and SIBAL do not have a stagnation-point stretch.** Opposed spread is controlled by the gas residence time at the leading edge (∝ α/V_g²). Concurrent spread over a flat plate is controlled by the boundary-layer and flame-length residence time. A single axis "a" across these geometries would be a forced, invented coordinate.
- The rule "within a fuel phase, one map only if the coordinate is physically shared" therefore gives **per-geometry maps.** Share the y-axis (ambient O2, vol%) and the branch vocabulary (quench / blowoff, or radiative / kinetic). Each map keeps its own x-axis: a for rods, V_g for opposed, U₀ for concurrent flat.
- **What *is* comparable across geometries** is the scalar "lowest O2 that sustained a flame at any tested flow, for this geometry and thickness." Show it as a ranked list with geometry labels, never as points on a shared x-axis.
- A shared physical x-axis would be a Damköhler number, Da = t_res/t_chem, with a per-geometry t_res. Building it needs per-geometry t_chem and properties. That is research, not a 40-hour job, and it would be L1's invention. **Do not ship it.**

**Assumption A1:** BASS-II rods of all three radii share one boundary under the δ-normalization. *Falsified if* the O-test points for r = 0.635 cm sit systematically off Eq. 6.1 once re-extracted. [TM] Fig. 6.9 shows them on it.

---

## Q2. Buoyant stretch and placing 1g and partial-g points on the µg map

### Published forms

- **[OT00]**, citing Foutch & T'ien (1987):
  - a_b = [((ρe − ρ*)/ρe)·(g/R)]^½, where ρ* is the gas density at the average of T_max and T_e.
  - Mixed convection: **a = a_F (1 + a_b²/a_F²)^½ = √(a_F² + a_b²)** (quadrature).
  - Forced stretch for a cylinder: a_F = 2U/R.
  - Back-calculated from their own numbers (R = 2.5 cm → 16.2 s⁻¹; R = 200 cm → 1.8 s⁻¹): density ratio 0.669 (T* ≈ 908 K), so **K = 0.818** [S-A].
- **[M17]** Eq. 5: a_b = K√(g/r), with **K = 1.44 fitted** so that the 1g blowoff data line up with the BASS-II boundary. They use **linear superposition**, a_total = a_o + a_b, with a_b = 80 s⁻¹ at r₀, equivalent to U = 17 cm/s [S-A reproduces 1.440 and 17.0].
  - [M17] says "K is a density ratio [19]". But √(density ratio) ≤ 1, so K = 1.44 must also absorb geometry and calibration factors. **It is an empirical constant, not a property** [S-A].
  - [M17] also says: "The use of an empirical shift … predicates knowledge of the microgravity boundary, which is not generally the case."

### Placing a point on the TM's normalized axis

On the TM's normalized axis, the physical buoyant stretch K√(g/r) times (r/r₀)^½ becomes **K√(g/r₀), which does not depend on rod radius.** That is why one shift of 80 s⁻¹ collapses all radii in [M17] Fig. 8, and it is a consistency check that passes. So:

- **Quiescent g-level point:** x = K√(g/r₀).
- **Forced + buoyant point:** x = a_o + a_b (linear, [M17]) or x = √(a_o² + a_b²) (quadrature, [OT00]).

### Numbers [S-B]

Inputs: g₀ = 981 cm/s², r₀ = 0.318 cm, K ∈ {1.44 [M17], 0.818 [OT00]}. X is read from [TM] Eq. 6.1.

| Rod | g | a_b physical (s⁻¹), K=1.44 / 0.82 | a_b normalized (s⁻¹), K=1.44 / 0.82 | U-equivalent (cm/s), K=1.44 / 0.82 | X read from Eq. 6.1 (%), K=1.44 / 0.82 |
|---|---|---|---|---|---|
| 1/4" (r 0.318) | 1 | 80.0 / 45.4 | 80.0 / 45.4 | 17.0 / 9.6 | 14.74 / 14.16 |
| 1/4" | 0.38 | 49.3 / 28.0 | 49.3 / 28.0 | 10.5 / 5.9 | 14.22 / 13.87 |
| 1/4" | 0.16 | 32.0 / 18.2 | 32.0 / 18.2 | 6.8 / 3.9 | 13.93 / 13.70 |
| 3/8" (r 0.476) | 1 | 65.4 / 37.1 | 80.0 / 45.4 | 20.7 / 11.8 | 14.74 / 14.16 |
| 3/8" | 0.38 | 40.3 / 22.9 | 49.3 / 28.0 | 12.8 / 7.3 | 14.22 / 13.87 |
| 3/8" | 0.16 | 26.1 / 14.9 | 32.0 / 18.2 | 8.3 / 4.7 | 13.93 / 13.70 |
| 1/2" (r 0.635) | 1 | 56.6 / 32.2 | 80.0 / 45.4 | 24.0 / 13.6 | 14.74 / 14.16 |
| 1/2" | 0.38 | 34.9 / 19.8 | 49.3 / 28.0 | 14.8 / 8.4 | 14.22 / 13.87 |
| 1/2" | 0.16 | 22.6 / 12.9 | 32.0 / 18.2 | 9.6 / 5.4 | 13.93 / 13.70 |

### What this implies, qualitatively (labelled "model read-out, not data")

1. **On this rod map, pure buoyancy reaches the µg minimum (a = 8–12 s⁻¹) at about 0.010–0.023 g (K = 1.44) or 0.031–0.070 g (K = 0.82)** [S-C], well below lunar g.
   - So the rod-stagnation map, read with buoyant stretch treated as equivalent to forced stretch, gives a lunar limit (13.7–13.9%) *between* the µg minimum (13.5%) and the 1g zero-forced-flow value (14.2–14.7%). It does **not** reproduce "lunar g is nearly the most flammable condition" (NTRS 20260001966). That statement comes from thin-fuel and downward-spread evidence plus the T'ien (1986) model.
   - This is a geometry and material dependence to display, not a contradiction to resolve. It also shows why L1 must never transfer a rod result to fabrics.
2. **Ventilated partial g** (1/4" rod, forced flow concurrent with buoyancy) [S-F]:
   - Moon, U = 5 cm/s: 13.90–14.33% across the {linear, quadrature} × {K = 1.44, 0.82} choices.
   - Moon, U = 20 cm/s: 15.00–15.51%.
   - Mars, U = 5 cm/s: 14.01–14.62%.
   - **The 0.3–0.6-point spread is the model-choice band.** Show it as the bound, never as one curve.
   - [M17] reports that the 1g data are linear in a_o down to low forced stretch. That is weak empirical support for linear superposition *in this geometry*. At zero forced flow the two rules agree by construction.
3. The 1g value read at zero forced flow (14.74% with K = 1.44) is not the WSTF/Hirsch 1g upward limit of 15.4% [TM §6.1.4.4]. That 15.4% was measured in a different apparatus with 4 cm/s of added flow. **The "1g limit" itself depends on test method by about 0.7 points.** L1 must label which 1g comparator it shows.

### Assumptions

| # | Assumption | What would falsify it |
|---|---|---|
| A2 | Buoyant stretch at the rod tip scales as √(g/r) ([OT00] form) | Partial-g centrifuge rod limits (FSJ 2024) not following a √g shift |
| A3 | A buoyant stretch a_b has the same effect on extinction as an equal forced stretch | Same paper; also [I25]'s finding that lunar-g limits do not line up with the 1g forced-flow line |
| A4 | K is the same at 0.16g and 0.38g as at 1g | K depends on flame temperature; [M17]: "Further research is needed to determine the applicability of the buoyant stretch constant K" |
| A5 | 5-s drop and centrifuge effects (Coriolis, g-gradient) are not in this map | — |

---

## Q3. What exactly are ICES-2025-392's "Flammability Compensation Factors"?

### Quantity and derivation (quoted from [I25] §III.A and Table 2)

- **Test.** WSTF "Upward High-flow Oxygen Index" (UHOI), 1g. Concurrent upward forced flow in a 7.4 cm ID quartz duct (based on ISO 4589-4). Samples 5.2 × 14.0 cm (PMMA 0.8 mm thick). **56.5 kPa (8.2 psia).** Extinction criterion: **flame out within 5 s** (not Test 1's 15 cm). Forced flows 60, 80, 100 and 144 cm/s for all materials, plus 25 and 40 cm/s for PMMA.
- **Limit point.** "the highest concentration where 5 (out of 5) consecutive passes were observed."
- **Factor.** "performing a best fit line to the WSTF limit points … we used the one-tailed 95 percent confidence interval [slope] … Extrapolating the worst-case 95% confidence interval slope … from the presumed 1-g buoyant velocity of 35 cm/s to zero would give a conservative 1-g to lunar-g flammability delta that could be applied to other test methods."
- **Arithmetic check:** ΔO2 = slope₉₅ (mole fraction per cm/s) × 35 cm/s. Every row reproduces [S-A]: PMMA 0.00056 × 35 = 1.96 → "1.9"; PC 2.27 → "2.3"; Nomex Velcro 0.32; P213 1.40; Beefy-T flaming 0.80 → "0.82"; Beefy-T smolder 1.75 → "1.8".

### What the factors are not

- **Not a measured lunar-minus-1g difference.** The CF uses only WSTF 1g data. The lunar-g centrifuge data are compared against it afterwards.
- **Not the Damköhler model.** The Damköhler analysis (Eqs. 1–9, Fig. 13) motivates and checks the trend. The CF itself is a linear statistical extrapolation.
- **The 35 cm/s is assumed, not measured.** [I25]: "the buoyant velocity is considered to be not determined in this paper … 35 cm/s could be considered to be a conservatively high estimate."
  - The CF scales linearly with this choice. At 17 cm/s ([M17] rod-tip equivalent) or 20 cm/s (Hirano, used in [TM] §6.1.5), PMMA's factor is 0.95 or 1.12 points instead of 1.96 [S-E].

### NASA's own comparison: where the method works and where it fails ([I25] §III)

- **PMMA, P213 and Beefy-T flaming:** "the lunar-g buoyant limit was found to be less than the extrapolated value (for any assumed buoyant velocity) from the WSTF testing. This result is contrary to expected behavior … Further study of this unexplained behavior is warranted to before the UHOI can be accepted as a material flammability standard."
  - That is, **for these materials even the zero-flow extrapolation may not be conservative.**
  - Figure 7, read visually: the PMMA lunar line sits near a mole fraction of 0.135, close to the WSTF zero-flow intercept. This is a figure read. Do not quote it.
- **Polycarbonate and Nomex Velcro:** "the lunar-g buoyant extinction is at substantially higher oxygen concentrations than the WSTF data." The likely cause is the quench (HTL) branch for high-pyrolysis-temperature materials. **The CF is then conservative but beside the point.**
- **Conclusion of the paper:** "increased flammability at lunar conditions may not be a universal issue."

### Can it sit beside BASS-II's "15.4% → 13.5%"?

**Only as separate rows of an evidence stack, never on one axis and never as one number.** The two 1.9-point values (PMMA CF 1.9; TM 15.4 − 13.5 = 1.9) are a numerical coincidence across non-comparable quantities:

| Attribute | BASS-II µg shift [TM] | ICES-2025-392 PMMA CF [I25] |
|---|---|---|
| Quantity | Measured µg minimum (13.5%) vs a measured 1g upward limit (15.4%, Hirsch/WSTF, 4 cm/s) | Extrapolated decrease along a 1g forced-flow line from 35 cm/s to 0 |
| Target gravity | µg with *forced* low flow (a = 8–12 s⁻¹) | Lunar g, quiescent (a correction meant for lunar use) |
| Pressure | ~1 atm (MSG; [TM] §2: 99.2–99.5 kPa in reported tests) | 56.5 kPa |
| Geometry | Rod tip, axial stagnation, r = 0.318–0.635 cm | 0.8 mm sheet, upward concurrent |
| Criterion | Steady flame vs extinction over minutes (quench took >100 s, [TM] §6.1.4.2) | Extinct within 5 s |
| Derivation | Direct measurement | Statistics (95% one-tailed slope) times an assumed velocity |

**Honest framing (in Rokib's voice):** "Two independent NASA test lines say the same thing about PMMA: a 1g limit is not the worst case. ISS rods burned about 2 points lower in a gentle breeze. NASA's lunar method subtracts about 2 points. Different tests, different pressures, different quantities. We show both and merge neither. NASA also reports where its lunar method fails: PMMA, P213 and cotton went out at lower O2 than even the zero-flow extrapolation, and polycarbonate and Nomex showed no enhancement."

---

## Q4. NASA's TM suggestion: extrapolate the 1g blowoff boundary to zero stretch

**It has already been done by NASA.** [M17] (ICES-2017-370; also [M16], and Olson, FLARE workshop 2016):

> "the actual flammability boundary as given by the BASS-II data can be approximated simply by the extrapolating the linear blowoff boundary to zero stretch, which estimates that 13.4% O2 is the limiting oxygen concentration … quite close to the observed 13.6% O2 minimum."

[TM] §6.1.5 adds: "If multiple limits at different forced plus buoyant flows were obtained along the blowoff boundary, one could linearly extrapolate to zero flow velocity and get a reasonable yet conservative estimate." [I25] is the 2025 multi-material, 8.2 psia successor (UHOI).

### What remains open, and what L1 can honestly add

- **The open part is the buoyant stretch, not the extrapolation.** With the calibrated K = 1.44, the zero-stretch estimate is 13.40%. With the a priori density-ratio K = 0.82, it is 13.98% [S-D].
  - That ~0.6-point band is the honest uncertainty of the method when the µg boundary is *not* known in advance.
  - The a priori end is **unconservative** relative to the measured 13.5%.
- **Can it be implemented from public data in 40 hours?**
  - **As a reproduction with a sensitivity band: yes.** Inputs:
    - (i) [TM] Eq. 6.1 (published fit).
    - (ii) [M17] Figs. 5, 7 and 8, the 1g blowoff points for 5 radii at 15–18% O2. These are figures only, so digitize them and give the digitization error.
    - (iii) The PSI O-test rows for the µg points (see Q5 for the flow and O2 caveats).
    - (iv) K from [M17] and [OT00].
    - All are open NTRS / PSI.
  - **As a new result: no.**
    - The 1g data exist only as figures.
    - The only multi-material 1g blowoff data at habitat pressure are [I25]'s WSTF limits (figures only), on sheets, not rods.
    - Calibrating K for any material other than PMMA needs that material's µg boundary, which does not exist publicly.
- **Novelty claim allowed:** "an interactive, sourced reproduction of NASA's proposed zero-stretch method, showing how the answer moves with the buoyant-stretch assumption." **Not allowed:** "we propose / validate a new test method."

**Assumption A6:** the 1g blowoff boundary is linear in stretch down to zero. [M17] and [TM] report it as linear. *Falsified for* thin and high-pyrolysis-temperature materials by [I25] (PC, Nomex: quench branch shifts to higher velocity).

---

## Q5. Assigning an O2 value to each BASS-II point

### Facts

- **What the table holds.** [PSI] has only *initial* and *final* calibrated O2 per test, no timestamps per flow step and **no outcome column.**
  - Outcomes ("quench at pot 0.31", "blowoff fan 78", "no sustained flame") are in the **Test observations column of [TM] Appendix A**, which is absent from the PSI CSV and the PSI test-matrix spreadsheet.
  - Some Appendix A notes give step dwell times (e.g., O15b: "3.5 min pot 0.5; 5 min 0.35; 4 min 0.34 …").
- **Calibration.** [FAQ]: "The O2 sensor was out of calibration, so the MCA ISS reading was used to correct the initial ISS 'air' reading of the sensor for the day via a constant offset."
  - [TM] Appendix A prints both calibrated and uncalibrated pairs, about 1.0 point apart (O4: 14.8 → 13.6 calibrated, 13.9 → 12.7 uncalibrated). **PSI's values are the calibrated pair.** Using the other pair would overstate the µg enhancement by about a point.
- **Mixing.** The MSG work volume is 250 L. Leak residence time is "500+ min" [TM §1.3], so within a test the O2 drop is set by fuel burned, not by leakage.
- **Precedents in the TM:**
  - Olson's boundary uses "the flow speed at which the flames extinguished … along with the **postburn O2 sensor reading**" [TM §6.1.4.4].
  - Miller "assum[ed] a linear profile between O2 concentration at the start and the end of each test" [TM §5.1].
- **Drawdown sizes** [S-G], points O2 (median / max): Olson 0.5 / 1.3; Fernandez-Pello 0.6 / 1.7; Miller 1.1 / 3.2; Bhattacharjee 0.1 / 0.5; T'ien 0.0 / 0.4.
- **Bad cells.** B2 (22.2→1.6), P22a (20.8→0.6), P22b (20.0→39.1), T28a (20.7→0.9) and T28b (20.7→40.4) are spreadsheet formula artifacts present in the source too. For example, 39.1 = 20.0 + 19.1 and 0.9 = 20.7 − 19.8. B14 and F3 have no final value. **Exclude and flag all of them.** Several are also failed ignitions.

### Rule for L1 (physically justified, conservative for fire safety)

1. **Terminal extinction (quench or blowoff that ends the test):** O2 = calibrated final. This matches [TM]. The flame went out at the end, so the post-burn bulk value is the closest measurement.
2. **Intermediate "stable flame at step k":** show the **interval [final, initial]**.
   - If a single plotted value is needed, use *final*. The real O2 at step k was ≥ final, so this errs toward "more flammable" (conservative).
   - Linear-in-time interpolation (Miller's method) is biased *high* in decreasing-flow tests. Burning is faster at the early higher-flow steps, so O2 falls faster early. Use it only where Appendix A gives dwell times, and label it approximate.
3. **Ignition failures** (e.g., O12 at 13.6→13.5, "no sustained flame at any flow"; O16; O5b) are **ignition-limit evidence, not extinction points.** [TM]: ignition limit ≈ 14.5% vs extinction 13.6%. Plot them in their own layer.
4. **Reburns of a preheated sample** (O15b, O13b, P25) get a flag. [TM] O15b note: "much lower than previous; rod heatup effect?"
5. **Consistency check to show in the product.** For PMMA, ΔCO2/ΔO2 should be ≈ 5/6 = 0.83 ([TM] Fig. 6.13). O4 gives 1.00/1.2 = 0.83. Across O-tests with ≥ 0.4-point drawdown the ratio is 0.57–1.06 [S-G]. Outliers (O14, O6, O20) need a look before they are plotted.

### Flow coordinate caveat (affects every quench-branch point)

- The quench steps are at pot ≈ 0.27–0.36, where the air display reads 0.
- [FAN] calibrates pot 0.5 → 0–3.75 cm/s and pot 1 → 0–5.75 cm/s (2 restrictors). The calibration varies day to day, and pot 10 runs 20–40 cm/s depending on the day.
- [FAN] note: "the fan turns off at a finite voltage (above 3.8 volts), so it is recommended to not use the 3.8 volts zero flow value."
- [TM]: "uncertainty in the flow at the very low velocities (<1 cm/s) along the quenching branch."
- **So the x-coordinate of the quench branch is an extrapolation below calibration, with error of order 100%.** Use the same-day calibration and show x error bars. The blowoff branch (pot ≥ 4) is well calibrated.

**Answer to "recoverable from the table?"**
- **Terminal points: yes** (final O2).
- **Intermediate points: only as intervals** from the table alone, or approximately where [TM] Appendix A gives dwell times.
- **Outcomes: not from the PSI table at all.** They need [TM] Appendix A's observation column (open PDF), which is where C2's extraction effort should go.

---

## Q6. Verdict

**Core physics: correct and defensible *if* L1 is a per-geometry, source-faithful evidence map, not a unified map or a predictor.** The underlying science is NASA's and is well documented. L1's defensible value is:

- (a) machine-readable, cited extraction of points the PIs only published as figures and notes;
- (b) correct coordinates per geometry;
- (c) side-by-side evidence with attributes;
- (d) the honest sensitivity bands this note computes.

### Corrections L1 must absorb before build

1. a = (3/2)(U/r)(r/r₀)^½, not 1.5U/r.
2. Per-geometry maps, never one map across rods, films and SIBAL.
3. P-tests are opposed-flow rods, not the stagnation map.
4. The compensation factor is an extrapolation using an assumed 35 cm/s, not a lunar measurement.
5. NASA has already done the zero-stretch extrapolation (2017: 13.4% vs 13.6%).
6. Outcomes live in TM Appendix A, not in PSI.

### Three claims L1 may make (each with its source on screen)

1. **"In ISS tests, PMMA rods kept burning down to 13.5–13.6% O2 in a gentle breeze (normalized stretch 8–12 s⁻¹, i.e. about 1.7–2.5 cm/s for the 1/4" rod and up to ~3.6 cm/s for the 1/2" rod), below the 15.4% upward limit measured on Earth with 4 cm/s added flow"** ([TM] §6.1.4.4). Label it "measured, ~1 atm, PMMA rods."
2. **"NASA's two published routes from Earth tests to low-g limits — zero-stretch extrapolation (13.4% vs 13.6% observed, ICES-2017-370) and lunar compensation factors (0.32–2.3 points, ICES-2025-392) — rest on an undetermined buoyant velocity. Here is how far each answer moves when that assumption moves"** (13.40–13.98%; PMMA CF 0.95–1.96; [S-D], [S-E]).
3. **"NASA's own data show the lunar correction is material-dependent in sign"**: lower lunar limits than extrapolated for PMMA, P213 and cotton; higher for polycarbonate and Nomex ([I25] §III). L1 shows each material's branch label (blowoff vs quench).

### Three claims L1 must never make

1. **Never merge or subtract the BASS-II µg shift and an ICES compensation factor**, or say they "agree" or "validate" each other. Different gravity, pressure, geometry, criterion and derivation; the 1.9 = 1.9 match is a coincidence.
2. **Never present a partial-g limit read off the µg rod map** (e.g., "13.9% on the Moon") as a prediction, a certification input or a finding.
   - It is a model read-out under A2–A4, untested against the paywalled FSJ 2024 centrifuge data, and it disagrees in shape with NASA's thin-fuel "lunar is nearly the most flammable" evidence.
   - Never transfer a rod result to fabrics or other materials.
3. **Never claim novelty for the zero-stretch extrapolation, a "new test method", a unified cross-geometry flammability map, or "Test 1 margin of safety" values** (ledger #2, #3). Never call any output "certified", "guaranteed" or "conservative" unless the specific conservatism argument (e.g., "final O2 errs toward more flammable") is stated next to it.

### Risks that remain

- The quench-branch flow is uncertain to order 100%.
- Digitizing [M17] figures adds error that must be stated.
- The FSJ 2024 partial-g rod paper may already show where A3 fails. Try to obtain it (author preprint or an NTRS version) before any partial-g read-out ships.
