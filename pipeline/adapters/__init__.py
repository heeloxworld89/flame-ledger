"""Data adapters. ONE interface (base.DataAdapter), two implementations (Bass2Adapter, FlexAdapter).

The H10 fallback is `Config(hero_adapter="flex")`: a swap, not a rewrite.
"""
from pipeline.adapters.base import DataAdapter, get_adapter

__all__ = ["DataAdapter", "get_adapter"]
