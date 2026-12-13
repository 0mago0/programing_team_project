"""F8 效能實驗執行 run_experiment（規格 R49～R51；成員 A 以 TDD 開發）。"""
from __future__ import annotations

from dataclasses import replace
from time import perf_counter

from .backtrack import backtrack_search
from .exhaustive import exhaustive_search
from .types import BACKTRACK, DEFAULT_TIME_LIMIT, EXHAUSTIVE


def run_experiment(datasets, time_limit=DEFAULT_TIME_LIMIT, repeat=3, clock=perf_counter, searches=None):
    if repeat < 1:
        raise ValueError("repeat 必須至少 1")
    if searches is None:
        searches = {EXHAUSTIVE: exhaustive_search, BACKTRACK: backtrack_search}
    results = []
    for size, (catalog, request) in datasets.items():
        for algorithm, search in searches.items():
            times = []
            finished = True
            run = None
            for _ in range(repeat):
                start = clock()
                run = search(catalog, request, time_limit)
                elapsed = clock() - start
                times.append(elapsed)
                if not run.finished or elapsed >= time_limit:
                    finished = False
                    break
            results.append(replace(run, algorithm=algorithm, size=size,
                                   seconds=sum(times) / len(times), finished=finished))
    return results
