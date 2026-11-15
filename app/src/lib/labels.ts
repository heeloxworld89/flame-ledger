import type { ScoreComponent } from "../types/generated";

/** Display labels for ranker components. Raw enum values never render. */
export const COMPONENT_LABEL: Record<ScoreComponent["name"], string> = {
  o2_fraction_overlap: "O2 fraction",
  total_pressure_overlap: "Total pressure",
  fuel_class_match: "Fuel class",
  flow_regime_match: "Flow regime",
  fire_safety_role: "Fire-safety role",
  gravity_relevance: "Gravity relevance",
};
