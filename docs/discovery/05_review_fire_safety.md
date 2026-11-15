# 05 · Kill round: fire-safety and physics review

**Source:** the nasa-fire-safety-reviewer agent (its tools were read-only, so the main session saved its review). This is a working lens, not an affiliation; nothing here implies NASA review or endorsement.

**Scope:** leaders L1–L5 in `04_candidates.md`. The reviewer read the BASS-II CSV row by row and opened ICES-2025-392 (text: https://ntrs.nasa.gov/api/citations/20250002114/downloads/ICES_2025-392-correctedcaptions.pdf.txt).

## 0. Facts verified in this pass

### ICES-2025-392 compensation factors

UHOI is the "Upward High Gas Velocity Oxygen Index".
- **Samples:** "5.2 cm by 14.0 cm" flat sheets and fabrics (PMMA 0.8 mm), tested at 56.5 kPa (8.2 psia).
- **Velocity:** "The 1-g buoyant velocity was estimated by Takahashi to be 35 cm/s, but the lunar gravity velocity is not known." The paper calls 35 cm/s "conservatively high".
- **How the ΔO2 values are built:** Table 2 equals the upper one-tailed 95% slope × 35 cm/s. For PMMA, 0.00056 × 35 ≈ 1.96.
  - So each value is an **extrapolation of the 1g forced-flow blowoff fit to zero flow**, not a measured lunar−1g difference.
  - The authors call the buoyant velocity "not determined".
  - Lunar-g limits for PMMA, P-213 and cotton fell *below* the extrapolation ("contrary to expected behavior").

### MSG work volume
About 255 L (from secondary sources). It is unclear whether BASS-II used the full volume or a duct loop. The duct cross-section is still unverified (ledger #30).

### BASS-II CSV (PSI-25), as read

**The flow cells mix three quantities:**
- fan-display counts (about 40–233)
- pot settings (0.26–10)
- "Air display" in cm/s (0–47)

The columns swap between rows. O5a and O13a put fan counts in parentheses in the Air column; M10 puts pot values in the Fan column.

**The Air display is unreliable exactly where it matters.** It reads "0", "<1" or "low" on the quench branch. The ReadMe says: "Response time is very slow (~1 min)".

**O2 draws down during a test:**
- M17: 18.8 → 17.1
- P5: 19.3 → 17.6
- P13a: 20.7 → 19.1
- O4: 14.8 → 13.6
- O13a: 15.9 → 14.6

**Products accumulate across consecutive tests** (6/26, O6 → O9):
- O2: 16.7 → 14.8%
- CO2: 0.32 → 1.96%
- CO: 1 → 794 ppm
- Readings marked "OR" or "over" appear elsewhere.

**Two different outcome classes look alike:**
- O12, "no ign at any flow" at 13.6%, is an **ignition** failure.
- O4, ending at 13.6%, is an established flame **surviving**.

The TM agrees: sustained ignition failed below an initial O2 of about 14.5%, while established flames survived down to 13.6%. These are different limits.

**Artefacts:**
- final O2 of 1.6, 0.6 and 0.9 (B2, P22a, T28a)
- final O2 of 39.1 and 40.4 (P22b, T28b)
- "80122" (T15)
- 2018 dates (T9, T18)
- negative CO offsets

## 1. L1: Goldilocks Map (C2 + C3 + C11)

### Pre-step check

1. **Zero-base physics.**
   - At g → 0, forced flow is both the only convective O2 supply and the only convective loss. That gives a U-curve: quench from radiative loss and O2 starvation on one side, blowoff from Da on the other.
   - At 0.16g, U_b is about 0.55× its 1g value (g^1/3 scaling) or about 0.41× (g^1/2), so it may sit near the minimum.
   - The 1g assumption that breaks: that upward buoyant flow is the worst case.
2. **Contradiction: BASS-II PMMA rods vs Saffire-II silicone.**
   - BASS-II rods burn about 2 points below the 1g limit.
   - Saffire-II silicone burns in 1g but not in µg.
   - The hidden variables: Saffire-II ran at 20 cm/s, far from the minimum; silicone forms a silica ash layer; the ignition energies differed (BASS-II ignition delay was up to about 10× the Test 1 igniter on-time).
3. **Blind spot.** A material that passes 1g screening can sustain a flame at lower O2 in low-flow zones near surfaces. The data are exactly the cells where the Air display reads 0.
4. **Why not done.** The physics has been done (Olson & Ferkul 2017; TM-20210011385; Marcum/Olson/Ferkul 2016; ICES-2025-392). What's new is an open, cited, test-level reconstruction from the PSI log, **not** the map itself.
5. **Solo leverage.** About 10 hours to parse and hand-check 129 rows; the compensation-factor panel is one table. Feasible only if we don't attempt our own boundary model.

### Six gates

| Gate | Verdict | Reason |
|---|---|---|
| 1 Prompt fidelity | Weak | It needs the summarize/rank/interpret shell to be visible. |
| 2 Cross-investigation physics | Conditional pass | Solids must stay on solid maps. It fails the moment CFI-G or BRE O2 lands on the same axis. |
| 3 Blind spot | Pass | NASA's own words. |
| 4 Correct math | Weak | Extraction plus plotting; the bound is NASA's. The risk is in time-assigning O2 and converting flow to stretch. |
| 5 Utility | Pass (researcher); weak (habitat engineer) | All solids data is ≤22.2% O2, at about 1 atm. |
| 6 Visual | Pass | — |

### What breaks trust with a Glenn scientist

- **Labelling 16% or 15.4% as "Test 1" or "MOC".** These are 1g mixed-convection limits for the same rod geometry (WSTF data with 4 cm/s added flow, TM ref. 23).
- **Putting the BASS-II shift and the ICES compensation factor in one evidence-stack column.** They differ in gravity (0g vs lunar), in kind (measured vs extrapolated), in pressure (14.7 vs 8.2 psia), in geometry (rods vs sheets), and in coordinate (stretch 8–12 s⁻¹ vs slope × 35 cm/s). **The 1.9 = 1.9 match is a coincidence.** Presenting it as agreement ends trust.
- **Point-valued O2.** Extinction O2 lies somewhere in [final, initial], so show an interval.
- **A flow axis taken from the Air display.** Use the fan calibration .xlsx (pot → cm/s) and show its error.
- **One stretch axis for everything.** a = 1.5U/r (in the TM it carries an (r/r0)^½ factor; see `05_physics_check.md`) applies only to the rod-tip stagnation flame. Films, slabs and SIBAL are flat-plate concurrent or opposed spread. Use one panel per geometry.
- **Not labelling flow direction.** BASS-II's opposed-spread rod limits (17.5% µg; none below 16.4% at any flow) are a different limit from the 13.5% tip-flame minimum.
- **Not saying "which 0g".** BASS-II is forced-flow 0g. NASA's "worse than 0g" means quiescent 0g. Label every 0g point.
- **Ignoring vitiation.** CO2 at about 1–2% and CO up to over 1000 ppm accumulated. CO2 mildly inerts the flame, so the low-O2 finding is probably *conservative*. Say so.
- **Counting ignition failures as flammability limits.** Keep three outcome classes: ignition, extinction, blowoff.
- **Presenting lunar points as PSI data.** LUCI and the drop-tower centrifuge points are NTRS, not PSI. LUCI's "20% → 14.3%" is a drawdown in air, with Coriolis effects.
- **Our own voice.** "De-rating", "margin" and "supports" must not appear in the product's own words.

### Bounding logic (A1, the effective-flow mapping)

- **The blowoff branch has a NASA precedent.** Marcum/Olson/Ferkul 2016 correlate 1g mixed-convection blowoff with µg forced-flow blowoff: they estimated 13.4% against an observed 13.6%. **Reproduce and show this 1g consistency check:** the µg map at u = U_b(1g) should give the measured 1g limit for the same geometry.
- **A1 is unsupported on the quench branch.** Buoyancy changes the flame's shape, standoff and radiative view.
- **A1 is contradicted for some materials even on the blowoff branch.** In ICES, 3 of 5 materials fell below the extrapolation.
- **U_b is unresolved.** It is 35 cm/s (Takahashi via ICES) or about 18 cm/s (α-scaling). Show both as a band; never a single lunar velocity.
- **The first objection to expect:** "Your points come from initial/final O2 and display readings; the published boundary used calibrated flow and video extinction times." The only answer is a visible validation against the published 13.5% at 8–12 s⁻¹.

### Would I keep it open?

- **As a researcher: yes.** It gives me BASS-II test-level conditions with source-cell quotes.
- **As a habitat certifier at 8.2 psia / 34%: no.** It supports a material-selection *argument* (low-flow µg can extend PMMA-like flammability by about 2 points, at about 1 atm and ≤22% O2), not a number.
- **Decisions it informs:** material selection, and the ventilation spec. The µg minimum sits at near-surface flows of a few cm/s; for a ¼" rod, a = 8–12 s⁻¹ means U ≈ 1.7–2.5 cm/s.

### The single change

Rebuild the map as bracketed intervals per step:
- O2 in [final, initial]
- u from the calibration, with its error
- one panel per geometry and flow direction
- an on-screen validation against the published minimum

The compensation factors go on a separate panel, with their definition written out.

## 2. L2: contradiction and coverage ledger (C5 + C1)

**Gates:** G1 pass, G2 weak, G3 pass, G4 fail/weak (classification, no bound), G5 weak, G6 weak.

**Trust killers:**
- reconciling by assertion, with no number
- false contradictions (16% vs 15.4% use different 1g references)
- CFI-G / Flame Design XO2 = 0.85 (the inverse-flame oxidizer stream) placed on the habitat O2 axis
- FLEX droplets counted as material coverage at 34%
- contradictions the LLM invented

**Use:** training and literature review only; it supports no specific design decision.

**Fix:** hand-verify about 8 pairs, side by side in shared terms: u, thickness, stretch/Da, pressure, X_O2 and p_O2, which 0g, reference test.

## 3. L3: detection lag vs hazard (C4)

**Physics:** µg has no ceiling layer, so smoke dilutes through the whole volume. SAME saw larger particles below 8.1 cm/s. Partial stratification returns at 0.16g.

**Blind spot:** the detector reads clear while CO exceeds the SMAC. This is the strongest blind spot of the five.

**But** the Saffire IV–VI timelines are in NTRS, not PSI.

**Gates:** G1 weak, G2 weak, G3 pass, G4 weak (a well-mixed box model dC/dt = S/V − QC/V is correct but sparsely calibrated), G5 pass in concept, G6 pass.

**Trust killers:**
- implying the alarm timeline is PSI data
- calling SAME-R's Rt/R0 a temperature (it's a heater resistance ratio)
- treating the 1-h and 24-h SMACs as instantaneous thresholds
- "ionization = M0" (ledger #39)
- smoke-vs-dust claims from DAFT's 2 rows

**Fix:** fold it into L1 as a sealed-vessel panel: BASS-II ΔCO/ΔCO2 per burn, Saffire VI quotes labelled as outside PSI, and a box model with cabin volume and air exchange as on-screen inputs.

## 4. L4: atmosphere-transfer checker (C12)

**Physics:** at reduced total pressure, flammability tracks the O2 mole fraction more than its partial pressure ("Fire responds to total oxygen concentration", NTRS 20260001966). Pressure still enters through Da and radiation. 10.2/26.5 and 8.2/34 are physiologically equivalent, not flammability-equivalent.

**Gates:** G2 fail, G5 fail. It is dangerous because its output reads as a certification determination. It is also blocked on the unopened 6016C text.

**Verdict: kill.** Keep only an atmosphere-axis explainer inside L1:
- 21/14.7
- 30/10.2
- 26.5/10.2
- 28.5/9.6
- 34/8.2 (control band up to 37)

Show each as both X_O2 and p_O2.

## 5. L5: FLEX "extinguished ≠ safe" (C8)

**Physics:** extinction is radiative at large D and low-Da at small D. He and CO2 change heat capacity and diffusivity. Cool flames come from n-alkane NTC chemistry.

**Gates:** G1 pass, G2 weak, G3 weak pass, G4 weak pass, G5 weak, G6 pass.

**Weaknesses:**
- Droplets under bulk dilution are only an analog of total flooding, not of an extinguisher discharge on a cabin solid.
- The space is crowded (30 of 70 rivals).

**Trust killers:**
- claiming cool flames for methanol (verify before stating)
- "CO2 fails, explosive reignition" (ledger #34)
- labelling the "CO" column as CO (it's almost certainly CO2)
- the 0 mmHg row (an artefact)
- LOI plotted vs p_O2
- generalizing to solids

**Fix:** frame it as post-extinguishment monitoring: the heptane hot→cool region, the PSI-117 CSVs as validation, and a "does not cover" box.

## 6. Cross-cutting

### Language rewrites

**Replace:** "PMMA: µg low-flow 1.9 pts below 1g; lunar CF 1.9 pts at 35 cm/s".
**With two separate lines:**
- "BASS-II (TM-20210011385): µg minimum 13.5% O2 at stretch 8–12 s⁻¹ vs a 15.4% 1g upward limit with 4 cm/s forced flow. Cast PMMA rods, ISS cabin atmosphere."
- "ICES-2025-392: 1g blowoff fit extrapolated from an assumed 35 cm/s to zero flow; upper 95% slope = 1.9 points. 0.8 mm flat PMMA, 8.2 psia. The authors call the buoyant velocity 'not determined'."

**Other rewrites:**
- "negative Oxygen Margin of Safety of 2.4%" → attribute it as the 2014 poster's wording (NTRS 20160000593), with the 2021 13.5 vs 15.4 beside it.
- "how much de-rating does the evidence support" → "which O2 shifts have been measured or estimated, and under what conditions".
- "first open machine-readable µg flammability boundary" → "test-level reconstruction of BASS-II conditions from the PSI log, every value quoted. The boundary itself is published (Olson & Ferkul 2017)."
- "Your 30%/10.2 pass does not transfer…" → delete.
- "Nothing above 22.2% O2 for solids in PSI" → "Highest initial O2 in the BASS-II PSI table is 22.2% (the 39–40% entries are artefacts). Saffire-I/II report about 21.5–22.1%."

### Sealed-vessel coupling

**A new lead from the existing data:** BASS-II has CO and CO2 at the start and end of every burn. A rough look at 8 rows suggests ΔCO/ΔCO2 rises from about 0.013 at 22% O2 (O1) to about 0.06–0.07 at 14–16% (O4, O13a, O15b). If it holds, **near-limit µg flames are the dirtiest**.

Caveats:
- the values are volume-averaged
- the CO sensor goes over range above 1000 ppm, and has offsets
- the readings accumulate across tests

**This is a lead to verify, not a result.**

- **Pressure rise:** no BASS-II pressure data in PSI. Saffire IV/V: "average vehicle conditions did not rise to unacceptable levels" at up to 10 kW.
- **Crew response:** the Saffire VI alarm at 981 s (NTRS, not PSI).

### Data reality

| Leader | Verdict |
|---|---|
| L1 | Usable only with the fan calibration and interval treatment. |
| L2 | Usable. |
| L3 | Thin in PSI. |
| L4 | Blocked. |
| L5 | Rich. |

## 7. Ranking

**Standalone ranking:** L1 > L5 > L2 > L3 > L4.

**Build:** L1 plus an L3-lite sealed-vessel panel from the same 129 BASS-II rows. **No unlisted direction is clearly better.**

**Top three fixes:**
1. Separate, defined panels for the BASS-II shift and the compensation factor. Never "agreement".
2. Bracketed intervals, flow from the calibration, one panel per geometry and flow direction, with ignition, extinction and blowoff kept separate.
3. On-screen consistency checks: the reconstruction vs the published 13.5% at 8–12 s⁻¹, and the Marcum 1g/µg blowoff check, with the U_b band (18–35 cm/s).

## Sources

- ICES-2025-392 text: https://ntrs.nasa.gov/api/citations/20250002114/downloads/ICES_2025-392-correctedcaptions.pdf.txt
- ESA, Microgravity Science Glovebox: https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/Columbus/Microgravity_Science_Glovebox
- Local: `data/raw/psi_experimental_tables/PSI-25_Experimental table_BASS-II.csv`; the discovery notes.
