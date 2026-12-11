"""F8 回溯搜尋 backtrack_search（規格 R44、R46、R50；成員 E 以 TDD 開發）。"""
from __future__ import annotations

import time

from ..data_manager import SchoolCatalog
from ..schedule_search import prepare_search
from .types import BACKTRACK, DEFAULT_TIME_LIMIT, SearchRequest, SearchRun


def backtrack_search(catalog: SchoolCatalog, request: SearchRequest,
                     time_limit: float = DEFAULT_TIME_LIMIT) -> SearchRun:
    """回溯搜尋所有可行課表。"""
    run = SearchRun(BACKTRACK, size=len(dict.fromkeys(request.electives)))
    prepared = prepare_search(catalog, request)
    if prepared.problems:
        run.problems = list(prepared.problems)
        return run
    electives = prepared.electives
    start = time.perf_counter()

    def can_extend(chosen, course, max_credits):
        slots = {s for c in chosen for s in c.time_slots}
        if any(s in slots for s in course.time_slots):
            return False
        return sum(c.credits for c in chosen) + course.credits <= max_credits

    def visit(chosen, index):
        if time.perf_counter() - start >= time_limit:
            run.finished = False
            return
        run.nodes += 1
        credits = sum(c.credits for c in chosen)
        if credits + sum(c.credits for c in electives[index:]) < request.min_credits:
            return
        if index == len(electives):
            run.checked += 1
            run.solutions.add(tuple(sorted(c.course_id for c in chosen)))
            return
        course = electives[index]
        if can_extend(chosen, course, request.max_credits):
            visit(chosen + [course], index + 1)
            if not run.finished:
                return
        visit(chosen, index + 1)

    required = prepared.required
    if sum(c.credits for c in required) <= request.max_credits:
        visit(list(required), 0)
    run.seconds = time.perf_counter() - start
    return run
