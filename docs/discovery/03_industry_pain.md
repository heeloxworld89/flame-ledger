# 03 · Industry pain: spacecraft materials flammability and fire safety

*Discovery note, Loop 1(c). Written 2026-11-14. Every quote below was opened in the primary source (PDF text extracted, or the page fetched). Search snippets are not used as evidence.*

**Conventions**
- **[V]** means I opened the source and the quote is verbatim.
- **[V-sum]** means the page was read through a fetch summarizer: the wording is reliable, but check it before putting it on screen.
- **[U]** means unverified. Do not state it as fact.
- PDF copies of most sources are in the session scratchpad (not durable). Re-download them from the URLs given.

---

## Sharpest pains (quoted)

**P1. Test 1 is pass/fail and only valid at the atmosphere tested, so a new atmosphere means a new test.**
> "It is pass-fail and is only valid at the atmosphere tested."

Olson (NASA GRC), Beeson (WSTF) and Fernandez-Pello (UCB), *Applying Flammability Limit Probabilities and the Normoxic Upward Limiting Pressure Concept to NASA STD-6001 Test 1*, ICES-2014-179. https://ntrs.nasa.gov/api/citations/20150004099/downloads/20150004099.pdf [V]

> "It just tells us "pass" or "fail" of the material in the environment exposed in the tests (No quantitative information). If environmental conditions (e.g. oxygen concentration) are changed, the tests shall be performed again."
> "Several repetition of the tests are necessary, due to data scattering tendency of upward flame spread. Takes cost and time."
> "Available test apparatus is limited to a few space agencies. Utilization by non-governmental organization is difficult."

Kikuchi et al. (JAXA) with Fujita (Hokkaido), *Current Status of the Investigation on Materials Flammability under Microgravity in "FLARE" Project*, AMS 2018, slide "Motivations of New Approach". https://iss.jaxa.jp/kiboexp/news/images/2018ams_flare.pdf [V]

**P2. The existing data sit at the old atmospheres. Exploration is moving off them.**
> "NASA has data for many materials in a 30% O2 environment, but limited material flammability data above this O2 limit. Further, many commonly used ISS materials are flammable above 30% O2. This results in a required change of materials in 21% of the assessed sub-systems for the 10.2 psia/26.5% O2 environment and 70% of the assessed subsystems for the 8.2 psia/34% O2 environment. … in the majority of cases for the 8.2 psia/34% O2 environment, alternate materials will need to be developed."

NESC, *Impacts of Reduced Pressure Atmospheres on ECLSS Architectures*, NASA/TM-20260003925 (NESC-RP-20-01610), May 2026. Executive summary. https://ntrs.nasa.gov/citations/20260003925 [V]

> "The existing materials flammability database contains mostly data from Space Shuttle testing in oxygen concentration of 30 % by volume and 70.1 kPa total pressure. Thus, unknown fire risks impede selection for the Constellation Program of environments with higher oxygen content at lower total pressures…"
> "The test conditions and its pass/fail test logic do not provide sufficient quantitative materials flammability information for an advanced space exploration program."

Hirsch, Williams, Harper, Beeson (WSTF) and Pedley (JSC), *Oxygen Concentration Flammability Thresholds of Selected Aerospace Materials Considered for the Constellation Program*, NTRS 20070018178 (about 2007; venue [U]). https://ntrs.nasa.gov/api/citations/20070018178/downloads/20070018178.pdf [V]

The same paper argues that determining limits "will also eliminate the need to retest materials if the baseline maximum oxygen concentration is increased at a later date." [V] **This is a 2007 statement of the same pain in P1, and it is still open in 2026 (see P2 NESC and P3).**

**P3. Almost nothing in the commercial catalog passes at the Artemis surface atmosphere.**
> "Recent testing within the agency has revealed the lack of commercial-off-the-shelf (COTS) materials that can meet safety requirements in oxygen-enriched environments."
> "Overall, recent testing revealed very few textiles capable of passing NASA-STD-6001 Test 1 … at 37% O2 and 8.2 psia and even when textiles do pass by themselves, they may not pass in configuration with other textiles…"
> "…commercial development of textiles with high flammability performance beyond 21% O2 is not typically economical due to the limited customer base."

Aly (Bastion), Gao (Amentum), Shaw (NESC) and Walker (JSC; Project Manager, HLS Softgoods and Fire-resistant Textile Development), *Fire-resistant Textile Development for Exploration Vehicles with Enriched-Oxygen Cabin Environments*, ICES-2026-301. https://ntrs.nasa.gov/api/citations/20260003042/downloads/301-ICES_Paper_2026-FR-Textiles_Final_04-13-2026.pdf [V]

**P4. Flammability depends on configuration: a pass on the coupon does not mean a pass in the assembly.**
> "…the memo cautioned that materials may be more flammable in the as-used configuration and care must be taken in interpreting test results." (ICES-2026-301, on the July 2024 memo from the NASA Cross Program Flammability SME [V])

The paper gives an example: a PTFE fabric passed alone at 36% O2 / 8.2 psia, but failed when layered with cotton at 36%, 34% and 32% O2. (ICES-2026-301, Fig. 1 [V])

> "The testing identified gaps with the current test approach outlined in the NASA standard, particularly for combinatorial configurations (e.g., seams, zippers, etc.)."
> "The standard "Test 1" materials test for flammability does not evaluate breaching, resulting in a gap in test capability…"

NESC Technical Bulletin 26-03, *Flammability Testing Configuration and Approach of Barrier Material Assemblies*, 2026 (cites the JSC-ES4-24-030 memo: Test 1 "is not sufficient to evaluate the materials and layups used in barrier hardware"). https://www.nasa.gov/wp-content/uploads/2026/03/tb-26-03.pdf ; NTRS 20260001542 [V]

**P5. All certification data come from 1g. Partial g is unknown and will not be known in time for HLS.**
> "Essentially all existing test data for flammability of flight materials are from 1-g testing, and consequently, minimal flammability data exists at varying O2 concentrations in partial-gravity environments (O-4). … definitive data will not be available to affect the HLS Program."

NESC-RP-20-01610, §7.1.3.2 [V]

> "Many of the fire safety protocols that are in place for spacecraft in low-gravity, such as the material screening performed by NASA-STD-6001 Test 1 and shutting off the spacecraft ventilation upon detecting a fire, are questionable or ineffective in partial-gravity. … there is no testing capability currently available."

Ruff, Urban and Dietrich (NASA GRC), *Spacecraft Fire Safety Technology Development Plan for Exploration Missions*, ICES-2020-173. https://ntrs.nasa.gov/api/citations/20205000063/downloads/ICES-2020_173%20Fire%20Safety%20revised%20final%20manuscript%20-%202020%2007%2020.pdf [V]

> "This approach has provided a practical means to assess the great number of materials … But the approach has important uncertainties. … some materials that will not burn in 1-g will burn in 0-g (with a low-speed flow) or in partial gravity…"
> "An extensive materials qualification test series there would be ideal, but such tests will need to be put off until an extended human presence on the Moon is established."

Ferkul (USRA/GRC), Kralik and Liao (CWRU), *Material Flammability at Lunar and Martian Gravity*, LPSC 2026 abstract. https://ntrs.nasa.gov/api/citations/20260000646/downloads/Ferkul-Lunar%20and%20Planetary%20Science%20Conference%202026.pdf [V]

**P6. Flight-experiment data (the PSI kind) do not plug into the certification framework without a bridge.**
> "Flight test restrictions … will prevent testing large standard-size NASA-STD-(I)-6001B samples. Smaller size samples will have to be used, with different pass/fail criteria than those prescribed in the standard. Consequently, correlation of flammability threshold data obtained with special sample configurations (i.e., rods, narrow samples …), ignition source, etc., and data obtained under standard conditions, has been considered necessary to extend the applicability of flight experiment conclusions to standard test results."

Hirsch, Juarez, Peyton, Harper (WSTF) and Olson (GRC), *Selected Parametric Effects on Materials Flammability Limits*, NTRS 20110008636. https://ntrs.nasa.gov/api/citations/20110008636/downloads/20110008636.pdf [V]

BASS-II's stated objective: "Begin to bridge the gap between the normal gravity NASA-STD-6001 Test #1 method, ground-based microgravity tests, and actual material flammability in microgravity." It found: "The 1g blowoff for the ¼" rod is at 16% oxygen, whereas we obtained steady spreading at 13.6% oxygen in BASS-II. Thus the material has a negative Oxygen Margin of Safety of 2.4% O2, and the normal gravity flammability limits should be de-rated by at least that much."

Ferkul et al., *Combustion of Solids in Microgravity: Results from the BASS-II Experiment*, ASGSR 2014 poster. https://ntrs.nasa.gov/api/citations/20160000593/downloads/20160000593.pdf [V]

*(Ledger cross-check: this verifies the numbers in CLAIMS_LEDGER #1 (16.0 vs 13.6, ¼" PMMA rod) and shows that "negative Oxygen Margin of Safety of 2.4% O2" is the authors' own wording, which bears on #3. The flow speeds in #1 are not verified here.)*

**P7. Data can't be carried across atmospheres naively, even at equal O2 partial pressure.**
> "Lower O2% / higher P data cannot be conservatively applied to higher O2% /lower P environments despite equivalent partial pressures."

Harper, Juarez, Perez, Hirsch and Beeson (WSTF), *Oxygen Partial Pressure and Oxygen Concentration Flammability: Can They Be Correlated?*, NTRS 20160004937. https://ntrs.nasa.gov/api/citations/20160004937/downloads/20160004937.pdf [V]

> "For at least one of the materials tested, the data indicate that a material with an MOC of 30% oxygen at 10.2 psia would fail NASA-STD-(I)-6001B Test 1 at 25.9% oxygen and 14.7 psia." (NTRS 20110008636 [V])

So even the "more severe" atmosphere does not always bound the "milder" one. JSC 29353B says the same: "for the vast majority of materials, yet some exceptions can occur." [V]

**P8. Certifying at one atmosphere boxes in operations for decades (ISS lesson).**
> "After eight years of ISS operations, one lesson learned is that it may have been advisable for the entire habitable volume to have been designed and evaluated at a single concentration rather than two … increased operational flexibility would have been available if the entire USOS had been designed and evaluated against a 30% oxygen concentration condition."

Golden (Boeing ISS Program), *International Space Station Materials: Selected Lessons Learned*, NTRS 20070018274 (venue [U]). https://ntrs.nasa.gov/api/citations/20070018274/downloads/20070018274.pdf [V]

**P9. The data system itself is closing: MAPTIS now charges, and access is registration only.**
> "Due to funding cuts, MAPTIS is implementing cost-sharing." "Effective January 2026, all non-NASA users and NASA programs must pay based on the number of registered users." Accounts without a qualifying affiliation, program or payment "are under review and will be temporarily locked until payment is arranged."

https://maptis.nasa.gov/Home and https://maptis.nasa.gov/Features [V-sum]

NASA-STD-6016C w/Chg 1: "Note: Accessibility to MAPTIS is by registration only." [V]

Its data quality is uneven: "Some of the paper files for the tests were reviewed for details not currently recorded in the MAPTIS system." The reference material itself is noisy: "Non-repeatable flammability behavior of Kydex® 100 has been noted previously."

Engel, Richardson and Davis (MSFC), *Reference Material Kydex® 100 Test Data Message for Flammability Testing*, NTRS 20040084025. https://ntrs.nasa.gov/api/citations/20040084025/downloads/20040084025.pdf [V]

**P10. "Passing" has long been criticized as not the same as "non-flammable".**
> "Test 1 has been criticized for being an ignition limit test rather than a flammability limit test." (ICES-2014-179 [V])
> "materials passing the standard NASA screening test should not be treated as non-flammable." (Ohlemiller, NISTIR 4882, 1992; https://www.nist.gov/publications/assessment-nasa-flammability-screening-test-and-related-aspects-material-flammability [V-sum])
> "…the overall goal to be met in the future is to move away from screening and into a method that establishes a targeted assessment of material flammability and intrinsic material properties…" (Legros, Fernandez-Pello, T'ien, Torero et al., IAC-12-A2.2.3; https://iafastro.directory/iac/paper/id/15754/abstract-pdf/IAC-12,A2,2,3,x15754.brief.pdf [V])

---

## 1. Who needs what atmosphere

| Vehicle / program | Atmosphere (max O2 / pressure) | Source | Status |
|---|---|---|---|
| ISS USOS, nominal | 14.7 psia (13.9–15.2), max 24.1% O2; hardware certified at 24.1%/14.7 | NESC-RP-20-01610 §6; Golden 2007 | [V] |
| ISS airlock (EVA prebreathe), Shuttle EVA prep | 30% / 10.2 psia | JSC 29353B Table 1 (https://ntrs.nasa.gov/api/citations/20150020937/downloads/20150020937.pdf) | [V] |
| Orion MPCV | 30% / 10.2 psia (JSC 29353B); NESC table: 10.2–14.7 psia, 21–26.5% for Gateway ops, 10.2 psia / 26.5% for lunar lander ops | JSC 29353B; NESC-RP-20-01610 Table | [V] |
| Commercial Crew | 14.7 / 21% | NESC-RP-20-01610 Table | [V] |
| Lunar/Mars surface (HLS, Foundation Surface Habitat) | 8.2 psia, ≥33.7% O2 (HEO-DM-1006, 2021); with control bands the max could be "between 36 and 40%". The textiles program certifies to 34% + 3% margin = **37%** | NESC §7.1.3.2; ICES-2026-301 | [V] |
| Challenge text | "30% or greater … 10.2 psi or less" | docs/CHALLENGE.md | [V] |
| SpaceX Starship HLS / Blue Origin Blue Moon cabin | Not publicly stated. NESC refers to "HLS-type atmospheres", and NASA's HLS softgoods team targets 37%/8.2 | NESC; ICES-2026-301 | [U] for vendor specifics |
| JAXA/Toyota pressurized rover ("Lunar Cruiser") | "an enclosed space where the air pressure is controlled to create an environment similar to Earth's"; about 7 m² cabin; 2 crew for 30 days | Toyota Times, 2023-09-26, https://toyotatimes.jp/en/toyota_news/1039.html [V-sum] | Numbers [U] |
| Lunar Terrain Vehicle | Unpressurized (general knowledge) | Not checked | [U] |
| Axiom, Vast Haven-1, Starlab, Orbital Reef | No public atmosphere spec or flammability-certification statement found. NASA gives performance requirements and developers write their own master documents (Aerospace America, "Staying alive", 2025-07-01) | https://aerospaceamerica.aiaa.org/features/staying-alive/ [V-sum] | [U] |
| FM2 (lunar flammability experiment) | NASA page: "atmospheric conditions planned for future lunar habitats or vehicles"; 4 samples; PI Ferkul. A snippet says 21%/14.7 and 34%/8.2, not opened | https://www.nasa.gov/glenn/.../flammability-of-materials-on-the-moon-fm2/ [V-sum]; LPSC 2026 says "planned launch date of late 2026" [V] | Atmospheres [U] |

**Takeaway.** At least five distinct certification atmospheres are live at once: 21/14.7, 24.1/14.7, 26.5/10.2, 30/10.2 and 34–40/8.2. Pass/fail at one does not transfer cleanly to another (P7). Each new vehicle multiplies the test matrix.

## 2. How certification actually works (process facts)

- **NASA-STD-6001B** is active: Version B, Change 3, change date 2025-06-09 (https://standards.nasa.gov/standard/nasa/nasa-std-6001 [V-sum]). Whether it is a mandatory standard is shown ambiguously on that page [U].
- **Test 1 criteria** (6001B interim text, https://ntrs.nasa.gov/api/citations/20110012152/downloads/20110012152.pdf, §7.1.3 [V]): "No specimen material of the five standard-sized specimens burns >15 cm (6 in)", "No test specimen propagates a flame by the transfer of burning debris", and "Failure of any one specimen constitutes failure of the material in that test environment."
- **The method is ISO 14624-1**: "The test method defined in ISO 14624-1 … shall be followed for this test, with the following exceptions…" [V].
- **MOC** is defined as "The maximum oxygen concentration at which at least five specimens pass." 6001B: "If the worst-case environment is uncertain, determination of the maximum oxygen concentration is recommended." [V]
- **The worst case is required**: "The worst-case anticipated use environment (most hazardous pressure, temperature, material thickness, and fluid exposure conditions) shall be used…" [V]
- **Hardware per ICES-2026-301** [V]: a closed 1400-litre chamber; a typical specimen 2.5 in × 17 in; a chemical igniter for about 25–30 s. Two modes: a single setpoint test, or an MOC test (fix the pressure, step O2 up until failure). Two configurations: standard edge ignition, or the "J" configuration for textiles. When the J configuration is used, "additional verification on seam configurations is needed."
- **Statistics are thin**: five specimens per point. Olson et al. 2014 model near-limit outcomes as Poisson and propose a single "1/3 burn" limit plus a Normoxic Upward Limiting Pressure (NULP) with SF ≈ 10 kPa (ICES-2014-179 [V]). TB 26-03 used "a statistical analysis of the … MAPTIS database for Test 1 data" to set replicate counts [V].
- **NASA-STD-6016C w/Chg 1, [MPR 44] Flammability Control** (https://standards.nasa.gov/sites/default/files/standards/NASA/C-w/Change-1/1/2023-11-15-NASA-STD-6016C-w-Chg-1-Final_0.pdf [V]):
  - It lists exceptions a–i: minor quantities (<15 linear cm and ≤80 cm² in crew areas), sealed containers, vented metal electronics boxes, metal heat sinks, overcoated materials, and JSC 29353 configuration analysis.
  - **Exception (f) is the rule for moving data between atmospheres.** Materials that pass "may be used in an environment with an oxygen concentration lower than the test level without further testing (provided that the oxygen partial pressure is no greater than the partial pressure at the test level or general test data exist to demonstrate that the higher oxygen partial pressure is outweighed by the lower percentage concentration…)". *This is a mechanical rule: a tool could check it.*
  - "Many situations arise where flammable materials are used in an acceptable manner without test, using mitigation practices and the MUA approval system."
- **MUA (Materials Usage Agreement)**: "Systems containing materials that have not been tested or do not meet the criteria … shall be verified to be acceptable in the use configuration by analysis or testing", with the MUA "submitted to the responsible NASA Center's M&P organization for approval" (6001B §4.2 [V]). NESC 2026 adds: "Historically, programs with O2 concentrations to 30% at 10.2 psia have accepted some flammable hardware by material usage agreement (MUA)… However, many items that were accepted for the ISS are not likely to be acceptable for Exploration programs without modification." [V]
- **JSC 29353B** (*Flammability Configuration Analysis for Spacecraft Applications*, Pedley, July 2014) [V]: "the cost of designing and building spacecraft using only nonflammable materials is extraordinary and unnecessary." Its design solutions are "appropriate for environments containing up to 30 percent oxygen". Its note: at "34 percent oxygen at 8.2 psia … material flammability must be evaluated at this higher oxygen concentration."
- **MAPTIS**: Test 1 reports "shall be submitted to MAPTIS" (6001B [V]). It holds material codes and ratings (6016C [V]). Access is registration only and, since January 2026, paid (P9).
- **The legacy selection list is inactive**: MSFC-HDBK-527F / JSC 09604 (*Materials Selection List for Space Hardware Systems*) is listed **INACTIVE** (https://standards.nasa.gov/standard/msfc/msfc-hdbk-527 [V-sum]).
- **Data age**: "NASA-STD-6001 recommends that materials be retested if existing data are over 10 years old" (NESC 2026 §7.1.3, said in the *offgassing* context [V]). Whether the same recommendation applies to flammability data is [U].
- **WSTF**: "customize oxygen concentration from 0-100%, pressure control up to 10,000 psi" (https://www.nasa.gov/centers-and-facilities/white-sands/flammability [V-sum]). Since 1980, "NASA authorized WSTF to open its facility to private firms" (NASA Spinoff, https://spinoff.nasa.gov/node/9581 [V-sum]).
- **Cost and turnaround of Test 1 / MOC testing: [U].** No public rate sheet, price or lead time was found after four targeted searches. The FLARE slide says only "Takes cost and time." **Never put a dollar figure on screen.**

## 3. Engineer complaints, by theme (beyond the top section)

- **Data gaps for specific items** (NESC 2026 [V]):
  - "No flammability data are available for flammable paint on metallic substrates at 34-40% O2 and 8.2 psia (F-12e)."
  - "An evaluation of IMV materials was not possible due to lack of data."
  - F-12: "NASA has limited empirical material flammability data at O2 concentrations higher than 30%".
  - F-13: "with the exception of Solimide HT-340, no open-cell foams with suitable performance exist at this time."
  - It names heritage materials likely to fail at 32–40%: "Armaflex and Solimide AC-550 polyimide", "Bisco HT-200", "Black KB 10 tape, blue duct tape", "Nomex", and "Polyethylene covered in aluminum foil tape".
  - R-6: "Conduct material development where gaps in available materials exist to meet flammability requirements in high O2 environments."
- **Configuration traps**: "Armaflex AP … passes flammability in 30% O2. However, when covered by the black KB 10 tape, the configuration is flammable (F-12d)" (NESC 2026 [V]). And the PTFE-plus-cotton layup (ICES-2026-301 [V]).
- **Even the flagship fabric is marginal**: NESC TB 26-05 on webbings: "The standard meta-aramid or nylon webbings do not meet the flammability requirements in elevated oxygen"; candidates had "MOCs of 37% and 35% oxygen … at 8.2 psia"; "Flammability performance after wear and tear was not assessed." (https://www.nasa.gov/centers-and-facilities/nesc/tb-26-05-webbings-for-use-in-elevated-oxygen-environments/ [V-sum], 2026-07-31)
- **Heritage supply is gone**: "Most of the fibers and textiles developed during Apollo … and Skylab … are no longer commercially available" (ICES-2026-301 [V]).
- **The architecture-level gap is recognized**: Moon to Mars Architecture Definition Document Rev B (2024) lists "Non-flammable Materials, Additives, Coatings for Habitable Volumes" as an architecture-driven child gap (as cited in ICES-2026-301 [V]; ADD not opened).
- **Test geometry** (IAC-12 [V]): "As implemented, Test 1 does not fully consider the significance of: surface geometry (e.g. grooves and fins); interactions with adjacent surfaces …; and the impact of the diffusivity of the metal mounting structure."
- **External radiation** (NISTIR 4882 [V-sum]): materials that passed "showed widely varying degrees of flammability enhancement" under external radiation. NIST recommended NASA "supplement their existing flammability screening test".
- **Commercial-provider voice** (sparse): Starlab's Barry Finger: "Will we adopt all these standards, or relax some of them?" Sierra Space's Shawn Buckley on static discharge "in a highly oxygenated environment". (Aerospace America 2025 [V-sum].) No public statement from Axiom, Vast, Starlab or Orbital Reef on materials-flammability certification difficulty was found [gap].

## 4. Tools and databases that exist today

| Tool | What it is | Access | Gap it leaves |
|---|---|---|---|
| **NASA MAPTIS** | "single-point source for materials properties for NASA"; Test 1 reports, ratings, material codes | Registration; paid since January 2026; "NASA and NASA associated contractors and organizations" [V-sum] | Not open to the public; pass/fail ratings per atmosphere; uneven records (P9); no microgravity or partial-g layer |
| MSFC-HDBK-527 / JSC 09604 | Legacy materials selection list with flammability ratings | INACTIVE [V-sum] | Frozen |
| JSC 29353B | Rules for configuration analysis | Public PDF [V] | Validated only to 30% O2 |
| ECSS-Q-ST-70-21C / EN 16602-70-21 | ESA flammability screening (Test 1 upward; Test 2 oxygen concentration limit; Test 3 wire) | Public PDF https://ecss.nl/wp-content/uploads/standards/ecss-q/ECSS-Q-ST-70-21C5February2010.pdf [V] | Atmosphere is project-specified; no gravity term |
| ESA ESMDB / ESMAT preferred lists | European materials database and preferred lists | esmat.esa.int failed to load (TLS mismatch) | [U] |
| JAXA FLARE / SCEM (Kibo) | A method to predict the microgravity limit (MLOC) from 1g LOI; SCEM runs at up to 45% O2 and low pressure | Research programme | Not yet a standard; JIS adoption announced in 2024, standard number [U] |
| Commercial flammability-data tools for spacecraft | **None found** | n/a | **White space.** Nobody publicly joins certification data (Test 1/MOC) to microgravity flight data (PSI) |

## 5. ESA and JAXA equivalents and their pains

- **ECSS-Q-ST-70-21C (2010)** [V]:
  - "The test pressure and atmosphere to represent the most hazardous atmosphere anticipated in the spacecraft shall be specified." So like NASA, it is atmosphere-specific.
  - "The choice of which test method is used is dependant on the project concerned and is specified within the business agreement."
  - Passing materials "can be considered for general application, within the constraints of the test conditions used."
  - A failure leads to a configuration test, then a deviation request. The wire test is valid only up to "a maximum oxygen concentration of volume fraction 25 %."
  - It explicitly points to "NASA STD 6001 Test 1."
  - **Pain:** a harmonization problem. Each programme specifies its own atmosphere and its own test (Test 1 or the OI-based Test 2).
- **Agency standards differ**: Golden 2007 [V] notes that microgravity behaviour is "quite different than those observed using the standard test methods required by the NASA, the Russian Space Agency, or the European Space Agency standards (NASA-STD-6001, P17375-082, or ECSS-Q-70-21A, respectively)."
- **ISO 14624-1** is the base method for 6001B Test 1 [V].
- **JAXA FLARE** (PI Fujita; co-investigators include NASA GRC and WSTF staff per the AMS 2018 slides [V]):
  - "1G test results are not always conservative on materials flammability!"
  - Goal: "Proposal of new international standard on evaluation of solid materials flammability in space".
  - Method: predict ΔO2 = LOC1g − MLOC from ISO 4589-2 LOI data.
  - ISO 4589-4 (HOI) is in development at ISO/TC61/SC4.
- **JAXA leaflet (2026)** [V]: plans include "Establishment of JIS standards based on ISO standards for HOI testing" and "Establishment as a de facto standard for materials flammability evaluation in Low Earth Orbit (LEO)", plus lunar applicability (FLARE-2, FLARE-3). https://humans-in-space.jaxa.jp/2026/07/Leaflet_CombustionExperimentInMicrogravity.pdf
- **JAXA press release, 2024-03-28** [V-sum]: "Research Results of a Spacecraft Fire Safety Investigation at "Kibo" published as a New Japanese Industrial Standards." https://global.jaxa.jp/press/2024/03/20240328-1_e.html (the JIS number is [U]).

## 6. Counter-evidence and tensions (do not hide these)

- **"The test is conservative" (ISS view, 2007).** Golden [V]: "microgravity combustion findings are quite comforting because they show that the long-established test conditions … are conservative … the shear preponderance of test data under natural convection conditions will keep the use of data from the standard methods with us for many years."
- **"It may not be conservative" (GRC, JAXA and NESC, 2014–2026).** BASS-II, Ruff et al. 2020, FLARE 2018, NESC 2026 and Ferkul 2026 (all [V]). Ruff 2020 qualifies this: prior evidence came from "thin samples of a small number of materials that do not pass NASA's flammability test", and "the data set collected to date is very limited." *Both views are on record. The honest product shows the disagreement and the evidence base, and does not pick a side by fiat.*
- **Pressure matters less than O2 fraction above about 6 psia.** Harper 2016 [V]: "For pressures above 41 kPa (6 psia) – All show a strong dependence on oxygen concentration with little relation to total pressures." This supports a simple O2-fraction axis for 8.2–14.7 psia, with the P7 caveat.

## 7. What this means for discovery (hypotheses for the strategist, not decisions)

1. **The pain is real, current and atmosphere-shaped.** Engineers have pass/fail points at a few atmospheres, need answers at 34–40%/8.2 psia (and in partial g), and are re-testing or developing new materials. Any dashboard that **makes it visible which atmospheres, flows and gravity levels the evidence covers, and where it doesn't**, matches this pain directly.
2. **PSI data are the bridge WSTF says is needed (P6).** BASS/BASS-II/Saffire give microgravity limits under different sample geometries and criteria from Test 1. A tool that puts PSI flight results and public Test 1/MOC numbers (NTRS papers) **side by side, with conditions harmonized and the differences flagged**, is something nobody has published. MAPTIS is closed and paid; NTRS and PSI are open.
3. **6016C exception (f) is codifiable.** "Given tested at (O2%, P), which target atmospheres are covered without re-test?" is a deterministic check against a quoted rule. It is a credible, verifiable feature, *as long as it is framed as evidence-mapping, not certification.*
4. **The 1g→µg (and partial-g) margin is the known open question.** Examples: BASS-II's 2.4-point de-rating, FLARE's ΔO2, Ferkul's lunar hypothesis. Showing where PSI data imply a ΔO2 and where no data exist fits the brief's "interpret" and "rank", and R1's "bound, don't predict".
5. **Do not overreach:**
   - We cannot see MAPTIS.
   - We have no cost numbers.
   - No commercial-station developer has publicly complained about flammability certification.
   - Configuration effects (P4) can't be computed from coupon data, only flagged.

## 8. Open items and [U] list

- Test 1 / MOC cost and lead time (WSTF or commercial labs). **[U]**; none found.
- Atmospheres for Starship HLS, Blue Moon, Haven-1, Starlab, Orbital Reef, Axiom Station, Gateway modules and the JAXA rover's numbers. **[U]**
- Whether the CLD requirements (CLDP-REQ-1130 / CSP-O-001, per secondary sources) invoke NASA-STD-6001/6016. **[U]**; primary documents not opened.
- FM2 test atmospheres and delivery vehicle (CLPS CP-21 vs an HLS demo flight: conflicting snippets). **[U]**
- The JIS standard number from the JAXA 2024 release. **[U]**
- ESA ESMDB/ESMAT access rules. **[U]**
- Whether NASA-STD-6001B's 10-year data-age recommendation covers flammability or only offgassing. **[U]**
- Venues for NTRS 20070018178 and 20070018274. **[U]**
