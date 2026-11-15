# Receipts for PROJECT_PAGE.md

Each number or factual claim on the project page, with the source it comes from. Repo files are listed with their path; NASA papers with their page or table.

| Claim on the page | Receipt |
|---|---|
| 24 PSI combustion investigations | `app/public/data/investigations.json` (24 cards); live Brief: "summarizes 24 NASA combustion studies (PSI)" (Brief.tsx:139) |
| Moon base "likely 30% or greater" O₂, 10.2 psi or less; no partial-gravity data in PSI yet; LUCI and FM2 may be added | `docs/CHALLENGE.md` (challenge text, verbatim) |
| 126 of 129 PSI-table runs matched; O20, O21, O22 unmatched; 0 key conflicts | `app/public/data/accuracy.json` → `join` |
| 17 flame limits from 16 ISS runs | live Brief panel text; `app/public/data/hero_ucurve.json` → `points` |
| Blind 99/110 (90.0%, Wilson 83.0–94.3%) | `accuracy.json` → `blind_correct`, `n_scored`, `blind_wilson_ci_low/high` (0.8298, 0.9432) |
| Adjudicated 100/110 (90.9%, 84.1–95.0%) | `accuracy.json` → `adjudicated_correct`, `wilson_ci_low/high` (0.8407, 0.9499) |
| Rules-only 88/110 (80.0%, 71.6–86.4%) | `accuracy.json` → `baseline.rules_only` = 0.8; `results/gold30_disagreements.md` l.3; `docs/plan/CHECKPOINTS.md` l.133; Wilson interval recomputed (0.716, 0.864) |
| 11 disagreements | `results/gold30_disagreements.md`; BOARD E1-2 |
| 30 runs, fixed seed, 20 random (stratified by PI) + 10 purposive | `pipeline/gold/sample.py` docstring; `accuracy.json` → `sample_seed` 20261114, `n_runs` 30 |
| 80% gate set before scoring; passed | `accuracy.json` → `gate.threshold` 0.8, `gate.passed` true; `docs/plan/CHECKPOINTS.md` (H10) |
| Ranker weights 0.1 / 0.1 / 0.2 / 0.2 / 0.2 / 0.2 | `app/public/data/rank.json` → `default_weights` |
| Lunar habitat preset 34% O₂ at 8.2 psia (EAWG) | `pipeline/config.py` MISSION_PRESETS; NTRS 20150021491; CLAIMS_LEDGER row 6 (VERIFIED) |
| Lunar alternate preset 28.5% at 9.6 psi | `pipeline/config.py`; ICES-2026-324 (NTRS 20260002050); CLAIMS_LEDGER row 6 (VERIFIED there; the PDF is not in data/raw, and the auditor did not re-check it) |
| Lunar top-ranked = BASS-II; O₂ range tops out at 22.2 vol%, 11.8 points below 34% | `rank.json` → `rankings[lunar]` row 1; live Brief "Top-ranked for the Moon-base preset:" line (Brief.tsx:140) |
| ISS cabin, rover, Mars presets "assumed" | `pipeline/config.py` (`"assumed"` basis); chips on screen read "[assumed]" |
| 13.6% O₂ final chamber reading at run O4 | PSI-25 CSV row 51 + TM-20210011385 Table A.5 (receipt on the O4 point; tour test checks `table=A.5`) |
| TM fitted boundary bottoms out near 13.5% O₂ | Panel A legend: "dotted: TM's stated minimum, ≈13.5% O₂"; TM Eq. 6.1 fit |
| O4 flow only bounded (below the fan calibration's range) | `hero_ucurve.json` O4 point → `u_last_stable_cm_s.method` = `bound_below_calibration`; fan calibration sheet note D1 |
| "the buoyant velocity is considered to be not determined in this paper" | ICES-2025-392 p. 10 §III.A (quoted in `compensation.json` provenance) |
| "35 cm/s could be considered to be a conservatively high estimate"; "not determined in this paper"; "worst-case 95% confidence interval slope" | ICES-2025-392 p. 10 (`passages.json` `ices2025_392_txt://p10/3`; live Brief box "One input its own paper calls …") |
| PMMA factor 1.9 printed (Table 2); 0.95 at 17 cm/s (our arithmetic) | ICES-2025-392 Table 2; `app/public/data/sensitivity.json` |
| Centrifuge: lunar limit "to be less than the extrapolated value (for any assumed buoyant velocity)" | ICES-2025-392 p. 9 (live Brief blind-spot box) |
| U_b marks 17 / 20 / 35 cm/s and their origins | `sensitivity.json` → `config.u_b_marks` (M17 ICES-2017-370, H74 Hirano via TM, I25 Takahashi via ICES-2025-392) |
| PMMA 1.96 at 35 cm/s (derived), printed 1.9; 0.95 at 17 cm/s | Panel B live readout; `compensation.json` PMMA row (printed 1.9, Table 2 p. 11); `pipeline/tests` `test_compensation_factor` (0.95 / 1.12 / 1.96) |
| Six materials in Panel C, centrifuge sign quoted for five (none stated for Beefy-T smolder) | `compensation.json` → 6 rows (PMMA, Polycarbonate, Nomex Velcro, P 213, Beefy-T flaming, Beefy-T smolder; smolder sign "unknown") |
| ~1.9-point coincidence, different quantities | `compensation.json` → `disclaimer`; GUARDRAILS rule 1 |
| BASS-II report computes at 1 atm | TM-20210011385 p. 11 (Brief gap-line note) |
| 476 indexed passages | `app/public/data/passages.json` (476) |
| Interpreter: Sonnet 5.5, ≤3 model calls, 1,500 output tokens, one retry, verbatim-quote check, banned-phrase check | `api/interpret.ts` header + `MAX_TURNS`, `MAX_OUTPUT_TOKENS`, `validateDraft`, `bannedHits` |
| Per-IP and daily limits | BOARD, Rokib's decisions Sun 04:3x (5/min/IP, $1/day then cached-only); `api/interpret.ts` |
| Five cached answers: four Opus 5.5, one Sonnet 5.5 | `app/public/data/interpreter_presets.json` → `answers[].model` |
| 24 card summaries by Opus 5.5 | `investigations.json` → `cards[].summary_model`; About footer |
| Pipeline AI step only for rows the rules leave unresolved; quote must match the source cell | `pipeline/bass2/ai_reconcile.py` docstring |
| Live-service outage message is distinct from the refusal | BOARD BLOCKER note (Sun 04:2x) |
| Tests: 165 Python, 65 front-end (vitest re-run Sun 15 Nov after the README change: 65 passed), narration, film browser test | last full run before this page: pytest 165 passed (9 xfail), vitest 65, narration 6/6, `app/e2e/tour.e2e.mjs` all passed |
| Film 28.1 s; ElevenLabs eleven_multilingual_v2, voice "George" | `docs/pitch/FILM_SCRIPT.md` (ffprobe 28.133 s); `app/public/tour/tour.json` → `voice`; `docs/plan/VOICE_SPEND.md` |
| 22 CSV files across 20 investigations; PSI-25 docs | `data/raw/psi_experimental_tables/MANIFEST.csv`; `data/raw/psi_bass2_docs/MANIFEST.csv` |
| NTRS titles, authors, years | NTRS API (`https://ntrs.nasa.gov/api/citations/<id>`), checked Sun 15 Nov; `data/raw/ntrs/MANIFEST.csv` |
| Hirano et al. 1974 citation and 20 cm/s | TM-20210011385 §6.1.5 text and its Ref. 32 |
| Takahashi 35 cm/s (Ref. 16) | ICES-2025-392 p. 10: "estimated by Takahashi16 to be 35 cm/s" |
| ormas-monitor derivation; OXIMO patterns | `NOTICE`; `README.md` "Prior work by the author"; `docs/plan/06_reuse.md` |
| Package versions (React 19, Vite 8, Tailwind 4) | `app/package.json` (19.3.1, 8.3.8, 4.3.5) |
| ~1.9-point gap: 13.5% µg minimum vs 15.4% 1 g upward limit with 4 cm/s | TM-20210011385 p. 76 and §6.1.5.5; GUARDRAILS rule 6 |
| Compensation factor = worst-case one-tailed 95% slope × U_b; conservative delta | ICES-2025-392 p. 10 §III.A |
| K = 1.44 not independent; 17 cm/s from the same fit | ICES-2017-370 p. 7; `sensitivity.json` (`independent=false`) |
