"""M-RANK. Deterministic, transparent."""
from __future__ import annotations

from pipeline.config import MISSION_PRESETS
from pipeline.ranker import rank


def test_default_weights_sum_to_one():
    assert abs(sum(rank.DEFAULT_WEIGHTS.values()) - 1.0) < 1e-12


def test_rank_deterministic():
    from pipeline.cards.build import build_cards
    cards = build_cards()
    a, b = rank.rank_all(cards), rank.rank_all(cards)
    assert [r.model_dump() for r in a] == [r.model_dump() for r in b]
    assert [r.preset_id for r in a] == [p.id for p in MISSION_PRESETS]
    for res in a:
        assert len(res.rows) == 24
        for row in res.rows:
            assert abs(sum(c.contribution for c in row.components) - row.score) < 1e-9
            assert all(c.reason for c in row.components)


def test_presets_differ():
    from pipeline.cards.build import build_cards
    res = {r.preset_id: [x.investigation_id for x in r.rows] for r in rank.rank_all(build_cards())}
    assert res["iss"] != res["lunar"]


def test_null_card_fields_score_as_no_evidence():
    """A null card range is 'no evidence' (raw 0, reason says so), never imputed; a non-null range is never labelled so."""
    from pipeline.cards.build import build_cards
    cond = {"o2_fraction_overlap": "o2", "total_pressure_overlap": "pressure", "flow_regime_match": "airflow",
            "gravity_relevance": "gravity"}
    cards = {c.psi_id: c for c in build_cards()}
    for res in rank.rank_all(list(cards.values())):
        for row in res.rows:
            card = cards[row.investigation_id]
            for c in row.components:
                if c.name in cond:
                    r = getattr(card.conditions, cond[c.name])
                    is_null = r.lo is None and r.hi is None
                    assert c.reason.startswith(rank.NO_EVIDENCE) == is_null, (row.investigation_id, c.name)
                if c.reason.startswith(rank.NO_EVIDENCE):
                    assert c.raw == 0 and c.contribution == 0
