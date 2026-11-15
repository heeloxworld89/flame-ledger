"""M-B2-FACTS. The "never guess" rule (pattern from ormas-monitor report/facts.py: "Nothing here guesses... None...
'unknown'"; rewritten, not copied).

CONTRACT
- sourced(value, unit, prov, transform=None, confidence=None) -> SourcedValue; raises if prov is empty.
- unknown(reason) -> SourcedValue(value=None, null_reason='unknown: <reason>')   # source exists but is unclear
- unstated(what) -> SourcedValue(value=None, null_reason='unstated: <what>')     # no opened source says it
- The UI renders both as "unknown" but the receipt shows which. An unsupported field is None, never a default.
"""
from __future__ import annotations

from pipeline.models import Provenance, SourcedValue


def sourced(value, unit: str | None, prov: list[Provenance], transform: str | None = None, confidence: str | None = None) -> SourcedValue:
    """A value with >= 1 provenance entry. None is never accepted here: use unknown() / unstated()."""
    if value is None:
        raise ValueError("sourced() needs a value; use unknown() or unstated() for nulls")
    if not prov:
        raise ValueError("sourced() needs >= 1 provenance entry (non-negotiable 2)")
    return SourcedValue(value=value, unit=unit, prov=list(prov), transform=transform, confidence=confidence)


def unknown(reason: str) -> SourcedValue:
    """The source exists but is unclear, corrupt or conflicting."""
    if not reason or not reason.strip():
        raise ValueError("unknown() needs a reason")
    return SourcedValue(value=None, null_reason=f"unknown: {reason.strip()}")


def unstated(what: str) -> SourcedValue:
    """No opened source states this value."""
    if not what or not what.strip():
        raise ValueError("unstated() needs a description")
    return SourcedValue(value=None, null_reason=f"unstated: {what.strip()}")
