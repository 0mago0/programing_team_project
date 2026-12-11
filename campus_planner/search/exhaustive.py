"""F8 窮舉搜尋 exhaustive_search（成員 F，TDD：REFACTOR 階段）。

決策樹逐門決定每門候選選修「選或不選」，不剪枝，所有葉節點都完整檢查：
n 門選修 → nodes = 2^(n+1) - 1（含根節點）、checked = 2^n。
可行條件與 F7 find_schedules 相同（R33）：學分在上下限之間（含邊界）且時段不衝堂。

實作重點：
- 以明確的堆疊走訪決策樹，不使用遞迴。
- 學分、已占用時段與「是否已衝堂」都隨選／退選增量維護，葉節點只做 O(1) 判斷。
- 不剪枝是這個演算法的定義（作為與回溯搜尋比較的基準），衝堂後仍會走完整棵子樹。
"""
from __future__ import annotations

import time
from collections import Counter
from typing import NamedTuple

from ..data_manager import SchoolCatalog
from ..models import Course, TimeSlot
from ..schedule_search import prepare_search
from .types import EXHAUSTIVE, SearchRequest, SearchRun

TIME_CHECK_INTERVAL = 1024      # 每走訪這麼多個節點才檢查一次逾時
_MIN_SECONDS = 1e-9             # 計時器解析度不足時的下限，確保 seconds > 0


class _Frame(NamedTuple):
    """堆疊上的一個工作。kind 為 'visit'（走訪節點）、'take'（選入後走訪）或 'undo'（退選）。"""

    kind: str
    index: int
    course: Course | None = None


class _State:
    """目前這條路徑上的選課狀態，支援 O(1) 選入與退回。"""

    def __init__(self, required: list[Course]) -> None:
        self.credits = 0
        self.slot_counts: Counter[TimeSlot] = Counter()
        self.clashes = 0         # 被占用超過一次的時段數；0 代表目前沒有衝堂
        for course in required:
            self.add(course)

    def add(self, course: Course) -> None:
        self.credits += course.credits
        for slot in course.time_slots:
            self.slot_counts[slot] += 1
            if self.slot_counts[slot] == 2:
                self.clashes += 1

    def remove(self, course: Course) -> None:
        self.credits -= course.credits
        for slot in course.time_slots:
            if self.slot_counts[slot] == 2:
                self.clashes -= 1
            self.slot_counts[slot] -= 1


def exhaustive_search(catalog: SchoolCatalog, request: SearchRequest,
                      time_limit: float | None = None) -> SearchRun:
    """窮舉所有「選修選或不選」的組合，檢查後保留可行課表。不修改 catalog。

    time_limit 為秒數上限（None 代表不限時）；超過時提早停止，finished=False。
    """
    start = time.perf_counter()
    prepared = prepare_search(catalog, request)       # R44 共同前處理
    run = SearchRun(
        algorithm=EXHAUSTIVE,
        size=len(dict.fromkeys(request.electives)),   # F5 篩選前的候選門數
        solutions=set(),
        nodes=0,
        checked=0,
        finished=True,
        problems=list(prepared.problems),
        seconds=0.0,
    )
    if not run.problems:
        run.finished = _walk_tree(run, prepared.required, prepared.electives, request, start, time_limit)
    run.seconds = max(time.perf_counter() - start, _MIN_SECONDS)
    return run


def _walk_tree(run: SearchRun, required: list[Course], electives: list[Course],
               request: SearchRequest, start: float, time_limit: float | None) -> bool:
    """走完整棵決策樹並把結果寫進 run；回傳是否完整走完（False 代表逾時）。

    每個節點要做的事都延後到它從堆疊取出時才做，所以狀態（學分、時段）
    永遠只反映「目前這條路徑」，不會被還沒走到的兄弟分支提早修改。
    """
    state = _State(required)
    base_ids = [c.course_id for c in required]
    chosen_ids: list[str] = []
    leaf = len(electives)
    stack = [_Frame("visit", 0)]

    while stack:
        frame = stack.pop()

        if frame.kind == "undo":                      # 離開「選」的子樹，還原狀態
            state.remove(frame.course)
            chosen_ids.pop()
            continue
        if frame.kind == "take":                      # 進入「選」的子樹，先套用這門課
            state.add(frame.course)
            chosen_ids.append(frame.course.course_id)

        if _timed_out(run.nodes, start, time_limit):
            return False
        run.nodes += 1

        if frame.index == leaf:                       # 葉節點：完整檢查一組
            run.checked += 1
            if _is_feasible(state, request):
                run.solutions.add(tuple(sorted([*base_ids, *chosen_ids])))
            continue

        course = electives[frame.index]
        # 後進先出：依序推入「選」的收尾、「選」、「不選」，取出順序即為 不選 → 選 → 退選
        stack.append(_Frame("undo", frame.index, course))
        stack.append(_Frame("take", frame.index + 1, course))
        stack.append(_Frame("visit", frame.index + 1))
    return True


def _timed_out(visited: int, start: float, time_limit: float | None) -> bool:
    """每 TIME_CHECK_INTERVAL 個節點檢查一次；第 0 個節點一定檢查，讓 time_limit=0 立即停止。"""
    if time_limit is None or visited % TIME_CHECK_INTERVAL:
        return False
    return time.perf_counter() - start >= time_limit


def _is_feasible(state: _State, request: SearchRequest) -> bool:
    """R33：學分含上下限邊界，且沒有任何時段被重複占用。額滿與禁止時段已由 F5 事先排除。"""
    return state.clashes == 0 and request.min_credits <= state.credits <= request.max_credits