# DECISION: Flame in Freefall (NASA Space Apps 2026)

**Status:** decided by Rokib on 2026-11-14 (he approved the direction in `docs/PROPOSAL.md`).
**Binding rules:** [`docs/GUARDRAILS.md`](GUARDRAILS.md). They override anything below.
**Event:** Universal Event, with a registered teammate (eligibility requires 2 or more people). Rokib does all the work.
**Clock:** H0 = Sat Nov 14, 13:15 Dhaka. Submission closes **Sun Nov 15, 23:59 (+06)**, about H34.7. Source: Project Submission Guide.
**Resources:** an Anthropic API key (yes) and a Vercel account (yes; CLI logged in on this Mac, project `flame-freefall-psi`).
**Name:** *Flame Ledger*, subtitle "ISS fire tests, rebuilt with receipts" (chosen by Rokib, Sun 15 Nov). No "NASA" in the title or logo; NASA appears only as the data source.

> **Correction (Sat 2026-11-14, ~17:55 Dhaka, from PC-0 source extraction; data wins):** ICES-2025-392 Table 2 prints PMMA **1.9**; 1.96/1.12/0.95 are our arithmetic (100 × 0.00056 × U_b). K = 0.82 and 13.98% are **not published**: they are our derivation from Olson & T'ien 2000 Table 1 (K spread 0.80–0.84 → 13.96–13.99%). The "not determined" wording must be quoted exactly ("…the buoyant velocity is considered to be not determined in this paper."). "Flat sheets" and "upper-95%" are our glosses. Details: `docs/CLAIMS_LEDGER.md` (Corrections from PC-0).

## One-sentence pitch

A PSI dashboard that summarizes and ranks the 24 PSI combustion investigations for a chosen crew environment, then interprets the hardest open question (how a 1g flammability result translates to the Moon). It does this by rebuilding NASA's own ISS flame tests from the raw logs and showing how far each published 1g→low-g route moves with the buoyant term NASA calls "not determined": the buoyant velocity for the compensation factor, and the buoyant-stretch constant K for the zero-stretch extrapolation.

## User and the screen they cannot ignore

**Users:**
- **Primary:** combustion and fire-safety researchers (NASA Glenn, academia).
- **Secondary:** habitat and life-support engineers and students. They get an evidence argument, not numbers.

**The screen they cannot ignore: the PMMA bridge.**
- **Left:** BASS-II rod tests, rebuilt run by run from the PSI logs. They reach (or honestly fail to reach) NASA's published 13.5–13.6% O2 minimum.
- **Right:** NASA's two published routes, kept apart. Each has its own input and its own target condition.
  - **Compensation factor (ICES-2025-392).** A 1g→lunar ΔO2 for flat sheets at 8.2 psia. The U_b slider drives **only this route**. For PMMA the factor runs from 0.95 to 1.96 points as U_b goes from 17 to 35 cm/s. The slider marks are labelled by where each value comes from: 17 is the rod-tip equivalent (M17), 20 is Hirano, 35 is Takahashi via ICES-2025-392. This is a sweep across literature values, not a physical range.
  - **Zero-stretch extrapolation (ICES-2017-370 / Marcum 2016).** Predicts the µg rod minimum at about 1 atm. It is driven by **discrete K variants, not by the slider**.
    - K = 0.82 is a-priori (density ratio): 13.98%, against 13.6% observed. **This is the independent check.**
    - K = 1.44 was fitted on this µg boundary: 13.40%. It is **labelled "not independent".**
    - The line is built from TM Eq. 6.1, not from digitized 1g data.
  - The numbers are reproduced in `docs/discovery/scripts/physics_check_numbers.py`. (Reviewed in Wave 1 step 6, which flagged the circularity.)
- **Beside it:** NASA's centrifuge signs. The sign depends on the material.

## The three deliverables

1. **The BASS-II three-way rebuild.**
   - Inputs: the PSI-25 table, the Appendix A outcomes in NASA/TM-20210011385, and the per-day MSG fan calibration.
   - Output: per-run records with an O2 interval, calibrated flow with its error, an outcome class (ignition failure / extinction / blowoff), and a verbatim source quote on every field.
   - Accuracy is measured against a hand-labelled **gold-30** set. The data is downloadable.
2. **The hero screen.** Three panels, never merged:
   - Panel A: the U-curve in TM stretch coordinates, a = (3/2)(U/r)(r/r₀)^½ with r₀ = 0.318 cm.
   - Panel B: route sensitivity.
   - Panel C: the compensation-factor table plus the centrifuge signs.
3. **Explorer, ranker and interpreter.**
   - **Explorer:** 24 investigation cards, using the challenge's schema.
   - **Ranker:** a deterministic mission ranking with the score breakdown visible. The presets are ISS 21%/14.7, lunar 34%/8.2 @0.16g, alternate 28.5%/9.6, and rover; Mars is labelled "assumed".
   - **Interpreter:** grounded Claude tool use behind a server-side key. Every sentence is cited, otherwise it returns the exact refusal string. Preset answers are cached so the demo survives API failure.

## MVP vs stretch

**MVP, the H24 gate:**
- **a default "Brief" landing view on one screen** (this is Gate 1). It shows:
  - the lunar-preset top 5, with the score breakdown;
  - one cached, cited interpreter answer;
  - a hero thumbnail;
  - the accuracy badge, with its Wilson CI and the blind score.
- the explorer and ranker
- the rebuild (Olson concurrent rods, at minimum) with the accuracy badge
- Panels A and C
- receipts (one click shows the source of any value)
- a live Vercel URL

**Strong:**
- Panel B (route sensitivity with the U_b slider)
- the live interpreter, with cached presets
- the rebuild extended to all PIs, with the geometry panels kept separate

**Stretch:**
- a contradictions card set
- a sealed-vessel ΔCO/ΔCO2 panel (with the investigator-series confound shown)
- FLEX post-extinguishment

## Fallback: FLEX

**Trigger:** at **H10**, gold-30 rebuild accuracy is below **80%**, or the Appendix A join fails.

**Then:** switch the hero to the 274 FLEX droplet tests (PSI-69). The extinction-diameter map frames "extinguished ≠ safe" for alkanes, with a consistency check (not validation) against the PSI-117 CSVs (wording corrected Sat 14 Nov to match CHECKPOINTS). The explorer, ranker and interpreter are unchanged. The data-adapter interface has both BASS-II and FLEX implementations from Wave 1 onward.

## Never claim (verbatim from PROPOSAL.md §5)

- Never merge, or subtract between, the BASS-II shift and a compensation factor (the 1.9 = 1.9 match is a coincidence).
- Never present a partial-g read-out as a prediction.
- Never call 16% or 15.4% a Test 1 or MOC value.
- Never claim the method is new.
- Never carry rod results over to fabrics.

Plus every item in [`docs/GUARDRAILS.md`](GUARDRAILS.md).

## Rejected (details in `docs/PROPOSAL.md`)

| Idea | Why rejected |
|---|---|
| R1 as a novelty claim | NASA publishes compensation factors, and CWRU holds the PSI grant. |
| Lur'e/ISS moonshot | Correctness risk. |
| Atmosphere-transfer checker | Reads as certification. |
| Coverage atlas / RAG chat as the product | Commodity. |
| Smoke-vs-dust detection | The data is too thin. |
| Vision flame monitor | Video is too large, and lead time is unproven. |
| Detection-lag as the product | Not in PSI. |
| "Near-limit flames are dirtier" | Confounded. |

## SI-use disclosure

Space Apps rules require disclosure. Code, extraction and drafting are AI-assisted. Direction, choices and final judgement are Rokib's. This goes on the project page.
