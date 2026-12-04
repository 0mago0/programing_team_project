"""F7 限制檢查：衝堂、缺必修、額滿（規格 R33-1、R33-2、R33-4）與評分（R37）。"""
from __future__ import annotations

from ..data_manager import SchoolCatalog, remaining_seats
from ..enrollment import DAY_NAMES, Conflict, _group_overlaps
from ..models import Course
from .types import ScheduleStats, Weights

BASE_SCORE = 100.0


def _conflict_errors(courses: list[Course]) -> list[str]:
    """檢查課表內任兩門課的時段重疊，重用 F2 的 _group_overlaps。"""
    errors: list[str] = []
    for i, c1 in enumerate(courses):
        for c2 in courses[i + 1:]:
            overlaps = sorted(
                _group_overlaps("衝堂", c1.time_slots, c2.course_id, c2.name, c2.time_slots),
                key=Conflict.sort_key,
            )
            for overlap in overlaps:
                when = f"星期{DAY_NAMES[overlap.day - 1]}第 {'、'.join(overlap.periods)} 節"
                errors.append(f"{c1.course_id} 與 {c2.course_id} {when}衝堂")
    return errors


def _missing_required_errors(courses: list[Course], required: list[str]) -> list[str]:
    """檢查指定必修課是否全部排入。"""
    present_ids = {course.course_id for course in courses}
    return [f"缺少必修 {req_id}" for req_id in dict.fromkeys(required) if req_id not in present_ids]


def _full_course_errors(catalog: SchoolCatalog, courses: list[Course]) -> list[str]:
    """檢查課表內是否包含剩餘名額為 0（或以下）的課程，重用 F1 remaining_seats。"""
    errors: list[str] = []
    for course in courses:
        seats = (
            remaining_seats(catalog, course.course_id)
            if course.course_id in catalog.courses
            else course.capacity
        )
        if seats <= 0:
            errors.append(f"{course.course_id} 已額滿")
    return errors


def violations(
    catalog: SchoolCatalog,
    courses: list[Course],
    required: list[str],
) -> list[str]:
    """一次檢查衝堂、缺必修、額滿，回傳所有違反項目清單。"""
    return (
        _conflict_errors(courses)
        + _missing_required_errors(courses, required)
        + _full_course_errors(catalog, courses)
    )


def _penalty(stats: ScheduleStats, weights: Weights) -> float:
    return (
        weights.days * stats.days
        + weights.gaps * stats.gaps
        + weights.early * stats.early
        + weights.outside * stats.outside
    )


def score(stats: ScheduleStats, weights: Weights | None = None) -> float:
    """R37 評分函式：分數 = 100 - 扣分項 + 偏好加分。"""
    active_weights = weights if weights is not None else Weights()
    return BASE_SCORE - _penalty(stats, active_weights) + active_weights.favorite * stats.favorite_ratio