"""Orchestrator + config + chain (pass in Wave 1)."""
from __future__ import annotations

import json

import pytest

from pipeline.config import DEFAULT, MISSION_PRESETS, Config
from pipeline.provenance import chain


def test_run_writes_all_files_and_log(tmp_path):
    from pipeline.run import run
    status = run(publish_dir=tmp_path / "p", results_dir=tmp_path / "r", clean_dir=tmp_path / "c")
    assert len(status) == 10
    assert (tmp_path / "r" / "bass2_accuracy.json").exists()
    ok, n, msg = chain.verify(tmp_path / "c" / "provenance_log.jsonl")
    gold = sorted(p.name for p in (tmp_path / "p" / "gold").glob("*")) if (tmp_path / "p" / "gold").exists() else []
    assert gold in ([], ["adjudication.json", "gold30_blind_v1.csv"])     # RB-3: published only with a matching lock
    assert ok and n == 12 + len(gold), msg


def test_flex_swap_is_config_only(tmp_path):
    from dataclasses import replace
    from pipeline.run import run
    run(replace(DEFAULT, hero_adapter="flex"), publish_dir=tmp_path / "p", results_dir=tmp_path / "r", clean_dir=tmp_path / "c")
    hero = json.loads((tmp_path / "p" / "hero_ucurve.json").read_text())
    assert hero["meta"]["adapter"] == "flex" and hero["y_axis"]["unit"] == "mol%"


def test_config_constants():
    c = DEFAULT
    assert c.r0_cm == 0.318 and set(c.k_candidates) == {1.44, 0.82}
    assert (c.u_b_min_cm_s, c.u_b_max_cm_s) == (17.0, 35.0)
    presets = {p.id: p for p in MISSION_PRESETS}
    assert (presets["iss"].o2_pct, presets["iss"].pressure_psia, presets["iss"].g) == (21.0, 14.7, 0.0)
    assert (presets["lunar"].o2_pct, presets["lunar"].pressure_psia, presets["lunar"].g) == (34.0, 8.2, 0.16)
    assert (presets["lunar_alt"].o2_pct, presets["lunar_alt"].pressure_psia) == (28.5, 9.6)
    assert presets["mars"].status == "assumed" and presets["rover"].status == "assumed"
    with pytest.raises(ValueError):
        Config(u_b_min_cm_s=40.0)


def test_chain_detects_tampering(tmp_path):
    p = tmp_path / "log.jsonl"
    with chain.ProvenanceLog(p, "2026-11-14T00:00:00+00:00") as log:
        log.write("pipeline_start", pipeline_version="x", config={})
        log.write("pipeline_end", n_files=0)
    assert chain.verify(p)[0]
    lines = p.read_text().splitlines()
    lines[0] = lines[0].replace('"x"', '"y"')
    p.write_text("\n".join(lines) + "\n")
    assert not chain.verify(p)[0]


def test_chain_is_reproducible(tmp_path):
    heads = []
    for name in ("a", "b"):
        with chain.ProvenanceLog(tmp_path / f"{name}.jsonl", "2026-11-14T00:00:00+00:00") as log:
            log.write("source_ingested", source_id="psi25_csv", path="p", sha256="0" * 64)
            heads.append(log.head)
    assert heads[0] == heads[1]
