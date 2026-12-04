"""F7 候選課表統計 schedule_stats（規格 R36，D 的 TDD 案例）。

F3 的 timetable_stats 只能算已選課的學生；schedule_stats 直接計算任意一組候選課程，
空堂定義與 F3 相同。課程資料取自規格書 2.3.2 範例（M1、E1～E4）。
"""
from __future__ import annotations

import pytest

from campus_planner.models import Course, TimeSlot
from campus_planner.schedule_search import ScheduleStats
from campus_planner.search.stats import schedule_stats


def course(course_id: str, credits: int, *slots: tuple[int, str]) -> Course:
    return Course(course_id, course_id, credits, False, "老師", 30, "R101", [TimeSlot(d, p) for d, p in slots])


M1 = course("M1", 3, (1, "3"), (1, "4"))
E1 = course("E1", 3, (2, "1"), (2, "2"))
E2 = course("E2", 3, (3, "3"), (3, "4"))
E3 = course("E3", 2, (1, "6"), (1, "7"))
E4 = course("E4", 2, (2, "2"), (2, "3"))


# ---------- 正常案例 ----------

def test_same_day_gap_counts_as_one() -> None:
    """第一個測試（TDD 分配表）：M1＋E3 → 到校天數 1、空堂 1、早八 0。"""
    stats = schedule_stats([M1, E3])
    assert (stats.days, stats.gaps, stats.early) == (1, 1, 0)


def test_returns_schedule_stats() -> None:
    assert isinstance(schedule_stats([M1]), ScheduleStats)


@pytest.mark.parametrize(
    ("courses", "expected"),
    [   # 規格書 2.3.2 的 6 個可行課表：（天數, 空堂, 早八）
        ([M1, E2], (2, 0, 0)),
        ([M1, E2, E3], (2, 1, 0)),
        ([M1, E3, E4], (2, 1, 0)),
        ([M1, E1], (2, 0, 1)),
        ([M1, E2, E4], (3, 0, 0)),
        ([M1, E1, E3], (2, 1, 1)),
    ],
)
def test_example_plans_match_spec_table(courses: list[Course], expected: tuple[int, int, int]) -> None:
    stats = schedule_stats(courses)
    assert (stats.days, stats.gaps, stats.early) == expected


def test_order_of_courses_does_not_matter() -> None:
    assert schedule_stats([E3, M1, E1]) == schedule_stats([M1, E1, E3])


def test_outside_counts_periods_not_in_preferred() -> None:
    # 偏好第 3、4 節：M1 兩節都在內，E3 的第 6、7 節不在 → 2
    assert schedule_stats([M1, E3], preferred_periods=["3", "4"]).outside == 2


def test_favorite_ratio() -> None:
    # 偏好 E1、E2，只排入 E1 → 1/2
    assert schedule_stats([M1, E1], favorites=["E1", "E2"]).favorite_ratio == pytest.approx(0.5)
    assert schedule_stats([M1, E1, E2], favorites=["E1", "E2"]).favorite_ratio == pytest.approx(1.0)


def test_does_not_modify_input() -> None:
    courses = [E3, M1]
    preferred, favorites = ["3"], ["E3"]
    schedule_stats(courses, preferred, favorites)
    assert courses == [E3, M1] and preferred == ["3"] and favorites == ["E3"]
    assert M1.time_slots == [TimeSlot(1, "3"), TimeSlot(1, "4")]


# ---------- 邊界案例 ----------

def test_empty_schedule_is_all_zero() -> None:
    assert schedule_stats([], ["5"], ["E1"]) == ScheduleStats(0, 0, 0, 0, 0)


def test_unset_preferences_count_as_zero() -> None:
    """R36：preferred_periods、favorites 未設定時，偏好時段外與偏好課程比例皆為 0。"""
    stats = schedule_stats([M1, E1, E3])
    assert stats.outside == 0 and stats.favorite_ratio == 0


def test_gap_uses_period_order_across_9_and_a() -> None:
    """節次順序以 PERIOD_ORDER 為準：第 9 節與第 a 節相鄰，第 8 節與第 a 節之間空 1 節。"""
    night = course("N1", 2, (5, "8"), (5, "a"))
    assert schedule_stats([night]).gaps == 1
    assert schedule_stats([course("N2", 2, (5, "9"), (5, "a"))]).gaps == 0


def test_gaps_are_summed_per_day_not_across_days() -> None:
    # 星期一第 1 節、星期二第 9 節：各自只有一節，不算空堂；星期一有第 1 節 → 早八 1
    split = course("S1", 2, (1, "1"), (2, "9"))
    assert schedule_stats([split]) == ScheduleStats(days=2, gaps=0, early=1, outside=0, favorite_ratio=0)


def test_conflicting_slot_is_counted_once_for_gaps() -> None:
    # E1 與 E4 在星期二第 2 節衝堂：星期二佔第 1～3 節，沒有空堂，早八 1
    stats = schedule_stats([E1, E4])
    assert (stats.days, stats.gaps, stats.early) == (1, 0, 1)


def test_favorites_with_duplicates_are_counted_once() -> None:
    assert schedule_stats([M1], favorites=["M1", "M1", "E1"]).favorite_ratio == pytest.approx(0.5)
