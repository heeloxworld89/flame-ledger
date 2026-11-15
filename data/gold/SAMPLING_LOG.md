# Gold-30 sampling log

- Drawn: 2026-11-14 17:31 UTC+06:00, before any parser, calibration or outcome output exists (`records.json` is still the placeholder; `pipeline/bass2/reconcile.py` is unimplemented).
- Seed: 20261114. Attempts: seed 20261114: drawn, no outcome constraints (by design).
- Universe: the 129 runs in the PSI-25 CSV. Unit: one run.
- Purposive 10 (pre-registered in Wave 1, `pipeline/gold/sample.py`): O4, O8b, O10, O12, O22, P16, P22b, B16, T15, F3.
- Random, Bhattacharjee: B10, B7, B21
- Random, Ferkul: F4
- Random, Fernandez-Pello: P9, P14, P3b
- Random, Miller: M18, M1, M10, M3
- Random, Olson: O13b, O17, O1, O8a, O20
- Random, T'ien: T22, T3, T13, T11
- Spread: 23 distinct GMT test days (45, 49, 50, 51, 57, 100, 167, 174, 175, 177, 178, 183, 188, 189, 190, 192, 195, 196, 202, 203, 204, 213, 216); 23 distinct material strings; 6 PIs.
- Deviation from 07 §5.1: no balancing on provisional outcome classes and no outcome coverage constraints, because those need a rules-based outcome guess before blind labelling. Stratified by PI, then spread across test days and materials (two-pass seeded walk).
- Sheet: `docs/gold/LABEL_SHEET.csv`, SHA-256 `c2e7fa94cc69d99712e090a5973773b6ac3a349ecdd99186fc7d228c9f233779` (blank labels). Row order is a seeded shuffle (seed 20261115); the sheet does not mark purposive vs random.

## Pre-registered scoring (fixed before any label exists)

- Scored fields: outcome, extinction_o2_pct, o2_start_pct, fan_setting_raw (Rokib's Wave 2 field list). `notes` and `confidence` are not scored.
- Primary metric: micro field accuracy = correct / scored over the scored fields for all 30 runs, with a Wilson 95% interval. Also per field, outcome k/30, Olson-only, random-20 vs purposive-10, and rules-only vs rules+AI.
- outcome: exact enum match. o2_start_pct, extinction_o2_pct: numeric match within 0.05. fan_setting_raw: the numeric value of the token matches when both parse as one number (`.36` = `0.36`, `pot 6.0` = `6.0`); otherwise case- and whitespace-normalised string match.
- Gold `unclear`: scored. The pipeline is correct only if it abstains (null plus an anomaly-log entry).
- Gold `N/A`: excluded from the denominator, unless the pipeline asserted a value there, which counts as wrong.
- H10 accuracy criterion: micro >= 0.80 on the blind labels (the join criterion in CHECKPOINTS.md is unchanged). Gold is never edited to match the pipeline; adjudication changes need a one-line reason and are reported separately from the blind score.
