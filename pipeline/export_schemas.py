"""Write schemas/*.schema.json from pipeline/models.py (the single source of truth).

Run:  python3 -m pipeline.export_schemas          (writes)
      python3 -m pipeline.export_schemas --check  (exit 1 if schemas/ is stale; used by tests)

Mode is 'serialization', so every field the pipeline always writes is `required` (clean TS types downstream).
"""
from __future__ import annotations

import json
import sys

from pipeline.config import SCHEMA_DIR, SCHEMA_VERSION
from pipeline.models import EXPORTED

DIALECT = "https://json-schema.org/draft/2020-12/schema"


def build_all() -> dict[str, dict]:
    out: dict[str, dict] = {}
    for stem, model in EXPORTED.items():
        schema = model.model_json_schema(mode="serialization")
        out[stem] = {"$schema": DIALECT, "x-schema-version": SCHEMA_VERSION, **schema}
    return out


def render(schema: dict) -> str:
    return json.dumps(schema, indent=2, ensure_ascii=False, sort_keys=False) + "\n"


def main(argv: list[str]) -> int:
    check = "--check" in argv
    SCHEMA_DIR.mkdir(parents=True, exist_ok=True)
    stale = []
    for stem, schema in build_all().items():
        path = SCHEMA_DIR / f"{stem}.schema.json"
        text = render(schema)
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(path.name)
        else:
            path.write_text(text, encoding="utf-8")
    if check and stale:
        print("stale schemas (run python3 -m pipeline.export_schemas):", ", ".join(stale))
        return 1
    if not check:
        print(f"wrote {len(EXPORTED)} schemas to {SCHEMA_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
