"""Cheap repo-level guardrail checks (pass in Wave 1, must keep passing)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_no_dropna_in_bass2():
    """07_data_plan §4 invariant: rows are never silently dropped."""
    for p in (ROOT / "pipeline" / "bass2").glob("*.py"):
        assert "dropna(" not in p.read_text(), p


def test_no_nasa_marks_in_app_assets():
    """GUARDRAILS #5: no NASA logos, insignia or patches."""
    bad = re.compile(r"(nasa|meatball|worm|insignia|patch)", re.I)
    for p in (ROOT / "app" / "public").rglob("*"):
        if p.is_file() and p.suffix.lower() in {".svg", ".png", ".jpg", ".jpeg", ".ico", ".webp", ".gif"}:
            assert not bad.search(p.name), p


def test_ignore_files_exclude_secrets_and_legacy():
    for name in (".gitignore", ".vercelignore"):
        text = (ROOT / name).read_text()
        for needed in ("legacy codebase/", "legacy research/", ".env", "docs/raw/", ".claude/", "node_modules"):
            assert needed in text, f"{name} must exclude {needed}"


def test_api_key_never_in_client_code():
    for p in (ROOT / "app" / "src").rglob("*.ts*"):
        t = p.read_text()
        assert "ANTHROPIC_API_KEY" not in t and "VITE_ANTHROPIC" not in t, p


# --------------------------------------------------------------------------------------------- banned phrases
# GUARDRAILS #1, #2, #5, #6 + gate review step 6. Scans every string in the published JSON and the comment-stripped
# source of app/src/**/*.ts(x). Case-insensitive. Comments are skipped (they explain the rules); api/ and the
# pipeline's critic are not scanned because their guardrail prompts must name the banned phrases.

BANNED: dict[str, re.Pattern] = {name: re.compile(rx, re.I) for name, rx in {
    "test1_or_moc_next_to_1g_limit": r"(\btest\s*1\b|\bmoc\b).{0,40}\b(16|15\.4)\s*%|\b(16|15\.4)\s*%.{0,40}(\btest\s*1\b|\bmoc\b)",
    "validates_compensation": r"validat(es|ed) .*compensation",
    "agrees_with": r"agrees? with",
    "margin_of_safety": r"margin of safety",
    "certif": r"certif",
    "lunar_prediction": r"predict(ion|s)? .*(moon|lunar)",
    "nasa_logo": r"nasa logo",
    "bare_zero_g": r"(?<![\d.])0\s*g\b",
}.items()}
# Only "margin of safety" may appear, and only inside a verbatim, attributed source field.
ATTRIBUTED_ONLY = {"margin_of_safety"}
ATTRIBUTED_KEYS = {"quote", "cited_text"}


def _hits(text: str, attributed: bool = False) -> list[str]:
    return [n for n, rx in BANNED.items() if rx.search(text) and not (attributed and n in ATTRIBUTED_ONLY)]


def _json_strings(node, key=None, parent=None):
    """Yield (string, attributed) for every string value in a JSON tree."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _json_strings(v, k, node)
    elif isinstance(node, list):
        for v in node:
            yield from _json_strings(v, key, parent)
    elif isinstance(node, str):
        attributed = key in ATTRIBUTED_KEYS or (key == "text" and isinstance(parent, dict) and ("prov" in parent or "source_id" in parent))
        yield node, attributed


def _strip_comments(src: str) -> str:
    src = re.sub(r"/\*[\s\S]*?\*/", lambda m: "\n" * m.group(0).count("\n"), src)   # keep line numbers
    return re.sub(r"(?<![:\"'])//[^\n]*", "", src)


def test_banned_phrase_regexes_bite():
    """Controls: each pattern catches a known-bad line and spares the canonical safe wording."""
    from pipeline.config import CF_TARGET_CONDITION, K_NOT_INDEPENDENT_LABEL, SENSITIVITY_CAPTION, ZS_TARGET_CONDITION
    from pipeline.models import COINCIDENCE_DISCLAIMER
    bad = {
        "test1_or_moc_next_to_1g_limit": ["Test 1 limit 16%", "15.4 % (MOC)", "MOC: 16%"],
        "validates_compensation": ["The rebuild validates the compensation factor"],
        "agrees_with": ["BASS-II agrees with ICES-2025-392", "these agree with"],
        "margin_of_safety": ["a 2-point margin of safety"],
        "certif": ["certified for lunar use", "Certification"],
        "lunar_prediction": ["a prediction for the Moon", "predicts lunar flammability"],
        "nasa_logo": ["NASA logo in header"],
        "bare_zero_g": ["the 0 g minimum", "0g vs 1g"],
    }
    for name, samples in bad.items():
        for s in samples:
            assert name in _hits(s), (name, s)
    for safe in (COINCIDENCE_DISCLAIMER, SENSITIVITY_CAPTION, CF_TARGET_CONDITION, ZS_TARGET_CONDITION,
                 K_NOT_INDEPENDENT_LABEL, "16% (1 g upward-burning limit, 2014 report)", "Lunar 0.16 g", "µg, quiescent",
                 "10 g", "Not a prediction."):
        assert _hits(safe) == [], safe
    assert _hits("a margin of safety", attributed=True) == []


def test_published_json_has_no_banned_phrases():
    import json
    files = sorted((ROOT / "app" / "public" / "data").glob("*.json"))
    assert files, "run python3 -m pipeline.run first"
    found = []
    for p in files:
        data = json.loads(p.read_text(encoding="utf-8"))
        if p.name == "passages.json":
            # The retrieval corpus: each passage "text" is a verbatim, hash-checked span of a NASA source (NASA's words,
            # e.g. "agree with", "0g"), not a claim of ours. Every other field is still scanned, and the interpreter
            # drops any of ITS OWN sentences that hit a banned phrase (api/interpret.ts validator).
            data = {**data, "passages": [{k: v for k, v in q.items() if k != "text"} for q in data.get("passages", [])]}
        for s, attributed in _json_strings(data):
            found += [(p.name, n, s[:80]) for n in _hits(s, attributed)]
    assert found == []


def test_app_source_has_no_banned_phrases():
    files = [p for p in (ROOT / "app" / "src").rglob("*.ts*") if p.suffix in {".ts", ".tsx"}]
    assert any(p.suffix == ".tsx" for p in files)
    found = []
    for p in files:
        for i, line in enumerate(_strip_comments(p.read_text(encoding="utf-8")).splitlines(), 1):
            found += [(str(p.relative_to(ROOT)), i, n, line.strip()[:80]) for n in _hits(line)]
    assert found == []
