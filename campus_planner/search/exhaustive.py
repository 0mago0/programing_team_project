"""F8 窮舉搜尋 exhaustive_search（成員 F，TDD：GREEN 階段）。

決策樹逐門決定每門候選選修「選或不選」，不剪枝，所有葉節點都完整檢查：
n 門選修 → nodes = 2^(n+1) - 1（含根節點）、checked = 2^n。
可行條件與 F7 find_schedules 相同（R33）：學分在上下限之間（含邊界）且時段不衝堂。
"""
from __future__ import annotations

import time

from ..data_manager import SchoolCatalog
from ..models import Course
from ..schedule_search import prepare_search
from .types import EXHAUSTIVE, SearchRequest, SearchRun


def exhaustive_search(catalog: SchoolCatalog, request: SearchRequest,
                      time_limit: float | None = None) -> SearchRun:
    """窮舉所有「選修選或不選」的組合，檢查後保留可行課表。不修改 catalog。

    time_limit 為秒數上限（None 代表不限時）；超過時提早停止，finished=False。
    """
    start = time.perf_counter()
    prepared = prepare_search(catalog, request)       # R44 共同前處理
    size = len(dict.fromkeys(request.electives))      # F5 篩選前的候選門數

    run = SearchRun(
        algorithm=EXHAUSTIVE,
        size=size,
        solutions=set(),
        nodes=0,
        checked=0,
        finished=True,
        problems=list(prepared.problems),
        seconds=0.0,
    )
    if run.problems:
        run.seconds = _elapsed(start)
        return run

    required, electives = prepared.required, prepared.electives
    chosen: list[Course] = []
    timed_out = False

    def expired() -> bool:
        return time_limit is not None and time.perf_counter() - start >= time_limit

    def visit(index: int) -> None:
        nonlocal timed_out
        if timed_out:
            return
        if expired():
            timed_out = True
            return
        run.nodes += 1
        if index == len(electives):                   # 葉節點：完整檢查一組
            run.checked += 1
            courses = required + chosen
            if _is_feasible(courses, request):
                run.solutions.add(tuple(sorted(c.course_id for c in courses)))
            return
        visit(index + 1)                              # 不選這門
        chosen.append(electives[index])               # 選這門
        visit(index + 1)
        chosen.pop()

    visit(0)
    run.finished = not timed_out
    run.seconds = _elapsed(start)
    return run


def _is_feasible(courses: list[Course], request: SearchRequest) -> bool:
    """R33：學分含上下限邊界，且所有時段互不重複。額滿與禁止時段已由 F5 事先排除。"""
    credits = sum(c.credits for c in courses)
    if not request.min_credits <= credits <= request.max_credits:
        return False
    slots = [slot for c in courses for slot in c.time_slots]
    return len(slots) == len(set(slots))


def _elapsed(start: float) -> float:
    """耗時秒數；取下限避免計時器解析度造成 0。"""
    return max(time.perf_counter() - start, 1e-9)