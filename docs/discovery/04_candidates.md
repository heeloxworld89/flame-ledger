# 04 · Candidates (Loop 2: diverge, then merge)

**Inputs:** `02_data_inventory.md`, `03_*.md`, and `LOG.md` Loop 1.

**Honesty note:** R1 was already in context from the context-load session. The candidates below were generated from the Loop 1 evidence first, then checked against R1 at the end. Rokib makes the final choice; Space Apps rules say SI must not be used to come up with the idea (`03_landscape.md` §1.4). These are research inputs.

---

## Constraints the evidence imposes on every candidate

1. **The brief is the gate.** Summarize, rank and interpret, with a real AI layer (`docs/CHALLENGE.md`).
2. **Commodity features are table stakes, not a win.** About 88 rival repos already offer cited RAG chat, mission-preset ranking, "untested above X% O2" gap maps, 3D flames and "we refuse to predict" (`03_landscape.md` §3.2). MicroFire Atlas does these well.
3. **Usable data in 48 hours** is the 22 PSI experimental-table CSVs (open, CC0) plus open NTRS PDFs. It is not the video or raw archives (`02_data_inventory.md` §1).
4. **The naive partial-g bound is contested and already funded.**
   - Liao holds the PSI grant on it.
   - NASA's ICES-2025-392 already publishes 1g→lunar compensation factors (worst case 2.3 points O2).
   - The field reports both enhancement *and* reduction at lunar g (`03_landscape.md` §5.1).
5. **The demo is 30 seconds or 7 slides.** The core result must read on one screen.

---

## Fresh candidates (C1–C12)

| # | One-line pitch | User → decision | Data (in inventory?) | AI role (real?) | Rokib's edge | 30-s "aha" |
|---|---|---|---|---|---|---|
| **C1** | **Evidence Coverage Atlas**: an atmosphere × gravity × flow × material grid showing where any evidence exists | Habitat engineer → "is my design point covered?" | PSI tables + NTRS (yes) | Extraction + grounded Q&A (real) | Auditability | "Nothing above 22.2% O2 for solids in PSI" heatmap. **Commodity** (23/70 rivals have gap maps). |
| **C2** | **The BASS-II Flammability Map, rebuilt from the flight logs**: an LLM parses 129 free-text test logs into (material, geometry, O2, flow, outcome) steps, giving the first open machine-readable µg flammability boundary | Combustion researcher → reuse the data; check models against it | PSI-25 table, ReadMe, fan calibration (yes, downloaded) | **Core**: structured extraction of messy logs with verbatim spans, hand-checked accuracy | Controls, auditability | Each dot is a real ISS test step, clickable to its CSV cell; the U-curve appears. |
| **C3** | **Compensation-Factor Bridge**: one flammability map putting 1g limits (WSTF, published), µg low-flow (BASS-II, PSI) and lunar-g (ICES-2025-392 drop-tower centrifuge; LUCI slides) side by side, branch-labelled (blowoff vs quench), showing where NASA's 1g→lunar compensation approach agrees and where it breaks | Glenn/NESC flammability team; materials engineer → "how much de-rating does the evidence support, and where is it uncertain?" | PSI + published tables in open NTRS PDFs (yes, partly; LUCI is slides only) | Extraction of NTRS tables; interpreter explains each discrepancy with cited mechanisms | Bounds-with-assumptions mindset | Three facilities, three gravity levels, one map. "PMMA: µg low-flow 1.9 pts below 1g; lunar CF 1.9 pts at 35 cm/s." (Different quantities: show both, never merge.) 0/70 rivals mention compensation factors. |
| **C4** | **Time-to-Alarm vs Time-to-Harm**: across Saffire IV–VI and SAME/SAME-R, when did detectors alarm versus when CO/CO2 crossed exposure limits | ECLSS / detection engineer → detector type and placement, response time | SAME-R table (109 rows) in PSI; Saffire VI in NTRS, not PSI (partly) | Extraction of NTRS timelines; interpreter | Health monitoring, alarm-lag thinking | "Alarm at 981 s, after most hazardous gas release" (NTRS 20240002981). Only 4/70 rivals touch toxicity. **Thin PSI data.** |
| **C5** | **Contradiction Ledger, physics-checked**: pairs of findings that seem to disagree (silicone 1g-burns / µg-not; "Test 1 conservative" vs "not conservative"; 16% vs 15.4%; UHOI anomaly), each reconciled by a hidden variable (flow, thickness, which "0g", reference test) | Researcher, student → which claim applies to my regime | NTRS + PSI (yes) | Contradiction mining + regime-check agent (real) | NESC habit (pre-step Q2) | "These two NASA papers disagree. Here's the variable that reconciles them." Emberfall claims 58 contradictions, text-only. |
| **C6** | **FM2 Pre-flight Brief**: rank PSI evidence by how much it informs FM2's planned 8.2 psia, 37/33/29/25% test | FM2 / HLS team → what's known before flight | FM2 slides (NTRS) + PSI (yes) | Ranking + interpretation | — | Very timely, but a narrow user, and the material isn't named publicly. |
| **C7** | **Next-Experiment Value Ranker**: which test cell shrinks uncertainty most | Program planner | Depends on C2/C3 | Optimizer + explanation | Bounds | MicroFire's "Evidence Gain Planner" overlaps. |
| **C8** | **"Extinguished ≠ safe" suppression map**: FLEX's 274 droplet tests, extinction diameter vs O2/He/CO2/pressure, with the cool-flame branch | Suppression designer | PSI-69 (yes) | Extraction + interpretation | Absorbing state / second attractor (as an analogy only) | Hot-flame vs cool-flame extinction regions. 30/70 rivals mention FLEX. |
| **C9** | **Smoke-vs-dust discriminator**: SAME-R vs DAFT moments | Detector designer | DAFT table has only 3 rows (thin) | Classifier | — | **Data too thin.** Dies on data. |
| **C10** | **Flame-as-feedback explorer**: Lur'e / S-curve reduced model with local ISS margins | Theorist, student | Calibrate to 1 case | Little | Strong (ISS) | Pretty, but high correctness risk and weak prompt fidelity. |
| **C11** | **Witness-mode provenance**: every AI sentence and every number hash-chained to a PSI cell or NTRS page; a "verify this answer" button | All → trust | — | Critic agent rejects unsourced sentences | ormas-monitor `record/chain.py`; the Witness essay | A layer, not a product. |
| **C12** | **Atmosphere-Transfer Checker**: given a material's published 1g result at atmosphere A, apply the written NASA-STD-6016C exception (f) logic to say whether evidence transfers to atmosphere B (e.g., 30%/10.2 → 34%/8.2), then stack the µg and lunar evidence | Materials engineer at a commercial station or lander → "do I need to retest?" | 6016C text [U: confirm access]; published Test 1 / MOC values in NTRS (yes, partly) | Rule engine + interpreter (the AI explains; rules decide) | Proof-vs-heuristic tiers | "Your 30%/10.2 pass does *not* transfer to 34%/8.2: here's the clause." Risk: reads like certification. Must be framed as an evidence map. |

---

## Checked against the recommendations (`docs/recommendations/R1_*`)

| R1 element | Verdict after Loop 1 |
|---|---|
| Harmonized cards (Layer 1) | **Keep** as table stakes. Rivals have them, so build them fast from the 22 tables. |
| Partial-g bound via u_eff mixing law (Layer 2) | **Change.** NASA's own coordinate is stretch rate / Damköhler. NASA has published compensation factors and an open anomaly. "0g and 1g bound partial g" is contested, so any bound must be branch-aware and allow both signs. R1's insight survives as "read the outcome off the measured map" (bound the cause, not the effect). The novelty claim does **not** survive: we cross-check NASA's method, we don't invent it. |
| Prevention / detection / suppression views | Prevention gets the core. Detection becomes a C4-lite panel only if time allows. Suppression (C8) is a stretch. |
| Lur'e / ISS moonshot | **Drop** for 48 hours (C10). |
| SI layer (Layer 5) | **Keep, and sharpen.** The AI's hardest real job is C2 (parsing messy flight logs) plus C11 (source-checked answers). |
| Audit ledger | **Keep** (C11; reuse `record/chain.py`). |

---

## Merged leaders going into the kill round

**L1 = C2 + C3 + C11, inside a competent summarize/rank/interpret shell.**
- Working name: **"Goldilocks Map"** [placeholder].
- What it is: the first open flammability map rebuilt from PSI's own flight logs, shown next to NASA's 1g and lunar-g evidence, with every point traceable to source.
- The decision view: material × habitat atmosphere × gravity → the evidence stack (1g result, µg low-flow shift, lunar compensation factor) with sources and branch labels. No certification language.

**L2 = C5 + C1.** A physics-checked contradiction and coverage ledger across investigations: lower build risk and broader, but nearer to rivals.

**L3 = C4.** Detection lag vs hazard: the underserved angle, but thin PSI data.

**L4 = C12** as a feature of L1, not standalone (certification-language risk).

**L5 = C8.** The FLEX "extinguished ≠ safe" map: data-rich, but crowded.

## Kill questions for Loop 3

1. **C2 feasibility.** Do the BASS-II logs parse into coherent (O2, u, outcome) points? Do they show a quench branch at low u, with a minimum near 13.5–14.5% O2? How bad is the O2 drawdown during a burn (O4: 14.8→13.6)?
2. **Overlap.** Has a rival (FlameAtlas: "logistic quenching boundary on 47 SIBAL µg tests"; z1xO: "de Ris + Damköhler blowoff vs BASS-II") already shipped C2/C3?
3. **Physics.** Is the stretch-rate coordinate (a = 1.5U/r for rods; buoyant stretch) correct for putting rods, films and SIBAL on one map? What exactly do ICES-2025-392's compensation factors mean (ΔO2 at 35 cm/s, 95% CI)? Can they be shown beside BASS-II without mixing quantities?
4. **Utility.** Would a Glenn PI or habitat engineer keep it open?
5. **Buildability.** Can one person ship it in about 40 hours?
