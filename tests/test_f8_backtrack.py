"""F8 回溯搜尋 backtrack_search 單元測試（規格 R44、R46、R47、R50；TDD 成員 E）。

資料與預期結果用 B 的 tests/f7_data.py（規格書 V4.0／V5.0 第 2.3.2 節）：
必修 M1，候選選修 E1～E5，學分 6～8；E5 額滿由 F5 事先排除，剩 E1～E4 依序決定選或不選。
V5.0 2.3.2 的回溯決策樹人工算出：節點 19、走到底完整檢查 6 組、可行解 6 個。
"""
from __future__ import annotations

from f7_data import EXPECTED_PLANS, make_catalog, request

from campus_planner.models import TimeSlot
from campus_planner.schedule_search import find_schedules
from campus_planner.search.backtrack import backtrack_search
from campus_planner.search.types import BACKTRACK

EXPECTED_SOLUTIONS = {plan[0] for plan in EXPECTED_PLANS}


# ---------- 正常案例 ----------

def test_example_visits_19_nodes_and_finds_six_solutions() -> None:
    """TDD 第一個測試（規格書 V5.0 3.2 節）：nodes 19、6 個可行解與 EXPECTED_PLANS 相同。"""
    run = backtrack_search(make_catalog(), request())
    assert run.nodes == 19
    assert run.solutions == EXPECTED_SOLUTIONS
    assert run.count == 6


def test_example_run_record() -> None:
    """R46、R47：走到底的 6 組正好都是可行解；記錄演算法名稱、候選門數與完成狀態。"""
    run = backtrack_search(make_catalog(), request())
    assert run.algorithm == BACKTRACK
    assert run.size == 5                        # F5 篩選前的候選選修門數
    assert run.checked == 6
    assert run.finished is True
    assert run.problems == []
    assert run.seconds >= 0


def test_same_solutions_as_f7() -> None:
    """R47：可行解與 F7 find_schedules 找到的課表相同。"""
    catalog = make_catalog()
    f7 = find_schedules(catalog, request())
    assert backtrack_search(catalog, request()).solutions == {plan.course_ids for plan in f7.plans}


def test_forbidden_slot_removes_elective_before_search() -> None:
    """R44：禁止時段由 F5 事先排除 E1，剩 E2～E4。"""
    run = backtrack_search(make_catalog(), request(forbidden=[TimeSlot(2, "1")]))
    assert run.solutions == {("E2", "M1"), ("E2", "E3", "M1"), ("E3", "E4", "M1"), ("E2", "E4", "M1")}


# ---------- 邊界案例 ----------

def test_only_required_course() -> None:
    """0 門選修：只有起點一個節點，必修本身就是唯一的可行解。"""
    run = backtrack_search(make_catalog(), request(electives=[], min_credits=3, max_credits=3))
    assert (run.nodes, run.checked) == (1, 1)
    assert run.solutions == {("M1",)}


def test_no_solution_prunes_early() -> None:
    """學分剛好 13 時無解：只走 8 個節點就全部剪掉（剪枝 1、3），沒有組合走到底。"""
    run = backtrack_search(make_catalog(), request(min_credits=13, max_credits=13))
    assert run.solutions == set()
    assert (run.nodes, run.checked) == (8, 0)
    assert run.finished is True and run.problems == []


def test_elective_order_does_not_change_solutions() -> None:
    """R47：候選選修順序不同，決策樹不同，但可行解集合相同。"""
    run = backtrack_search(make_catalog(), request(electives=["E5", "E4", "E3", "E2", "E1"]))
    assert run.solutions == EXPECTED_SOLUTIONS


def test_time_limit_zero_stops_search() -> None:
    """R50：超過時間上限就停止，finished 為 False，只保留停止前找到的解。"""
    run = backtrack_search(make_catalog(), request(), time_limit=0)
    assert run.finished is False
    assert run.solutions <= EXPECTED_SOLUTIONS
    assert run.nodes < 19


# ---------- 錯誤案例 ----------

def test_unknown_course_is_reported_without_search() -> None:
    """R44：R32 輸入錯誤時不搜尋，節點數為 0。"""
    run = backtrack_search(make_catalog(), request(electives=["E1", "X9"]))
    assert run.problems == ["課程 X9 不存在"]
    assert (run.nodes, run.count) == (0, 0)


def test_min_credits_greater_than_max() -> None:
    run = backtrack_search(make_catalog(), request(min_credits=9, max_credits=6))
    assert "最低學分 9 大於最高學分 6" in run.problems
    assert run.nodes == 0


def test_f5_problem_is_reported_without_search() -> None:
    """R44：必修 E5 額滿，由 F5 回報問題，不搜尋。"""
    run = backtrack_search(make_catalog(), request(required=["E5"]))
    assert any("E5" in p and "額滿" in p for p in run.problems)
    assert run.nodes == 0 and run.solutions == set()


def test_search_does_not_modify_catalog() -> None:
    catalog = make_catalog()
    before = (dict(catalog.courses), {sid: list(s.enrolled_courses) for sid, s in catalog.students.items()})
    backtrack_search(catalog, request())
    after = (dict(catalog.courses), {sid: list(s.enrolled_courses) for sid, s in catalog.students.items()})
    assert before == after
