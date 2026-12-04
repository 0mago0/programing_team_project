from __future__ import annotations

from campus_planner.models import Course, TimeSlot
from campus_planner.search.credits import credits_within


def _course(cid: str, credits: int) -> Course:
    return Course(cid, f"課程{cid}", credits, False, "王老師", 50, "A101", [TimeSlot(1, "3")])


def test_credits_below_low() -> None:
    """低於學分下限應回傳 False。"""
    assert credits_within([_course("CS101", 3), _course("CS102", 2)], 6, 9) is False


def test_credits_equal_boundaries() -> None:
    """剛好等於下限與上限應回傳 True。"""
    assert credits_within([_course("CS101", 3), _course("CS102", 3)], 6, 9) is True
    assert credits_within([_course("CS101", 3), _course("CS102", 3), _course("CS103", 3)], 6, 9) is True


def test_credits_above_high() -> None:
    """超過學分上限應回傳 False。"""
    assert credits_within([_course("CS101", 4), _course("CS102", 3), _course("CS103", 3)], 6, 9) is False