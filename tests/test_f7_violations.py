"""F7 限制檢查 violations 單元測試（規格 R33-1、R33-2、R33-4）。"""
from __future__ import annotations

from campus_planner.data_manager import SchoolCatalog
from campus_planner.models import Course, Student, TimeSlot
from campus_planner.search.violations import violations


def _make_course(
    course_id: str,
    slots: list[tuple[int, str]],
    *,
    capacity: int = 30,
    required: bool = False,
) -> Course:
    return Course(
        course_id=course_id,
        name=f"課程{course_id}",
        credits=3,
        required=required,
        teacher="王老師",
        capacity=capacity,
        classroom="A101",
        time_slots=[TimeSlot(day, period) for day, period in slots],
    )


def _sample_catalog() -> SchoolCatalog:
    m1 = _make_course("M1", [(1, "1"), (1, "2")], required=True)
    e1 = _make_course("E1", [(2, "2")])
    e4 = _make_course("E4", [(2, "2"), (2, "3")])
    e5 = _make_course("E5", [(3, "5")], capacity=1)
    s1 = Student("S001", "測試生", "資工系", enrolled_courses=["E5"])
    return SchoolCatalog(
        courses={"M1": m1, "E1": e1, "E4": e4, "E5": e5},
        students={"S001": s1},
    )


def test_conflict_detected_with_day_and_period() -> None:
    """規格書第一個測試：M1 + E1 + E4 應回傳「E1 與 E4 星期二第 2 節衝堂」。"""
    catalog = _sample_catalog()
    courses = [catalog.courses["M1"], catalog.courses["E1"], catalog.courses["E4"]]
    assert violations(catalog, courses, ["M1"]) == ["E1 與 E4 星期二第 2 節衝堂"]


def test_no_violations_returns_empty_list() -> None:
    catalog = _sample_catalog()
    courses = [catalog.courses["M1"], catalog.courses["E1"]]
    assert violations(catalog, courses, ["M1"]) == []


def test_missing_required_course() -> None:
    catalog = _sample_catalog()
    courses = [catalog.courses["E1"]]
    assert violations(catalog, courses, ["M1"]) == ["缺少必修 M1"]


def test_full_course_detected_via_remaining_seats() -> None:
    catalog = _sample_catalog()
    courses = [catalog.courses["M1"], catalog.courses["E5"]]
    assert violations(catalog, courses, ["M1"]) == ["E5 已額滿"]


def test_collects_all_violations_at_once() -> None:
    """同時發生衝堂、缺必修、額滿時，必須一次全部列出。"""
    catalog = _sample_catalog()
    courses = [catalog.courses["E1"], catalog.courses["E4"], catalog.courses["E5"]]
    result = violations(catalog, courses, ["M1"])
    assert result == [
        "E1 與 E4 星期二第 2 節衝堂",
        "缺少必修 M1",
        "E5 已額滿",
    ]