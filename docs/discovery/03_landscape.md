# 03 · Landscape scan (discovery, 2026-11-14)

The rules for this file:
- Every item below was opened (HTML, PDF, or the NTRS/GitHub API) unless it is marked **[U]**.
- **[U]** means unverified: only a search snippet or a secondary source was seen. Do not state it as fact.
- Quotes are verbatim from the opened source.
- NTRS records were read through `https://ntrs.nasa.gov/api/citations/<id>`, and PDFs through the download link on each record.

---

## 1. Official challenge: URL, Resources, judging criteria, dates

### 1.1 Challenge page
- **URL:** https://www.spaceappschallenge.org/2026/challenges/flame-in-freefall/. It was confirmed from the page's embedded data: slug `flame-in-freefall`, `firstPublishedAt` 2026-09-17, `lastPublishedAt` 2026-11-13T03:46Z. The categories are Advanced and Intermediate, and the skill is "Space Exploration".
- The Teams tab is at the same URL plus `?tab=teams`.
- The page body matches `docs/CHALLENGE.md`.

### 1.2 Resources tab URLs (extracted from the page source)

| Resource | URL |
|---|---|
| PSI Data Repository: Combustion Science | https://psi.nasa.gov/physci/repo/search?q=combustion |
| NASA Combustion Science | https://www.nasa.gov/glenn/glenn-expertise-space-exploration/physical-sciences-program/combustion-science/ |
| NASA ScienceCasts: The Power of Studying Combustion on the ISS | https://www.youtube.com/watch?v=W1oXykoz9zg |
| A Researcher's Guide to ISS Combustion Science | https://www.nasa.gov/missions/station/a-researchers-guide-to-combustion-science/ |
| Apollo 1 | https://sma.nasa.gov/sma-disciplines/accllp/apollo-1 |
| Apollo 13 | https://sma.nasa.gov/sma-disciplines/accllp/apollo-13 |
| 25 Years Ago: Fire Aboard Space Station Mir | https://www.nasa.gov/history/25-years-ago-fire-aboard-space-station-mir/ |
| Fireman's Air Tanks | https://spinoff.nasa.gov/node/9582 |
| Fire Detector | https://spinoff.nasa.gov/node/9407 |
| New Technology for the Fire Attire | https://spinoff.nasa.gov/node/9918 |

Two notes:
- The PSI site is a JavaScript single-page app; a plain fetch returns an empty shell.
- PSI now sits under the consolidated BPS Data / OSDR site. Source: "OSDR and PSI Unveil New Consolidated Website", published 2025-09-30, https://science.nasa.gov/science-research/biological-physical-sciences/osdr-and-psi-unveil-new-consolidated-website/

### 1.3 Judging criteria (verbatim)
Source: the Judging & Awards Guide, https://www.spaceappschallenge.org/resources/judging-awards-guide (page dated November 13, 2026).

> "At every level of judging, from Local and Universal Events to Executive Judging, your project will be evaluated on a scale of 1-to-5, in each of the following criteria:"

**Impact**: "This project makes an impact by addressing either a minor or major problem, which influences the quality and quantity of its overall effect. The extent to which it inspires or helps others varies, ranging from a broad audience to a select few."
- *Score of 5:* "This project demonstrates exceptional impact, addressing a significant problem with proposed solutions. Its reach is extensive, inspiring, benefits a large audience, or could change the world. The quality and effectiveness of the project far exceeds expectations, setting a high standard for others."

**Creativity**: "This project demonstrates originality and innovation. It introduces a novel concept that has not been attempted before or presents an improvement upon existing ideas in a meaningful way. This project is distinguished by its level of creativity, showcasing a fresh perspective or inventive execution."
- *Score of 5:* "This project showcases remarkable creativity, introducing a groundbreaking approach that has never been attempted before. It challenges conventional methods, presenting an original and inventive proposed solution that stands out in its field. The uniqueness of the idea makes it a true innovation."

**Validity**: "This project presents a proposed solution that is grounded in scientific principles and demonstrates technical, functional, or logical feasibility. It is designed to effectively achieve its intended purpose and has the potential to function in real-world applications. The completeness of the proposed solution varies—it may be fully developed or still require significant refinement. Additionally, the usability and user-friendliness of the project influence its practicality and accessibility."
- *Score of 5:* "This proposed solution is scientifically sound and technically feasible, demonstrating strong alignment with established principles. It is fully developed and ready for real-world implementation, effectively achieving its intended purpose. The project is highly usable and user-friendly, making it accessible and practical for widespread application."

**Relevance**: "This project fully and directly addresses the challenge for which it was submitted, demonstrating a strong alignment with the intended objectives. It meaningfully integrates NASA data, utilizing it as a core component of the proposed solution rather than a superficial addition. The depth of engagement with the data enhances the project's credibility and effectiveness."
- *Score of 5:* "This project thoroughly engages with the challenge, delivering a proposed solution that is deeply connected to the intended goals. NASA data is integral to the project's success, providing meaningful insights that drive the innovation forward. The use of data is well-executed, enhancing both the credibility and impact of the solution."

**Presentation**: "The team effectively communicated their project, clearly conveying the challenge, their proposed solution, and its significance. The storytelling was engaging and well-structured, ensuring the audience understood the project's purpose and impact. The clarity, organization, and delivery of their presentation played a key role in making their ideas compelling and clear. Judges evaluate the demo and full project to compute this score."
- *Score of 5:* "The team delivered a well-structured and compelling presentation, clearly articulating the challenge, proposed solution, and importance of the project. Their storytelling was engaging, allowing the audience to fully grasp the significance and potential impact of the work. The delivery was polished, structured, and highly effective in communicating their ideas."

The guide adds: "remember to pay equal attention to the final criterion: presentation."

**The ten Global Awards (verbatim):**
- Best Use of Science: "The project that makes the best and most valid use of the scientific method."
- Best Use of Data: "The project that best makes space data accessible or leverages it to a unique application."
- Best Use of Technology: "The project that exemplifies the most innovative use of technology."
- Galactic Impact: "The project with the most potential to improve life on Earth or the universe."
- Best Mission Concept: "The project with the most plausible concept and design."
- Most Inspirational: "The project that captures our hearts."
- Best Storytelling Award: "The project that most creatively communicates the potential of open data through the art of storytelling."
- Global Connection Award: "The project that best connects people around the world through technology."
- Art & Technology Award: "The project that most effectively combines technical and creative skills."
- Local Impact Award: "The project that demonstrates the greatest potential for making a difference in their local community."

### 1.4 Dates and hard rules
Sources:
- The 2026 page: https://www.spaceappschallenge.org/2026/
- The judging guide (above)
- The Project Submission Guide: https://www.spaceappschallenge.org/resources/project-submission-guide/

Dates:
- **Hackathon:** November 14–15, 2026.
- **Submission window:** opens Saturday Nov 14 at 9:00 AM and closes **Sunday Nov 15 at 11:59 PM local time** (Local Event time).
- **Announcements:** Global Nominees on **Dec 3, 2026**; Global Finalists and Honorable Mentions on **Dec 17, 2026**; Global Winners on **Jan 26, 2027**.

Rules:
- **Demo:** "either in the form of a slide presentation (7-slide limit including title and intro slides) or a video presentation (30-second limit)". "Projects that exceed these limits will not be eligible for Global Judging."
- **Team size:** "Local Event teams must have at least one (1) person". A solo entry is eligible.
- **NASA data:** "To be eligible for a Global Award, you must use at least one NASA data or resource."
- **SI/AI use rule (important for this agent-assisted workflow):** "SI should not be used to (come up with your idea of how to solve the challenge)." Teams must "clearly indicate where and how SI tools were utilized", and code and data "Must acknowledge SI generation in descriptive text and metadata". Judges "will evaluate originality, intent, and execution based on the SI‑assisted elements". **Implication:** the final concept choice must visibly be Rokib's. Discovery outputs are research inputs, and the project page needs an honest SI-use note. (This conflicts in tone with CLAUDE.md's "No AI attribution in commits". Commits are not the project page, but the page itself must disclose.)
- **Branding:** generated content "may not use, contain, or modify any NASA branding or design elements".

---

## 2. Existing tools and interfaces (official and academic)

| Tool | What it is | Gap relative to this challenge |
|---|---|---|
| **PSI** (psi.nasa.gov, now under BPS Data/OSDR) | A repository of raw flight data, images and video. The decadal survey says PSI "was opened in 2015 and contains most of the original data (including images and videos) from experiments in reduced-gravity environments" and that "42 awards have been funded" from its data. Source: NASEM *Thriving in Space*, ch. 2, https://www.nationalacademies.org/read/26750/chapter/4 | A repository, not an interpreter. No cross-investigation comparison, ranking or synthesis was seen. |
| **Space Station Research Explorer (SSRE)** | https://www.nasa.gov/mission/station/research-explorer/ (page loads; the content is JS-rendered). It is an investigation, facility and publication database. **[U]**: the description comes from NASA's Annual Highlights of Results, seen only as a snippet. | Per-investigation descriptions. No physics harmonization and no fire-safety lens. |
| **NASA Combustion Science pages (GRC)** | One page per investigation (Resources tab link). | Narrative only. |
| **ATOM toolbox (G-Space Inc.)** | A PSI-funded award (ROSES-2021): "a simple computer vision, data analytics and machine learning tool, to expand the meaning and interpretation of existing microgravity data in the PSI system". PI Ioana Cozmuta. Source: https://science.nasa.gov/science-news/biological-physical/nasa-selects-5-proposals-to-provide-new-insights-from-openly-available-data-in-the-physical-sciences-informatics-system. Its claimed freemium access through PSI is **[U]** (company material). | Image and feature extraction, not aimed at fire safety. Whether it is publicly usable today is **[U]**. |
| **GitHub `Sybilade/nasa-osdr-psi-analysis`** | Jupyter notebooks on GeneLab and PSI data (GitHub API). | Not combustion-focused. |
| **Academic combustion visualization** (Sandia S3D feature-based statistics, arXiv 1903.12349) | Tools for DNS simulation data. | Simulation data, not flight experiments. |

PSI-funded combustion re-analyses (these show what NASA pays people to do with PSI data):
- **Ya-Ting Liao (CWRU)**, ROSES-2022: **"Predicting Material Flammability in Partial Gravity using Microgravity and Ground Data"**. NASA: "The proposed work would leverage material flammability data in microgravity and normal gravity to predict burning behaviors and flammability boundaries of solid materials in partial gravity." Source: https://science.nasa.gov/?p=126641 (2023-08-02). **This is the R1 thesis, already funded at NASA.** Liao's CV lists an active award to Nov 2026 (https://engineering.case.edu/sites/default/files/Ya-Ting%20Tseng%20Liao%20CV%20August%202026.pdf **[U]**, seen via snippet only).
- **Robert Pitz (Vanderbilt)**: "Effect of stretch and curvature on cool flame transitions & structures using tubular flames" (ROSES-2021, same page as ATOM).
- **Yu-Chien Chien (UC Irvine)**: "PeleLM CFD of Ion Driven Winds from Diffusion Flames", using E-FIELD Flames data. Source: https://science.nasa.gov/science-research/biological-physical-sciences/nasa-selects-proposals-to-provide-new-insights-from-openly-available-data/ (2021-06-16).

**Bottom line:** no official or academic tool was found that summarizes, ranks and interprets PSI combustion investigations across hardware for fire safety. That gap is the brief's premise, and it is still open on the official side. On the hackathon side it is now heavily contested (§3).

---

## 3. Prior and concurrent Space Apps projects

### 3.1 Prior years
- **BurningSat (2014, CubeWorld challenge).** Source: https://2014.spaceappschallenge.org/project/burningsat. It proposed a satellite smoulder experiment: "Smouldering fires in space are understudied and extremely dangerous… A satellite smoulder experiment would provided invaluable data on how material smoulder in a microgravity environment". Code: github.com/wsellier/BurningSat. This was a concept, not a data tool.
- No other prior-year Space Apps project on microgravity combustion was found. Wildfire projects exist but are a different problem.

### 3.2 This year's competitors (critical)
A GitHub API search on 2026-11-14 found **88 public repos** for "flame in freefall" or new "microgravity combustion" work. Most were created between Sep 17 and Nov 13, 2026, and **70 have READMEs**. Several are from Bangladeshi local events (e.g. FlameAtlas: "Dhaka local event"; FlameSense: Rajshahi). A keyword scan of the 70 READMEs:

| Feature | READMEs |
|---|---|
| RAG / retrieval Q&A | 30 |
| Ranking | 31 |
| NTRS corpus | 24 |
| Suppression / FLEX | 30 |
| "Gap" displays | 23 |
| Saffire | 19 |
| 3D / Three.js flame | 15 |
| Partial-g / lunar-g | 12 |
| LUCI | 9 |
| ML classifiers (logistic, GBM etc.) | 8 |
| 34% O2 / 8.2 psi framing | 7 |
| Extraction accuracy / hand-check | 7 |
| Toxicity / SMAC | 4 |
| NASA-STD-6001 | 4 |
| Damköhler | 2 |
| WSTF | 1 |
| Knowledge graph | 1 |
| "Compensation factor" | **0** |

Representative builds (README text):
- **MicroFire Atlas** (https://microfire-atlas.vercel.app). A nine-stage "challenge mode": find, compare, summarize, rank, interpret, AI, gap, next. Page-cited BASS-II tests, ranking stability under weight variation, "no record reaches 34 % oxygen", a refusal to give probabilities, an "Evidence Gain Planner", and a toggle for the 28.5 % / 66.2 kPa alternate atmosphere. **This is the strongest competitor seen.**
- **Emberfall** (0xdevabir/runtime-terrors). "1,334 NASA NTRS reports… 20,145 indexed passages… 1,812 quote-verified findings… 58 open contradictions found". It gives mission-aware briefings.
- **The 34% Question / SPICA** (eres0045/spica-firelab). A 3D ISS glovebox with live O2, pressure and flow sliders. It claims "solids were never tested above 22.2% O₂" in PSI **[U: their claim; we must verify it ourselves]**.
- **FlameAtlas** (MahmudulHasanJoy). A logistic quenching boundary fitted to 47 SIBAL µg tests, with cross-validation against a baseline. It parses "all 22 PSI experimental-table CSVs".
- **FlameSense** (sujit70777). Mission mode at 34 % O2, plus a "Gravity Twin". It cites "Takahashi et al. 2026, partial-gravity aircraft tests (Proc. Combust. Inst.)" **[U: paper not located]**.
- **Fotia**. Droplet burning predictions for spacecraft atmospheres, with distance to the nearest NASA test.
- **z1xO**. A de Ris spread model with Damköhler blowoff, compared against BASS-II.
- **Ember Index**. O2–pressure envelope overlap ranking with weight sliders.

**Implications:**
- These ideas are now **commodity**: cited RAG chat, mission-preset ranking, an "untested above X % O2" gap map, a 3D flame, and "we refuse to predict".
- Judges at a Dhaka local event will likely see several of them side by side.
- Creativity has to come from somewhere else (see §6).

---

## 4. AI for science in combustion and flammability

| Work | What it does | Status |
|---|---|---|
| **FlamePilot** (Xiao, Zhang, Mao, Li, Chen; PKU), arXiv 2601.01357, 2026-01-04, https://arxiv.org/abs/2601.01357 | An LLM agent for CFD combustion workflows (OpenFOAM/DeepFlame) that "is also capable of learning from scientific articles, extracting key information to guide the simulation". It reports "a perfect 1.0 executability score and a 0.438 success rate". | Opened. Simulation automation, not experiment synthesis. |
| **Gagnon, Carey & Fernandez-Pello (2021)**, "Using an Artificial Neural Network to Predict Flame Spread Across Electrical Wires", *J. Energy Resour. Technol.* 143(9) | An ANN that merges horizontal, inclined, vertical and µg wire-spread data. The reported ~1200 points and ~14 % error are **[U]** (snippet). | The citation is verified as ref. 36 in the Gollner decadal white paper (below). |
| **Xia (Xi), Torero & Guibaud (2022)**, "Data Driven Forecast of Concurrent Flame Spread in Micro-Gravity", *Combust. Flame*, https://discovery.ucl.ac.uk/10145279/1/Data%20Driven%20Forecast%20of%20Concurrent%20Flame%20Spread_uploaded.pdf | Data assimilation plus a physical model to forecast spread, validated on large-scale µg data (Saffire). | The method summary is **[U]** (snippet; the PDF was not parsed). |
| **"Advancing flame retardant prediction: A self-enforcing machine learning approach for small datasets"**, *Applied Physics Letters*, 2023/06, https://par.nsf.gov/biblio/10496338 | LOI prediction on a small dataset. | Title, venue and date verified. The 163-sample, ~3 % error figures are **[U]**. |
| **"Predicting the flammability of epoxy resins from their structure"**, *J. Therm. Anal. Calorim.* 148 (2023), doi 10.1007/s10973-022-11638-4 | An ANN from structure and small-scale tests. | **[U]** (page blocked). |
| IMDEA Materials epoxy UL-94/LOI model (510 samples) | | **[U]** (press release only). |
| MCC (microscale combustion calorimetry) ML | ANN or neuro-fuzzy prediction of HRC (heat release capacity) from process inputs (e.g. *Polymers* 2020, 12(1):122). | No structure-to-HRC ML found **[U]**. Group-contribution methods (Lyon, van Krevelen) are the classical baseline. |
| **ML for NASA-STD-6001 MOC** | | **None found.** NASA's 1g ULOI/MOC work is experimental (NTRS 20150004099 **[U]**). |
| Combustion knowledge graphs | | Nothing substantive found for microgravity or fire safety. |
| ML in spacecraft fire detection | The Fortenberry et al. decadal white paper suggests "machine learning techniques like positive matrix factorization… and deep long-short term memory neural networks with variational autoencoders… could be used to reduce complex data sets and efficiently identify analyte sources." Source: https://ntrs.nasa.gov/api/citations/20210022143/downloads/Fire%20detection%20white%20paper%20final%20211031.pdf | Opened. |

**The field's own constraint on AI (opened).** Gollner et al., decadal white paper "Solid Fuel Combustion in Partial and Micro-Gravity" (NTRS 20210022402), https://ntrs.nasa.gov/api/citations/20210022402/downloads/217-_GollnerMichaelJ.pdf:
> "there is also potential to further enhance and possibly multiply our understanding between different scales by using machine learning (ML) and other tools based on artificial intelligence (AI) methods. These modern techniques may serve to establish heretofore unnoticed or neglected correlations between limited experiments on materials in spaceflight and the comparatively extensive work done in 1-g; however, correlations must remain grounded in chemical and physical properties known to scale."

The decadal survey (ch. 2, opened) says: "Integrated analyses across experiments can be enhanced by the use of AI and machine learning to identify common changes or key factors associated with the space environment."

---

## 5. Recent papers by the investigation teams, and the open problems they name

All NTRS items below were opened through the API (abstract), and the PDF where marked.

### 5.1 Partial-gravity material flammability (the hottest live topic)

**Urban, Olson, Dietrich, Stocker, Johnston, Ferkul, Ruff, Zayac, Harper, Juarez, Peralta, Fernandez-Pello, Thomsen, Liao, Beeson**, "Solid Fuel Ignition Testing for Lunar Applications, Theory and Experimental Results", ICES-2025-392 (NTRS 20250002114; PDF opened).
- Purpose: "NASA has initiated a program to develop a new test method that provides an estimate of the flammability enhancement expected in lunar gravity". It "develops a Damköhler-number based estimate of the blow-off flammability limit", comparing WSTF 1g high-speed blowoff tests (UHOI) with lunar-g data from the GRC 5.2 s drop-tower centrifuge. It acknowledges NESC support.
- **Table 2, "Flammability Compensation Factors"**: ΔO2 % at 35 cm/s, 95 % confidence interval: PMMA 1.9, polycarbonate 2.3, Nomex Velcro 0.32, P213 1.4, Beefy-T flaming 0.82, Beefy-T smolder 1.8. "The worst-case delta for these materials can be seen to be 2.3%."
- Open problems, verbatim:
  - "the lunar-g buoyant limit was found to be less than the extrapolated value (for any assumed buoyant velocity) from the WSTF testing. This result is contrary to expected behavior… Further study of this unexplained behavior is warranted to before the UHOI can be accepted as a material flammability standard."
  - "high temperature materials may not exhibit enhanced flammability at lunar-g. This would be significant because most of the candidate materials for enhanced oxygen use are higher pyrolysis temperature materials… there may still be a flammability enhancement at Martian-g levels since Martian buoyant flows may still be on the blow-off (CKL) branch."
  - Conclusion: "increased flammability at lunar conditions may not be a universal issue, however further research is needed to validate this possibility."
  - Also: "given the absence of a common understanding of the relevant velocity, the buoyant velocity is considered to be not determined in this paper."

**Ferkul, Kralik, Liao**, "Material Flammability at Lunar and Martian Gravity", LPSC 2026 extended abstract (NTRS 20260000646, PDF opened), plus slides with Johnston (NTRS 20260001966, PDF opened).
- Abstract: "Related work suggests that oxygen concentration for flammability reaches a minimum value in the vicinity of g = g Lunar." Also: "partial-g fire in an extraterrestrial habitat is a real hazard that is expected to be substantially worse than in 0-g and potentially worse than even 1-g."
- Slides: "Numerical and experimental evidence suggests that Lunar gravity is nearly the most flammable condition."
- Slides, habitat atmosphere: "HLS, Lunar habitat and pressurized rover will nominally use 8.2 psia / 34% O2, 66% N2… Control bands are expected to allow up to 37% O2".
- **FM2 (re-planned):** it will test one material from the "Phase 3 … HLS and NESC material flammability effort" at 8.2 psia, starting at 37/33/29/25 % O2 and burning to threshold. Slide 13 lists the candidate material matrix (Ortho 116, RTV630, Synergy Pro, PBI Max, Nomex, Kapton tape and others).
- The flammability-map slide (citing T'ien 1986) shows the U-shaped boundary, with a quenching branch at low flow/g and a blowoff branch at high flow/g.

**Ferkul, Johnston, Kralik, Liao**, "Lunar Combustion Investigation: Flammability Results from a Rotating Sounding Rocket", ASGSR 2025 (NTRS 20250010653, abstract).
- "These are the first-ever, extended-duration (greater than 25 seconds) combustion tests performed in simulated Lunar gravity" on a spinning New Shepard (11 RPM, 1.22 m radius).
- The O2 drawdown defines a limiting extinction value.
- **LUCI results exist in NTRS presentations but are not in PSI.**

**Olson, Neumann, Valletta, Ogorzaly, Owens**, "Partial gravity flammability of cast PMMA rods in concurrent axial stagnation flow", *Fire Safety Journal* 150 (2024) 104267. The citation is verified (Ferkul 2026 slides, p. 19); the paper itself was not opened.

**Konno et al. (2022)**, *Proc. Combust. Inst.*: downward/opposed flame spread over wires in partial gravity (Hokkaido eprint, https://eprints.lib.hokudai.ac.jp/dspace/bitstream/2115/92809/1/Konno%20et%20al.%20-%202022%20-%20Experimental%20study%20on%20downwardopposed%20.pdf). The finding is **[U]** (snippet).

**Alpert, Kennedy, Welsh, Young, Mercer, Baird**, "Surface Vehicle Atmospheric Considerations for Moon to Mars Exploration", ICES-2026-324 (NTRS 20260002050, PDF opened).
- "NASA Artemis requirements for sustained missions are targeting an average pressure of 8.2 psi (56.5 kPa) and a 34% oxygen concentration… less is known about oxygen concentrations above 30% oxygen, leading to flammability concerns such that NASA teams have alternatively performed testing utilizing a vehicle atmopshere that stays below 30% (average pressure of 9.6 psi (66.2 kPa) and a 28.5% oxygen concentration)."
- Table 2: Architecture 1 is 8.2 psi with an MOC of 37 %; Architecture 2 is 9.6 psi with an MOC of 30 %.
- The abstract names open areas where "standards or guidelines do not yet exist for cumulative mission decompression sickness risk and partial gravity compensation factors."
- **This matters for the challenge text.** Its "30% or greater… 10.2 psi or less" is consistent with both architectures, but NASA has an alternate atmosphere below 30 %.

### 5.2 Large-scale spacecraft fires (Saffire)

**Urban, Ruff, Ferkul, Easton, Johnston, Owens, Olson, Fortenberry, Graf, … T'ien, Liao, Fernandez-Pello, … Jomaas**, "Preliminary Results from the Saffire VI Experiment", ICES-2024 (NTRS 20240002981, PDF opened). The conclusion, verbatim:
> "the ambient concentrations of carbon monoxide and carbon dioxide rose significantly with the PMMA tests exceeding the 1-hour carbon dioxide limit and the 24-hour carbon monoxide limit. The smoke from the fire event was readily detected by an ionization detector and a light scattering system but a typical alarm threshold was only achieved at 981 seconds. By this time most of the hazardous gas release had occurred… the smoke and gaseous products are a much greater concern… Further work will be needed to extend these results to the partial gravity environment expected on future mission to the moon and Mars."

**Urban et al.**, "Fire Safety Implications of Preliminary Results from Saffire IV and V…", ICES-2021-266 (NTRS 20210011521, PDF opened). From the summary, verbatim:
- "Extinguishment of thin charring fuels at increased oxygen cannot be assumed to occur rapidly in quiescent conditions."
- "Overheated materials in quiescent conditions or in low-flow zones in low gravity can produce stratified fuel mixtures that can result in dramatic deflagrations during ignition."
- "Thick fuel flame growth was found to be dissimilar from that seen in NASA STD 6001 Test 1. This does not invalidate the test but does affect the interpretation of the test results"
- "a flame was seen to jump a 4.5 cm gap to ignite a previously warmed PMMA surface."

**Niehaus, Urban, Ruff, Berger, Easton**, "Spacecraft Fire Safety Predictions using Verified Saffire Model", ICES 2026 (NTRS 20260001600).
- An FDS model validated on Saffire is now used for scenarios: HCl fate, ECLSS shutoff, and a Li-ion battery heat-release rate "considerably higher than what was determined from the burning of solid fuels".

**Niehaus & Urban**, "Compartment Fire Modeling of a Crew Cabin in 1-g and Lunar-g", ASGSR 2024 (NTRS 20240015018).
- "in both the low and high HRR cases, the temperature in the cabin was higher in the Lunar-g case than in the 1-g case."

### 5.3 Detection (SAME / SAME-R lineage: Meyer, Mulholland, Urban, Ruff)
- **Fortenberry, Balasubramaniam, Urban**, AAAR 2023 (NTRS 20230013826): CFD of smoke transport in a lunar habitat. "Optimal smoke detector placement will depend on a combination of buoyant plume velocities, induced by partial gravity, and Environmental Control and Life Support Systems (ECLSS) parameters… must also address the need for rapid Lunar dust removal".
- **Fortenberry et al.**, decadal fire-detection white paper (NTRS 20210022143, PDF opened). Priorities, verbatim:
  1. "Identification of realistic fire scenarios and characterization of fire signatures from unstudied and understudied fuels. Fuels prioritized for immediate testing include LIBs and the crew clothing fabric to be selected for Artemis missions."
  2. "Evaluation of gravity impacts on fire signatures and plume transport."
  3. "Evaluation of exploration atmosphere impacts on fire signatures in reduced gravity."
  4. "Development of improved detection systems using data from spacecraft fire safety experiments… reduce nuisance alarms from suspended cabin and lunar dust."
- Classic SAME papers (Meyer, Mulholland et al., *Aerosol Sci. Technol.* 2015; *Fire Saf. J.* 2018) are cited in that white paper. They were not opened here.

### 5.4 Droplets, cool flames, gaseous flames (Nayagam, Williams, Dietrich, Stocker)
- **Williams & Nayagam**, "Cool-flame dodecane-droplet extinction diameters", *Combust. Flame* (2026, accepted manuscript; NTRS id 77379521988671; no abstract in NTRS).
- **Waddell, Dietrich, Nayagam**, "The Effect of Pressure on Radiative Losses in Hot, Warm, and Cool Microgravity Spherical Diffusion Flames", *Combust. Flame* 2026 (NTRS 20260002014). "These results demonstrated the importance of using the optically thick assumption to accurately account for radiative losses in these flames, which are crucial to capture flame behaviours such as radiative extinction and reignitions."
- **Stocker**, "Fire and Flame Research in the ISS Combustion Integrated Rack", USNCM 2025 (NTRS 20250001364). It states that CIR has run 14 independent experiments, and adds: "they have all featured laminar, non-premixed flames at near ambient pressures. Most have been axisymmetric or spherically symmetric." It also says "excessive radiative heat loss led to an absence of soot and often oscillations that led to quenching. Yet, it was found that microgravity flames of gaseous fuel can burn steadily despite the radiative heat loss."
- The decadal survey (opened) on cool flames: "low-temperature cool-flame combustion cannot be visibly observed", which it frames as a fire-safety protocol issue.
- **Not found or not opened in this pass:** recent BRE (Quintiere, Sunderland) journal results. Only theses were seen: Dehghani 2022 UMD dissertation, https://drum.lib.umd.edu/handle/1903/29303 **[U]**. Also missing: an E-FIELD (Dunn-Rankin) flight-results paper (only the 2023 PeleLM modeling preprint **[U]**), s-Flame/FLARE (Axelbaum), and T'ien and Fernandez-Pello papers after 2022 beyond those listed. A follow-up is needed if the direction leans on them.

### 5.5 Reviews and community roadmaps

**NASEM decadal survey, *Thriving in Space* (2023), ch. 2**, https://www.nationalacademies.org/read/26750/chapter/4 (opened):
> "Material flammability in microgravity (not just in 1 g but in partial gravity), however, can be higher than that in normal Earth's gravity. Therefore, the quantification of the difference as a function of partial gravity is important to universally use flammability index as the material screening method. The minimum limiting oxygen concentration (MLOC) in microgravity can allow comparison between MLOC and MOC/LOI to determine the quantitative differences. MLOC can be affected by flow velocity, flow direction, material thickness, presence of conductor, external heating, ambient pressure, and so on, and therefore requires a thorough assessment."

The same chapter: "Finding 2-1: Open data and software enable both funded scientists and the broader community."

**Gollner, Wichman, Liao, Carmignani et al.**, decadal white paper (NTRS 20210022402, opened). Co-signers include Dietrich, Fernandez-Pello, Olson, Nayagam, Quintiere and Williams.
- "our accumulated experiments and modeling have not yet led to an era of predictive fire safety during spaceflight as it has in the built-on-Earth (1g) environment."
- "BASS experiments… agreed with ground-based predictions of flammability, except that the limiting regimes… are expanded in actual (i.e., not simulated) microgravity."
- "available results suggest that Lunar and Martian gravity levels could actually enhance the propensity for concurrent-flow flame spread… This testing identified a 'sweet spot' for expanded flammability regimes… close to Lunar gravity".
- "a connection between actual microgravity and simulated microgravity… is completely absent for the condition of partial gravity. An open, and very challenging question is therefore: 'How does one simulate, on Earth, the partial gravity conditions encountered in destinations such as the Moon, or Mars?'"
- Further named needs: solid-phase kinetics; scale and geometry effects; Li-ion batteries ("Focused study is urgently needed"); and LES (large-eddy simulation) sub-grid assumptions "based solely on Earth observations".

**Ruff, Urban, Dietrich**, "Spacecraft Fire Safety Technology Development Plan For Exploration Missions", ICES-2020 (NTRS 20205000063, abstract).
- Exploration "will substantially expand this parameter space to include, extended durations, dormancy intervals, increased oxygen concentrations, partial gravity conditions and the presence of surface dust."

**Rojas-Alva & Jomaas (2022)**, "A historical overview of experimental solid combustion research in microgravity", *Acta Astronautica*, doi 10.1016/j.actaastro.2022.01.037 **[U]**. The abstract was seen via snippet; it reports that a handful of materials dominate the studies.

---

## 6. White space: what nobody has built

Inferred from §2–5. Each item is a gap, not yet a recommendation.

1. **The PSI-to-NASA-test-method bridge.**
   - NASA's own 1g-to-lunar "Flammability Compensation Factors" (ICES-2025-392), the WSTF UHOI data, and the "unexplained" lunar-g-below-extrapolation anomaly live in ICES/NTRS PDFs. None of the 70 competitor READMEs mentions compensation factors, and only one mentions WSTF.
   - A tool could place each PSI µg datapoint (BASS/BASS-II, Saffire, BRE) and each published lunar-g point (LUCI, drop-tower centrifuge) on the **same flammability map (O2 vs. effective flow), with branch labels (blowoff/CKL vs. quench/HTL)**. It would then show where the compensation-factor approach holds and where it breaks (the high-pyrolysis-temperature materials, Mars-g). Nobody has built this, and it speaks directly to the live HLS/NESC work.
   - **Caveat for R1:** "0g and 1g bound partial g" is contested by the field itself. Ferkul says lunar-g is "nearly the most flammable condition"; Urban says some materials are *less* flammable at lunar-g. A bound must be **branch-aware and non-monotone in g**, or it will be wrong. Liao (CWRU) holds the funded version of the naive idea.
2. **Detection and post-ignition hazard synthesis.**
   - Saffire VI's alarm at 981 s, after "most of the hazardous gas release", plus SMAC (spacecraft maximum allowable concentration) exceedances, SAME/SAME-R smoke statistics, DAFT dust vs. smoke, and the lunar-dust nuisance-alarm problem.
   - Competitors cluster on flammability. Only 4 of 70 READMEs mention toxicity or SMAC, and few treat detection beyond a list entry.
   - Gap: a detection-timeline view across investigations (time to alarm vs. time to hazardous CO/CO2), tied to the white paper's four priorities.
3. **Cross-investigation contradiction and anomaly ledger, physics-checked.**
   - Emberfall counts "58 open contradictions" from text, but nobody checks contradictions against a physical regime map.
   - Examples: BASS limits expanded vs. ground predictions; Saffire thick-fuel growth "dissimilar" from Test 1; the UHOI anomaly.
4. **Extraction accuracy as a first-class product feature.** Only 7 of 70 READMEs mention hand-check, precision or recall. A measured accuracy score on a hand-labelled PSI/NTRS sample is rare and maps directly to Validity and to "Best Use of Science".
5. **Coverage relative to the FM2 test matrix.**
   - FM2 is about to test one Phase-3 material at 8.2 psia and 37/33/29/25 % O2.
   - A tool that ranks PSI investigations by how much they inform *that specific planned test*, including which Phase-3 materials have any µg analog in PSI, is concrete and timely.
   - Competitors use generic "34 %" presets and do not reference the FM2 or NESC matrix.
6. **ML grounded in scaling.**
   - The field's own white paper asks for ML correlations between scarce µg data and abundant 1g data that "remain grounded in chemical and physical properties known to scale".
   - No ML model for NASA-STD-6001 MOC was found, and no µg-aware ML model either. A physics-feature model (Da, a radiative-loss proxy, pyrolysis temperature) with an honest baseline is open, though data scarcity is severe.
7. **Underserved user: the habitat or ECLSS designer, not the curious reader.** Competitors target "researchers" and "explorers aged 8-13". The open problems are owned by ECLSS and atmosphere teams: airflow set-points, detector placement, the 8.2/34 vs. 9.6/28.5 trade.

**Risks to note:**
- (a) MicroFire Atlas already does find, compare, rank, gap and refusal well. Matching it is table stakes, not differentiation.
- (b) The Space Apps rule that SI must not be used to come up with the idea means the decision memo must record Rokib's own choice and reasoning.
- (c) LUCI and lunar-g data are in NTRS, **not in PSI**. Using them is allowed ("at least one NASA data or resource") but must be labelled clearly as outside PSI.
