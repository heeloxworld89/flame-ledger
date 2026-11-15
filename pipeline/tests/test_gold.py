"""M-GOLD. Pre-registered sample + scoring (07_data_plan §5)."""
from __future__ import annotations

from pipeline.gold import sample, score
from pipeline.tests._marks import wave2


def test_purposive_set_is_preregistered():
    assert sample.PURPOSIVE_10 == ("O4", "O8b", "O10", "O12", "O22", "P16", "P22b", "B16", "T15", "F3")
    assert sum(sample.RANDOM_PER_PI.values()) + len(sample.PURPOSIVE_10) == 30


def test_wilson():
    lo, hi = score.wilson95(24, 30)
    assert 0.6 < lo < 0.8 < hi < 0.95
    assert score.wilson95(0, 0) == (0.0, 1.0)


def test_draw_sample_deterministic():
    by_pi = {"Olson": [f"O{i}" for i in range(1, 23)], "Fernandez-Pello": [f"P{i}" for i in range(1, 26)],
             "Bhattacharjee": [f"B{i}" for i in range(1, 23)], "Miller": [f"M{i}" for i in range(1, 21)],
             "T'ien": [f"T{i}" for i in range(1, 30)], "Ferkul": ["F1", "F2", "F3", "F4"]}
    a = sample.draw_sample(by_pi, {})
    b = sample.draw_sample(by_pi, {})
    assert a.ids == b.ids and len(a.ids) == 30 and set(sample.PURPOSIVE_10) <= set(a.ids)


def test_score_cli_end_to_end_on_synthetic_labels(tmp_path, monkeypatch):
    """Synthetic labels (all 'unclear') in temp dirs: never locks or publishes anything real."""
    import csv
    import json
    import shutil
    from pipeline import config
    from pipeline.config import GOLD_DIR, ROOT
    from pipeline.gold.sample import read_label_sheet
    gdir, rdir, pdir = tmp_path / "gold", tmp_path / "results", tmp_path / "pub"
    for d in (gdir, rdir, pdir):
        d.mkdir()
    shutil.copy(GOLD_DIR / "gold30_sample.json", gdir)
    monkeypatch.setattr(config, "GOLD_DIR", gdir)
    monkeypatch.setattr(config, "RESULTS_DIR", rdir)
    monkeypatch.setattr(config, "PUBLISH_DIR", pdir)
    rows = read_label_sheet(ROOT / "docs" / "gold" / "LABEL_SHEET.csv")
    for r in rows:
        r.update(outcome="unclear", extinction_o2_pct="unclear", o2_start_pct=r["psi_o2_initial_cal"].strip(),
                 fan_setting_raw="unclear")
    fake = tmp_path / "filled.csv"
    with open(fake, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    rep = score.score(fake)
    assert (gdir / "gold30_blind_v1.csv").exists() and (pdir / "accuracy.json").exists()
    assert rep.per_field["o2_start_pct"].correct == 30 and rep.n == 120
    assert json.loads((pdir / "accuracy.json").read_text())["blind_accuracy"] == rep.blind_accuracy
    assert (rdir / "gold30_disagreements.md").read_text().startswith("# Gold-30 disagreements")
