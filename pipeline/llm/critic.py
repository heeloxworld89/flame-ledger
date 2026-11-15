"""M-LLM. One critic pass over AI-drafted card summaries and ranking reasons (pattern from OXIMO debate.py +
debate_critic.j2, REWRITTEN with the Anthropic SDK and a tool schema; no jinja2, no UnifiedAdapter).

CONTRACT
- critique(sentences, sources, config) -> CriticResult{issues[{severity, description, suggestion, sentence_index}],
  approval: bool}. Criteria: every sentence cited; numbers match the cited source; no NEVER_CLAIM phrase.
- FAIL CLOSED: any API error, parse failure or missing field -> approval False with an issue saying why.
  (Legacy bugs avoided: approval ignored in round 1; failed call silently {}; unbound synthesis at max_rounds=0.)
- deterministic_screen(sentences) -> list[issue]: the no-LLM part (banned phrases, uncited sentences). Runs first.
Key: ANTHROPIC_API_KEY from the environment at call time. Never logged, never written to disk.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from pipeline.config import DEFAULT, Config
from pipeline.models import CitedSentence

# GUARDRAILS + DECISION never-claim list, as screenable phrases (case-insensitive). Extend via project-manager only.
NEVER_CLAIM = (
    "agrees with the compensation factor", "validates the compensation factor", "validated dataset",
    "moon flammability prediction", "predicted lunar", "certified", "pass/fail", "safety margin",
    "test 1 value", "moc value", "our method", "novel method", "new method",
)


@dataclass
class CriticResult:
    approval: bool
    issues: list[dict] = field(default_factory=list)


def deterministic_screen(sentences: list[CitedSentence]) -> list[dict]:
    """TODO(M-LLM)"""
    raise NotImplementedError("TODO(M-LLM): deterministic_screen")


def critique(sentences: list[CitedSentence], sources: dict[str, str], config: Config = DEFAULT) -> CriticResult:
    """TODO(M-LLM)"""
    raise NotImplementedError("TODO(M-LLM): critique")
