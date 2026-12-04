"""F7 可行課表搜尋 find_schedules 單元測試（規格 R32、R34、R35、R38～R41；TDD 成員 E）。

測試資料與預期結果依規格書 V4.0 第 2.3.2 節「範例與人工預期解」：
必修 M1，候選選修 E1～E5，學分上下限 6～8。
B 的共用小資料 tests/f7_data.py 完成前，先在本檔建立同一組資料。
"""
from __future__ import annotations

import pytest

from campus_planner.data_manager import SchoolCatalog, add_course, add_student
from campus_planner.models import Course, Student, TimeSlot
from campus_planner.schedule_search import SearchRequest, Weights, find_schedules


def course(course_id: str, credits: int, slots: list[tuple[int, str]], required: bool = False,
           capacity: int = 30) -> Course:
    return Course(course_id, f"課程{course_id}", credits, required, "林老師", capacity, "A101",
                  [TimeSlot(day, period) for day, period in slots])


@pytest.fixture
def catalog() -> SchoolCatalog:
    c = SchoolCatalog()
    add_course(c, course("M1", 3, [(1, "3"), (1, "4")], required=True))
    add_course(c, course("E1", 3, [(2, "1"), (2, "2")]))                # 早八
    add_course(c, course("E2", 3, [(3, "3"), (3, "4")]))
    add_course(c, course("E3", 2, [(1, "6"), (1, "7")]))                # 與 M1 同一天，中間空第 5 節
    add_course(c, course("E4", 2, [(2, "2"), (2, "3")]))                # 與 E1 星期二第 2 節衝堂
    add_course(c, course("E5", 2, [(4, "3"), (4, "4")], capacity=1))    # 已額滿
    add_student(c, Student("S001", "王小明", "資工系", ["E5"], 24))
    return c


def example_request(**changes) -> SearchRequest:
    request = SearchRequest(required=["M1"], electives=["E1", "E2", "E3", "E4", "E5"],
                            min_credits=6, max_credits=8)
    for name, value in changes.items():
        setattr(request, name, value)
    return request


def ranking(result) -> list[tuple[tuple[str, ...], float]]:
    return [(plan.course_ids, plan.score) for plan in result.plans]


# ---------- 正常案例 ----------

def test_example_has_six_plans_and_best_is_m1_e2(catalog: SchoolCatalog) -> None:
    """TDD 第一個測試（規格書 3.2 節）：共 6 個可行課表，第一名為 M1、E2，80 分。"""
    result = find_schedules(catalog, example_request())
    assert result.problems == []
    assert len(result.plans) == 6
    assert result.plans[0].course_ids == ("E2", "M1")
    assert result.plans[0].score == 80


def test_full_ranking_matches_manual_answer(catalog: SchoolCatalog) -> None:
    """R38：同為 75 分、2 天、1 節空堂時，學分多（8 學分）者在前。"""
    result = find_schedules(catalog, example_request())
    assert ranking(result) == [
        (("E2", "M1"), 80),
        (("E2", "E3", "M1"), 75),
        (("E3", "E4", "M1"), 75),
        (("E1", "M1"), 72),
        (("E2", "E4", "M1"), 70),
        (("E1", "E3", "M1"), 67),
    ]
    best = result.plans[0]
    assert best.credits == 6
    assert (best.stats.days, best.stats.gaps, best.stats.early) == (2, 0, 0)


def test_full_elective_is_filtered_and_subsets_are_counted(catalog: SchoolCatalog) -> None:
    """E5 額滿由 F5 事先排除，剩 E1～E4 共 2^4 = 16 種組合。"""
    result = find_schedules(catalog, example_request())
    assert result.checked == 16
    assert all("E5" not in plan.course_ids for plan in result.plans)


def test_favorite_course_changes_ranking(catalog: SchoolCatalog) -> None:
    """R41：E1 設為偏好課程後，含 E1 的課表加 20 分。"""
    result = find_schedules(catalog, example_request(favorites=["E1"]))
    assert ranking(result)[:3] == [
        (("E1", "M1"), 92),
        (("E1", "E3", "M1"), 87),
        (("E2", "M1"), 80),
    ]


def test_heavier_early_weight_and_tie_on_days(catalog: SchoolCatalog) -> None:
    """R41＋R38：早八權重 30 時 M1、E1 與 M1、E2、E4 同為 70 分，到校天數少者在前。"""
    request = example_request(favorites=["E1"], weights=Weights(early=30))
    result = find_schedules(catalog, request)
    order = [plan.course_ids for plan in result.plans]
    assert order[0] == ("E2", "M1")
    assert order[3:5] == [("E1", "M1"), ("E2", "E4", "M1")]
    assert result.plans[3].score == result.plans[4].score == 70


# ---------- 邊界案例 ----------

def test_required_listed_as_elective_is_not_duplicated(catalog: SchoolCatalog) -> None:
    """R35：同一課表只列一次，與課程輸入順序無關。"""
    request = example_request(electives=["E4", "M1", "E3", "E2", "E1", "E2"])
    result = find_schedules(catalog, request)
    ids = [plan.course_ids for plan in result.plans]
    assert len(ids) == len(set(ids)) == 6
    assert all(plan.course_ids == tuple(sorted(plan.course_ids)) for plan in result.plans)


def test_forbidden_slot_removes_elective_before_search(catalog: SchoolCatalog) -> None:
    result = find_schedules(catalog, example_request(forbidden=[TimeSlot(2, "1")]))
    assert result.checked == 8                       # 剩 E2、E3、E4
    assert [plan.course_ids for plan in result.plans] == [
        ("E2", "M1"), ("E2", "E3", "M1"), ("E3", "E4", "M1"), ("E2", "E4", "M1")]


def test_no_electives_only_required(catalog: SchoolCatalog) -> None:
    result = find_schedules(catalog, example_request(electives=[], min_credits=3, max_credits=3))
    assert ranking(result) == [(("M1",), 90)]
    assert result.checked == 1


def test_no_plan_lists_exclusion_counts(catalog: SchoolCatalog) -> None:
    """R40：F5 判斷可行但搜尋不到時，列出被排除組合的原因統計。"""
    result = find_schedules(catalog, example_request(min_credits=13, max_credits=13))
    assert result.plans == []
    assert result.checked == 16
    assert result.problems == ["找不到可行課表：檢查 16 組，衝堂 1 組、學分不足 15 組、學分超過 0 組"]


# ---------- 錯誤案例 ----------

def test_f5_problem_is_reported_without_search(catalog: SchoolCatalog) -> None:
    """R40：必修本身額滿等問題由 F5 直接列出，不進行搜尋。"""
    result = find_schedules(catalog, example_request(required=["E5"]))
    assert result.plans == [] and result.checked == 0
    assert any("必修 E5" in p and "額滿" in p for p in result.problems)


@pytest.mark.parametrize("changes, message", [
    ({"required": ["X9"]}, "課程 X9 不存在"),
    ({"electives": ["E1", "Y1"]}, "課程 Y1 不存在"),
    ({"min_credits": 9, "max_credits": 6}, "最低學分 9 大於最高學分 6"),
    ({"min_credits": -1}, "學分不可為負數"),
    ({"weights": Weights(gaps=-5)}, "權重不可為負數"),
    ({"electives": [f"E{i}" for i in range(1, 18)]}, "候選選修最多 16 門"),
])
def test_invalid_input_stops_before_search(catalog: SchoolCatalog, changes, message) -> None:
    """R32：輸入錯誤時不搜尋，直接回報原因。"""
    result = find_schedules(catalog, example_request(**changes))
    assert result.plans == [] and result.checked == 0
    assert any(message in p for p in result.problems), result.problems


def test_search_does_not_modify_catalog(catalog: SchoolCatalog) -> None:
    """R34：只考慮輸入條件，不修改任何資料。"""
    before = (dict(catalog.courses), {sid: list(s.enrolled_courses) for sid, s in catalog.students.items()})
    find_schedules(catalog, example_request())
    after = (dict(catalog.courses), {sid: list(s.enrolled_courses) for sid, s in catalog.students.items()})
    assert before == after
