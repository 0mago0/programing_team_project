"""F8 解集合比對 compare_solutions 單元測試（成員 B 負責）。"""
from __future__ import annotations

from campus_planner.models import Course, TimeSlot
from campus_planner.search.compare import compare_solutions


def _c(cid: str) -> Course:
    return Course(cid, f"課程{cid}", 3, False, "王老師", 50, "A101", [TimeSlot(1, "3")])


def test_compare_identical_solutions() -> None:
    """兩組解集合完全相同時應回傳 True。"""
    c1, c2, c3 = _c("CS101"), _c("CS102"), _c("CS103")
    run_a = [[c1, c2], [c1, c3]]
    run_b = [[c1, c2], [c1, c3]]
    assert compare_solutions(run_a, run_b) is True


def test_compare_missing_solution() -> None:
    """其中一邊少一個可行解時應回傳 False。"""
    c1, c2, c3 = _c("CS101"), _c("CS102"), _c("CS103")
    run_a = [[c1, c2], [c1, c3]]
    run_b = [[c1, c2]]
    assert compare_solutions(run_a, run_b) is False


def test_compare_extra_solution() -> None:
    """其中一邊多一個可行解時應回傳 False。"""
    c1, c2, c3 = _c("CS101"), _c("CS102"), _c("CS103")
    run_a = [[c1, c2]]
    run_b = [[c1, c2], [c2, c3]]
    assert compare_solutions(run_a, run_b) is False


def test_compare_different_order_same_content() -> None:
    """解的順序與課表內課程順序不同，但實際內容相同時應回傳 True。"""
    c1, c2, c3 = _c("CS101"), _c("CS102"), _c("CS103")
    run_a = [[c1, c2], [c1, c3]]
    run_b = [[c3, c1], [c2, c1]]
    assert compare_solutions(run_a, run_b) is True
