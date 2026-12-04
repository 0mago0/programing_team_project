"""F7 多條件最佳課表搜尋（規格 R32～R43）。

輸入必修、候選選修、學分上下限、不可上課時段與偏好條件，搜尋所有可行課表，依評分函式排序。
各項檢查與統計在 campus_planner/search/ 底下，各由負責成員以 TDD 開發；
本模組負責組合：find_schedules（E）與 format_search_result（A）。
"""
from __future__ import annotations

from collections import Counter
from itertools import combinations

from .course_filter import FilterCriteria, filter_courses
from .data_manager import SchoolCatalog
from .models import PERIOD_ORDER, Course
from .search.types import MAX_ELECTIVES, Plan, ScheduleStats, SearchRequest, SearchResult, Weights

__all__ = ["MAX_ELECTIVES", "Plan", "ScheduleStats", "SearchRequest", "SearchResult", "Weights",
           "find_schedules", "format_search_result"]

# R40 被排除組合的原因（依檢查順序：先學分，再衝堂）
TOO_FEW, TOO_MANY, CONFLICT = "學分不足", "學分超過", "衝堂"


def find_schedules(catalog: SchoolCatalog, request: SearchRequest) -> SearchResult:
    """搜尋所有可行課表並排序（R32、R34、R35、R38～R40）。不修改 catalog。

    1. 輸入檢查（R32），有錯就不搜尋。
    2. 用 F5 filter_courses 事先排除額滿、禁止時段、與必修衝堂的選修；F5 列出的問題直接回報（R40）。
    3. 必修全部排入，搜尋剩餘選修的所有子集合（R34），每個子集合只產生一次（R35）。
    4. 依 R38 排序；沒有可行課表時列出排除原因統計（R40）。
    """
    result = SearchResult(problems=_input_problems(catalog, request))
    if result.problems:
        return result

    filtered = filter_courses(catalog, FilterCriteria(
        wanted=_unique(request.electives), required=request.required,
        min_credits=request.min_credits, max_credits=request.max_credits, unavailable=request.forbidden))
    if filtered.problems:
        result.problems = list(filtered.problems)
        return result

    required = [catalog.courses[cid] for cid in _unique(request.required)]
    # F5 的 wanted 為空清單時代表全部課程，所以沒有候選選修時不取 F5 的候選結果
    electives = [c.course for c in filtered.candidates] if request.electives else []

    excluded: Counter[str] = Counter()
    for subset in _all_subsets(electives):
        result.checked += 1
        courses = required + subset
        reason = _exclusion_reason(courses, request)
        if reason:
            excluded[reason] += 1
        else:
            result.plans.append(_make_plan(courses, request))

    result.plans.sort(key=_rank_key)
    if not result.plans:
        result.problems.append(f"找不到可行課表：檢查 {result.checked} 組，{CONFLICT} {excluded[CONFLICT]} 組、"
                               f"{TOO_FEW} {excluded[TOO_FEW]} 組、{TOO_MANY} {excluded[TOO_MANY]} 組")
    return result


# ---------------------------------------------------------------- 輸入與搜尋


def _unique(ids: list[str]) -> list[str]:
    """去除重複、保留原順序。"""
    return list(dict.fromkeys(ids))


def _input_problems(catalog: SchoolCatalog, request: SearchRequest) -> list[str]:
    """R32 輸入檢查。"""
    problems = [f"課程 {cid} 不存在" for cid in _unique(request.required + request.electives)
                if cid not in catalog.courses]
    if request.min_credits > request.max_credits:
        problems.append(f"最低學分 {request.min_credits} 大於最高學分 {request.max_credits}")
    if min(request.min_credits, request.max_credits) < 0:
        problems.append("學分不可為負數")
    w = request.weights
    if min(w.days, w.gaps, w.early, w.outside, w.favorite) < 0:
        problems.append("權重不可為負數")
    if len(_unique(request.electives)) > MAX_ELECTIVES:
        problems.append(f"候選選修最多 {MAX_ELECTIVES} 門")
    return problems


def _all_subsets(electives: list[Course]):
    """依大小產生所有子集合（含空集合），共 2^n 個。"""
    for size in range(len(electives) + 1):
        for subset in combinations(electives, size):
            yield list(subset)


def _exclusion_reason(courses: list[Course], request: SearchRequest) -> str | None:
    """不符合 R33 必要條件時回傳原因。額滿與禁止時段已由 F5 事先排除。"""
    credits = sum(c.credits for c in courses)
    if credits < request.min_credits:
        return TOO_FEW
    if credits > request.max_credits:
        return TOO_MANY
    slots = [slot for c in courses for slot in c.time_slots]
    if len(slots) != len(set(slots)):
        return CONFLICT
    return None


# ---------------------------------------------------------------- 統計、評分與排序


def _make_plan(courses: list[Course], request: SearchRequest) -> Plan:
    stats = _stats(courses, request.preferred_periods, request.favorites)
    ids = tuple(sorted(c.course_id for c in courses))                # R35：與加入順序無關
    return Plan(ids, sum(c.credits for c in courses), stats, _score(stats, request.weights))


def _stats(courses: list[Course], preferred_periods: list[str], favorites: list[str]) -> ScheduleStats:
    """R36 偏好統計；空堂定義與 F3 相同，節次順序以 PERIOD_ORDER 為準。"""
    by_day: dict[int, list[int]] = {}
    for slot in (s for c in courses for s in c.time_slots):
        by_day.setdefault(slot.day, []).append(PERIOD_ORDER.index(slot.period))
    outside = 0
    if preferred_periods:
        outside = sum(1 for c in courses for s in c.time_slots if s.period not in preferred_periods)
    ratio = 0.0
    if favorites:
        ratio = sum(1 for c in courses if c.course_id in favorites) / len(favorites)
    return ScheduleStats(
        days=len(by_day),
        gaps=sum(max(p) - min(p) + 1 - len(p) for p in by_day.values()),
        early=sum(1 for p in by_day.values() if PERIOD_ORDER.index("1") in p),
        outside=outside,
        favorite_ratio=ratio,
    )


def _score(stats: ScheduleStats, w: Weights) -> float:
    """R37 評分公式。"""
    return (100 - w.days * stats.days - w.gaps * stats.gaps - w.early * stats.early
            - w.outside * stats.outside + w.favorite * stats.favorite_ratio)


def _rank_key(plan: Plan) -> tuple:
    """R38：分數高 → 到校天數少 → 空堂少 → 學分多 → 課程代號字典序。"""
    return (-plan.score, plan.stats.days, plan.stats.gaps, -plan.credits, plan.course_ids)


# ---------------------------------------------------------------- 輸出（A）


def format_search_result(result: SearchResult, top: int = 3) -> str:
    """R39 文字輸出：可行課表數、檢查組合數與前 top 名；沒有可行課表時列出原因（R40）。"""
    if not result.plans:
        return "\n".join(["搜尋失敗："] + [f"  {problem}" for problem in result.problems])
    shown = result.plans[:top]
    lines = [f"可行課表 {len(result.plans)} 個（檢查 {result.checked} 組），顯示前 {len(shown)} 名："]
    for rank, plan in enumerate(shown, 1):
        lines += _plan_lines(rank, plan)
    return "\n".join(lines)


def _plan_lines(rank: int, plan: Plan) -> list[str]:
    """一個課表的兩行輸出：名次、分數、課程、學分；以及 R36 各項統計。"""
    st = plan.stats
    return [f"第 {rank} 名｜{plan.score:g} 分｜{'、'.join(plan.course_ids)}｜{plan.credits} 學分",
            f"  到校 {st.days} 天｜空堂 {st.gaps} 節｜早八 {st.early} 天｜時段外 {st.outside} 節｜"
            f"偏好課程 {st.favorite_ratio:.0%}"]
