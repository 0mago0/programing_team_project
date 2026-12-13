"""F8 效能實驗執行 run_experiment（規格 R49～R51；成員 A 以 TDD 開發）。

對每組資料依序跑窮舉與回溯：
- 每種方法重複 repeat 次，時間用 clock 量（預設 time.perf_counter），取平均（R49）。
- 任一次超過 time_limit 或搜尋自己回報未完成，就標 finished = False 並不再重複；
  節點數與解數保留停止當次的數字，不推估完整時間（R50）。
- clock 與 searches 可換成假時鐘、假搜尋，讓計時與超時邏輯不用真的等就能測試（R53）。
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import replace
from time import perf_counter

from ..data_manager import SchoolCatalog
from .backtrack import backtrack_search
from .exhaustive import exhaustive_search
from .types import BACKTRACK, DEFAULT_TIME_LIMIT, EXHAUSTIVE, SearchRequest, SearchRun

Search = Callable[[SchoolCatalog, SearchRequest, float], SearchRun]
Datasets = Mapping[int, tuple[SchoolCatalog, SearchRequest]]

DEFAULT_SEARCHES: dict[str, Search] = {EXHAUSTIVE: exhaustive_search, BACKTRACK: backtrack_search}


def run_experiment(datasets: Datasets, time_limit: float = DEFAULT_TIME_LIMIT, repeat: int = 3,
                   clock: Callable[[], float] = perf_counter,
                   searches: Mapping[str, Search] | None = None) -> list[SearchRun]:
    """datasets 為 {門數: (catalog, request)}；回傳每組資料、每種方法各一個 SearchRun，順序與輸入相同。"""
    if repeat < 1:
        raise ValueError("repeat 必須至少 1")
    searches = DEFAULT_SEARCHES if searches is None else searches
    return [_measure(size, algorithm, search, catalog, request, time_limit, repeat, clock)
            for size, (catalog, request) in datasets.items()
            for algorithm, search in searches.items()]


def _measure(size: int, algorithm: str, search: Search, catalog: SchoolCatalog, request: SearchRequest,
             time_limit: float, repeat: int, clock: Callable[[], float]) -> SearchRun:
    """同一組資料、同一種方法重複 repeat 次；超時就停下，回傳平均時間與最後一次的結果。"""
    times: list[float] = []
    for _ in range(repeat):
        start = clock()
        run = search(catalog, request, time_limit)
        times.append(clock() - start)
        if not run.finished or times[-1] >= time_limit:
            return _summary(run, algorithm, size, times, finished=False)
    return _summary(run, algorithm, size, times, finished=True)


def _summary(run: SearchRun, algorithm: str, size: int, times: list[float], finished: bool) -> SearchRun:
    """以 run_experiment 量到的平均時間取代搜尋自己回報的時間；不修改原本的 run。"""
    return replace(run, algorithm=algorithm, size=size, seconds=sum(times) / len(times), finished=finished)
