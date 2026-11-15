# 03: NASA's stated fire-safety problems and gaps (primary sources)

**Compiled:** 2026-11-14, discovery loop 1(b).
**Method:** every quote below comes from a document that was downloaded and read in full text (NTRS PDFs pulled through the NTRS API, then `pdftotext`). Search snippets were used only to find documents.
**Markers:**
- **[U]** means unverified: seen only in a snippet or secondary source, or the full text was paywalled.
- "NTRS" plus a number means `https://ntrs.nasa.gov/citations/<number>`.

**Attribution rule:** quotes are cited to the *document*, not to a person. The author lists are bibliographic only. Nothing here implies that any named researcher knows about this project.

---

## The 5 sharpest stated needs (quoted)

1. **The 1g screening test may not be conservative in space, and NASA says so in writing.**
   > "The test is quite successful at identifying highly flammable materials; however, the test cannot be assumed to indicate that a material will not burn under those conditions in low gravity."

   Source: *Fire Safety Implications of Preliminary Results from Saffire IV and V*, ICES-2021-266, NTRS 20210011521.

   BASS-II states it as its hypothesis: the upward 1g test "is considered to be the worst-case geometry for flammability of the material on Earth. However, it may not be conservative for flammability in space." (BASS-II Summary Report, NASA/TM-20210011385, §1.1, NTRS 20210011385.)

2. **Partial-g flammability is a named "major gap", and there is no facility to close it.**
   > "A major gap in our understanding of flammability on exploration missions is the flammability in partial-gravity. Many of the fire safety protocols … such as the material screening performed by NASA-STD-6001 Test 1 and shutting off the spacecraft ventilation upon detecting a fire, are questionable or ineffective in partial-gravity. Unfortunately, there is no terrestrial facility in which to conduct these experiments."

   Source: Ruff, Urban, Dietrich, *Spacecraft Fire Safety Technology Development Plan for Exploration Missions*, ICES-2020-173, NTRS 20205000063.

3. **Exploration atmospheres break the material database, and partial-g data won't arrive in time for HLS.**
   > "NASA has data for many materials in a 30% O2 environment, but limited material flammability data above this O2 limit … This results in a required change of materials in … 70% of the assessed subsystems for the 8.2 psia/34% O2 environment."

   > "Essentially all existing test data for flammability of flight materials are from 1-g testing, and consequently, minimal flammability data exists at varying O2 concentrations in partial-gravity environments (O-4) … definitive data will not be available to affect the HLS Program."

   Source: NESC report NESC-RP-20-01610, NASA/TM-20260003925 (May 2026), NTRS 20260003925.

4. **Smoke detection is late, and the toxic gas arrives first.**
   > "a typical alarm threshold was only achieved at 981 seconds. By this time most of the hazardous gas release had occurred."

   Source: *Preliminary Results from the Saffire VI Experiment*, ICES-2024-365, NTRS 20240002981.

   And from a decadal-survey white paper:
   > "the ISS detector failed to alarm for Kapton smoke in half of the tests and for Teflon smoke in two-thirds of the tests."

   Source: Fortenberry et al., *Research Questions and Challenges for Improved Spacecraft Fire Detection*, NASEM BPS Decadal white paper, NTRS 20210022143.

5. **NASA asked, as early as 2001, for partial-g predictions from µg data.**
   > "Very little data is available on combustion behavior in partial gravity yet this information is required for future exploratory missions. There is a need to obtain such data, or possibly appropriate theoretical predictions or scaling analysis, from microgravity data."

   Source: *Research Needs in Fire Safety for the Human Exploration and Utilization of Space: Proceedings and Research Plan*, 2003, NTRS 20030053425, recommendation 5.

   BASS-II adds: "Earthbound flammability tests need a reliable method to account for this extension of flammability in microgravity environments." (NTRS 20210011385, §6.)

**Priority signal:** NASA's *Civil Space Shortfall Ranking* (July 2024) places shortfall **"1520: Fire Safety for Habitation"** at **integrated rank 10 of 187**, just below "1519: Environmental Monitoring for Habitation" at rank 7. Source: https://www.nasa.gov/wp-content/uploads/2024/07/civil-space-shortfall-ranking-july-2024.pdf (the integrated table; the document states there are 187 shortfalls).

---

## 1. Roadmaps, technology gaps and ISS lessons

**Spacecraft Fire Safety Technology Development Plan** (Ruff, Urban, Dietrich, ICES-2020-173, NTRS 20205000063). This is the closest thing to a public NASA fire-safety roadmap. It is maintained by the ECLSS System Capability Leadership Team; the figures are the October 2019 roadmap.

- **Scope expansion:** future missions "will substantially expand this parameter space to include, extended durations, dormancy intervals, increased oxygen concentrations, partial gravity conditions and the presence of surface dust."
- **Roadmap "swim lanes", verbatim:**
  - Material Flammability, Ignition and Fire Growth
  - Partial-Gravity Material Flammability
  - Fire Detection: Validation and Vehicle Scale Transport
  - Fire Detection: Orion
  - Contingency Monitor
  - Post-Fire Cleanup
  - Emergency Breathing Apparatus
  - Fire Suppression
  - Characterization of Li-ion Battery Fires
  - Integrated Testing
- **Terrestrial analogies mislead:** "experience in terrestrial fire safety practices is probably more misleading than it is helpful."
- **Systems coupling:** "there is no simple fire detection and suppression approach that will work for all potential vehicle designs. Instead the specific vehicle must be modeled…"
- **Flammability:** "prior work in low gravity has shown that some materials may be more flammable in low-gravity than in the normal gravity conditions of the test … Further testing, in extended low gravity, of materials that are typically used in spacecraft is necessary to better characterize the reliability of the current flammability standard."
- **Fire growth in complex geometry:** "To date, this issue is entirely unexplored (in low-gravity)." The context is the two-pieces-of-wood kindling effect.
- **Li-ion:** "The full impact of a Li-ion fire on a spacecraft cannot be reliably predicted at this time owing to limited knowledge of the heat and hazardous product release from a burning laptop in low-gravity."
- **Fire history:** "Since the 1960s, of the 10 reported events that resulted in the loss of crew, two events involved fire (both in ground-based testing). On-orbit, there have been 13 fire or near-ignition overheat events of which two were grave." Also: "all of the most serious events were in the presence of enhanced oxygen."

**Saffire objectives paper** (Schoren, Ruff, Urban, 2016, NTRS 20170001636). The experiments address "gaps in spacecraft fire safety knowledge and capabilities identified by NASA's Fire Safety System Maturation Team." Its Table 5 lists the remaining needs:
- growth and end state of realistic fires
- flames in complex geometries and exploration atmospheres
- performance of a prototype Orion/ISS combustion product monitor
- multi-moment detection, to "Demonstrate capability to reject nuisance alarms"
- rate of decay of gas species after a fire
- clean-up rate with a prototype smoke-eater
- "Performance of low-momentum water mist suppression"

It also states its own limit: "a relatively small number of tests will be conducted … A thorough evaluation of these phenomena would require many more samples and range of materials."

**2001 workshop** (NTRS 20030053425). It already identified partial-g as distinct: "At partial gravity levels, the effects of buoyancy, convection, and diffusion can combine to produce unique combustion results." It also notes: "Current NASA standard flammability test techniques do not take smoldering combustion into account."

**[U] NASA Technology Taxonomy TX06 (fire-safety sub-area):** the exact TX06.x wording was not opened. Cite the 2020 roadmap and the 2024 shortfall instead.

---

## 2. NASA-STD-6001B Test 1: what it is and its documented limits

**Text opened:** NASA-STD-(I)-6001B, the *interim* version approved 2008-04-21 (NTRS 20110012152). The final 6001B (2011, Change 2 2016) was not opened; later NASA papers (e.g., NTRS 20150004099) give consistent definitions.

**Purpose (§7.1.1):** "to determine if a material, when exposed to a standard ignition source, will self-extinguish and not transfer burning debris."

**Atmosphere (§7.1.2a):** "Test 1 shall evaluate the candidate material in the worst-case atmosphere to which the material could be exposed." §4.1f defines the worst case as the "most hazardous pressure, temperature, material thickness, and fluid exposure conditions." So Test 1 is **not** fixed at 21% / 14.7 psia.

- **Historical worst case:** "This has historically been 30% O2, 10.2 psia (shuttle pre-EVA atm)" (FM2 presentation, March 2026, NTRS 20260001966).
- **NASA's existing data:** "extensive 1-g data on polymeric materials flammability in 24.1% O2 at 14.7 psia … and 30% O2 at 10.2 psia" (NESC TM-20260003925).

**Specimens and pass criteria:**
- Five specimens, each 300 × 65 mm, mounted vertically and ignited at the bottom.
- Pass if "No specimen material of the five standard-sized specimens burns >15 cm (6 in)" and there is no debris transfer that ignites the paper below.
- "Failure of any one specimen … shall constitute failure of the material."

**MOC (§7.1.4c):** "Maximum Oxygen Concentration: The maximum oxygen concentration at which at least five specimens pass the acceptance criteria of this test." Also: "If the worst-case environment is uncertain, determination of the maximum oxygen concentration is recommended."

- **Method:** Olson, Beeson, Fernandez-Pello (ICES-2014-179, NTRS 20150004099) describe a modified Test 1 in which O2 "is successively reduced to identify the Upward Limiting Oxygen Index (1g ULOI) and the Maximum Oxygen Concentration (1g MOC)." 1g ULOI is defined as the O2 at which a material passes "50% of the time."
- **Validity:** Test 1 "is pass-fail and is only valid at the atmosphere tested."
- **Proposed alternative:** the same paper proposes a statistical alternative (a Poisson model, defining the limit where about 1/3 of samples fail). It also proposes the "Normoxic Upward Limiting Pressure (NULP)" with a safety factor "SF = safety factor to account for enhanced flammability in spacecraft" (SF "on the order of 10 kPa").

**Documented critiques (quoted):**
- **Not conservative in low g:** see Top-5 #1 (Saffire IV/V; BASS-II).
- **Wrong geometry for thick fuels in low g:** "Thick fuel flame growth was found to be dissimilar from that seen in NASA STD 6001 Test 1. This does not invalidate the test but does affect the interpretation of the test results." And: "flames on thick fuels will not grow or spread concurrently in low gravity … instead, spread is more likely to be seen in opposed (downward) spread." (NTRS 20210011521.)
- **Surface structure:** "NASA STD 6001 requires testing with the worst case (usually the thinnest) sample. These results indicate that relatively thin surface structures must be considered." (NTRS 20210011521.)
- **Upward is not always worst in low g:** "An upward-spreading (concurrent-flow) flame on Earth is nearly always more hazardous than a downward-spreading (opposed-flow) flame. ‒ Which configuration is more hazardous in reduced gravity? ‒ Depends on flow speed." (*Results of Large-Scale Spacecraft Flammability Tests*, ICES 2017, NTRS 20170008805.)
- **The opposite surprise (silicone):** Saffire-II silicone sheets that burn upward in 1g (the 0.27 mm sheet was "almost always completely consumed") did **not** spread in µg at 20 cm/s. "More work is needed to understand the differences between the normal and micro-g flammability of silicone." (NTRS 20170008805.) **So µg is not uniformly worse.** This is a key honesty point for any "bound".
- **Ignition, not just spread:** for PMMA rods in BASS-II, "The ignition delay time can be up to almost 10 times longer than the NASA STD–6001 standard igniter on time." (NTRS 20210011385, §6.)

### 1g limit vs microgravity limiting O2 (BASS-II, PMMA rods): the ledger #1 numbers

| Source | 1g comparator | µg result | Notes |
|---|---|---|---|
| ASGSR 2014 poster, *Combustion of Solids in Microgravity: Results from the BASS-II Experiment*, NTRS 20160000593 | "The 1g blowoff for the ¼" rod is at 16% oxygen" | "we obtained steady spreading at 13.6% oxygen in BASS-II" | Poster text continues: "Thus the material has a negative Oxygen Margin of Safety of 2.4% O2, and the normal gravity flammability limits should be de-rated by at least that much." Also: "The minimum in the flammability boundary is at low speed, on the order of diffusive flows." |
| BASS-II Summary Report, NASA/TM-20210011385 (2021), §6.1 (later, refined analysis) | "observed upward flame spread limit of 15.4 percent O2 (in normal gravity with an additional 4-cm/s forced flow (Ref. 23))". Ref. 23 is Hirsch et al. (WSTF). | "The minimum O2 concentration of 13.5 percent O2 at a of 8 to 12 s–1" (a = stretch rate = 3/2 U/r) | Same TM: ambient O2 in the tests "was varied from 13.6 to 22.2 percent". Also: "flames ignited at a higher O2 survived to final O2 concentrations as low as 13.6 percent O2". And: "Below an initial O2 concentration of ~14.5 percent O2, a sustained ignition could not be achieved." |

**Interpretation for the product:**
- The **2014** NASA poster gives 16% vs 13.6% (2.4 points).
- The **2021** TM gives 15.4% vs 13.5% (1.9 points), against a different 1g reference.
- Both should be shown with their sources. Don't merge them.
- The µg minimum sits at stretch 8–12 s⁻¹. The ledger's "u∞ ≈ 1–2.1 cm/s" is **not** stated in either document [U]. Convert from stretch only with the rod radius stated.

The TM also gives the language for the gap:
> "the material remains flammable under the weak ventilation only obtainable in microgravity. This 'Goldilocks' zone of flow is unfortunately typical of spacecraft ventilation flows near surfaces."

The TM proposes a fix: "Extrapolation of the normal-gravity blowoff boundary to zero stretch may be a viable method to estimate this enhanced flammability if a buoyant stretch can be included."

**Other BASS-II limit comparisons (TM-20210011385):**
- **Opposed spread over PMMA rods (§4):** "in microgravity, flame spread was observed at O2 concentrations as low as 17.5 percent, in normal gravity, flame spread was not observed below 19 percent."
- **Opposed-flow rods:** "opposed-flow flame spread was not observed below 16.4 percent O2 at any flow" (§6).
- **The 2020 roadmap's summary:** "Marcum et al. showed that PMMA rods would burn at substantially lower oxygen concentrations in low-gravity than in 1-g" (citing Proc. Combust. Inst. 37, 2019).
- **[U]** Sci. Reports 2017 (Link et al.): µg spread "sustained at lower oxygen concentration (17%) than in normal gravity (18%)". This came from a search snippet only.

---

## 3. Exploration atmospheres

**EAWG history** (Evidence Report, *Risk of Hypobaric Hypoxia from the Exploration Atmosphere*, NTRS 20150021491; also NTRS 20130013505). The 2006 EAWG recommendations, verbatim:
- Launch and transport vehicles should operate at "14.7 psia / 21% O2 and 10.2 psia / 26.5% O2."
- "Lunar and Mars landers should operate at both 10.2 psia / 26.5% O2 and 8.0 psia / 32% O2."
- "Surface spacesuits should operate at 100% O2 and at a pressure range of 3.5 to 8.0 psia."
- "Long-duration lunar and Mars habitats should operate at 8.0 psia / 32% O2 nominally."
- The recommendations assumed a "control box of ± 0.2 psia total pressure and ± 2.0% O2."

The 8/32 point was chosen as "a mildly hypoxic atmosphere with acceptable flammability risk."

**The 2012 change:** "After re-evaluation in 2012, the 8/32 environment was altered to 8.2 psia and 34% O2 to reduce the hypoxic stress." 8.2/34 (inspired O2 pressure 128 mmHg) "is also physiologically equivalent to the staged decompression atmosphere of 10.2 psia / 26.5% O2 (inspired O2 pressure = 127 mmHg) used on 34 different shuttle missions." An HEOMD AA memorandum then "directed programs … to begin the work to enable the updated Exploration Atmosphere of 8.2 psia and 34% O2."

**Current requirement and flammability impact** (NESC TM-20260003925, May 2026):
- "HEO-DM-1006 … specifies that a nominal total cabin pressure of 8.2 psia and O2 greater than or equal to 33.7% is needed for Exploration missions with high-frequency EVA."
- "the maximum O2 concentration could be between 36 and 40%."
- Finding **F-12:** "NASA has limited empirical material flammability data at O2 concentrations higher than 30%, but many ISS materials are unlikely to meet the requirements at higher (32-40%) O2 concentrations." The materials it names include Nomex, Armaflex foam, silicone-fiberglass insulations and duct tape.
- Recommendation **R-6:** "Conduct material development where gaps in available materials exist to meet flammability requirements in high O2 environments."
- Partial g, the key passage: "limited data exists that suggest materials will be more flammable in partial gravity environments, because the gas flow velocities from natural buoyancy are greater than the flow velocities for worst-case combustion."

**Glenn framing** (FM2 presentation, March 2026, NTRS 20260001966):
- "HLS, Lunar habitat and pressurized rover will nominally use 8.2 psia / 34% O2, 66% N2."
- "Control bands are expected to allow up to 37% O2."
- "Humans respond well to constant oxygen partial pressure … Fire responds to total oxygen concentration … Fire risk sets the maximum oxygen boundary."

**The challenge's own text:** "30% or greater, with a corresponding pressure of 10.2 psi or less." See CHALLENGE.md. The NASA sources above say 8.2 psia / ≥33.7–34%, up to 36–40% with control bands. **Show both, with sources.**

---

## 4. LUCI and FM2

**LUCI (Lunar Combustion Investigation)**

Source: Ferkul, Johnston, Kralik, Liao, ASGSR Dec 2025, NTRS 20250010653.

- **Vehicle and launch:** a spinning Blue Origin New Shepard; "it finally launched Feb 4 2025."
- **Gravity simulation:** "A steady vehicle rotation of 11 RPM is established, with an effective radius of rotation of 1.22 m."
- **Duration:** "These are the first-ever, extended-duration (greater than 25 seconds) combustion tests performed in simulated Lunar gravity." The burn lasted "over two and a half minutes."
- **Samples and atmosphere:** SIBAL fabric (5 × 30 cm) and a 4 mm PMMA rod, in air at normal pressure.
- **Hypothesis:** "some materials burning in partial-g are more flammable than on Earth. This has important implications for the current 1-g material screening method used by NASA."
- **Outcome:** "The LUCI scientific objectives were achieved. Material flammability testing at partial-g is feasible using a spinning vehicle."
- **Data:** SIBAL partial-g vs 1g flame-base spread was 0.9 vs 1.5 mm/s. 1g SIBAL extinction "happens ~ 45 seconds sooner than partial-g extinction." PMMA in lunar g: "O2% decreases from 20% to 14.3%."
- **Caveat:** the Coriolis force disturbs the flames.
- **Ledger:** LUCI is not in PSI (consistent with the challenge).

**FM2 (Flammability of Materials on the Moon)**

- **NASA Glenn page:** https://www.nasa.gov/glenn/glenn-expertise-space-exploration/physical-sciences-program/combustion-science/flammability-of-materials-on-the-moon-fm2/. It calls FM2 "the first-ever combustion experiment to be performed on another planetary body." Its objectives:
  - "Verify whether some materials burning in partial-gravity environments may be more flammable compared to 1g."
  - "Provide a bridge between the standard 1g material screening method and actual behavior in reduced gravity."
- **Vehicle and status: conflicting sources.**
  - 2024 poster (NTRS 20240015307): "will be sent to the surface of the Moon on a Commercial Lunar Payload Services (CLPS) lander mission CP-21."
  - LPSC 2026 abstract (NTRS 20260000646): "planned launch date of late 2026."
  - LPSC 2026 presentation v2 (NTRS 20260001966): "Delivered to the Lunar Surface by the SpaceX uncrewed demo." It also reports a re-plan after "BPS management requested that the FM2 experiment increase alignment with NASA's exploration needs."
  - **Launch status as of today is unknown [U].**
- **Current concept (NTRS 20260001966):**
  - "Test a material with an expected Lunar LOC of 24-26%."
  - Four tests at 8.2 psia, starting at 37%, 33%, 29% and 25% O2.
  - Fabric "Synergy Pro 'Navy'", 2 × 20 cm.
  - 14.4 L chamber.
  - Sensors for O2, CO2, CO and humidity.
  - Objective B: "Find flammability limit of 1 material per flight at 8.2 psia upward burning", to validate "Phase 3 testing in support of HLS and NESC program."
- **Physics claim stated by NASA (same deck):** "Numerical and experimental evidence suggests that Lunar gravity is nearly the most flammable condition." And: "Oxygen concentration for flammability reaches a minimum value in the vicinity of g = gMoon (left; model)." And: "Downward flame spread rate peaks in partial-g [Sacksteder; KC-135 experiments]."
- **LPSC abstract (NTRS 20260000646):** "partial-g fire in an extraterrestrial habitat is a real hazard that is expected to be substantially worse than in 0-g and potentially worse than even 1-g." It expects FM2 to "refine understanding of the conditions when the test may not be conservative enough, and likely will lead to an amended test procedure."
- **Ledger #20:** FM2 is on "the SpaceX uncrewed demo" per a March 2026 NASA deck, but an earlier poster says CLPS CP-21. Ferkul is the lead author of the FM2 and LUCI documents, but no document opened says he "leads" them. **Never state who leads; cite the documents.**

---

## 5. Saffire results

**Saffire-I to III** (2016–17; *Results of Large-Scale Spacecraft Flammability Tests*, ICES 2017, NTRS 20170008805; objectives paper NTRS 20170001636)

- **Saffire-I:** SIBAL fabric 40.6 × 94 cm (objectives paper: "approximately 0.94 meters long and 0.4 meters wide"), 20 cm/s flow, 21.7% O2.
  - "Average flame spread rate is 1.8 mm/s; estimated average flame power is 1200 +/- 300 W; Total burn time is 420 s."
  - Opposed spread: 1.3 mm/s.
  - Concurrent flame length plateaued "around 40 mm".
  - Flame-length fluctuation: "about 1.4 Hz before finally becoming more stable at about 90 s", then "around 0.75 Hz".
- **Saffire-II:** "9 samples, each 5 cm x 29 cm", 20 cm/s flow (25 cm/s for one sample), initial O2 22.1%.
  - Ignition was chosen "to mimic the NASA 6001 Test 1 ignition, 736 J applied uniformly for 9.2 s."
  - Silicone: "none of the silicone samples burned."
  - Nomex HT90-40 under a burning PMMA lead-in ("460 + 50 W"): "the fabric was not ignited." The paper adds: "On Earth, it will only burn if the oxygen concentration is increased to around 24 to 25%."
- **Stated gap:** "there remains a substantial gap in our understanding of fire behavior in spacecraft." Also: growth "cannot be expected to scale linearly based on small-scale test data."

**Saffire IV/V** (2020–21, Cygnus; ICES-2021-266, NTRS 20210011521). Samples were 40 cm wide; some tests ran at reduced pressure (≈71–73 kPa per the paper's table).
- "despite having heat release rates up to 10 kW, the average vehicle conditions did not rise to unacceptable levels."
- "Flames were seen to develop to nearly steady lengths in all configurations … This contrasts with upward spread in normal gravity which usually shows continued growth."
- "Once a flame achieved its limiting size, downstream flames were inhibited or extinguished by the oxygen 'shadow' of the upstream flame."
- "Extinguishment of thin charring fuels at increased oxygen cannot be assumed to occur rapidly in quiescent conditions."
- "Overheated materials in quiescent conditions or in low-flow zones in low gravity can produce stratified fuel mixtures that can result in dramatic deflagrations during ignition."
- "a flame was seen to jump a 4.5 cm gap to ignite a previously warmed PMMA surface."
- "one cannot assume simple growth predictions (e.g. t2) as is typically done for normal gravity fires."
- "the best fire prevention strategies may be different from the best extinguishment strategies."

**Saffire VI** (flight launched August 2023; ICES-2024-365, NTRS 20240002981):
- "Practical scale fires ranging from 1.5 to 3.2 kW … the temperature only increased significantly very near to the fire itself."
- CO and CO2 rose, "with the PMMA tests exceeding the 1-hour carbon dioxide limit and the 24-hour carbon monoxide limit."
- Alarm at 981 s; see Top-5 #4.
- "Further work will be needed to extend these results to the partial gravity environment."

---

## 6. Smoke detection: SAME / SAME-R, DAFT, detector issues

- **Origins:** "Given the limited number of spacecraft fires to date, spacecraft fire detection and suppression systems have necessarily been based on terrestrial systems … adapted from terrestrial systems for spacecraft applications without verification of their effectiveness in low-gravity." (NTRS 20205000063.)
- **Shuttle vs ISS:** "the ISS detectors more sensitive to larger particles while the Shuttle detectors were designed to reject larger particles … driven primarily by available technology for terrestrial systems rather than data." (NTRS 20205000063.)
- **Dilution and HEPA filtration:** "the entire vehicle volume must be brought up to the alarm threshold rather than smoke collecting in a thin layer at the ceiling." Also: "The net result is accumulation of hazardous compounds while alarm triggering is delayed." (NTRS 20205000063; Urban et al. 2016, *Fire Detection Tradeoffs as a Function of Vehicle Parameters*, NTRS 20170000248.)
- **SAME results** (NASA SAME summary, https://www.nasa.gov/wp-content/uploads/2025/07/smoke-aerosol-measurement-experiment-same.pdf):
  - 30 samples of 5 materials: Teflon, Kapton, silicone rubber, cellulose and dibutyl-phthalate.
  - "arithmetic mean diameters are all in the 100 to 200 nanometer (nm) range."
  - For silicone, "although the AMD for silicone rubber is 227 nm, almost half the particle mass is larger than 1000 nm."
  - "the primary target for detection is the pre-fire heating products and not the soot and ash."
  - Exploration needs "increased reliability of fire detection systems in addition to robust false alarm resistance."
- **Detector failures, nuisance alarms and gravity effect** (white paper, NTRS 20210022143):
  - Kapton/Teflon non-alarms; see Top-5 #4.
  - "when ISS crew members vacuum the cabin, they typically disable the smoke detectors to prevent suspended dust from causing alarms."
  - Gravity effect: "smoke particles generated in microgravity were larger compared to those generated in ground experiments below an air flow threshold of 8.1 cm s-1, with the most significant size and morphology differences observed during no-flow tests."
  - Lunar g: "In lunar gravity, the dependence of smoke particle size on air flow remains unclear."
  - Detector placement in a lunar cabin "must be evaluated through further research."
  - Exploration atmosphere: "material flammability limits are not expected to meet current requirements under elevated O2 (34%) and reduced pressure conditions (8.2 psi)."
- **No reference fires** (NTRS 20205000063): "Owing to the limited experience with spacecraft fires, no such database exists." The proposal: "a set of transfer standards could be developed that manufacturers could use to validate their system performance."
- **No common detector:** "There is no common fire detector used on existing spacecraft." (NTRS 20205000063.)
- **[U] SAME-R and DAFT/DAFT-2 results:** not opened in this pass. The challenge confirms that the SAME instrument was reused for dust in DAFT.
- **Artemis II alarm:** quote the challenge only (the commander's quote). No cause is given anywhere opened.

---

## 7. FLEX, suppression, post-fire cleanup and toxicity

**FLEX** (Nayagam, Dietrich, Williams, JASMAC-33, Oct 2021, NTRS 20210022617):
- Methanol LOI: "The limiting oxygen index (LOI) ~ 12-13% oxygen at atmospheric pressure." The ranges tested were 13–30% O2, 5–75% CO2 and 5–45% He.
- Cool flames: "A new phenomenon where a hot flame extinction leads to a low-temperature, 'cool-flame' burning in microgravity has been observed for the first time."
- Fire safety: "These cool flames produce partially oxidized fuel and potentially re-ignite to hot flames posing fire safety concerns in spacecraft environments."
- Model gap: "Existing, widely-used detailed chemical kinetic models do not accurately predict the 2nd stage cool flame extinction (and warm flame) and need further improvement." On the simplified model: "dodecane extinction diameters are over predicted appreciably."
- FLEX-1250 (n-dodecane, air, 1 atm, D0 = 4 mm): "De,HF = 3.55 mm … De,CF = 0.40 mm."
- FLEX-1256 (3 atm): warm flames; "Oscillatory extinction observed for the first time."
- Cool flame temperature from theory: "~ 800K".

**FLEX detailed results** (NASA/TP-2015-216046, NTRS 20150023456):
- Objective: "A principle objective was to determine the limiting oxygen index (LOI) … This objective reflected the FLEX focus on investigating fire safety in spacecraft."
- "Observed LOI values for these fuels appear to be slightly lower than initially expected."
- CO2-dilution tests ran until quasi-steady burning stopped, which "represented the minimum carbon dioxide mole fraction required to extinguish or prevent the spread of a flame." The tests used 1.0 atm / 21% O2 and 0.70 atm / 30% O2, i.e., ISS nominal and EVA pre-breathe.
- **[U]** CO2-diluted LOI ≈ 0.14 (methanol) and 0.17 (heptane), from Dietrich et al. 2014, Microgravity Sci. Technol., DOI 10.1007/s12217-014-9372-2. This is paywalled and was seen only in a snippet.

**Suppression needs:**
- **Pressure and O2 limits** (NESC TM-20260003925): "The ISS water-mist and MPCV water-spray PFEs are certified for use in a 10.2 psia and 30% O2 environment." Finding F-20: "Increased O2 concentrations could reduce all PFE abilities to extinguish fire."
- **Water spray** (2020 roadmap, NTRS 20205000063): "a water spray portable fire extinguisher is being developed for use in Orion." Suitability for Gateway/HLS "will depend on multiple factors." Also: "As partial gravity mission are considered, the requirements will change further." And: "further technology validation testing is needed to examine new suppression concepts."
- **Ventilation shutdown** may be "questionable or ineffective in partial-gravity" (Top-5 #2).
- **Saffire IV/V:** "reducing air flow to a small value rather than quiescent conditions may be useful to disperse fuel vapor and help cool the material to enable extinction."

**Post-fire cleanup, toxicity and monitoring** (NTRS 20205000063):
- HF/HCl/HCN quantities were estimated; "HF HCl transport in a spacecraft needs further study to understand the level of adsorption to spacecraft materials."
- "Further work is needed with other spacecraft compounds and fire sources to fully characterize the compounds that should be monitored."
- The Orion Smoke Eater Filter (OSEF) and the Anomaly Gas Analyzer are in development.
- "Proper design of such systems will require improved prediction of the possible level of contamination of the spacecraft in a post-fire environment."
- NESC: "The OSEF has not been tested or certified for 8.2 psia (F-12)."

---

## 8. Partial-gravity flammability evidence (drop tower, centrifuge, parabolic flight)

**Downward (opposed) spread, KC-135, 0.05–0.6 g** (Sacksteder & T'ien 1993, NTRS 19930040901, abstract): "Downward burning flammability and flame spread rates are shown to be enhanced by reductions in gravitational acceleration. These data have fire safety implications for the planning of lunar and Martian outposts."

**Upward spread, KC-135, 0.1 / 0.16 / 0.38 g at 0.2–0.4 atm** (Feier et al. 2001, NTRS 20010059376): "Observed steady flame propagation speeds and pyrolysis lengths were approximately proportional to the gravity level." So for upward spread the trend is **monotone** in g. Non-monotone behaviour is reported for downward spread and for the O2 limit, not for every metric.

**Extended flammability zone near lunar g** (2020 roadmap, NTRS 20205000063):
> "Both of these studies observed an extended flammability zone where materials were flammable at lower oxygen concentrations at partial gravity conditions near lunar gravity levels compared to both normal gravity and microgravity conditions. These results suggest that flammability limits determined in normal gravity may not be conservative however, the data set collected to date is very limited."

The studies cited are aircraft (Sacksteder & T'ien 1994) and the GRC 5.2 s drop tower centrifuge (Ferkul & Olson 2011, J. Thermophys. Heat Transfer 25(3)).

**NASA decks (NTRS 20260001966):**
- "Lunar gravity is nearly the most flammable condition."
- The O2 limit minimum "in the vicinity of g = gMoon (model)", referencing a T'ien 1986 flammability-boundary figure.
- Downward spread "peaks in partial-g".
- Centrifuge drop tests on PMMA rods: Olson et al., *Partial gravity flammability of cast PMMA rods in concurrent axial stagnation flow*, Fire Safety Journal 150 (2024) 104267. The paper itself was not opened [U]; the slide says "Drop tower limits experiment time to ~5 s."
- Parabolic flight, 5 cm SIBAL, lunar g, 21% O2, 1 atm: "Steady, downward spread occurs for the entire 20-sec test time." The flame base spread rate in air was 0.086 cm/s (aircraft) and 0.11 cm/s (centrifuge drop).

**FM2 poster (NTRS 20240015307):**
- "Lunar gravity has been found to increase the limits of flammability for some materials compared to Earth gravity, presenting a goldilocks zone of reduced convective heat loss, while generating enough buoyant flow to replenish fresh oxygen."
- "SIBAL fabric has been found to only burn downward in air in lunar gravity (via Lunar gravity centrifuge and parabolic flight) where on Earth's gravity it extinguishes immediately after ignition."

**Nomex for FM2** (NTRS 20250010975): drop-tower and centrifuge experiments "show significant differences in the burning characteristics between 1-g with and without a concurrent flow, microgravity with a concurrent flow, and in Lunar gravity with no forced flow."

**Facility limits** (NTRS 20260000646): "5 s for drop tower and ~25 s for aircraft". ISS centrifuges have "small radii of rotation producing appreciable Coriolis effects."

**Bottom line on the ledger #16 / #33 hypothesis.** NASA documents **do** state possible non-monotone behaviour: a lower O2 limit near lunar g than at both 1g and *quiescent* 0g. The evidence is limited (thin fuels, short durations, models), and NASA says so ("the data set collected to date is very limited").

Important nuance for any bound: µg *with low forced flow* (BASS-II) can also beat 1g. "0g" in these comparisons often means *quiescent* 0g. The product must label which 0g it means.

---

## CLAIMS_LEDGER items checked in this pass

| # | Verdict | Source and quote |
|---|---|---|
| 1 | **VERIFIED (source wording), with a later refinement** | NTRS 20160000593 (ASGSR 2014 poster): "The 1g blowoff for the ¼" rod is at 16% oxygen, whereas we obtained steady spreading at 13.6% oxygen in BASS-II." The later TM-20210011385 gives a µg minimum of 13.5% at a = 8–12 s⁻¹ vs a 1g upward limit of 15.4% (with 4 cm/s forced flow). The **flow "1–2.1 cm/s" is not stated** in either [U]. |
| 2 | **REFUTED as worded** | 6001B §7.1.2a: worst-case atmosphere. Test 1 "is pass-fail and is only valid at the atmosphere tested" (NTRS 20150004099). MOC = "maximum oxygen concentration at which at least five specimens pass" (§7.1.4c). |
| 3 | **Source wording exists; still REFRAME** | The poster itself says "negative Oxygen Margin of Safety of 2.4% O2". Quote it with attribution, and show the TM's 1.9-point version beside it. |
| 4 | **SUSPECT, likely a misread** | No CO yield of 0.14 or 0.013 g/g in the BASS-II TM or the CSA-CP paper (NTRS 20150019858). The values **0.144** and **0.013** appear in BASS-II TM Table 5.1 as **flame spread rates in mm/s** (tests M16 and M18). Cut. |
| 5 | **REFUTED** | 6001B: "worst-case atmosphere". Historically "30% O2, 10.2 psia (shuttle pre-EVA atm)" (NTRS 20260001966). |
| 6 | **VERIFIED (34% / 8.2 psia)** | NTRS 20150021491: "altered to 8.2 psia and 34% O2", with 10.2/26.5 as its physiological equivalent. NESC: HEO-DM-1006 requires "8.2 psia and O2 greater than or equal to 33.7%", with a maximum of up to 36–40%. Mars habitat atmosphere: still "assumed". |
| 7 | **Partly VERIFIED** | FLEX-1250 n-dodecane/air/1 atm/D0 = 4 mm: "De,HF = 3.55 mm … De,CF = 0.40 mm" (NTRS 20210022617). The 700–840 K and 1970 K values are **not found** [U]; the deck gives "~800K" from theory. |
| 8 | **REFUTED for BASS-II** | BASS-II PMMA-rod pre-quenching oscillations are "at 1.1 Hz" (TM §6). Saffire-I fluctuated at 1.4 Hz, then about 0.75 Hz. The FLEX 0.4 Hz figure was not found [U]. |
| 9 | **REFRAME** | The exact quoted wording is not in NTRS 20210022617. Actual text: "Existing, widely-used detailed chemical kinetic models do not accurately predict the 2nd stage cool flame extinction (and warm flame) and need further improvement." Separately, for the *simplified* model: "dodecane extinction diameters are over predicted appreciably." |
| 11 | **VERIFIED** | NTRS 20170001636: "Saffire-II has a sample card that contains 9 samples, each 5 cm x 29 cm." |
| 16 / 33 | **Supported as a NASA-stated hypothesis with limited evidence** | NTRS 20205000063: "extended flammability zone … near lunar gravity levels compared to both normal gravity and microgravity." NTRS 20260001966: "Lunar gravity is nearly the most flammable condition." Keep it as "NASA-reported possibility". |
| 17 | **VERIFIED (with conditions)** | NTRS 20210022143: µg smoke particles were "larger … below an air flow threshold of 8.1 cm s-1" (SAME, oxidative pyrolysis smoke). |
| 20 | **Partly resolved** | FM2 is "Delivered to the Lunar Surface by the SpaceX uncrewed demo" (NTRS 20260001966, March 2026). The earlier poster says CLPS CP-21. Who leads it is not stated; don't claim it. |
| 23 | **REFRAME** | Saffire-I: "approximately 0.94 meters long and 0.4 meters wide" (40.6 × 94 cm), not 0.4 × 1.0 m. |
| 25 / 26 | **Partly VERIFIED** | NTRS 20170009141 (BRE, 5.2 s drop tower, not ISS): "two burner diameters, 25 mm and 50 mm … methane and ethylene … The effect of the ambient pressure and oxygen concentration on the heat of gasification are also examined." Whether L_g "varies" is not stated in the abstract [U]. |

---

## What this means for choosing a direction (notes for the strategist, not decisions)

- **Data and status:** NASA's own documents name the gap that R1 targets: partial-g flammability, Test 1 conservatism, and exploration-atmosphere material data above 30% O2. The FM2 re-plan is explicitly aimed at "the HLS and NESC material flammability effort". PSI has no partial-g data. LUCI data exists only in slides.
- **The honest bound has three regimes, not two:**
  - 1g (buoyant, upward Test 1)
  - µg with low forced flow (BASS-II, the "Goldilocks zone")
  - partial g (NASA: possibly the worst)

  Silicone in Saffire-II shows that µg can also be *less* flammable. Any bound must allow both signs.
- **Detection and toxicity are underserved, with quotable numbers:**
  - The 981 s alarm.
  - Kapton/Teflon non-alarms.
  - Dust and vacuuming false alarms.
  - CO/CO2 exceeding the 1-h and 24-h limits.
- **"Ranking" hooks NASA itself uses:**
  - the Civil Space Shortfall rank 10
  - the roadmap swim lanes
  - the NESC findings F-12, F-20 and O-4

## Sources opened (local text copies in the session scratchpad)

**NTRS records** (`https://ntrs.nasa.gov/citations/<id>`):
- 20205000063
- 20210011521
- 20240002981
- 20170008805
- 20170001636
- 20210011385
- 20160000593
- 20150004099
- 20110012152
- 20150021491
- 20130013505
- 20260003925
- 20250010653
- 20260001966
- 20260000646
- 20240015307
- 20250010975
- 20210022143
- 20170000248
- 20210022617
- 20150023456
- 20030053425
- 19930040901
- 20010059376
- 20040053567
- 20170009141

**Other sources:**
- NASA Civil Space Shortfall Ranking, July 2024 (nasa.gov PDF)
- NASA SAME summary PDF (nasa.gov)
- NASA Glenn FM2 page
