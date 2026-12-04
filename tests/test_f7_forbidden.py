# tests/test_f_forbidden_slots.py
from __future__ import annotations

from campus_planner.models import PERIOD_ORDER, Course, TimeSlot
from campus_planner.search.forbidden import hits_forbidden


def course(course_id: str, slots: list[tuple[int, str]]) -> Course:
    return Course(course_id, f"課程{course_id}", 3, True, "林老師", 30, "A101",
                  [TimeSlot(day, period) for day, period in slots])


# ---------- 正常案例 ----------

def test_no_hit() -> None:
    result = hits_forbidden([course("A", [(1, "1"), (1, "2")])], [TimeSlot(2, "1")])
    assert result == []


def test_hit_one_slot() -> None:
    result = hits_forbidden([course("A", [(1, "1"), (1, "2")])], [TimeSlot(1, "2")])
    assert result == [TimeSlot(1, "2")]


def test_forbid_whole_day() -> None:
    whole_day = [TimeSlot(3, p) for p in PERIOD_ORDER]
    assert hits_forbidden([course("A", [(3, "5")])], whole_day) == [TimeSlot(3, "5")]


# ---------- 邊界案例 ----------

def test_adjacent_period_not_hit() -> None:
    assert hits_forbidden([course("A", [(1, "3")])], [TimeSlot(1, "4")]) == []


def test_same_period_other_day_not_hit() -> None:
    assert hits_forbidden([course("A", [(1, "3")])], [TimeSlot(2, "3")]) == []


def test_empty_forbidden_list() -> None:
    assert hits_forbidden([course("A", [(1, "3")])], []) == []


def test_empty_courses() -> None:
    assert hits_forbidden([], [TimeSlot(1, "3")]) == []


def test_multiple_courses_all_checked() -> None:
    courses = [course("A", [(1, "1")]), course("B", [(2, "2")])]
    assert hits_forbidden(courses, [TimeSlot(2, "2")]) == [TimeSlot(2, "2")]