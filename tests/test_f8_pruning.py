"""F8 剪枝判斷 can_extend 單元測試（成員 C，規格 R46）。"""
from __future__ import annotations

from campus_planner.data_manager import SchoolCatalog
from campus_planner.models import Course, Student, TimeSlot
from campus_planner.search.pruning import can_extend
from campus_planner.search.types import SearchRequest


def _make_course(
    course_id: str,
    slots: list[tuple[int, str]],
    *,
    credits: int = 3,
    capacity: int = 30,
) -> Course:
    return Course(
        course_id=course_id,
        name=f"課程{course_id}",
        credits=credits,
        required=False,
        teacher="王老師",
        capacity=capacity,
        classroom="A101",
        time_slots=[TimeSlot(day, period) for day, period in slots],
    )


def _sample_catalog() -> SchoolCatalog:
    c1 = _make_course("C1", [(1, "1"), (1, "2")], credits=3)
    c_ok = _make_course("C2", [(2, "1")], credits=3)
    c_conflict = _make_course("C3", [(1, "2")], credits=2)
    c_heavy = _make_course("C4", [(3, "1")], credits=4)
    c_forbid = _make_course("C5", [(4, "5")], credits=2)
    c_full = _make_course("C6", [(5, "1")], credits=2, capacity=1)
    student = Student("S001", "測試生", "資工系", enrolled_courses=["C6"])
    return SchoolCatalog(
        courses={c.course_id: c for c in [c1, c_ok, c_conflict, c_heavy, c_forbid, c_full]},
        students={"S001": student},
    )


def test_can_extend_when_valid() -> None:
    catalog = _sample_catalog()
    req = SearchRequest(max_credits=6, forbidden=[TimeSlot(4, "5")])
    assert can_extend([catalog.courses["C1"]], catalog.courses["C2"], req, catalog) is True


def test_rejects_time_conflict() -> None:
    catalog = _sample_catalog()
    req = SearchRequest(max_credits=10)
    assert can_extend([catalog.courses["C1"]], catalog.courses["C3"], req, catalog) is False


def test_rejects_exceeding_max_credits() -> None:
    catalog = _sample_catalog()
    req = SearchRequest(max_credits=6)
    assert can_extend([catalog.courses["C1"]], catalog.courses["C4"], req, catalog) is False


def test_rejects_forbidden_slot() -> None:
    catalog = _sample_catalog()
    req = SearchRequest(max_credits=10, forbidden=[TimeSlot(4, "5")])
    assert can_extend([catalog.courses["C1"]], catalog.courses["C5"], req, catalog) is False


def test_rejects_full_course() -> None:
    catalog = _sample_catalog()
    req = SearchRequest(max_credits=10)
    assert can_extend([catalog.courses["C1"]], catalog.courses["C6"], req, catalog) is False


def test_supports_max_credits_int_interface_for_backtrack() -> None:
    """相容 backtrack.py 的 can_extend(chosen, course, max_credits) 介面。"""
    catalog = _sample_catalog()
    assert can_extend([catalog.courses["C1"]], catalog.courses["C2"], 6) is True
    assert can_extend([catalog.courses["C1"]], catalog.courses["C4"], 6) is False