"""M-EXTRACT. Deterministic validator, retry loop, JSON recovery."""
from __future__ import annotations

from pipeline.extract import json_recovery, retry, validate
from pipeline.tests._marks import wave2


def test_quote_matching():
    assert validate.normalise_ws("  a \n b\t c ") == "a b c"
    assert validate.quote_in_source("blowoff  fan\n78", "x Blowoff blowoff fan 78 y")
    assert not validate.quote_in_source("fan 79", "blowoff fan 78")


@wave2("M-EXTRACT recover_json never repairs truncation, never mangles URLs")
def test_json_recovery():
    assert json_recovery.recover_json('{"a": 1') is None
    assert json_recovery.recover_json('x ```json\n{"u": "https://ntrs.nasa.gov/a"}\n``` y') == {"u": "https://ntrs.nasa.gov/a"}
    assert json_recovery.recover_json('pre {"a": {"b": "}"}} post') == {"a": {"b": "}"}}


@wave2("M-EXTRACT retry: failed validation -> unextracted, never kept")
def test_retry_fails_closed():
    calls = []

    def call(payload, feedback):
        calls.append(feedback)
        return {"x": 1}

    res = retry.extract_with_retry(call, lambda d: validate.ValidationResult(errors=["bad quote"]), payload="chunk", max_retries=2)
    assert res.status == "unextracted" and res.value is None and len(calls) == 3
