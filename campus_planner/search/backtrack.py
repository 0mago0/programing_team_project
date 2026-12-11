"""F8 回溯搜尋 backtrack_search（規格 R44、R46、R50；成員 E 以 TDD 開發）。"""
from __future__ import annotations

from ..data_manager import SchoolCatalog
from .types import DEFAULT_TIME_LIMIT, SearchRequest, SearchRun


def backtrack_search(catalog: SchoolCatalog, request: SearchRequest,
                     time_limit: float = DEFAULT_TIME_LIMIT) -> SearchRun:
    """回溯搜尋所有可行課表（尚未實作）。"""
    raise NotImplementedError
