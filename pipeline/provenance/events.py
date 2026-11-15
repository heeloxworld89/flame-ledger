"""Event vocabulary for the provenance log (pattern from ormas-monitor schema.py `EVENT_FIELDS` / `validate_event`;
rewritten, not copied).

CONTRACT
- EVENT_FIELDS maps each event name to its required fields (beyond seq/time/event/prev/hash).
- validate_event(line) -> list[str]: a list of problems; empty means valid. Never raises on bad input.
- Bookends: every run starts with `pipeline_start` and ends with `pipeline_end`.
"""
from __future__ import annotations

EVENT_FIELDS: dict[str, tuple[str, ...]] = {
    "pipeline_start": ("pipeline_version", "config"),
    "source_ingested": ("source_id", "path", "sha256"),
    "record_extracted": ("record_id", "adapter", "status"),
    "anomaly_logged": ("anomaly_id", "reason_code"),
    "gold_scored": ("gold_sha256", "micro_accuracy"),
    "bound_computed": ("route_id", "material"),
    "answer_cached": ("question", "kind", "receipt_digest"),
    "file_published": ("path", "schema", "sha256", "placeholder"),
    "pipeline_end": ("n_files",),
}


def validate_event(line: dict) -> list[str]:
    """TODO(M-PROV): return problems for a log line: unknown event, missing required field, wrong seq type.

    Wave 2 contract: never raises; `validate_event({"event": "nope"}) == ["unknown event 'nope'"]`.
    """
    raise NotImplementedError("TODO(M-PROV): validate_event")
