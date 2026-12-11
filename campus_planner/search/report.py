"""F8 比較表輸出 format_comparison（規格 R52；成員 D 以 TDD 開發）。"""
from __future__ import annotations

from collections.abc import Sequence

from .types import SearchRun


def format_comparison(runs: Sequence[SearchRun]) -> str:
    raise NotImplementedError
