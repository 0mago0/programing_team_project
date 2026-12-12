"""F8 回溯剪枝判斷 can_extend（成員 C，規格 R46）。"""
from __future__ import annotations

from collections.abc import Sequence

from ..data_manager import SchoolCatalog, remaining_seats
from ..models import Course, TimeSlot
from .types import SearchRequest


def _has_time_conflict(partial: Sequence[Course], course: Course) -> bool:
    occupied = {slot for chosen in partial for slot in chosen.time_slots}
    return any(slot in occupied for slot in course.time_slots)


def _exceeds_credits(partial: Sequence[Course], course: Course, max_credits: int) -> bool:
    return sum(chosen.credits for chosen in partial) + course.credits > max_credits


def _hits_forbidden(course: Course, forbidden: Sequence[TimeSlot]) -> bool:
    forbidden_set = set(forbidden)
    return any(slot in forbidden_set for slot in course.time_slots)


def _is_full(course: Course, catalog: SchoolCatalog | None) -> bool:
    if catalog is not None and course.course_id in catalog.courses:
        return remaining_seats(catalog, course.course_id) <= 0
    return course.capacity <= 0


def can_extend(
    partial: Sequence[Course],
    course: Course,
    request_or_max: SearchRequest | int,
    catalog: SchoolCatalog | None = None,
) -> bool:
    """判斷目前課表 partial 能否再加入 course（相容 SearchRequest 與 int 學分上限）。"""
    if isinstance(request_or_max, SearchRequest):
        max_credits = request_or_max.max_credits
        forbidden: Sequence[TimeSlot] = request_or_max.forbidden
    else:
        max_credits = request_or_max
        forbidden = ()

    return not (
        _has_time_conflict(partial, course)
        or _exceeds_credits(partial, course, max_credits)
        or _hits_forbidden(course, forbidden)
        or _is_full(course, catalog)
    )