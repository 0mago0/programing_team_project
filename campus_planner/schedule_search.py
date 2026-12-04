"""F7 多條件最佳課表搜尋（規格 R32～R43）。

輸入必修、候選選修、學分上下限、不可上課時段與偏好條件，搜尋所有可行課表，依評分函式排序。
各項檢查與統計在 campus_planner/search/ 底下，各由負責成員以 TDD 開發；
本模組負責組合：find_schedules（E）與 format_search_result（A）於後續 TDD 中加入。
"""
from __future__ import annotations

from .search.types import MAX_ELECTIVES, Plan, ScheduleStats, SearchRequest, SearchResult, Weights

__all__ = ["MAX_ELECTIVES", "Plan", "ScheduleStats", "SearchRequest", "SearchResult", "Weights"]


from itertools import combinations

from .course_filter import FilterCriteria, filter_courses
from .data_manager import SchoolCatalog
from .models import PERIOD_ORDER

__all__ += ["find_schedules"]


def find_schedules(catalog: SchoolCatalog, request: SearchRequest) -> SearchResult:
    """搜尋所有可行課表並排序（R32、R34、R35、R38～R40）。"""
    result = SearchResult()
    for cid in dict.fromkeys(request.required + request.electives):
        if cid not in catalog.courses:
            result.problems.append(f"課程 {cid} 不存在")
    if request.min_credits > request.max_credits:
        result.problems.append(f"最低學分 {request.min_credits} 大於最高學分 {request.max_credits}")
    if request.min_credits < 0 or request.max_credits < 0:
        result.problems.append("學分不可為負數")
    w = request.weights
    if min(w.days, w.gaps, w.early, w.outside, w.favorite) < 0:
        result.problems.append("權重不可為負數")
    if len(dict.fromkeys(request.electives)) > MAX_ELECTIVES:
        result.problems.append(f"候選選修最多 {MAX_ELECTIVES} 門")
    if result.problems:
        return result

    criteria = FilterCriteria(wanted=list(dict.fromkeys(request.electives)), required=request.required,
                              min_credits=request.min_credits, max_credits=request.max_credits,
                              unavailable=request.forbidden)
    filtered = filter_courses(catalog, criteria)
    if filtered.problems:
        result.problems = list(filtered.problems)
        return result

    required = [catalog.courses[cid] for cid in dict.fromkeys(request.required)]
    # F5 的 wanted 為空清單時代表全部課程，所以沒有候選選修時不取 F5 的候選結果
    electives = [c.course for c in filtered.candidates] if request.electives else []
    conflict = low = high = 0
    for size in range(len(electives) + 1):
        for subset in combinations(electives, size):
            result.checked += 1
            courses = required + list(subset)
            credits = sum(c.credits for c in courses)
            if credits < request.min_credits:
                low += 1
                continue
            if credits > request.max_credits:
                high += 1
                continue
            slots = [s for c in courses for s in c.time_slots]
            if len(slots) != len(set(slots)):
                conflict += 1
                continue
            days = {}
            for s in slots:
                days.setdefault(s.day, []).append(PERIOD_ORDER.index(s.period))
            stats = ScheduleStats(
                days=len(days),
                gaps=sum(max(p) - min(p) + 1 - len(p) for p in days.values()),
                early=sum(1 for p in days.values() if 0 in p),
                outside=sum(1 for s in slots if s.period not in request.preferred_periods)
                if request.preferred_periods else 0,
                favorite_ratio=(sum(1 for c in courses if c.course_id in request.favorites)
                                / len(request.favorites)) if request.favorites else 0,
            )
            score = (100 - w.days * stats.days - w.gaps * stats.gaps - w.early * stats.early
                     - w.outside * stats.outside + w.favorite * stats.favorite_ratio)
            ids = tuple(sorted(c.course_id for c in courses))
            result.plans.append(Plan(ids, credits, stats, score))
    result.plans.sort(key=lambda p: (-p.score, p.stats.days, p.stats.gaps, -p.credits, p.course_ids))
    if not result.plans:
        result.problems.append(f"找不到可行課表：檢查 {result.checked} 組，衝堂 {conflict} 組、"
                               f"學分不足 {low} 組、學分超過 {high} 組")
    return result
