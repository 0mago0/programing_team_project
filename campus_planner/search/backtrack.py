"""F8 回溯搜尋 backtrack_search（規格 R44、R46、R47、R50；成員 E 以 TDD 開發）。

與窮舉（R45）走同一棵決策樹：必修全部排入，依候選選修的順序逐門決定「選／不選」。
差別在中途剪枝（R46）：
  (1) 要加入的課與已選的課衝堂 → 不走「選」
  (2) 加入後超過學分上限     → 不走「選」
  (3) 目前學分加上剩下的選修全部選，也達不到下限 → 整個分支停止
(1)(2) 由 can_extend 判斷；(3) 在到達每個節點時檢查。走到底的組合一定可行（R47）。
"""
from __future__ import annotations

import time
from collections.abc import Sequence

from ..data_manager import SchoolCatalog
from ..models import Course
from ..schedule_search import prepare_search
from .types import BACKTRACK, DEFAULT_TIME_LIMIT, SearchRequest, SearchRun


def backtrack_search(catalog: SchoolCatalog, request: SearchRequest,
                     time_limit: float = DEFAULT_TIME_LIMIT) -> SearchRun:
    """回溯搜尋所有可行課表，回傳可行解集合、節點數、完整檢查組合數與時間。不修改 catalog。

    - 前處理（R32 輸入檢查、F5 篩選）用 prepare_search，與 F7、窮舉相同，不計入時間與節點（R44）。
    - nodes 為決策樹上實際走訪的狀態數，含起點；checked 為走到最底層的組合數。
    - 超過 time_limit 秒就停止，finished 設為 False，solutions 只含停止前找到的解（R50）。
    """
    run = SearchRun(BACKTRACK, size=len(dict.fromkeys(request.electives)))
    prepared = prepare_search(catalog, request)
    if prepared.problems:
        run.problems = list(prepared.problems)
        return run

    search = _Backtracker(prepared.electives, request.min_credits, request.max_credits, time_limit, run)
    required = list(prepared.required)
    required_credits = sum(c.credits for c in required)
    if required_credits <= request.max_credits:          # 必修本身就超過上限時，沒有任何可行解
        search.visit(required, required_credits, 0)
    run.seconds = time.perf_counter() - search.start
    return run


def _can_extend(chosen: Sequence[Course], course: Course, max_credits: int) -> bool:
    """R46 (1)(2)：course 不與 chosen 衝堂，且加入後不超過上限。

    與 C 的 search/pruning.py can_extend(chosen, course, max_credits) 介面相同；
    C 上傳後改為直接呼叫 C 的函式。
    """
    taken = {slot for c in chosen for slot in c.time_slots}
    if any(slot in taken for slot in course.time_slots):
        return False
    return sum(c.credits for c in chosen) + course.credits <= max_credits


class _Backtracker:
    """一次回溯搜尋的狀態：候選選修、學分範圍、計時與結果紀錄。"""

    def __init__(self, electives: list[Course], min_credits: int, max_credits: int,
                 time_limit: float, run: SearchRun) -> None:
        self.electives = electives
        self.min_credits = min_credits
        self.max_credits = max_credits
        self.time_limit = time_limit
        self.run = run
        # remaining[i]：第 i 門以後的選修全部選時可再增加的學分，供剪枝 (3) 使用
        self.remaining = [sum(c.credits for c in electives[i:]) for i in range(len(electives) + 1)]
        self.start = time.perf_counter()

    def _time_up(self) -> bool:
        if time.perf_counter() - self.start >= self.time_limit:
            self.run.finished = False
        return not self.run.finished

    def visit(self, chosen: list[Course], credits: int, index: int) -> None:
        """走訪「已決定前 index 門選修、目前課表為 chosen」這個節點。"""
        if self._time_up():
            return
        self.run.nodes += 1
        if credits + self.remaining[index] < self.min_credits:         # 剪枝 (3)
            return
        if index == len(self.electives):                                 # 走到底：一定可行
            self.run.checked += 1
            self.run.solutions.add(tuple(sorted(c.course_id for c in chosen)))   # R35 表示
            return
        course = self.electives[index]
        if _can_extend(chosen, course, self.max_credits):               # 剪枝 (1)(2)
            self.visit(chosen + [course], credits + course.credits, index + 1)    # 選
        self.visit(chosen, credits, index + 1)                           # 不選
