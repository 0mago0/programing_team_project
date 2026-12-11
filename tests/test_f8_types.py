"""F8 共用資料結構 SearchRun 的預設值（規格 V5.0 R47～R50）。各演算法的測試由負責成員以 TDD 另外撰寫。"""
from __future__ import annotations

from campus_planner.search.types import BACKTRACK, DEFAULT_TIME_LIMIT, EXHAUSTIVE, SearchRun


# ---------- 正常案例 ----------

def test_run_counts_solutions() -> None:
    run = SearchRun(EXHAUSTIVE, size=4, solutions={("E2", "M1"), ("E1", "M1")}, nodes=31, checked=16)
    assert run.count == 2 and run.finished is True


def test_runs_do_not_share_solutions() -> None:
    a, b = SearchRun(EXHAUSTIVE), SearchRun(BACKTRACK)
    a.solutions.add(("E2", "M1"))
    a.problems.append("x")
    assert b.solutions == set() and b.problems == []


# ---------- 邊界案例 ----------

def test_empty_run_has_zero_solutions() -> None:
    run = SearchRun(BACKTRACK)
    assert (run.count, run.nodes, run.checked, run.seconds) == (0, 0, 0, 0.0)


def test_unfinished_run_and_time_limit() -> None:
    assert SearchRun(EXHAUSTIVE, finished=False).finished is False
    assert DEFAULT_TIME_LIMIT == 10.0
    assert {EXHAUSTIVE, BACKTRACK} == {"窮舉", "回溯"}
