"""F7 評分函式 score 單元測試（規格 R37）。"""
from __future__ import annotations

from campus_planner.search.types import ScheduleStats, Weights
from campus_planner.search.violations import score


def test_score_matches_manual_calculation() -> None:
    """人工計算：100 - 10*3 - 5*2 - 8*1 - 2*4 + 20*0.5 = 54.0。"""
    stats = ScheduleStats(days=3, gaps=2, early=1, outside=4, favorite_ratio=0.5)
    assert score(stats, Weights()) == 54.0


def test_score_empty_schedule_is_100() -> None:
    assert score(ScheduleStats(), Weights()) == 100.0


def test_changing_weights_changes_recommendation_order() -> None:
    """換一組權重，推薦順序跟著變：A 天數少但有空堂，B 天數多但零空堂。"""
    plan_a = ScheduleStats(days=2, gaps=3)
    plan_b = ScheduleStats(days=4, gaps=0)

    prefer_fewer_days = Weights(days=20, gaps=2, early=0, outside=0, favorite=0)
    assert score(plan_a, prefer_fewer_days) > score(plan_b, prefer_fewer_days)

    prefer_no_gaps = Weights(days=2, gaps=20, early=0, outside=0, favorite=0)
    assert score(plan_b, prefer_no_gaps) > score(plan_a, prefer_no_gaps)