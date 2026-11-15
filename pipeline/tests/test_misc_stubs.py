"""M-LLM, M-PROV events, M-SRC, M-INDEX, M-B2-FACTS."""
from __future__ import annotations

import pytest

from pipeline import sources
from pipeline.bass2 import facts
from pipeline.index import passages
from pipeline.llm import critic
from pipeline.models import CitedSentence
from pipeline.provenance import events
from pipeline.tests._marks import wave2


@wave2("M-LLM deterministic screen flags never-claim phrases and uncited text")
def test_critic_screen():
    issues = critic.deterministic_screen([CitedSentence(text="The rebuild validates the compensation factor.", citation_ids=["x"])])
    assert issues


@wave2("M-LLM critic fails closed without an API key")
def test_critic_fails_closed(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    res = critic.critique([CitedSentence(text="A.", citation_ids=["x"])], {"x": "A."})
    assert res.approval is False and res.issues


@wave2("M-PROV validate_event")
def test_validate_event():
    assert events.validate_event({"event": "nope"}) == ["unknown event 'nope'"]


def test_sources_verify():
    got = sources.verify(["psi25_csv", "tm"])
    assert got["tm"].startswith("5ffa911f") and got["psi25_csv"].startswith("71e792bf")


def test_passages():
    ps = passages.build_passages()
    assert ps and len({p.id for p in ps}) == len(ps)


def test_facts():
    assert facts.unknown("x").value is None
    assert facts.unstated("pressure").null_reason.startswith("unstated")
    with pytest.raises(ValueError):
        facts.sourced(1.0, "vol%", [])
