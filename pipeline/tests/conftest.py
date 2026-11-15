"""Shared pytest fixtures. Feature tests are xfail(strict=False) until Wave 2 fills the stub (reason names the task)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def fixtures_dir() -> Path:
    return FIXTURES


@pytest.fixture(scope="session")
def calibration_cases() -> dict:
    return json.loads((FIXTURES / "calibration_cases.json").read_text())


@pytest.fixture(scope="session")
def sensitivity_cases() -> dict:
    return json.loads((FIXTURES / "sensitivity_cases.json").read_text())


@pytest.fixture(scope="session")
def fixtures_index() -> dict:
    return json.loads((FIXTURES / "fixtures_index.json").read_text())


@pytest.fixture()
def published(tmp_path) -> dict:
    """Run the pipeline into a temp dir (placeholder mode allowed) and return {file name: parsed JSON}."""
    from pipeline.run import run
    pub, res, clean = tmp_path / "pub", tmp_path / "res", tmp_path / "clean"
    run(publish_dir=pub, results_dir=res, clean_dir=clean)
    return {p.name: json.loads(p.read_text()) for p in pub.glob("*.json")}
