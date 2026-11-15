"""M-CARDS. One-off PSI API fetch, run BY HAND (never at build or request time). 07_data_plan §7.3.

    python3 -m pipeline.cards.fetch_psi            # fetch if the cache is missing
    python3 -m pipeline.cards.fetch_psi --refresh  # re-fetch and print a version/modifiedDate diff

CONTRACT
- fetch_all(out_dir=RAW_DIR/'psi_api', refresh=False) -> list[Path]: 1 search call
  (/geode-py/ws/repo/search?...fvalue=combustion%20science, expect 24 hits) + 24 investigation calls; polite delay;
  generic User-Agent (no personal details). Writes sanitised JSON + MANIFEST.csv.
- sanitise(inv) -> dict: contacts reduced to {firstName, lastName, roles, affiliation}; email/phone/fax/address
  removed; contacts whose only roles are contact roles (e.g. "Technical Point of Contact") are dropped entirely and
  counted in `contacts_removed`, so only the public investigation-team fields (PI, Co-I, Investigator, Project
  Scientist) remain; added/removed file lists reduced to counts by extension and folder; any e-mail address or
  phone number left in free text is replaced by a marker. The search cache drops the concatenated `Person` field.
- --refresh re-fetches and prints a diff of version/modifiedDate.

MANIFEST.csv columns: file, accession, url, bytes, sha256, retrieved, bytes_raw, sha256_raw, version, modifiedDate.
`bytes`/`sha256` describe the sanitised file on disk (what pipeline.sources.load_manifests verifies); `*_raw` describe
the API response before sanitising, so provenance survives the privacy step. The raw response is never written.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path, PurePosixPath

from pipeline.config import RAW_DIR, ROOT
from pipeline.provenance.chain import file_sha256

API = "https://psi.nasa.gov/geode-py/ws"
SEARCH_URL = (f"{API}/repo/search?q=&data_source=psi&type=investigation&size=500"
              "&ffield=Research%20Area&fvalue=combustion%20science")
INV_URL = API + "/repo/investigations/{acc}"
USER_AGENT = "psi-cards-snapshot/0.1 (public PSI API cache; no contact)"   # generic: no personal details
DELAY_S = 1.0
EXPECTED_HITS = 24
MANIFEST_FIELDS = ("file", "accession", "url", "bytes", "sha256", "retrieved", "bytes_raw", "sha256_raw", "version",
                   "modifiedDate")

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# Only unambiguous phone shapes (+1 216 433 1234, (216) 433-1234, 216-433-1234, 216.433.1234), so table numbers survive.
PHONE_RE = re.compile(r"(?:\+\d{1,3}[\s.-]?)?(?:\(\d{3}\)\s?|\b\d{3}[.-])\d{3}[.-]\d{4}\b")
CONTACT_KEEP = ("firstName", "midInitials", "lastName", "affiliation")
CONTACT_ONLY_ROLE = re.compile(r"point of contact|\bcontact\b", re.I)   # a contact role, not an investigator role
FILE_LISTS = ("added", "removed")


def _scrub(text: str) -> str:
    return PHONE_RE.sub("[phone removed]", EMAIL_RE.sub("[email removed]", text))


def _scrub_tree(node):
    if isinstance(node, dict):
        return {k: _scrub_tree(v) for k, v in node.items()}
    if isinstance(node, list):
        return [_scrub_tree(v) for v in node]
    if isinstance(node, str):
        return _scrub(node)
    return node


def _role_names(roles) -> list[str]:
    out = []
    for r in roles or []:
        name = r.get("annotationValue", "") if isinstance(r, dict) else str(r)
        if name.strip():
            out.append(name.strip())
    return out


def _file_summary(files: list) -> dict:
    """A file list reduced to aggregate counts (the full list is neither cached nor needed for cards)."""
    by_ext: Counter = Counter()
    by_folder: Counter = Counter()
    total = 0.0
    for f in files or []:
        name = str(f.get("file_name", ""))
        ext = PurePosixPath(name).suffix.lower().lstrip(".") or "(none)"
        by_ext[ext] += 1
        parts = PurePosixPath(str(f.get("remote_path") or "")).parts
        # remote_path looks like /Home/psi-data/PSI-25/<folder>/<file>; legacy rows may be shorter.
        folder = parts[4] if len(parts) > 5 else "(root)"
        by_folder[folder] += 1
        try:
            total += float(f.get("file_size") or 0)
        except (TypeError, ValueError):
            pass
    return {"n_files": sum(by_ext.values()), "total_bytes": int(total),
            "by_extension": dict(sorted(by_ext.items())), "by_folder": dict(sorted(by_folder.items()))}


def sanitise(inv: dict) -> dict:
    """Strip contact details and bulky file lists from one PSI investigation record (pure; input not modified)."""
    out = {k: v for k, v in inv.items() if k not in ("contacts", *FILE_LISTS)}
    if "contacts" in inv:
        kept, removed = [], 0
        for c in inv.get("contacts") or []:
            roles = _role_names(c.get("roles"))
            if not roles or all(CONTACT_ONLY_ROLE.search(r) for r in roles):
                removed += 1
                continue
            kept.append({**{k: str(c.get(k) or "") for k in CONTACT_KEEP if k != "midInitials" or k in c},
                         "roles": roles})
        out["contacts"] = kept
        out["contacts_removed"] = removed
    for key in FILE_LISTS:
        if key in inv:
            out[f"{key}_summary"] = _file_summary(inv[key])
    for key in ("experimentalTable", "images"):
        if isinstance(inv.get(key), list):
            out[key] = [{"file_name": f.get("file_name"), "file_size": f.get("file_size")} for f in inv[key]]
    return _scrub_tree(out)


def sanitise_search(res: dict) -> dict:
    """Search response -> hits' _source only, minus `Person` (names of every contact, incl. points of contact)."""
    hits = [{k: v for k, v in h.get("_source", {}).items() if k != "Person"}
            for h in res.get("hits", {}).get("hits", [])]
    return _scrub_tree({"total": len(hits), "hits": sorted(hits, key=lambda s: _acc_num(s.get("Accession", "")))})


def _acc_num(acc: str) -> int:
    m = re.match(r"PSI-(\d+)$", acc or "")
    return int(m.group(1)) if m else 10**9


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310 (fixed https host)
        return resp.read()


def _write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")


def read_manifest(out_dir: Path) -> dict[str, dict]:
    man = out_dir / "MANIFEST.csv"
    if not man.exists():
        return {}
    with open(man, encoding="utf-8", newline="") as fh:
        return {row["file"]: row for row in csv.DictReader(fh)}


def fetch_all(out_dir: Path | None = None, refresh: bool = False) -> list[Path]:
    out_dir = Path(out_dir) if out_dir else RAW_DIR / "psi_api"
    old = read_manifest(out_dir)
    if old and not refresh:
        return [out_dir / f for f in old]
    today = date.today().isoformat()
    rows: list[dict] = []
    written: list[Path] = []

    raw = _get(SEARCH_URL)
    search = json.loads(raw)
    clean = sanitise_search(search)
    if clean["total"] != EXPECTED_HITS:
        raise RuntimeError(f"search returned {clean['total']} combustion hits, expected {EXPECTED_HITS}")
    p = out_dir / "search_combustion.json"
    _write_json(p, clean)
    written.append(p)
    rows.append({"file": p.relative_to(out_dir).as_posix(), "accession": "search", "url": SEARCH_URL,
                 "bytes": p.stat().st_size, "sha256": file_sha256(p), "retrieved": today, "bytes_raw": len(raw),
                 "sha256_raw": hashlib.sha256(raw).hexdigest(), "version": "", "modifiedDate": ""})

    for acc in [h["Accession"] for h in clean["hits"]]:
        time.sleep(DELAY_S)
        url = INV_URL.format(acc=urllib.parse.quote(acc))
        raw = _get(url)
        inv = json.loads(raw)
        if inv.get("accession") != acc:
            raise RuntimeError(f"{url}: accession mismatch {inv.get('accession')!r}")
        p = out_dir / "investigations" / f"{acc}.json"
        _write_json(p, sanitise(inv))
        written.append(p)
        rows.append({"file": p.relative_to(out_dir).as_posix(), "accession": acc, "url": url,
                     "bytes": p.stat().st_size, "sha256": file_sha256(p), "retrieved": today, "bytes_raw": len(raw),
                     "sha256_raw": hashlib.sha256(raw).hexdigest(), "version": inv.get("version", ""),
                     "modifiedDate": inv.get("modifiedDate", "")})

    with open(out_dir / "MANIFEST.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=MANIFEST_FIELDS)
        w.writeheader()
        w.writerows(rows)

    if old:
        for r in rows:
            o = old.get(r["file"])
            if o is None:
                print(f"NEW      {r['file']}")
            elif (str(o.get("version")), o.get("modifiedDate")) != (str(r["version"]), r["modifiedDate"]):
                print(f"CHANGED  {r['file']}: version {o.get('version')} -> {r['version']}, "
                      f"modifiedDate {o.get('modifiedDate')} -> {r['modifiedDate']}")
        for f in set(old) - {r["file"] for r in rows}:
            print(f"GONE     {f}")
    return written


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m pipeline.cards.fetch_psi", description=__doc__.splitlines()[0])
    ap.add_argument("--refresh", action="store_true", help="re-fetch even if cached; print version diff")
    args = ap.parse_args(argv)
    paths = fetch_all(refresh=args.refresh)
    print(f"{len(paths)} files in {(RAW_DIR / 'psi_api').relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
