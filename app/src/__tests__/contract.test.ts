// @vitest-environment node
// Cross-language contract: every published JSON validates against schemas/ (ajv, draft 2020-12),
// and the TS constants match the schema consts written by pydantic.
import { describe, expect, it } from "vitest";
import { readFileSync, readdirSync } from "node:fs";
import Ajv2020 from "ajv/dist/2020";
import {
  CF_TARGET_CONDITION, DATA_FILES, DATASET_STATUS_LABEL, K_NOT_INDEPENDENT_LABEL, REFUSAL, SENSITIVITY_CAPTION,
  U_B_SWEEP_NOTE, ZS_LINE_BASIS, ZS_TARGET_CONDITION,
} from "../lib/contract";
import { CENTRIFUGE_SIGN_LABEL } from "../panels/Hero/CentrifugeOverlay";
import { GEOMETRY_LABEL } from "../panels/Hero/LeftUCurve";
import { COMPONENT_LABEL } from "../panels/Brief/Brief";

const schemaDir = new URL("../../../schemas/", import.meta.url);
const dataDir = new URL("../../public/data/", import.meta.url);
const load = (u: URL) => JSON.parse(readFileSync(u, "utf8"));
const schema = (stem: string) => load(new URL(`${stem}.schema.json`, schemaDir));

const PUBLISHED: Record<string, string> = {
  "records.json": "records_file", "anomalies.json": "anomalies_file", "investigations.json": "cards_file",
  "rank.json": "rank_file", "hero_ucurve.json": "ucurve_file", "sensitivity.json": "sensitivity_file",
  "compensation.json": "compensation_file", "accuracy.json": "accuracy_report",
  "interpreter_presets.json": "presets_file", "passages.json": "passages_file",
};

describe("contract", () => {
  it("DATA_FILES matches the published set and the files on disk", () => {
    expect(new Set(Object.values(DATA_FILES))).toEqual(new Set(Object.keys(PUBLISHED)));
    const onDisk = readdirSync(dataDir).filter((f) => f.endsWith(".json"));
    expect(new Set(onDisk)).toEqual(new Set(Object.keys(PUBLISHED)));
  });

  for (const [file, stem] of Object.entries(PUBLISHED)) {
    it(`${file} validates against ${stem}`, () => {
      const ajv = new Ajv2020({ strict: false, allErrors: true });
      const validate = ajv.compile(schema(stem));
      const ok = validate(load(new URL(file, dataDir)));
      expect(validate.errors ?? []).toEqual([]);
      expect(ok).toBe(true);
    });
  }

  it("refusal, dataset label and caption match the pydantic consts", () => {
    const text = JSON.stringify(schema("interpreter_answer"));
    expect(text).toContain(JSON.stringify(REFUSAL));
    expect(JSON.stringify(schema("accuracy_report"))).toContain(JSON.stringify(DATASET_STATUS_LABEL));
    expect(JSON.stringify(schema("sensitivity_route"))).toContain(JSON.stringify(SENSITIVITY_CAPTION));
  });

  it("Panel B route consts match the pydantic consts", () => {
    const text = JSON.stringify(schema("sensitivity_route"));
    for (const c of [CF_TARGET_CONDITION, ZS_TARGET_CONDITION, ZS_LINE_BASIS, K_NOT_INDEPENDENT_LABEL, U_B_SWEEP_NOTE]) {
      expect(text).toContain(JSON.stringify(c));
    }
  });

  it("every enum the UI displays has a label (raw enums never render)", () => {
    const row = schema("compensation_factor_row");
    expect(new Set(Object.keys(CENTRIFUGE_SIGN_LABEL))).toEqual(new Set(row.properties.centrifuge_sign.enum));
    const lp = schema("limit_point");
    expect(new Set(Object.keys(GEOMETRY_LABEL))).toEqual(new Set(lp.properties.geometry_class.enum));
    const rr = schema("rank_result");
    expect(new Set(Object.keys(COMPONENT_LABEL))).toEqual(new Set(rr.$defs.ScoreComponent.properties.name.enum));
  });

  it("ajv rejects K = 1.44 calibrated on the µg boundary but marked independent", () => {
    const ajv = new Ajv2020({ strict: false });
    const v = ajv.compile(schema("sensitivity_route"));
    const route = {
      route_id: "zero_stretch_extrapolation", material: "PMMA", label: "l", equation: "e", equation_source: "s",
      target_condition: ZS_TARGET_CONDITION, line_basis: ZS_LINE_BASIS, slider_driven: false,
      output: { name: "O2", unit: "vol%", formula: null, scale_default: "linear" }, line_points: [], observed: null,
      reproduced_by: "pipeline.sensitivity.routes", caption: SENSITIVITY_CAPTION,
      k_variants: [{ label: K_NOT_INDEPENDENT_LABEL, k: 1.44, basis: "calibrated_on_ug_boundary", independent: false,
        independence_label: K_NOT_INDEPENDENT_LABEL, parameters: [], estimate_o2_pct: null }],
    };
    expect(v(route)).toBe(true);
    const bad = structuredClone(route);
    bad.k_variants[0].independent = true;
    expect(v(bad)).toBe(false);
    expect(v({ ...route, input_range: [17, 35] })).toBe(false);
  });

  it("ajv rejects an altered refusal and an uncited sentence", () => {
    const ajv = new Ajv2020({ strict: false });
    const v = ajv.compile(schema("interpreter_answer"));
    expect(v({ kind: "refusal", question: "q", text: REFUSAL + " ", reason_code: "out_of_scope", cached: false })).toBe(false);
    expect(v({ kind: "answer", question: "q", model: "m", cached: true, receipt_digest: null,
      sentences: [{ text: "x", citation_ids: [] }], citations: [{ id: "a", title: "t", source_id: "s", locator: null, cited_text: null }] })).toBe(false);
  });
});