"""M-CARDS. 24 investigation cards."""
from __future__ import annotations

from pipeline.cards import build, fetch_psi
from pipeline.publish import validate


def test_24_cards():
    cards = build.build_cards()
    assert len(cards) == build.EXPECTED_CARDS
    for c in cards:
        assert validate("card", c.model_dump(mode="json")) == []
        assert c.source_url.startswith("https://")
    no_table = {c.psi_id for c in cards if c.conditions.o2.null_reason == "no PSI experimental table"}
    assert set(build.NO_TABLE) <= no_table


def test_sanitise():
    inv = {"contacts": [{"firstName": "A", "lastName": "B", "email": "x@y", "phone": "1", "roles": ["PI"], "affiliation": "U"}]}
    out = fetch_psi.sanitise(inv)
    assert "email" not in out["contacts"][0] and "phone" not in out["contacts"][0]


def test_mechanism_quotes_are_verbatim_and_link_across_phases():
    """Gate 2: each mechanism quote is a verbatim (whitespace-collapsed) span of the PSI field it names, and at least
    one mechanism links investigations of three or more fuel phases."""
    import json
    import re
    from collections import defaultdict
    from pipeline.cards.build import _load_api
    from pipeline.config import PUBLISH_DIR
    ws = lambda t: re.sub(r"\s+", " ", t).strip()
    cards = json.loads((PUBLISH_DIR / "investigations.json").read_text())["cards"]
    phases = defaultdict(set)
    for c in cards:
        api = _load_api(c["psi_id"])
        for m in c["mechanisms"]:
            q = m["quote"]["text"]
            assert q in ws(api[m["field"]]), (c["psi_id"], m["mechanism"])
            assert not re.search(r"\bet al\b", q)
            phases[m["mechanism"]].add(c["fuel_phase"])
    assert max(len(v) for v in phases.values()) >= 3


def test_ai_summaries_cite_only_their_own_card_verbatim():
    """Cached AI summaries (scripts/cache_summaries.ts): every citation is this card's own record (psi://<id>[~n]),
    every citation id resolves, and every cited_text is verbatim card text (a string leaf, a flattened `key: value`
    line, or a condition range as the interpreter prints it)."""
    import re
    ws = lambda t: re.sub(r"\s+", " ", str(t)).strip()
    fmt = lambda v: f"{v:g}" if isinstance(v, float) else str(v)

    def lines(o, key=""):
        if isinstance(o, dict):
            for k, v in o.items():
                if k not in ("summary", "summary_citations", "summary_model", "flags"):
                    yield from lines(v, k)
        elif isinstance(o, list):
            for v in o:
                yield from lines(v, key)
        elif o is not None:
            yield ws(o)
            yield ws(f"{key}: {o}")

    for c in build.build_cards():
        if not c.summary:
            continue
        d = c.model_dump(mode="json")
        pool = list(lines(d))
        for r in (d.get("conditions") or {}).values():
            if r and r.get("lo") is not None:
                hi = f" to {fmt(r['hi'])}" if r.get("hi") not in (None, r["lo"]) else ""
                pool.append(ws(f"{fmt(r['lo'])}{hi} {r.get('unit') or ''}"))
        ids = {x.id for x in c.summary_citations}
        assert 1 <= len(c.summary) <= 2
        assert all(i == f"psi://{c.id}" or i.startswith(f"psi://{c.id}~") for i in ids), c.psi_id
        assert {i for s in c.summary for i in s.citation_ids} <= ids
        for x in c.summary_citations:
            assert x.cited_text and any(ws(x.cited_text) in p for p in pool), (c.psi_id, x.id, x.cited_text)
        assert not any(f.startswith("null:summary") for f in c.flags)
