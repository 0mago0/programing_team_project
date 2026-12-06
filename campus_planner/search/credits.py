"""F7 學分上下限檢查（規格 R33-3，成員 B 負責）。"""
from __future__ import annotations

from collections.abc import Iterable

from ..models import Course


def credits_within(courses: Iterable[Course], low: int, high: int) -> bool:
    """檢查不重複課程的總學分是否落在 [low, high] 閉區間內（含上下限）。"""
    unique_courses = {course.course_id: course for course in courses}
    total_credits = sum(course.credits for course in unique_courses.values())
    return low <= total_credits <= high
