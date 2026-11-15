"""Contract tests (pass in Wave 1). The schemas are the interface; these keep them honest."""
from __future__ import annotations

import json

import pytest
from jsonschema import Draft202012Validator
from pydantic import ValidationError

from pipeline import export_schemas
from pipeline.config import REFUSAL, SCHEMA_DIR
from pipeline.models import EXPORTED, PUBLISHED, InterpreterAnswer, Provenance, SourcedValue
from pipeline.publish import validate

SHA = "0" * 64


def test_schemas_on_disk_match_models():
    assert export_schemas.main(["--check"]) == 0, "run: python3 -m pipeline.export_schemas"


@pytest.mark.parametrize("stem", list(EXPORTED))
def test_every_schema_is_valid_2020_12(stem):
    schema = json.loads((SCHEMA_DIR / f"{stem}.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    assert schema["$schema"].endswith("2020-12/schema")


def test_every_published_file_validates(published):
    assert set(published) == set(PUBLISHED)
    for name, data in published.items():
        assert validate(PUBLISHED[name], data) == [], name
        assert isinstance(data["meta"]["placeholder"], bool)
        if data["meta"]["placeholder"]:
            assert data["meta"]["placeholder_reason"]


def test_placeholders_carry_no_science_numbers(published):
    """GUARDRAILS #4/#9: placeholder lists are empty and scores null."""
    for key in ("records", "anomalies", "cards", "points", "lines", "routes", "rows", "passages"):
        for name, data in published.items():
            if data["meta"]["placeholder"] and key in data:
                assert data[key] == [], f"{name}.{key} must be empty while placeholder"
    acc = published["accuracy.json"]
    if acc["meta"]["placeholder"]:
        assert acc["micro_accuracy"] is None and acc["gate"]["passed"] is None and acc["n_scored"] == 0


def test_refusal_is_exact_const_in_schema():
    schema = json.loads((SCHEMA_DIR / "interpreter_answer.schema.json").read_text())
    consts = [d["properties"]["text"].get("const") for d in schema["$defs"].values() if "text" in d.get("properties", {})]
    assert REFUSAL in consts
    assert REFUSAL == "Not in the PSI dataset or indexed NASA reports."


def test_refusal_text_must_be_exact():
    ok = {"kind": "refusal", "question": "q", "text": REFUSAL, "reason_code": "out_of_scope", "cached": False}
    InterpreterAnswer.model_validate(ok)
    assert validate("interpreter_answer", ok) == []
    bad = {**ok, "text": REFUSAL.rstrip(".")}
    with pytest.raises(ValidationError):
        InterpreterAnswer.model_validate(bad)
    assert validate("interpreter_answer", bad) != []


def test_uncited_sentence_is_rejected():
    ans = {"kind": "answer", "question": "q", "model": "m", "cached": True, "receipt_digest": None,
           "sentences": [{"text": "A sentence.", "citation_ids": []}],
           "citations": [{"id": "psi25://run/O4", "title": "t", "source_id": "psi25_csv", "locator": None, "cited_text": None}]}
    with pytest.raises(ValidationError):
        InterpreterAnswer.model_validate(ans)
    assert validate("interpreter_answer", ans) != []


def test_citation_ids_must_resolve():
    ans = {"kind": "answer", "question": "q", "model": "m", "cached": True, "receipt_digest": None,
           "sentences": [{"text": "A sentence.", "citation_ids": ["psi25://run/O99"]}],
           "citations": [{"id": "psi25://run/O4", "title": "t", "source_id": "psi25_csv", "locator": None, "cited_text": None}]}
    with pytest.raises(ValidationError):
        InterpreterAnswer.model_validate(ans)


def test_sourced_value_needs_prov_or_reason():
    with pytest.raises(ValidationError):
        SourcedValue(value=13.6, unit="vol%")
    with pytest.raises(ValidationError):
        SourcedValue(value=None)
    SourcedValue(value=None, null_reason="unstated: pressure not stated per test in any opened source")
    p = Provenance(source_id="psi25_csv", source_file="data/raw/x.csv", sha256=SHA,
                   locator="csv:row=51;col=Calibrated final O2 % by vol", quote="13.6")
    SourcedValue(value=13.6, unit="vol%", prov=[p])
    # the JSON Schema enforces the same rule for the TS side
    assert validate("sourced_value", {"value": 13.6, "unit": "vol%", "prov": [], "transform": None, "confidence": None, "null_reason": None}) != []


def test_provenance_rejects_bad_hash():
    with pytest.raises(ValidationError):
        Provenance(source_id="tm", source_file="x", sha256="abc", locator="l", quote="q")
