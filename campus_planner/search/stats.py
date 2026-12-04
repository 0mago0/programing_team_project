"""F7 候選課表統計（規格 R36，D 負責）。

F3 的 timetable_stats 需要學生代號、只能統計已選課程；這裡直接統計任意一組候選課程，
供 F7 評分與 F8 兩種搜尋共用。空堂定義與 F3 相同，節次順序以 models.PERIOD_ORDER 為準。
"""
from __future__ import annotations

from collections.abc import Iterable, Sequence

from ..models import PERIOD_ORDER, Course
from .types import ScheduleStats

EARLY_PERIOD = PERIOD_ORDER.index("1")      # 早八：第 1 節


def _busy_periods_by_day(courses: Iterable[Course]) -> dict[int, set[int]]:
    """每天有課的節次位置（PERIOD_ORDER 索引）；衝堂的同一格只算一次。"""
    by_day: dict[int, set[int]] = {}
    for course in courses:
        for slot in course.time_slots:
            by_day.setdefault(slot.day, set()).add(PERIOD_ORDER.index(slot.period))
    return by_day


def _gaps(busy: set[int]) -> int:
    """同一天第一節到最後一節之間沒課的節數（同 F3 timetable_stats）。"""
    return max(busy) - min(busy) + 1 - len(busy)


def _outside(courses: Iterable[Course], preferred_periods: Sequence[str]) -> int:
    """不在偏好節次的節數；未設定偏好節次時為 0。"""
    if not preferred_periods:
        return 0
    preferred = set(preferred_periods)
    return sum(1 for course in courses for slot in course.time_slots if slot.period not in preferred)


def _favorite_ratio(courses: Iterable[Course], favorites: Sequence[str]) -> float:
    """排入的偏好課程數 ÷ 偏好課程總數（重複的偏好只算一次）；未設定時為 0。"""
    wanted = set(favorites)
    if not wanted:
        return 0
    chosen = {course.course_id for course in courses}
    return len(wanted & chosen) / len(wanted)


def schedule_stats(
    courses: Sequence[Course],
    preferred_periods: Sequence[str] = (),
    favorites: Sequence[str] = (),
) -> ScheduleStats:
    """計算一組候選課程的 R36 偏好統計：到校天數、空堂、早八、偏好時段外、偏好課程比例。

    純函式：不修改傳入的課程或清單，課程的先後順序不影響結果。
    """
    by_day = _busy_periods_by_day(courses)
    return ScheduleStats(
        days=len(by_day),
        gaps=sum(_gaps(busy) for busy in by_day.values()),
        early=sum(1 for busy in by_day.values() if EARLY_PERIOD in busy),
        outside=_outside(courses, preferred_periods),
        favorite_ratio=_favorite_ratio(courses, favorites),
    )
