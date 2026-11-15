# 03 · Earth transfer: where microgravity combustion results matter on the ground

**Loop 1, agent (e).** Researched 2026-11-14. Every statement below was checked against a page I actually opened: NASA Spinoff, NTRS, an AIAA paper PDF, VdS, ASTM store pages, Europe PMC, NIOSH/CDC, a USDA Forest Service record and NASA.gov. Short quotes are verbatim. **[U]** marks anything I saw only in a search snippet or secondary source and did not confirm on a primary page. No numbers are invented. Where I couldn't find a value, I say so.

**The brief's own words** (`docs/CHALLENGE.md`): *"Your dashboard could also address potential applications of the PSI data to fire safety on Earth. Fine-water-mist extinguishers … smoke detection and firefighter gear, including protective clothing and air tanks."* The Earth angle is optional, and it is phrased as **applications of the PSI data**. That distinction matters most below. Most famous NASA fire spinoffs are hardware transfers. They do not come from PSI combustion science.

---

## 0. Verdict up front

| # | Transfer | What actually transfers | Is it in PSI? | Strength of scientific link | Dashboard value |
|---|---|---|---|---|---|
| 1 | **SAME / SAME-2 → smoke-vs-dust nuisance-alarm rejection** (mines, dusty industry, data centres) | Measured particle-size distributions of pre-fire smoke, plus the multi-moment detection argument | **Yes** (SAME, SAME-R, DAFT) | **STRONG** | **Best Earth card.** It goes straight from PSI data to a real terrestrial pain point. |
| 2 | **SPICE / smoke points → fuel sooting, flame radiation, jet-fuel spec** | Laminar smoke point as a fuel property. It correlates with turbulent-fire radiant fraction (FM/NIST) and is a jet-fuel spec (ASTM D1322). | **Yes** (SPICE, plus soot in ACME Flame Design and s-Flame) | **STRONG** (as fundamental property data) | Good. "This number is also a terrestrial standard quantity." |
| 3 | **FLEX / FLEX-2 / CFI → cool flames, low-temperature chemistry, inert-gas suppression** | Diluent-limited extinction (CO2, He), LOI of droplets, cool-flame burning and kinetic-model validation data | **Yes** | **STRONG for kinetics validation; MODERATE for suppression; WEAK for "better car engines"** (the HCCI link is aspirational press language) | Good, with honest framing |
| 4 | **BASS-II / Saffire / BRE → "flammability limits depend on flow and test conditions"** (hypoxic oxygen-reduction rooms, ASTM E84-type tests) | A conceptual lesson, not a number: limiting O2 depends on flow, geometry and scale. Industry is arguing about exactly this for oxygen-reduction systems. | **Yes** | **WEAK as a direct transfer; STRONG as a methodological lesson** | Medium. An "interpretation" card, never a design value. |
| 5 | **Wildfire** | Microgravity removes buoyancy, the mechanism wildfire science says controls spread. That makes µg a control experiment, not a wildfire analogue. | Partly (BASS-II opposed/concurrent spread; the NSF/ISS NL wildfire-motivated project isn't confirmed in PSI) | **WEAK** (direct) / **MODERATE** (as a "buoyancy-off" reference case) | Low to medium. Easy to overclaim. |
| 6 | **Fine water mist** | ISS extinguisher hardware (valve spinoff). STS-107 MIST premixed-flame/mist data. | **No** (ISS extinguisher = hardware; MIST flew on the Shuttle. Check whether PSI has any mist data; SoFIE's "MIST" insert is a different thing, see §3.) | **WEAK** link to PSI data. The hardware story is real. | Context card only |
| 7 | **Firefighter air tanks and protective clothing** | 1970s–80s spacesuit and pressure-vessel/materials engineering | **No** | **None** (with respect to combustion data) | Context or credits only. Do not present it as a PSI application. |

**Bottom line for discovery:** if the product does an Earth angle, lead with **#1 (SAME → nuisance alarms)** and **#2 (smoke point → radiation/soot)**, because those are where *PSI measurements themselves* carry over. Use #3 and #4 as interpretation layers. Treat #6 and #7 as a "NASA fire tech on Earth" sidebar that is explicitly labelled as not coming from PSI data.

---

## 1. Smoke vs dust detection: mines, dusty industry, data centres. STRONG

### 1a. The 1970s spinoff named in the brief (hardware heritage)
NASA Spinoff, **"Fire Detector"**, originally published 1978. https://spinoff.nasa.gov/node/9407
- "the Brunswick Incipient Fire Detector, originally used in space shuttle orbiters, can discriminate" … "between combustion particles and extraneous matters such as dust."
- "This gives an important advantage; it is less susceptible to false alarms."
- "For large area applications such as mines, any number of sensors can be linked to a central processor/display unit"

### 1b. The PSI science behind it: SAME / SAME-2 (this is the real transfer)
Urban, Ruff, Greenberg, Fischer, Meyer, Mulholland, Yuan, Bryg, Cleary, Yang, **"Particle Morphology and Size Results from the Smoke Aerosol Measurement Experiment-2"**, AIAA 2012-3536 (42nd ICES). PDF via NTRS 20130000422: https://ntrs.nasa.gov/api/citations/20130000422/downloads/20130000422.pdf. I extracted the text and read it.
- Why the space data were needed: "there is no corresponding data set for spacecraft fires and consequently the fire detectors in current spacecraft were developed based upon terrestrial designs."
- Target: "the primary target for detection is the pyrolysis products and not the soot." This is early, pre-flaming detection, which is also what a mine or data centre wants.
- Shuttle vs ISS detectors: shuttle detectors were "based upon ionization fire detector technology … and used an inertial separator designed to eliminate particles larger than 1-2 micrometers". ISS detectors "use near-IR forward scattering, rendering them most sensitive to particles larger than a micrometer".
- Sizes: "Overall the majority of the average smoke particle sizes were found to be in the 200 nm to 400 nm range with the quiescent cases producing some cases with substantially larger particles." Also: "The zero flow conditions produced smoke particles that were 2 to 3 times larger than those produced at the nominal 8 cm/s flow rate."
- **The nuisance-alarm argument, verbatim:** "to have a system that would have the signal gain sensitive enough to trigger an alarm for the lower signal from small particles such as Teflon and Kapton without excessive nuisance alarms from large dust particles is difficult without some level of particle size discrimination."
- On the MPASS two-moment sensor: it "has the ability to discern the difference between a strong signal from a high smoke concentration and a strong signal from a lower concentration of very large dust particles, a feature which can minimize false smoke detector alarms."
- Conclusion: "detection methods that can measure more than one moment of the size distribution may show more successful detection and false alarm rejection than single moment detectors."
- Test envelope (for the dashboard's "conditions" panel): five materials ("Teflon, Kapton, cotton, silicone rubber and Pyrell"), heated below ignition, flow "from quiescent to 8 cm/s", smoke aging "from 11 to 1800 s".

NASA/JPL feature, **"Smoke particles are not all the 'SAME'"** (Phys.org, 5 Jan 2012), https://phys.org/news/2012-01-particles.html. MPASS developer P. Greenberg (NASA Glenn): "So you could eventually develop the logic that could tell the difference between smoke and dust." The article itself (not a named person) suggests portable sensors for first responders.

**DAFT** (brief: the SAME instrument "was instead used to detect dust"). I confirmed only from NTRS/search context that DAFT was a risk-reduction test of the P-Trak counter for SAME. I did not open a DAFT results paper or find ISS background counts **[U]**.

### 1c. The terrestrial pain is real and documented
- NIOSH (Edwards, Franks, Friel, Lazzara, Opferman), **"Underground Fire Detection and Nuisance Alarm Discrimination"** (Coal Age, 2000/2001), https://stacks.cdc.gov/view/cdc/220456. The abstract says the program "demonstrated the advantage of multiple fire sensors for early fire detection". It says a smoke + CO + MOS sensor combination can separate nuisance sources (diesel engines, acetylene torches) from real fire products, that rock dust makes sensor problems worse, and that a neural network was developed to discriminate nuisance alarms.
- A NIOSH lab study of a prototype ionization + optical-scattering detector "to reduce/eliminate nuisance alarms due to the presence of airborne dusts or diesel exhaust particles" appeared in search; its PDF link returned 404 **[U]**.
- Data centres and clean rooms: I found no primary source in this pass quantifying nuisance-alarm rates there **[U]**. Don't claim numbers.

**Why the link is strong:** the physics is gravity-independent at the detector. Smoke and dust differ in particle size distribution, and single-moment sensors confuse "many small" with "few large". SAME supplies *measured* size distributions of incipient smoke from real polymers, plus a flight-demonstrated two-moment discrimination method. The microgravity part (longer residence and aging, larger agglomerates at zero flow) widens the range of distributions a detector must handle. That carries over to Earth wherever transport is slow and diffusive (still air, aspirated sampling lines). **Caveat:** that analogy is my inference, not the paper's claim. Label it as interpretation.

**Dashboard surfacing:** an "Earth lens" on the SAME card. Plot measured count-mean / mass-mean diameters per material and flow against the sensitivity bands of ionization (sub-µm) vs forward-scatter (>1 µm) detectors, both as quoted from the paper. Then add an AI-generated "terrestrial relevance" note that cites the mine nuisance-alarm literature. That gives a *rank* signal (SAME-2 ranks #1 for detection insight) plus an *interpret* layer.

---

## 2. Soot, smoke points, flame radiation and emissions (SPICE, Flame Design). STRONG as property data

### 2a. What SPICE measured
- DeBold (2012, UMD thesis), https://drum.lib.umd.edu/items/8f83b34a-3a69-45d6-9aef-26aa04bcef43 (abstract): "Nonbuoyant laminar jet diffusion flames in coflowing air were observed aboard the International Space Station"; "Sooting propensity was observed to rank according to methane < ethane < ethylene < propane"; "This agrees with past normal gravity measurements except for the exchanged positions of ethylene and propane."; "This is the first time a laminar smoke point has been observed for methane at atmospheric pressure."
- The scaling exponents seen in search (length ∝ d^-0.67 · u^0.27; 57 new and 112 total smoke points) were not confirmed on the abstract page I opened **[U]**.

### 2b. Why smoke point matters on Earth (primary sources)
- **ASTM D1322 (jet fuel / kerosene smoke point)**, https://store.astm.org/d1322-24.html, §5.2: "The smoke point is quantitatively related to the potential radiant heat transfer from the combustion products of the fuel." It continues: "Because radiant heat transfer exerts a strong influence on the metal temperature of combustor liners … the smoke point provides a basis for correlation of fuel characteristics with the life of these components."
- **Fire radiation (FM / NIST):** Orloff, de Ris, Delichatsios, *Radiation From Buoyant Turbulent Diffusion Flames*, FMRC technical report, 1991, NIST grant. https://firedoc.nist.gov/article/MXcyXYQBWEcjUZEYtbhM: "The relationship between the radiant fraction, xr, of the total heat release rate from buoyant turbulent diffusion flames" … "and a fuel's laminar flame smoke point is refined and extended". Validity: "The present correlation does not apply for S<12 because of the increased importance of gaseous radiation". The smoke point therefore feeds terrestrial fire-radiation estimates. Smoke-point-based soot subgrid models in LES also appeared in search **[U, not opened]**.
- **Health and climate (Flame Design):** WashU, 9 May 2019, https://source.washu.edu/2019/05/flame-design-in-space-may-lead-to-soot-free-fire/. Axelbaum: "Soot, number one, is a pollutant." The article says soot is "the second-greatest contributor to atmospheric warming, next to carbon dioxide" (press framing; cite as the article's claim). It does not mention oxy-combustion. A NASA ACME slide naming "optimization of O2-enriched combustion" was seen only in a snippet **[U]**.
- NASA.gov, *Studying Combustion and Fire Safety* (26 Dec 2023), https://www.nasa.gov/missions/station/iss-research/studying-combustion-and-fire-safety/: Flame Design results "may help create more efficient and less polluting designs for burning fuel." ACME studies "examine fuel efficiency and pollutant production in combustion on Earth."

**Why the link is strong:** removing buoyancy lets residence time and flame structure be varied independently (the stated rationale for Flame Design and SPICE). That makes the measurements cleaner tests of soot-inception models, and those same models are used for Earth combustors and fire radiation. **The honest limit:** µg smoke-point *lengths* differ from 1g values. What transfers is the *model validation* and the fuel *ranking*, not the µg number plugged into ASTM D1322.

**Dashboard surfacing:** tag SPICE and Flame Design with "Earth uses: soot models, fire radiant fraction (FM correlation), jet-fuel smoke-point spec". Show the µg sooting-propensity ranking next to the 1g ranking, with the documented swap (ethylene/propane) as an "interpretation" callout.

---

## 3. Cool flames, low-temperature chemistry, diluent suppression (FLEX, FLEX-2, CFI). STRONG for kinetics, MODERATE for suppression

- **Cool flames exist and persist after the hot flame goes out:** Nayagam, Dietrich, Hicks, Williams, *Cool-flame Extinction During N-Alkane Droplet Combustion in Microgravity*, 2014 Central States meeting, NTRS 20140006750, https://ntrs.nasa.gov/citations/20140006750: "Large n-alkane droplets can continue to burn quasi-steadily following radiative extinction". The cool-flame extinction diameters "follow a trend reminiscent of the ignition delay times observed in previous studies". **That last link is the bridge to engines and autoignition chemistry.**
- **Engine framing is aspirational:** UC San Diego via ScienceDaily (28 Jul 2014), https://www.sciencedaily.com/releases/2014/07/140728141600.htm: "A better understanding of the cool flames' chemistry could help improve internal combustion engines in cars" … "by developing homogenous-charge compression ignition." That is article narration, not a demonstrated result. NASA.gov (2023) says cool-flame research "could lead to the development of more-efficient, less-polluting vehicles" and that FLEX-2 could "increase fuel efficiency for engines using liquid fuel on Earth". **Rate: WEAK as an engine claim; keep it to "provides validation data for low-temperature kinetics".**
- **Diluent suppression (Earth tie: inert-gas and clean-agent systems):** Nayagam, Dietrich, Hicks, Williams, *Methanol Droplet Combustion in Oxygen-Inert Environments in Microgravity*, 8th US National Combustion Meeting 2013, NTRS 20130014061, https://ntrs.nasa.gov/citations/20130014061: "The experiments also show that the limiting oxygen index for methanol in these diluent gases" is around 12–13% O2 by volume (tests in O2/N2/CO2 and O2/N2/He at 0.7 and 1 atm, diluent 0–70%). The heptane LOI 0.15 and methanol 0.12 in O2/N2 (Dietrich et al., Microgravity Sci. Tech. 2014) were seen only in snippets **[U]**.
- **Fire-safety tie (process industry):** ASTM E659, https://store.astm.org/e0659-15r23.html, scope: "determination of hot- and cool-flame autoignition temperatures of a liquid chemical"; §5.2: "These temperatures can be expected to vary with the test pressure and oxygen concentration." Cool-flame chemistry is therefore already a terrestrial *safety-test* quantity. FLEX and CFI give buoyancy-free cool-flame data. The transfer is to kinetic models, not to E659 values directly.
- Claims ledger #9 (the NTRS 20210022617 "kinetic models over-predict extinction diameters" quote): I opened the record. It is a JASMAC-33 presentation with **no abstract on the page**, so the quote is **still unverified**. Don't use it.

**Dashboard surfacing:** a "low-temperature chemistry" facet across FLEX, FLEX-2, CFI and CFI-G. Earth tags: autoignition safety (E659 concept), surrogate-fuel kinetic validation, inert-gas suppression (CO2 vs He diluent effectiveness). The AI layer should *refuse* to state engine-efficiency gains.

---

## 4. Building codes, material flammability, hypoxic (O2-reduced) rooms. WEAK direct, STRONG methodological

### 4a. Microgravity shows limiting O2 is not a material constant
- Link, Huang, Fernandez-Pello, Olson, Ferkul, *The Effect of Gravity on Flame Spread over PMMA Cylinders*, Sci. Rep. 2018, DOI 10.1038/s41598-017-18398-4. Abstract retrieved via the Europe PMC API: "as the opposed flow velocity is increased, the flame spread rate first increases, and then decreases, different from that on Earth." Also: "flame spread in microgravity could be faster and sustained at lower oxygen concentration (17%) than in normal gravity (18%)." Test range: "low-flow velocities ranging from 0.4 to 8 cm/s and oxygen concentrations from 15% to 21%."
- Ferkul et al., *Combustion of Solids in Microgravity: Results from the BASS-II Experiment* (2014), NTRS 20160000593, https://ntrs.nasa.gov/citations/20160000593: "The flames are quite sensitive to air flow speed in the range 0 to 5 cm/s"; "They can be sustained at very low flow speeds of less than 1 cm/s, when they become dim blue and stable"; "they can flare up quickly with a sudden increase in air flow speed."
- Beeson and Hirsch, *Improved Test Method to Determine Flammability of Aerospace Materials* (NIST-hosted PDF, ~2003), https://www.nist.gov/document/r0200470pdf (text extracted): NASA-STD-6001 Test 1 "provides conservative results by sustaining flaming combustion in less severe environments than those in which extinguishment occurs in **quiescent** microgravity environments". They also note that the pass/fail logic "does not allow a precise quantitative comparison". **Note the word "quiescent".** The BASS-II and Sci. Rep. results are for *low forced flow*, where µg can be worse. Both statements are true for their own conditions, and the dashboard must keep that distinction.
- Thomsen, Fernandez-Pello, Huang, Olson, Ferkul, *Buoyancy Effect on Downward Flame Spread Over PMMA Cylinders*, Fire Technology 56 (2020), pre-print PDF (text extracted), https://ira.lib.polyu.edu.hk/bitstream/10397/89518/1/43_FT_2020_Buoyancy_Rod.pdf. Spacecraft HVAC flows are "of the order of 100 to 200 mm/s" vs flame-induced buoyant flow "(300 to 600 mm/s)" in 1g. Reduced pressure can partly simulate reduced buoyancy, but the mixed-convection correlation "does not work as well for the microgravity data." **Earth spin:** reduced-pressure fire behaviour (high-altitude sites, aircraft) shares this buoyancy-reduction physics. I found no paper in this pass that makes that link explicitly **[U]**.

### 4b. The terrestrial oxygen-reduction (hypoxic) industry argues about exactly this
- **VdS** (German insurer test body), *Oxygen reduction* (undated page, © 2026), https://vds.de/en/certification/inspection-service/information-innovation/information-news/oxygen-reduction. Ignition limit = "Maximum oxygen concentration in a mixture of a flammable substance with air and nitrogen in which ignition does not occur", determined "under specified test conditions". Test scenarios "of ISO 14520 have proven to be suitable"; oxygen-index-type approaches (ISO 4589-2) "were quickly discarded." After FM Global's large-scale tests there are "repeated discussions about the extent to which the test methods used to date actually cover a corresponding risk." VdS reports that FM uses the **LOC** while VdS uses ignition limits. As the page reports them: FM LOC for cardboard packaging 11.1 vol%, and a residual O2 that can prevent fire development of about 15 vol%. VdS also notes that air supplied directly under the fire ("blowing into the fire") raises local O2.
- EN 16750 (oxygen reduction systems) has a normative Annex A on ignition thresholds, with tests for unfamiliar materials (seen in the DIN table of contents snippet; full text paywalled) **[U on details]**. A CFPA design margin of about 2 points below the ignition limit is from a secondary trade source **[U]**.
- **ASTM E84** (Steiner tunnel), https://store.astm.org/e0084-23.html: "The test is conducted with the specimen in the ceiling position"; it "is intended to provide only comparative measurements of surface flame spread"; it "does not by itself incorporate all factors required for fire-hazard or fire-risk assessment … under actual fire conditions." Microgravity data do not map onto E84 indices. **There is no defensible numeric transfer.**

**Honest rating.** On Earth, buoyancy is always present, so µg limiting-O2 values are **not** design values for hypoxic rooms, and nobody should read them that way. What *does* transfer is the lesson, backed by PSI data: **a limiting-O2 number is only meaningful together with its flow, orientation, geometry, ignition source and scale.** The VdS-vs-FM dispute is a live terrestrial example of that same problem. **Dashboard surfacing:** an "Interpretation" card: *"Why a single O2 limit is never enough: evidence from BASS-II (flow), Sci. Rep. 2018 (17% vs 18%), Beeson & Hirsch (quiescent µg is milder than Test 1), and the terrestrial ORS test-method debate."* No numbers should cross over from space to the Earth room.

**Product constraint spotted:** the ASTM E659 store page states: "Using Artificial Intelligence (AI) on ASTM standards and related intellectual property is prohibited." **The AI layer must not ingest ASTM standard text.** Cite the scope only, as quoted on the public page.

---

## 5. Wildfire. WEAK direct, MODERATE as a buoyancy-off reference

- **Wildfire spread is fundamentally buoyancy-driven.** Finney, Cohen, Forthofer, McAllister, Gollner, Gorham, Saito, Akafuah, Adam, English, *Role of buoyant flame dynamics in wildfire spread*, PNAS 112(32), 2015 (USFS Treesearch record), https://research.fs.usda.gov/treesearch/48668. Flame structure and intermittency "correlate with instabilities induced by the strong buoyancy of the flame zone itself", and "ignition in wildfires is critically dependent upon non-steady flame convection."
  - **Implication:** µg flames are *not* wildfire analogues. They are the **zero-buoyancy control case** that separates forced-flow and diffusive effects from buoyant ones.
- **An explicitly wildfire-motivated ISS project exists:** WPI/NSF/ISS National Lab, 5–6 Oct 2021, https://issnationallab.org/press-releases/worchester-polytech-nsf-funded-research-flame-spread/ and https://www.eurekalert.org/news-releases/930720. PI James Urban (WPI). The work "could someday help researchers better predict the spread of massive, deadly wildfires" and "could contribute to a future 'theory of wildfires'". It uses "a miniature wind tunnel, under a dynamic rate of airflow". **Status: an announcement, with no results on these pages. Not confirmed in PSI.**
- **NASA.gov's 2023 Earth-benefits page does not mention wildfire.** It does say Confined Combustion results "provide guidance for the design of structures, fire safety codes, and response in space and on Earth" (NASA's claim; I did not verify it against data).
- **Smoldering** (ember-like, porous-fuel smoulder): the µg smoulder work (MSC on STS-77/105/108) was Shuttle-era and is likely **not in PSI**. Snippets claim µg smoulder produced "dramatically larger production of combustion products" **[U]**. No ember or spotting microgravity data found.

**Dashboard surfacing:** at most a "wildfire relevance: indirect" tag on BASS-II and Saffire opposed/concurrent spread, with one sentence: "µg removes the buoyancy that drives wildfire spread; useful as a control case for flame-spread models, not as wildfire data." Do **not** build a wildfire feature on PSI data.

---

## 6. Fine water mist. WEAK link to PSI data (the hardware story is real)

- NASA Spinoff 2020, **"Zero-Leak Valve Holds Tight in Demanding Environments"**, https://spinoff.nasa.gov/node/11065: "fine-water-mist fire extinguishers were built to replace the carbon dioxide extinguishers"; "The extinguisher would discharge from any orientation because it didn't rely on gravity"; "Glenn Research Center and ADA Technologies developed a novel design that would work in microgravity." **The Earth spinoff is the valve:** "the same class of zero-leak valve is now stopping leaks in several industries on Earth."
- Colorado School of Mines, https://space.mines.edu/nasa-spinoff-magazine-showcases-mines-water-mist-iss-extinguishers: "The nine water mist fire extinguishers were built to replace the original CO2 fire suppression devices."
- **Science precursor (Shuttle, not ISS):** Abbud-Madrid, McKinnon, Amon, Gokoglu, *The Water-Mist Fire Suppression Experiment (Mist): Preliminary Results From the STS-107 Mission*, NTRS 20040053582, https://ntrs.nasa.gov/citations/20040053582: "Effective flame suppression is observed at progressively higher water loadings and smaller water droplet sizes." Results "will be used to assess the feasibility of using water mists as fire suppressants on Earth and on spacecraft." Claims about MicroCool/Fogco commercial use came from a SpaceNews/SpaceRef snippet **[U]**.
- **Terrestrial standard:** NFPA 750 (description via NZ Building CodeHub), https://codehub.building.govt.nz/resources/nfpa-750-2019: "design, installation, maintenance, and testing requirements for water mist fire protection systems". It says mist works by "displacing oxygen through water vapor," "cooling the flames and reducing radiant heat." A later edition exists (2023, reportedly superseded by 2027) **[U on current edition]**.
- **PSI check needed:** SoFIE's "MIST" insert is the *Material Ignition and Suppression Test*, a solid-fuel ignition/suppression study. It is named in Thomsen et al. 2020 ("SoFIE/MIST experiments"). It is not a water-mist test as far as I can tell **[U]**. If PSI has SoFIE-MIST suppression data, it could anchor a suppression card. Hand to the data-inventory agent.

**Dashboard surfacing:** a "NASA fire tech on Earth" sidebar card (hardware heritage) that says plainly: *"not derived from PSI datasets."*

---

## 7. Firefighter air tanks and protective clothing. NO combustion-data link

- NASA Spinoff, **"Fireman's Air Tanks"** (1976), https://spinoff.nasa.gov/node/9582. JSC + Scott Aviation. As summarised from the page: the backpack weighs 20 lb (13 lb lighter than conventional) for a 30-minute supply, at 4,500 psi, with an aluminium liner wrapped in resin-impregnated glass fibre. (The tool returned a paraphrase; re-quote verbatim before any public use.)
- NASA Spinoff, **"Space Technology for the Fire Department"** (1986), https://spinoff.nasa.gov/node/9518: "lightweight breathing system including face mask, frame, harness and air bottle marketed by Scott Aviation"; "Today every major manufacturer of breathing apparatus incorporates NASA technology in some form."
- NASA Spinoff, **"New Technology for the Fire Attire"** (1982), https://spinoff.nasa.gov/node/9918: Project FIRES (NASA + FEMA U.S. Fire Administration, managed by Marshall). It applied "lightweight, fire-resistant, heat-protective materials" from spacesuits and spacecraft. Data from fourteen municipal fire departments were to inform protective-ensemble standards.

These three spinoff pages are almost certainly the brief's Resources-tab links ("Fireman's Air Tanks", "Fire Detector", "New Technology for the Fire Attire"). The titles match exactly. **Add the URLs to `docs/CHALLENGE.md`** once Rokib confirms them from the Resources tab.

**Dashboard surfacing:** credits or heritage only. Presenting them as "applications of PSI data" would fail Gate 1 (correctness).

---

## 8. What this means for the product (input to candidates)

1. **An "Earth lens" is cheap, on-brief and judge-visible**, but it only earns points if it traces from a *PSI investigation* to a *terrestrial quantity or standard*. The three chains with primary-source backing:
   - **SAME-2 → particle-size distributions → multi-moment detection → mine nuisance alarms** (AIAA 2012-3536 + NIOSH 2000/01).
   - **SPICE → laminar smoke point → turbulent-fire radiant fraction (FMRC/NIST 1991) and jet-fuel spec (ASTM D1322)**.
   - **FLEX → diluent LOI and cool-flame data → kinetic models and inert-gas suppression** (NTRS 20130014061, 20140006750).
2. **The strongest interpretive insight for both Earth and space** is the same one: *limits are conditional on flow, scale and test method*. PSI shows it (BASS-II, Sci. Rep. 2018), Beeson & Hirsch frame it for NASA-STD-6001, and VdS vs FM shows Earth industry fighting over it for hypoxic rooms. It could become a "condition-aware comparison" feature that serves both audiences.
3. **The AI layer needs guardrails:** (a) never turn µg limits into Earth design values; (b) never state engine-efficiency or wildfire-prediction gains; (c) label hardware spinoffs as "not from PSI data"; (d) don't ingest ASTM text (ASTM's stated AI prohibition).
4. **Validation hook:** for the Earth cards, a hand-checkable consistency test is available. The µg sooting-propensity ranking matches the 1g ranking except for one swap (DeBold 2012). The dashboard can show this as an agreement check.

## 9. Open items for other agents
- Data inventory: confirm which of SAME, SAME-R, DAFT, SPICE, Flame Design, FLEX, FLEX-2, CFI, CFI-G, BASS-II, Saffire, SoFIE (incl. MIST) and Confined Combustion have *downloadable numeric data* in PSI.
- Claims ledger: add the Sci. Rep. 2018 "17% vs 18%" (verified via the Europe PMC abstract) under item 1/18 context. Mark #9 as still unverified (no abstract on the NTRS page).
- Retrieve the 2019 ICES paper *Flammability Limits from BASS-II Testing in Microgravity Compared to Normal Gravity Limits* (TTU repository returned 403) **[U]**.
- Re-quote "Fireman's Air Tanks" verbatim before any public use.
