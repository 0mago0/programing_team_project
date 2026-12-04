"""F7 多條件最佳課表搜尋（規格 R32～R43）。

輸入必修、候選選修、學分上下限、不可上課時段與偏好條件，搜尋所有可行課表，依評分函式排序。
各項檢查與統計在 campus_planner/search/ 底下，各由負責成員以 TDD 開發；
本模組負責組合：find_schedules（E）與 format_search_result（A）於後續 TDD 中加入。
"""
from __future__ import annotations

from .search.stats import schedule_stats
from .search.types import MAX_ELECTIVES, Plan, ScheduleStats, SearchRequest, SearchResult, Weights

__all__ = ["MAX_ELECTIVES", "Plan", "ScheduleStats", "SearchRequest", "SearchResult", "Weights", "schedule_stats"]
