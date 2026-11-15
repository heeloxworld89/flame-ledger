"""M-B2-TM. Appendix A extraction from the real PDF (data/raw/ntrs/TM-20210011385.pdf)."""
from __future__ import annotations

from collections import Counter

from pipeline.bass2 import tm_appendix
from pipeline.tests._marks import wave2


def test_extract_counts():
    rows = tm_appendix.extract_appendix_a()
    assert len(rows) == 126
    assert Counter(r.run_id[0] for r in rows) == Counter(tm_appendix.TABLE_COUNTS)
    assert all(r.cells.get(tm_appendix.O2_START) for r in rows)
    assert {"O20", "O21", "O22"}.isdisjoint({r.run_id for r in rows})


def test_o8b_observation():
    rows = {r.run_id: r for r in tm_appendix.extract_appendix_a()}
    obs = " ".join(rows["O8b"].cells.values())
    assert "78" in obs and rows["O8b"].pdf_page in tm_appendix.PDF_PAGES
