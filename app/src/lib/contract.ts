// Contract constants mirrored from pipeline/config.py. A vitest checks them against schemas/.
export const REFUSAL = "Not in the PSI dataset or indexed NASA reports.";
export const DATASET_STATUS_LABEL = "candidate contribution pending expert review";
export const SENSITIVITY_CAPTION =
  "Sensitivity of NASA's published methods to an undetermined input. Not a prediction.";
// Panel B route consts (pipeline/config.py). The two routes have separate inputs and separate target conditions.
export const CF_TARGET_CONDITION =
  "1g→lunar ΔO2, 5.2 cm by 14.0 cm samples, 8.2 psia, one-tailed 95 percent confidence interval";
export const ZS_TARGET_CONDITION = "µg PMMA rod minimum, ~1 atm";
export const ZS_LINE_BASIS = "Built from TM Eq. 6.1 (NASA/TM-20210011385), not from digitized 1 g data.";
export const K_NOT_INDEPENDENT_LABEL = "K calibrated on this µg boundary; not independent";
export const U_B_SWEEP_NOTE = "Literature-value sweep across published buoyant velocities, not a physical range.";

// Published files (pipeline/models.py PUBLISHED). The app fetches exactly these from /data/.
export const DATA_FILES = {
  records: "records.json",
  anomalies: "anomalies.json",
  investigations: "investigations.json",
  rank: "rank.json",
  ucurve: "hero_ucurve.json",
  sensitivity: "sensitivity.json",
  compensation: "compensation.json",
  accuracy: "accuracy.json",
  presets: "interpreter_presets.json",
  passages: "passages.json",
} as const;

/** NOSUP-1. Shown on every view (app shell footer). Copy to be cleared by claims-auditor. */
export const NOT_SUPPORTED =
  "What this does not support: ventilation, detector or suppression decisions, or material approval. " +
  "It shows NASA's own evidence, how it was rebuilt, and where that evidence stops. " +
  "Partial-gravity readouts are sensitivity views, not forecasts.";

/** Brief: who the dashboard is for (Rokib's decision 6). A statement of intended use, not a claim that anyone uses it. */
export const WHO_FOR = [
  { who: "habitat materials engineer", what: "which space fire evidence reaches a candidate Moon-base atmosphere, and how much one published Moon-gravity estimate moves with an input its own paper did not determine." },
  { who: "PSI researcher", what: "NASA's BASS-II ISS flame-test data, rebuilt run by run ({joined} of {total} PSI-table runs matched to the NASA test report appendix); click any point to open the table cell and report page behind it." },
] as const;

/** Brief: Earth transfer, verbatim from the challenge text (docs/CHALLENGE.md line 28). */
export const EARTH_TRANSFER = {
  short: "On Earth: fine-water-mist extinguishers developed for the ISS, and better smoke detection and firefighter gear.",
  quote: "Fine-water-mist extinguishers developed for use on the ISS have practical applications here on Earth, and NASA technology has similarly led to improvements in terrestrial smoke detection and firefighter gear, including protective clothing and air tanks.",
  locator: "docs/CHALLENGE.md, line 28 (NASA Space Apps 2026 challenge text, \"Flame in Freefall\")",
} as const;
