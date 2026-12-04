"""F7 共用資料結構的預設值（規格 R37、R42）。各檢查函式的測試由負責成員以 TDD 另外撰寫。"""
from __future__ import annotations

from campus_planner.schedule_search import MAX_ELECTIVES, Plan, ScheduleStats, SearchRequest, SearchResult, Weights


# ---------- 正常案例 ----------

def test_default_weights_follow_r37() -> None:
    w = Weights()
    assert (w.days, w.gaps, w.early, w.outside, w.favorite) == (10, 5, 8, 2, 20)


def test_request_lists_are_not_shared() -> None:
    a, b = SearchRequest(), SearchRequest()
    a.required.append("M1")
    a.weights.days = 30
    assert b.required == [] and b.weights.days == 10


# ---------- 邊界案例 ----------

def test_empty_result_is_not_feasible() -> None:
    assert SearchResult().feasible is False
    plan = Plan(("E2", "M1"), 6, ScheduleStats(days=2), 80)
    assert SearchResult(plans=[plan]).feasible is True


def test_max_electives_is_16() -> None:
    assert MAX_ELECTIVES == 16
