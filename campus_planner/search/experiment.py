"""F8 效能實驗執行 run_experiment（規格 R49～R51；成員 A 以 TDD 開發）。"""
from __future__ import annotations

from time import perf_counter

from .types import DEFAULT_TIME_LIMIT


def run_experiment(datasets, time_limit=DEFAULT_TIME_LIMIT, repeat=3, clock=perf_counter, searches=None):
    raise NotImplementedError
