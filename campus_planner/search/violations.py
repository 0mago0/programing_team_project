"""F7 限制檢查：衝堂、缺必修、額滿（規格 R33-1、R33-2、R33-4）。"""
from __future__ import annotations

from ..data_manager import SchoolCatalog, remaining_seats
from ..enrollment import DAY_NAMES, Conflict, _group_overlaps
from ..models import Course


def violations(
    catalog: SchoolCatalog,
    courses: list[Course],
    required: list[str],
) -> list[str]:
    """一次檢查衝堂、缺必修、額滿，回傳所有違反項目清單。"""
    errors: list[str] = []

    # 1. R33-1：任兩門課不可衝堂（重用 F2 _group_overlaps）
    for i, c1 in enumerate(courses):
        for c2 in courses[i + 1:]:
            overlaps = sorted(
                _group_overlaps("衝堂", c1.time_slots, c2.course_id, c2.name, c2.time_slots),
                key=Conflict.sort_key,
            )
            for overlap in overlaps:
                when = f"星期{DAY_NAMES[overlap.day - 1]}第 {'、'.join(overlap.periods)} 節"
                errors.append(f"{c1.course_id} 與 {c2.course_id} {when}衝堂")

    # 2. R33-2：必修全部排入
    present_ids = {course.course_id for course in courses}
    for req_id in dict.fromkeys(required):
        if req_id not in present_ids:
            errors.append(f"缺少必修 {req_id}")

    # 3. R33-4：不含剩餘名額 <= 0 的課程（重用 F1 remaining_seats）
    for course in courses:
        seats = (
            remaining_seats(catalog, course.course_id)
            if course.course_id in catalog.courses
            else course.capacity
        )
        if seats <= 0:
            errors.append(f"{course.course_id} 已額滿")

    return errors