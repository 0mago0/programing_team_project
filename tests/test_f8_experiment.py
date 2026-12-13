"""F8 效能實驗執行 run_experiment 單元測試（成員 A，規格 R49～R51）。

計時與超時用假時鐘與假搜尋測試（R53），不量真正的時間；
最後兩個測試用 tests/f8_data.py 的真實資料，確認兩種方法都有跑到且結果一致。
"""
from __future__ import annotations

import pytest

from f8_data import EXPECTED_COUNTS, make_dataset

from campus_planner.search.experiment import run_experiment
from campus_planner.search.types import BACKTRACK, EXHAUSTIVE, SearchRun


class FakeClock:
    """每呼叫一次前進 step 秒；也可用 steps 指定每次前進的量。"""

    def __init__(self, step: float = 0.5, steps: list[float] | None = None) -> None:
        self.now = 0.0
        self.step = step
        self.steps = list(steps or [])
        self.calls = 0

    def __call__(self) -> float:
        self.calls += 1
        self.now += self.steps.pop(0) if self.steps else self.step
        return self.now


class FakeSearch:
    """假搜尋：記下呼叫次數與收到的參數，回傳固定結果。"""

    def __init__(self, algorithm: str, nodes: int = 10, finished: bool = True) -> None:
        self.algorithm = algorithm
        self.nodes = nodes
        self.finished = finished
        self.calls: list[tuple[object, object, float]] = []

    def __call__(self, catalog, request, time_limit):
        self.calls.append((catalog, request, time_limit))
        return SearchRun(self.algorithm, size=99, solutions={("M1",)}, nodes=self.nodes,
                         checked=4, seconds=123.0, finished=self.finished)


def fake_searches(**kwargs) -> dict[str, FakeSearch]:
    return {EXHAUSTIVE: FakeSearch(EXHAUSTIVE, **kwargs), BACKTRACK: FakeSearch(BACKTRACK, **kwargs)}


def one_dataset() -> dict[int, tuple[str, str]]:
    return {8: ("catalog8", "request8")}


# ---- 平均時間（R49） ----

def test_average_time_with_fake_clock() -> None:
    """規格 3.2 範例：假時鐘每次前進 0.5 秒、重複 3 次，平均時間為 0.5 秒。"""
    runs = run_experiment(one_dataset(), repeat=3, clock=FakeClock(0.5), searches=fake_searches())
    assert [run.seconds for run in runs] == [0.5, 0.5]
    assert all(run.finished for run in runs)


def test_average_of_different_times() -> None:
    clock = FakeClock(steps=[1, 1, 1, 2, 1, 3, 1, 1, 1, 1, 1, 1])   # 窮舉 1、2、3 秒
    runs = run_experiment(one_dataset(), time_limit=10, repeat=3, clock=clock, searches=fake_searches())
    assert runs[0].seconds == pytest.approx(2.0)


def test_each_search_called_repeat_times_with_limit() -> None:
    searches = fake_searches()
    run_experiment(one_dataset(), time_limit=7, repeat=3, clock=FakeClock(), searches=searches)
    for search in searches.values():
        assert search.calls == [("catalog8", "request8", 7)] * 3


def test_seconds_measured_by_clock_not_search() -> None:
    """時間以 run_experiment 的時鐘為準，不用搜尋自己回報的 seconds。"""
    runs = run_experiment(one_dataset(), repeat=1, clock=FakeClock(0.25), searches=fake_searches())
    assert runs[0].seconds == 0.25


# ---- 輸出順序與內容（R51、R52） ----

def test_one_run_per_size_and_algorithm_in_order() -> None:
    datasets = {8: ("c8", "r8"), 12: ("c12", "r12"), 16: ("c16", "r16")}
    runs = run_experiment(datasets, repeat=1, clock=FakeClock(), searches=fake_searches())
    assert [(run.size, run.algorithm) for run in runs] == [
        (8, EXHAUSTIVE), (8, BACKTRACK), (12, EXHAUSTIVE), (12, BACKTRACK), (16, EXHAUSTIVE), (16, BACKTRACK)]


def test_keeps_search_counts() -> None:
    runs = run_experiment(one_dataset(), repeat=1, clock=FakeClock(), searches=fake_searches(nodes=31))
    assert runs[0].nodes == 31 and runs[0].checked == 4 and runs[0].solutions == {("M1",)}


def test_empty_datasets() -> None:
    assert run_experiment({}, clock=FakeClock(), searches=fake_searches()) == []


def test_repeat_must_be_positive() -> None:
    with pytest.raises(ValueError):
        run_experiment(one_dataset(), repeat=0, clock=FakeClock(), searches=fake_searches())


# ---- 超時（R50） ----

def test_timeout_on_third_repeat() -> None:
    """規格 3.2 範例：上限 1 秒，第 3 次花了 1.5 秒，finished 為 False，不再重複。"""
    clock = FakeClock(steps=[1, 0.5, 1, 0.5, 1, 1.5, 1, 0.5, 1, 0.5, 1, 0.5])
    searches = fake_searches()
    runs = run_experiment(one_dataset(), time_limit=1, repeat=3, clock=clock, searches=searches)
    assert runs[0].finished is False
    assert runs[1].finished is True


def test_search_reports_timeout() -> None:
    """搜尋自己回報 finished=False 時也標超時，且不再重複。"""
    searches = fake_searches(finished=False)
    runs = run_experiment(one_dataset(), repeat=3, clock=FakeClock(), searches=searches)
    assert [run.finished for run in runs] == [False, False]
    assert len(searches[EXHAUSTIVE].calls) == 1


def test_timeout_stops_repeating() -> None:
    clock = FakeClock(steps=[1, 5])
    searches = fake_searches()
    run_experiment(one_dataset(), time_limit=2, repeat=3, clock=clock, searches=searches)
    assert len(searches[EXHAUSTIVE].calls) == 1


# ---- 真實資料（R51） ----

def test_default_searches_on_real_data() -> None:
    runs = run_experiment({8: make_dataset(8)}, repeat=1)
    assert [run.algorithm for run in runs] == [EXHAUSTIVE, BACKTRACK]
    assert runs[0].solutions == runs[1].solutions
    assert runs[0].count == EXPECTED_COUNTS[8]
    assert runs[0].nodes > runs[1].nodes


def test_real_data_all_sizes_finish() -> None:
    runs = run_experiment({size: make_dataset(size) for size in (8, 12, 16)}, repeat=1)
    assert all(run.finished for run in runs)
    assert [run.count for run in runs] == [48, 48, 713, 713, 3345, 3345]
