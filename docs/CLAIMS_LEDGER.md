# Claims ledger

Every specific number or claim from Rokib's draft (`docs/raw/founder_draft_2026-11-14.md`) is listed here with its status. **Nothing goes on screen, in the video or on the project page unless its status is VERIFIED, with a source opened and quoted.** Update this file as you verify.

Statuses:
- **VERIFIED:** source opened, value quoted.
- **UNVERIFIED:** plausible, needs a source.
- **SUSPECT:** likely wrong or garbled.
- **REFRAME:** the idea is fine, the wording overclaims.
- **HYPOTHESIS:** something the product tests, never asserts.

## Physical and experimental claims

| # | Claim (draft) | Status | Where to check | Notes |
|---|---|---|---|---|
| 1 | BASS-II PMMA rod (0.635 cm): 1g limit 16.0% O2; burned in µg down to 13.6% O2 at u∞ ≈ 1–2.1 cm/s | UNVERIFIED | Olson & Ferkul BASS-II papers (Combust. Flame / Proc. Combust. Inst., about 2015–2019); PSI BASS-II entry; NTRS | The direction (µg limit below 1g at low flow) is well established. Pin the exact numbers, geometry and flow. |
| 2 | "Below 16.0% O2 is certified non-flammable under Test 1" | SUSPECT | NASA-STD-6001B text | Test 1 is pass/fail at a specified use atmosphere; MOC comes from repeated tests. Rewrite the framing. |
| 3 | The "−2.4% O2 negative margin of safety" | REFRAME | Derived from #1 | If #1 verifies, call it "a 2.4-point lower O2 limit in µg at low flow". "Margin of safety" has a formal engineering meaning; avoid it unless defined. |
| 4 | CO yield 0.14 g/g (µg) vs 0.013 g/g (1g), "10×" | SUSPECT | BASS-II emissions data, if any | No known source. Cut unless found. |
| 5 | Test 1 run at 21% O2 and 14.7 psi | SUSPECT | NASA-STD-6001B | Test 1 is run in the worst-case use atmosphere (for example, 30% O2 at 10.2 psi for some vehicles), not just at sea-level air. |
| 6 | Habitat atmosphere ≥30% O2, ≤10.2 psi; 34% at 8.2 psi; suits at 4.3 psi and 100% O2 | UNVERIFIED | Challenge text; NASA Exploration Atmospheres Working Group (EAWG) reports; NTRS | 8.2 psia / 34% O2 and 10.2 psia / 26.5% are commonly cited EAWG points. Quote the challenge for the rest. |
| 7 | FLEX: hot flame extinction at D ≈ 3.55 mm, cool flame to 0.40 mm, 700–840 K, reignition to 1970 K | UNVERIFIED | Nayagam et al. (Combust. Flame 2012 and later); Dietrich et al.; NTRS | Cool-flame burning after radiative extinction is real. The exact values depend on fuel and conditions; pin them per test. |
| 8 | 0.4 Hz oscillation at u∞ ≈ 3 mm/s (FLEX) and 1.0 cm/s (BASS-II) | UNVERIFIED | FLEX and BASS-II papers | Near-limit flame oscillations are reported in the literature; the specific frequencies need sources. |
| 9 | NTRS 20210022617 quote: "kinetic models over-predict extinction diameters…" | UNVERIFIED | ntrs.nasa.gov/citations/20210022617 | Open it and quote it exactly, or drop it. |
| 10 | Grant 80NSSC22K0364; E-FIELD simulation "requires over 30 days… on the supercomputer" | UNVERIFIED | NASA Task Book | Even if true, never frame it as "we solve in ms what DNS takes 30 days"; see T3. |
| 11 | Saffire-II samples 5 cm × 29 cm | UNVERIFIED | Saffire papers (Urban, Ruff, Ferkul et al.) | Saffire-I was one large cotton-fibreglass (SIBAL) sample; Saffire-II and -III had several samples. Check sizes per mission. |
| 12 | CFI-G up to 85% O2 | UNVERIFIED | PSI entry, CFI-G papers | |
| 13 | Artemis II false smoke alarm mentioned in the challenge | UNVERIFIED | Challenge text | Quote the challenge, nothing more. |
| 14 | 1g buoyant velocity ≈ 30 cm/s; Moon 5–12 cm/s | REFRAME | Compute | With the (gα ΔT/T)^(1/3) scale: about 18 / 10 / 13 cm/s (1g / Moon / Mars). Show inputs, and give it as an order of magnitude. |
| 15 | v_b = (Gr/Re²)·u_char | REFRAME | — | Gr/Re² = Ri is a ratio. Use it as a regime indicator. |
| 16 | A Moon fire can burn faster and hotter than at both 0g and 1g | HYPOTHESIS | Mixed-convection literature; partial-gravity flame-spread studies (parabolic flights, centrifuge, drop towers) | Present it as "possible non-monotone behaviour; our bound allows it", unless a source shows it. |
| 17 | Smoke aggregates grow larger in 0g | UNVERIFIED | SAME / SAME-R papers (Urban, Mulholland et al.) | |
| 18 | MOC drops in low-velocity µg flows (PSI-25, PSI-99) | UNVERIFIED (direction likely true) | PSI entries 25 and 99, plus the papers | Confirm what PSI-25 and PSI-99 actually are. |

## Theory claims

| # | Claim | Status | Honest version |
|---|---|---|---|
| T1 | The circle/Popov criterion "proves" the 16.0% vs 13.6% shift "by exact analytical margin" | REFRAME | A reduced Lur'e model, calibrated on data, can **reproduce** the shift and show which parameter (residence time vs radiative loss) drives it. It is not a proof. |
| T2 | ORMAS bounded local gradients guarantee that the learned Jacobian satisfies sector and ISS conditions | FALSE as stated | ORMAS bounds loss gradients with respect to hidden states, not Φ's slope. Get sector compliance by construction (slope-bounded parametrization). |
| T3 | "10 ms vs 30 supercomputer days" | REFRAME | "Reduced-order screening runs interactively in the browser; it complements, and does not replace, high-fidelity simulation." |
| T4 | Global certificates with an NTC negative-slope sector | REFRAME | Multiple equilibria allow only local ISS margins and regional certificates. |
| T5 | ormas-monitor prunes dead reaction channels in flamelet-generated manifolds (PSI-62) | SPECULATIVE | Keep it out of the pitch. A "future work" line at most. |
| T6 | Bounded local repair adapts certificates across hardware scales without forgetting | SPECULATIVE | Keep it out of the pitch. |
| T7 | "Rigorous upper and lower flammability bounds" at partial g | REFRAME | "Physically argued bounds under stated assumptions (monotonicity in effective flow, mixed-convection model choice), with a sensitivity band." Rigorous only if the assumptions are stated and the bound follows from them. |

## People

The judges named in the draft (Urban, Ruff, Olson, Dietrich) are real NASA Glenn researchers whose work we cite. **Never imply that they endorse, reviewed or know about the project.** Cite their papers; that's all.

## Added from the cognitive-stack draft (2026-11-14)

| # | Claim | Status | Notes |
|---|---|---|---|
| 19 | Stocker, Ferkul, Urban, Dietrich and Ruff wrote the challenge prompt | UNVERIFIED | Never state it. Cite their papers only. |
| 20 | Ferkul leads LUCI and FM2, flying on an uncrewed Starship HLS test flight | UNVERIFIED | Check NASA sources before any mention. |
| 21 | Quotes attributed to Urban (a flame is hollow; the 50 kW sealed-vessel point) | DO NOT QUOTE | The physics is fine to state in our own words, without attribution. |
| 22 | "Low-velocity ventilation delivers O2 faster than it removes heat" | REFRAME | The correct mechanism: at intermediate low flow, the residence time is long enough for chemistry (high Da) while convective cooling is small. Below that, radiative loss and O2 starvation quench; above it, blow-off. |
| 23 | Saffire panels 0.4 m × 1.0 m | UNVERIFIED | Likely Saffire-I (large SIBAL sample) vs Saffire-II's smaller samples (see #11). Pin per mission. |
| 24 | v_b ∝ √(g_eff L) | REFRAME | That is an inertial plume scale. Our flame-spread convention is (g α ΔT/T)^(1/3). Pick one per use, cite it, and show the sensitivity. |

## Added from draft 3 (2026-11-14)

| # | Claim | Status | Notes |
|---|---|---|---|
| 25 | BRE: 25 and 50 mm burners, 21–40% O2, 0.56–1.0 bar, ethylene/N2, matched L_g, ΔH_c, T_s, smoke point | UNVERIFIED (broadly consistent with BRE descriptions) | Check the PSI ACME/BRE entry and the Quintiere/Sunderland papers. |
| 26 | NTRS 20170009141: effective L_g varies with P, O2 and burner size in 0g | UNVERIFIED | Open it. If true, it is the backbone of B_eff (Tier 2). |
| 27 | B_eff with net radiative and conductive flux in the denominator | REFRAME | This is not new physics. Accounting losses in an effective heat of gasification is standard (Quintiere-style). Don't claim "classical theory failed". The value we add is applying it across PSI facilities, with sources. |
| 28 | CFI-G "inside-out flames push soot outside, stabilizing cool flames up to 85% O2" | SUSPECT (conflated) | Flame Design (soot vs flow direction and stoichiometric mixture fraction) and CFI-G (gaseous cool flames) are different studies. Separate the claims and source each one. |
| 29 | E-FIELD dials g_eff "from 0g through 0.16g and 0.38g"; g_eff = g + I_ion E/(ρAμ_i) | REFRAME | The ion-driven body force mimics some buoyancy effects. It is not equivalent to gravity (different spatial distribution, no density-gradient coupling). Use it as a cross-check with a stated equivalence model, never as partial-g data. |
| 30 | MSG duct about 7.6×7.6 cm; u∞ 0.4–40 cm/s | UNVERIFIED | |
| 31 | Small duct helps flames through flow acceleration; Saffire depletes O2 and raises pressure | UNVERIFIED (plausible) | Blockage and confinement effects are known concerns. Source the specifics. |
| 32 | Lunar v_b ≈ 8 cm/s | REFRAME | It's an order-of-magnitude value that depends on the scale used (see #14, #24). Compute it, show the inputs. |
| 33 | "Partial-gravity flammability overshoot" (lower MOC at 0.16g than at both 0g and 1g) | HYPOTHESIS | Search parabolic-flight and partial-g simulation literature. The effective-flow bound can show where it is possible. |
| 34 | Lowering flow → slower smoke transport; cool flames survive CO2 dilution and reignite | HYPOTHESIS / SUSPECT | Coupling is a valid systems point. The "CO2 fails, explosive reignition" claim needs a FLEX source. |
| 35 | Artemis II false smoke alarm caused by dust | UNVERIFIED | Quote the challenge text only. Don't add a cause. |
| 36 | ORMAS local Lipschitz bounds isolate a facility-distortion Jacobian that translates BRE 25 mm → Saffire scale | FALSE as stated | Gradient bounds don't make extrapolation across scales valid. Scale translation needs physics (radiation grows with size, confinement, depletion). Honest version: sensitivity attribution of a physics model (∂output/∂input along the DAG) showing which variable explains differences between facilities. |
| 37 | The ISS sector theorem gives a "mathematically guaranteed" partial-g envelope between the 0g and 1g limits | CONTRADICTS #33 | If the partial-g outcome is bounded between the 0g and 1g outcomes, an overshoot is impossible by assumption. Resolution: bound the **effective flow** u_eff(g, u∞), not the outcome, and read the outcome off the 0g flammability map. Then non-monotone behaviour appears naturally. See `docs/DECISION.md` / `docs/recommendations/R1_architecture_sketch.md`. |
| 38 | Module 4 rejects "100% of lunar dust false alarms" | FALSE framing | Report the measured separation with error rates on the available data. Never 100%. |
| 39 | Ionization sensor = M0, scattering = M2/M3 | SUSPECT | Ionization response is closer to number × diameter (about M1). Check the SAME papers' moment definitions. |
| 40 | Mars habitat 8.2 psi / 34% / 0.38g; SAME-R materials list; DAFT-2 lunar dust | UNVERIFIED | Mars atmosphere: label it "assumed design point" unless sourced. |

## Checked against the official challenge text (`docs/CHALLENGE.md`, 2026-11-14)

These override the statuses above.

| # | Result |
|---|---|
| 6 | **VERIFIED:** suits are 100% O2 at 4.3 psi; the Moon base and rovers will likely be at ≥30% O2 and ≤10.2 psi ("more than a 40% increase"). Still UNVERIFIED: the specific 34% / 8.2 psi point (needs an EAWG source) and any Mars habitat atmosphere (the challenge gives none, so label it "assumed"). |
| 12 | **VERIFIED:** CFI-G used up to 85% O2 from a spherical burner into N2 plus a fuel gas (e.g., propane), forming an inside-out flame. |
| 13 / 35 | **VERIFIED:** a smoke alarm went off on Artemis II (commander quote). **The challenge gives no cause.** Never say dust caused it. |
| 25 | **Partly VERIFIED:** BRE burned gaseous fuels to study material flammability **in still atmospheres** (no forced flow) as a function of material properties. The burner sizes, O2 and pressure ranges remain unverified. |
| 28 | **Partly VERIFIED:** inside-out flame and 85% O2 are confirmed. The soot-outside / cool-flame-stabilization mechanism remains SUSPECT. |
| 29 | **VERIFIED wording:** E-FIELD "mimicked" partial gravity through the electric field acting on flame ions. Keep the word "mimicked". |
| — | **VERIFIED:** all six ACME experiments used the same modular hardware in the CIR. FLEX, FLEX-2 and CFI used the MDCA in the CIR. BASS, BASS-II, SPICE and SLICE ran in the MSG using the fan-driven flow duct built for SPICE. One SAME/SAME-R instrument was reused for dust in DAFT/DAFT-2. FLEX studied suppression by CO2 and He dilution. |
| — | **VERIFIED:** no partial-gravity combustion data in PSI; future sources are LUCI and FM2; "microgravity and normal-gravity results could bound what occurs at intermediate gravity levels." |
| 19 | Still unverified. The challenge names no authors. |
| 20 | Still unverified. The challenge names LUCI and FM2 but no PI and no vehicle. |

## Checked in discovery (2026-11-14; sources in `docs/discovery/03_nasa_problems.md`, `05_physics_check.md`, `05_review_fire_safety.md`)

| # | Result |
|---|---|
| 1 | **VERIFIED at source wording:** "The 1g blowoff for the ¼" rod is at 16% oxygen … steady spreading at 13.6% oxygen in BASS-II" (NTRS 20160000593). The later TM-20210011385 refines this to a µg minimum of 13.5% at stretch 8–12 s⁻¹, against a 15.4% 1g upward limit with 4 cm/s forced flow. **Show both; do not merge them.** The flow "1–2.1 cm/s" is not stated anywhere; the TM stretch implies about 1.7–2.5 cm/s for the ¼" rod. Neither 16% nor 15.4% is a Test 1 or MOC value. |
| 2, 5 | **REFUTED:** Test 1 runs in the worst-case atmosphere (6001B §7.1.2a), historically 30% / 10.2 psia. |
| 3 | The poster's own words are "negative Oxygen Margin of Safety of 2.4% O2". Quote them with attribution only, never in our own voice. |
| 4 | **CUT:** 0.144 and 0.013 are flame spread rates in mm/s (TM Table 5.1), not CO yields. |
| 6 | **VERIFIED:** 8.2 psia / 34% (NTRS 20150021491). The NESC requirement is ≥33.7%, with a control band up to 36–40%. The alternate 9.6 psi / 28.5% atmosphere is from ICES-2026-324. |
| 7 | Partly verified. D_e,HF = 3.55 mm and D_e,CF = 0.40 mm (NTRS 20210022617). The temperatures are [U]. |
| 8 | **REFUTED for BASS-II:** the oscillations are 1.1 Hz, not 0.4 Hz. |
| 9 | **REFRAME:** that quote does not exist. The actual text: "do not accurately predict the 2nd stage cool flame extinction … need further improvement." |
| 11 | **VERIFIED:** Saffire-II had 9 samples, each 5 × 29 cm. |
| 16 / 33 | A NASA-stated hypothesis, with "very limited" evidence (NTRS 20205000063). Counter-evidence: ICES-2025-392 found no lunar enhancement for high-pyrolysis-temperature materials. |
| 17 | **VERIFIED, with conditions:** µg smoke particles are larger below 8.1 cm/s flow (NTRS 20210022143). |
| 23 | Saffire-I and -III: 0.4 × 0.94 m. |
| New | ICES-2025-392 compensation factors equal the upper-95% slope × an assumed 35 cm/s (0.8 mm flat sheets, 8.2 psia). PMMA: 1.96 at 35, 1.12 at 20, 0.95 at 17 cm/s (reproduced, `docs/discovery/scripts/physics_check_numbers.py`). "The buoyant velocity is considered to be not determined." **Never present it as agreeing with the BASS-II shift.** **Superseded by the PC-0 corrections below** (Table 2 prints 1.9; 1.96/1.12/0.95 are our arithmetic; 5.2 cm × 14.0 cm samples; one-tailed 95 percent CI). |

## Corrections from PC-0 source extraction (Sat 2026-11-14, ~17:55 Dhaka; data wins over plan)

Source: `data/clean/panel_quotes.json` (every quote string-checked against its hashed PDF page) and `docs/plan/PC0_report.md`.

| Claim as planned | What the source actually says | Status / how to show it |
|---|---|---|
| ICES-2025-392 Table 2: PMMA compensation factor **1.96** at 35 cm/s | Table 2 prints **1.9** (row "PMMA 0.00022 0.00056 1.9", p. 11) | Cite **1.9** to Table 2. 1.96 / 1.12 / 0.95 at 35 / 20 / 17 cm/s are **our arithmetic** (100 × 0.00056 × U_b) → cite `physics_check_numbers.py`, never "Table 2". |
| "The buoyant velocity is considered to be not determined" | Exact: "Consequently, given the absence of a common understanding of the relevant velocity, the buoyant velocity is considered to be not determined in this paper." (p. 10, §III.A) | Quote the full sentence (key `ices2025_392.buoyant_velocity_not_determined`) or the exact fragment "the buoyant velocity is considered to be not determined in this paper". |
| K = 0.82 (a-priori density ratio) → 13.98% | Neither K = 0.82 nor 13.98% is printed in any opened source | **Script-derived** from Olson & T'ien 2000 Table 1 (R = 2.5 cm row); other rows give K = 0.80–0.84 → 13.96–13.99%. Show as "our derivation from Olson & T'ien Table 1", with the 0.80–0.84 spread, never as a published K. |
| 13.40% (K = 1.44) | ICES-2017-370 and Marcum 2016 print "13.4%" | Show 13.4% to the printed precision; 13.40 is the script value. Still labelled "not independent". |
| ICES-2017-370: 80 s⁻¹, 17 cm/s, K = 1.44 | Marcum 2016 prints 78 s⁻¹, 16.5 cm/s, K = 1.4 | Both kept, discrepancy flagged in the receipt. |
| "flat sheets" | Paper: "5.2 cm by 14.0 cm samples" (u-shaped holders); 0.8 mm thickness stated for PMMA only | Use the paper's words. `CF_TARGET_CONDITION` const to be reworded at PC-1. |
| "upper-95% slope" | Paper: "one-tailed 95 percent confidence interval" / "worst-case 95% confidence interval slope" | Use the paper's words. |
| Centrifuge signs for PMMA rods | Rod centrifuge paper (Fire Safety J. 2024) not opened (paywalled) | Signs shown are for ICES-2025-392 samples at 8.2 psia only; never carried to rods. Beefy-T smolder = unknown. |
