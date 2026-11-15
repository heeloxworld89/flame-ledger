"""M-EXTRACT. Deterministic validator for extracted values. No LLM. A failed check is an ERROR, never a warning.

Pattern from OXIMO final_validator.py (error/warning lists, is_valid), REWRITTEN: the legacy validator fails open
(docs/plan/03_our_code.md, "Confirmed bug"); none of its code is ported.

CONTRACT
- normalise_ws(s) -> str: collapse all whitespace runs to one space, strip. The ONLY normalisation allowed on quotes.
- quote_in_source(quote, source_text) -> bool: normalise_ws(quote) is a substring of normalise_ws(source_text).
- reopen(prov) -> str: re-extract the text at prov.locator from prov.source_file (csv cell, xlsx cell, pdf table cell,
  docx paragraph, txt page). Raises LookupError if the locator does not resolve.
- validate_value(sv: SourcedValue) -> ValidationResult: every prov quote is verbatim at its locator; value parses from
  the quote (for direct values) or transform is set (for derived values); unit present for numbers.
- validate_record(record) -> ValidationResult: all leaves + outcome_evidence + limit_point.basis.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from pipeline.models import Provenance, Record, SourcedValue


@dataclass
class ValidationResult:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return not self.errors


def normalise_ws(s: str) -> str:
    """Collapse whitespace runs to one space and strip. The only normalisation allowed on quotes."""
    return " ".join(str(s or "").split())


def quote_in_source(quote: str, source_text: str) -> bool:
    """normalise_ws(quote) is a non-empty substring of normalise_ws(source_text). Case-sensitive."""
    q = normalise_ws(quote)
    return bool(q) and q in normalise_ws(source_text)


def reopen(prov: Provenance) -> str:
    """TODO(M-EXTRACT): locator grammar per config.SOURCES."""
    raise NotImplementedError("TODO(M-EXTRACT): reopen")


def validate_value(sv: SourcedValue) -> ValidationResult:
    """TODO(M-EXTRACT)"""
    raise NotImplementedError("TODO(M-EXTRACT): validate_value")


def validate_record(record: Record) -> ValidationResult:
    """TODO(M-EXTRACT)"""
    raise NotImplementedError("TODO(M-EXTRACT): validate_record")
