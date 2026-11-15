"""M-EXTRACT. JSON recovery, FALLBACK ONLY (tool-use output is already JSON). Pattern from OXIMO json_parser.py
(_try_json_block, _try_direct_parse, _try_brace_match), REWRITTEN.

CONTRACT
- recover_json(text) -> dict | None: try direct parse, then a ```json fenced block, then the first balanced {...}.
- NEVER strip comments (legacy regex mangles https:// URLs) and NEVER close truncated JSON (that invents structure).
  Truncated or invalid JSON returns None.
"""
from __future__ import annotations


def try_direct_parse(text: str) -> dict | None:
    """TODO(M-EXTRACT)"""
    raise NotImplementedError("TODO(M-EXTRACT): try_direct_parse")


def try_json_block(text: str) -> dict | None:
    """TODO(M-EXTRACT)"""
    raise NotImplementedError("TODO(M-EXTRACT): try_json_block")


def try_brace_match(text: str) -> dict | None:
    """TODO(M-EXTRACT): string-aware brace matching."""
    raise NotImplementedError("TODO(M-EXTRACT): try_brace_match")


def recover_json(text: str) -> dict | None:
    """TODO(M-EXTRACT)"""
    raise NotImplementedError("TODO(M-EXTRACT): recover_json")
