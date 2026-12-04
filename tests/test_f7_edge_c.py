"""F7 無解與邊界測試（C 負責部分）：必修衝堂、必修額滿、學分上下限相同、同分排序。

對象為 E 已完成的 find_schedules，不是 TDD；測試失敗時記為缺陷交由 E 修正。
測試資料用 tests/f7_data.py（規格書 V4.0 第 2.3.2 節）。
"""
from __future__ import annotations

from f7_data import make_catalog, request

from campus_planner.schedule_search import find_schedules


# ---------- 邊界案例 ----------

def test_min_equals_max_credits_keeps_exact_credits_only() -> None:
    # R33-3：上下限相同時，只留下剛好 6 學分的課表
    result = find_schedules(make_catalog(), request(min_credits=6, max_credits=6))
    assert [(p.course_ids, p.score) for p in result.plans] == [(("E2", "M1"), 80), (("E1", "M1"), 72)]
    assert all(p.credits == 6 for p in result.plans)


def test_same_score_more_credits_first() -> None:
    # R38：75 分的兩個課表天數、空堂都相同，學分多（8）的排在學分少（7）的前面
    plans = find_schedules(make_catalog(), request()).plans
    tied = [(p.course_ids, p.credits) for p in plans if p.score == 75]
    assert tied == [(("E2", "E3", "M1"), 8), (("E3", "E4", "M1"), 7)]


# ---------- 錯誤案例 ----------

def test_required_courses_conflict_reported_without_search() -> None:
    # R40：兩門必修互相衝堂，由 F5 可行性檢查直接回報，不進行搜尋
    result = find_schedules(make_catalog(), request(required=["E1", "E4"], electives=["E2"]))
    assert result.plans == []
    assert result.checked == 0
    assert result.problems == ["必修 E4 範例課程E4：與必修 E1 衝堂：星期二第 2 節"]


def test_required_course_full_reported() -> None:
    # R33-4：必修已額滿時無解，並說明原因
    catalog = make_catalog()
    catalog.courses["M1"].capacity = 1
    catalog.students["S900"].enrolled_courses.append("M1")
    result = find_schedules(catalog, request())
    assert result.plans == []
    assert result.problems == ["必修 M1 範例課程M1：課程已額滿"]
