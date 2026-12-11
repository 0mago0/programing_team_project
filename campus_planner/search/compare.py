"""F8 搜尋演算法解集合一致性比對（成員 B 負責）。"""
from __future__ import annotations

from collections.abc import Iterable, Sequence

from ..models import Course


def _normalize_schedules(runs: Iterable[Iterable[Course]]) -> list[frozenset[str]]:
    """將每組課表正規化為課程代號的不可變集合，並依字典序排列以利比對。"""
    normalized = [frozenset(course.course_id for course in schedule) for schedule in runs]
    return sorted(normalized, key=lambda ids: tuple(sorted(ids)))


def compare_solutions(
    run_a: Sequence[Iterable[Course]],
    run_b: Sequence[Iterable[Course]],
) -> bool:
    """比對兩組搜尋結果（如窮舉與回溯）是否產生完全一致的可行解集合。"""
    return _normalize_schedules(run_a) == _normalize_schedules(run_b)
