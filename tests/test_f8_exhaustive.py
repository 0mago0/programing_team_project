"""F8 窮舉搜尋 exhaustive_search 的完整測試（成員 F，TDD）。放在 tests/test_exhaustive.py。

分四組：基本行為、限制條件、無解與邊界、與其他搜尋一致。
"""
from __future__ import annotations

import pytest

from campus_planner.data_manager import SchoolCatalog
from campus_planner.models import PERIOD_ORDER, Course, Student, TimeSlot
from campus_planner.schedule_search import find_schedules
from campus_planner.search.backtrack import backtrack_search
from campus_planner.search.exhaustive import exhaustive_search
from campus_planner.search.types import EXHAUSTIVE, SearchRequest


# ---------------------------------------------------------------- 測試資料

def make_course(cid: str, day: int, period: str, credits: int = 3, capacity: int = 30) -> Course:
    return Course(cid, f"課程{cid}", credits, False, "老師", capacity, "A101", [TimeSlot(day, period)])


def make_catalog(*courses: Course) -> SchoolCatalog:
    catalog = SchoolCatalog()
    for course in courses:
        catalog.courses[course.course_id] = course
    return catalog


@pytest.fixture
def three_free():
    """必修 R1 加上三門互不衝堂、各 3 學分的選修。"""
    return make_catalog(
        make_course("R1", 1, "1"),
        make_course("E1", 2, "1"),
        make_course("E2", 3, "1"),
        make_course("E3", 4, "1"),
    )


def mixed_catalog() -> SchoolCatalog:
    """E2、E3 衝堂；學分 1～4 不等，用來和其他搜尋比對。"""
    return make_catalog(
        make_course("R1", 1, "1", 3),
        make_course("E1", 1, "2", 2),
        make_course("E2", 2, "3", 3),
        make_course("E3", 2, "3", 2),
        make_course("E4", 3, "5", 4),
        make_course("E5", 4, "6", 1),
    )


# ---------------------------------------------------------------- 基本行為

def test_algorithm_name_and_size(three_free):
    run = exhaustive_search(three_free, SearchRequest(required=["R1"], electives=["E1", "E2", "E3"]))
    assert run.algorithm == EXHAUSTIVE
    assert run.size == 3
    assert run.finished is True
    assert run.problems == []


def test_zero_electives_only_required(three_free):
    run = exhaustive_search(three_free, SearchRequest(required=["R1"]))
    assert run.solutions == {("R1",)}
    assert (run.nodes, run.checked) == (1, 1)


def test_no_conflict_all_subsets_are_solutions(three_free):
    run = exhaustive_search(three_free, SearchRequest(required=["R1"], electives=["E1", "E2", "E3"]))
    assert run.count == 8
    assert ("E1", "E2", "E3", "R1") in run.solutions
    assert ("R1",) in run.solutions


def test_nodes_and_checked_without_pruning(three_free):
    """n 門選修：節點數 2^(n+1)-1、完整檢查 2^n 組，與可行解數無關。"""
    run = exhaustive_search(three_free, SearchRequest(required=["R1"], electives=["E1", "E2", "E3"]))
    assert run.nodes == 15
    assert run.checked == 8


def test_solution_tuple_is_sorted_and_order_independent(three_free):
    a = exhaustive_search(three_free, SearchRequest(required=["R1"], electives=["E3", "E1", "E2"]))
    b = exhaustive_search(three_free, SearchRequest(required=["R1"], electives=["E1", "E2", "E3"]))
    assert a.count == 8
    assert a.solutions == b.solutions
    assert all(list(s) == sorted(s) for s in a.solutions)


def test_seconds_is_recorded(three_free):
    run = exhaustive_search(three_free, SearchRequest(required=["R1"], electives=["E1", "E2", "E3"]))
    assert run.seconds > 0


# ---------------------------------------------------------------- 限制條件

def test_conflicting_electives_never_together():
    catalog = make_catalog(make_course("R1", 1, "1"), make_course("E1", 2, "1"), make_course("E2", 2, "1"))
    run = exhaustive_search(catalog, SearchRequest(required=["R1"], electives=["E1", "E2"]))
    assert run.solutions == {("R1",), ("E1", "R1"), ("E2", "R1")}
    assert run.checked == 4          # 衝堂的組合也要完整檢查，只是不算解
    assert run.nodes == 7


def test_credit_bounds_are_inclusive(three_free):
    request = SearchRequest(required=["R1"], electives=["E1", "E2", "E3"], min_credits=6, max_credits=9)
    run = exhaustive_search(three_free, request)
    # R1(3) 加 1～2 門選修：C(3,1) + C(3,2) = 6 組
    assert run.count == 6
    assert ("R1",) not in run.solutions
    assert ("E1", "E2", "E3", "R1") not in run.solutions


def test_forbidden_slot_excludes_course(three_free):
    request = SearchRequest(required=["R1"], electives=["E1", "E2", "E3"], forbidden=[TimeSlot(2, "1")])
    run = exhaustive_search(three_free, request)
    assert run.count == 4            # 只剩 E2、E3 的子集合
    assert all("E1" not in s for s in run.solutions)


def test_full_course_excluded():
    catalog = make_catalog(make_course("R1", 1, "1"), make_course("E1", 2, "1", capacity=1),
                           make_course("E2", 3, "1"))
    catalog.students["S1"] = Student("S1", "甲", "資工系", ["E1"])     # E1 容量 1，已被選走
    run = exhaustive_search(catalog, SearchRequest(required=["R1"], electives=["E1", "E2"]))
    assert run.solutions == {("R1",), ("E2", "R1")}
    assert run.size == 2             # size 是 F5 篩選前的候選門數


def test_elective_conflicting_with_required_excluded():
    catalog = make_catalog(make_course("R1", 1, "1"), make_course("E1", 1, "1"), make_course("E2", 2, "1"))
    run = exhaustive_search(catalog, SearchRequest(required=["R1"], electives=["E1", "E2"]))
    assert run.solutions == {("R1",), ("E2", "R1")}


def test_course_in_both_required_and_electives_counts_as_required(three_free):
    run = exhaustive_search(three_free, SearchRequest(required=["R1"], electives=["R1", "E1"]))
    assert all("R1" in s for s in run.solutions)


# ---------------------------------------------------------------- 無解與邊界

def test_required_over_max_credits_has_no_solution(three_free):
    run = exhaustive_search(three_free, SearchRequest(required=["R1"], electives=["E1"], max_credits=2))
    assert run.count == 0
    assert run.finished is True
    assert run.problems != []        # F5 會回報「必修學分已超過最高學分」


def test_min_credits_unreachable_reports_problem(three_free):
    run = exhaustive_search(three_free, SearchRequest(required=["R1"], electives=["E1", "E2"], min_credits=20))
    assert run.count == 0
    assert run.problems != []


def test_required_conflict_reports_problems(three_free):
    three_free.courses["R2"] = make_course("R2", 1, "1")           # 與 R1 衝堂
    run = exhaustive_search(three_free, SearchRequest(required=["R1", "R2"], electives=["E1"]))
    assert run.problems != []
    assert run.count == 0
    assert run.nodes == 0


def test_all_required_full_reports_problems():
    catalog = make_catalog(make_course("R1", 1, "1", capacity=1), make_course("E1", 2, "1"))
    catalog.students["S1"] = Student("S1", "甲", "資工系", ["R1"])
    run = exhaustive_search(catalog, SearchRequest(required=["R1"], electives=["E1"]))
    assert run.problems != []
    assert run.count == 0


def test_unknown_course_reports_problems(three_free):
    run = exhaustive_search(three_free, SearchRequest(required=["XX"], electives=["E1"]))
    assert any("XX" in problem for problem in run.problems)
    assert run.nodes == 0


def test_min_greater_than_max_reports_problems(three_free):
    run = exhaustive_search(three_free, SearchRequest(required=["R1"], electives=["E1"], min_credits=10, max_credits=5))
    assert run.problems != []
    assert run.nodes == 0


def test_time_limit_zero_stops_immediately(three_free):
    run = exhaustive_search(three_free, SearchRequest(required=["R1"], electives=["E1", "E2", "E3"]), time_limit=0)
    assert run.finished is False
    assert run.count == 0


def test_sixteen_electives_full_tree():
    courses = [make_course("R1", 1, "1")]
    for i in range(16):
        courses.append(make_course(f"E{i:02d}", 2 + i // len(PERIOD_ORDER), PERIOD_ORDER[i % len(PERIOD_ORDER)], credits=1))
    run = exhaustive_search(make_catalog(*courses),
                            SearchRequest(required=["R1"], electives=[f"E{i:02d}" for i in range(16)]))
    assert run.nodes == 2 ** 17 - 1
    assert run.checked == 2 ** 16
    assert run.count == 2 ** 16
    assert run.finished is True


def test_does_not_modify_catalog(three_free):
    before = {cid: (c.credits, list(c.time_slots)) for cid, c in three_free.courses.items()}
    exhaustive_search(three_free, SearchRequest(required=["R1"], electives=["E1", "E2", "E3"]))
    after = {cid: (c.credits, list(c.time_slots)) for cid, c in three_free.courses.items()}
    assert before == after
    assert three_free.students == {}


# ---------------------------------------------------------------- 與其他搜尋一致（R44、R48）

def test_same_solutions_as_backtrack():
    request = SearchRequest(required=["R1"], electives=["E1", "E2", "E3", "E4", "E5"], min_credits=6, max_credits=10)
    ex, bt = exhaustive_search(mixed_catalog(), request), backtrack_search(mixed_catalog(), request)
    assert ex.count > 0
    assert ex.solutions == bt.solutions


def test_nodes_not_less_than_backtrack():
    request = SearchRequest(required=["R1"], electives=["E1", "E2", "E3", "E4", "E5"], min_credits=6, max_credits=10)
    ex, bt = exhaustive_search(mixed_catalog(), request), backtrack_search(mixed_catalog(), request)
    assert ex.nodes > bt.nodes       # 回溯有剪枝，節點數一定比窮舉少


def test_same_solutions_as_find_schedules():
    request = SearchRequest(required=["R1"], electives=["E1", "E2", "E3", "E4", "E5"], min_credits=6, max_credits=10)
    plans = {plan.course_ids for plan in find_schedules(mixed_catalog(), request).plans}
    assert plans
    assert exhaustive_search(mixed_catalog(), request).solutions == plans
