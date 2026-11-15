"""M-EXTRACT. Validate-then-fix loop for LLM-drafted values (pattern from OXIMO validation_loop.py, REWRITTEN).

CONTRACT
- extract_with_retry(call, validate, payload, max_retries=2) -> RetryResult
    call(payload, feedback: list[str] | None) -> dict      # one model call; model set explicitly by the caller
    validate(draft: dict) -> ValidationResult
  Sends the FULL source chunk every attempt (legacy truncated at 3,000 chars: do not). On final failure returns
  status='unextracted' with the last errors; never returns output that failed validation. Exceptions from `call`
  count as a failed attempt (fail closed), and are recorded.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Literal

from pipeline.extract.validate import ValidationResult


@dataclass
class RetryResult:
    status: Literal["extracted", "unextracted"]
    value: dict | None
    attempts: int
    errors: list[str] = field(default_factory=list)


def extract_with_retry(call: Callable[[Any, list[str] | None], dict], validate: Callable[[dict], ValidationResult],
                       payload: Any, max_retries: int = 2) -> RetryResult:
    """TODO(M-EXTRACT)"""
    raise NotImplementedError("TODO(M-EXTRACT): extract_with_retry")
