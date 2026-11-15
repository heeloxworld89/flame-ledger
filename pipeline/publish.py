"""Write a published JSON file only if it validates against its schema in schemas/. Fail closed.

Infrastructure, not feature code: used by pipeline.run for both placeholder and real outputs.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator
from pydantic import BaseModel

from pipeline.config import SCHEMA_DIR


@lru_cache(maxsize=None)
def validator(stem: str) -> Draft202012Validator:
    schema = json.loads((SCHEMA_DIR / f"{stem}.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def validate(stem: str, data: dict) -> list[str]:
    """Return a list of human-readable schema errors (empty means valid)."""
    return [f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}"
            for e in sorted(validator(stem).iter_errors(data), key=lambda e: list(map(str, e.absolute_path)))]


def write_validated(path: Path, stem: str, model: BaseModel) -> Path:
    data = model.model_dump(mode="json")
    errors = validate(stem, data)
    if errors:
        raise ValueError(f"{path.name} fails schema {stem}:\n  " + "\n  ".join(errors[:20]))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path
