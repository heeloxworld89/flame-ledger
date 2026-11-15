"""M-SRC. Source registry + hash check. The pipeline refuses to run on a hash mismatch (07_data_plan §1.1).

CONTRACT
- load_manifests() -> dict[str, str]: repo-relative path -> sha256, from every data/raw/**/MANIFEST.csv.
- verify(source_ids) -> dict[str, str]: source_id -> sha256 after recomputing with provenance.chain.file_sha256;
  raises SourceHashMismatch naming the file on any mismatch or missing manifest row.
- prov(source_id, locator, quote) -> Provenance: fills source_file and sha256 from the verified registry.
"""
from __future__ import annotations

import csv
import functools
from pathlib import Path

from pipeline.config import RAW_DIR, ROOT, SOURCES
from pipeline.models import Provenance
from pipeline.provenance.chain import file_sha256


class SourceHashMismatch(RuntimeError):
    pass


def load_manifests() -> dict[str, str]:
    """Repo-relative path -> sha256, from every data/raw/**/MANIFEST.csv."""
    out: dict[str, str] = {}
    for man in sorted(RAW_DIR.rglob("MANIFEST.csv")):
        with open(man, encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                rel = (man.parent / row["file"]).relative_to(ROOT).as_posix()
                out[rel] = row["sha256"].strip().lower()
    return out


@functools.lru_cache(maxsize=None)
def _verified(source_id: str) -> str:
    if source_id not in SOURCES:
        raise SourceHashMismatch(f"unknown source_id {source_id!r}")
    rel = SOURCES[source_id][0]
    want = load_manifests().get(rel)
    if want is None:
        raise SourceHashMismatch(f"{rel}: no MANIFEST.csv row")
    path = ROOT / rel
    if not path.exists():
        raise SourceHashMismatch(f"{rel}: file missing")
    got = file_sha256(path)
    if got != want:
        raise SourceHashMismatch(f"{rel}: sha256 {got} != manifest {want}")
    return got


def verify(source_ids: list[str]) -> dict[str, str]:
    """source_id -> recomputed sha256; raises SourceHashMismatch on any mismatch or missing manifest row."""
    return {sid: _verified(sid) for sid in source_ids}


def prov(source_id: str, locator: str, quote: str) -> Provenance:
    """Provenance with source_file and sha256 from the verified registry. Quote whitespace collapsed only."""
    q = " ".join(str(quote).split())
    return Provenance(source_id=source_id, source_file=SOURCES[source_id][0], sha256=_verified(source_id),
                      locator=locator, quote=q[:400])
