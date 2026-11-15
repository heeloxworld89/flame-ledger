"""M-INDEX (BOARD I0): the passage index is the only text the interpreter may quote.

Source text here is rebuilt independently of pipeline.index.passages (raw file, own tag strip, own JSON read), so a
passage that is not a verbatim span of its source fails.
"""
from __future__ import annotations

import html
import json
import random
import re

import pytest

from pipeline.config import ROOT
from pipeline.extract.validate import quote_in_source
from pipeline.index import passages
from pipeline.provenance.chain import file_sha256
from pipeline.sources import load_manifests

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?<!\d)\(?\d{3}\)?[-. ]\d{3}[-.]\d{4}(?!\d)")


@pytest.fixture(scope="module")
def ps():
    return passages.build_passages()


def _independent_source_text(p) -> str:
    src = passages.all_sources()[p.source_id]
    raw = (ROOT / src.path).read_text(encoding="utf-8")
    if src.path.endswith(".json"):
        field = re.search(r"field=(\w+)", p.locator).group(1)
        return json.loads(raw)[field]
    if "<html" in raw[:200]:
        return html.unescape(re.sub(r"<[^>]+>", " ", raw.split("</head>", 1)[1]))
    return raw


def test_passages(ps):
    """test_misc_stubs.test_passages without the Wave 2 xfail: non-empty, unique ids, stable across runs."""
    assert ps and len({p.id for p in ps}) == len(ps)
    again = passages.build_passages()
    assert [(p.id, p.text) for p in again] == [(p.id, p.text) for p in ps]


def test_every_source_indexed_and_hash_verified(ps):
    man = load_manifests()
    by_src = {p.source_id for p in ps}
    assert {"tm_txt", "ices2025_392_txt", "ices2017_370_txt", "marcum2016_txt"} <= by_src
    assert sum(s.startswith("psi") and s.endswith("_api") for s in by_src) == 24
    for sid in by_src:
        rel = passages.all_sources()[sid].path
        want = man[rel]
        assert file_sha256(ROOT / rel) == want
        assert all(p.sha256 == want for p in ps if p.source_id == sid)
    assert not any("20000004509" in passages.all_sources()[p.source_id].path for p in ps)   # garbled OCR excluded


def test_query_returns_passage_with_source_id(ps):
    hits = passages.search(ps, "buoyant stretch constant K density ratio")
    assert hits and hits[0].source_id in {"ices2017_370_txt", "marcum2016_txt"}
    assert all(h.source_id and h.id.startswith(h.source_id + "://") for h in hits)
    hits = passages.search(ps, "BASS-II hypothesis materials microgravity adequate ventilation")
    assert any(h.source_id == "psi25_api" for h in hits)


def test_20_random_passages_are_verbatim(ps):
    for p in random.Random(20261114).sample(ps, 20):
        assert quote_in_source(p.text, _independent_source_text(p)), p.id


def test_shape_and_hygiene(ps):
    for p in ps:
        n = len(p.text.split())
        assert n <= passages.MAX_WORDS and len(p.text) <= passages.MAX_CHARS, p.id
        assert n >= passages.MIN_RUN_WORDS or p.source_id.endswith("_api"), p.id
        assert not EMAIL.search(p.text) and not PHONE.search(p.text), p.id
        assert p.text == " ".join(p.text.split())                      # whitespace already normalised
    words = sorted(len(p.text.split()) for p in ps)
    assert 60 <= words[len(words) // 2] <= 200                          # median chunk inside the target band


def test_tm_locators_printed_and_pdf(ps):
    tm = [p for p in ps if p.source_id == "tm_txt"]
    assert tm
    for p in tm:
        m = re.fullmatch(r"txt:printed_page=(\d+);pdf_page=(\d+)", p.locator)
        assert m and int(m.group(2)) == int(m.group(1)) + passages.TM_PDF_OFFSET
        assert p.page == int(m.group(1)) and p.id.startswith(f"tm_txt://p{p.page}/")
        assert p.page not in passages.TM_TABLE_PAGES                    # never Appendix A table cells
    # Spot anchor: the TM Summary opens on printed page 1 (PDF 9).
    assert tm[0].id == "tm_txt://p1/1" and tm[0].text.startswith("The Burning and Suppression of Solids (BASS)")


def test_no_reference_lists(ps):
    ref_entry = re.compile(r"(^|\s)\d{1,3}\. [A-Z][\w'’-]+, ([A-Z]\.)+[,;:]")
    assert not [p.id for p in ps if len(ref_entry.findall(p.text)) >= 2]


def test_all_passages_are_verbatim(ps):
    from pipeline.extract.validate import normalise_ws
    cache: dict[str, str] = {}
    for p in ps:
        key = p.source_id + ("" if not p.source_id.endswith("_api") else p.locator)
        if key not in cache:
            cache[key] = normalise_ws(_independent_source_text(p))
        assert p.text in cache[key], p.id
