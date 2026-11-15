# 05 · Kill round: synthesis

**Inputs:**
- `05_review_judge.md`
- `05_review_fire_safety.md`
- `05_physics_check.md` (with `scripts/physics_check_numbers.py`)
- `05_bass2_parse_probe.md` (with `scripts/bass2_parse_probe.py`)
- the main session's CO probe (`scripts/bass2_co_ratio.py`, logged in `LOG.md`)

## Verdicts on the top 5

| Leader | Data accessible? | Physics correct? | Already done? | Would a Glenn PI or habitat engineer use it? | Solo in ~40 h? | AI real? | Verdict |
|---|---|---|---|---|---|---|---|
| **L1:** BASS-II map + compensation-factor bridge + provenance | Yes. PSI CSV + TM Appendix A (open PDF) + fan calibration .xlsx (downloaded) | Yes, **only** as separate per-geometry maps, O2 intervals, three outcome classes, and the compensation factor kept apart from the BASS-II shift | The boundary itself was published (2015/2017); SIBAL boundaries are in rival repos. **Not done:** rod test-level limits with per-day calibration, the compensation factors, the buoyant-velocity sensitivity | Researcher: yes (test-level data with quotes). Habitat engineer: as an argument and a sensitivity view, not a number | Yes, if we don't build our own boundary model | Yes: reconciling messy CSV cells and wrapped appendix prose into records, scored against hand labels | **SURVIVES, reframed** (below) |
| **L2:** contradiction + coverage ledger | Yes | Classification only; fails Gate 4 | Emberfall: 58 text-mined contradictions | Training / literature review only | Yes | Yes | Folded into L1 as a "contradictions" card set |
| **L3:** alarm vs harm | Thin in PSI (Saffire VI is in NTRS) | A box model is fine, but sparsely calibrated | Mostly no | Panel-level | Panel only | Weak | Stretch panel inside L1 |
| **L4:** atmosphere-transfer checker | 6016C text not opened | Reads as certification | — | Dangerous | — | — | **KILLED** |
| **L5:** FLEX post-extinguishment map | Rich (274 rows + PSI-117 check CSVs) | OK if restricted to alkanes and labelled as droplet analog | Crowded (30/70 rivals) | Suppression researcher | Yes | Moderate | **Runner-up / fallback** |

## What killed or changed parts of L1

1. **"First open flammability map": KILLED.** The boundary was published by Olson & Ferkul. The honest claim is a *test-level reconstruction* with calibrated flows and quoted sources.
2. **Showing "1.9 = 1.9" as agreement: KILLED.**
   - The compensation factor is (upper-95% slope of the 1g WSTF fit) × an *assumed* 35 cm/s, on 0.8 mm sheets at 8.2 psia.
   - The BASS-II figure is a *measured* µg minimum on rods at about 1 atm.
   - Show them in separate panels.
3. **One stretch axis across geometries: KILLED.** Use a = (3/2)(U/r)(r/r₀)^½ with r₀ = 0.318 cm, for rods in concurrent stagnation flow only. Films, slabs, SIBAL and opposed-flow rods each get their own panel.
4. **Point O2 values: KILLED.**
   - An extinction that ends the test takes the final O2.
   - A stable intermediate step takes the interval [final, initial].
   - Ignition failure is a separate class.
5. **The CO lead: WEAKENED.** It is confounded by investigator series, so it is not a headline.
6. **Partial-g "bound" as a prediction: KILLED.**
   - The rod-map read-out at lunar g (13.7–13.9%) conflicts with NASA's thin-fuel finding that lunar g is "nearly the most flammable".
   - NASA's centrifuge shows the sign is material-dependent: PMMA, P213 and cotton came out below the extrapolation; polycarbonate and Nomex Velcro showed no enhancement.
   - It can only be shown as a labelled read-out next to that conflict.

## What survived and got sharper

**Both NASA routes from 1g to low or partial g hang on one quantity that NASA calls undetermined: the buoyant velocity / buoyant stretch.**

- **ICES-2025-392:** "given the absence of a common understanding of the relevant velocity, the buoyant velocity is considered to be not determined in this paper."
- **Compensation-factor route:** the PMMA factor is 1.9 points at 35 cm/s, 1.12 at 20 cm/s, and 0.95 at 17 cm/s. That is reproduced from Table 2 slopes (`05_physics_check.md`).
- **Zero-stretch route (ICES-2017-370 / Marcum 2016):** it estimates 13.40% with K = 1.44 (fitted) against 13.98% with the a-priori K = 0.82 (not conservative), versus 13.6% observed.

So the screen that matters is not a prediction. It is **an open, cited view of how much the 1g→Moon answer moves across the range of that one undetermined input, with NASA's own measured anchors and NASA's own contrary centrifuge results beside it.** This is R1's "bound the cause, not the effect", now in NASA's coordinates and with NASA's numbers.

## Gate status, projected for the refined L1

| Gate | Status | Condition / reason |
|---|---|---|
| 1 Prompt fidelity | At risk → pass | Cards and a mission ranking strip must be on the landing screen. |
| 2 Cross-investigation physics | Pass | Per-geometry panels; solids never share an axis with gas or droplet O2. |
| 3 Blind spot | Pass | Test 1 conservatism and the partial-g gap, in NASA's words. |
| 4 Correct math | Pass, if… | Stretch formula, intervals, the reproduced compensation factors, and both K values are all shown. |
| 5 Utility | Pass for researchers | Downloadable test-level data; a sensitivity view for engineers. |
| 6 30-s visual | Pass, if… | One hero screen with a strict script. |

All six gates are projections. Nothing is built yet, so each must be re-run at Tier 1.
