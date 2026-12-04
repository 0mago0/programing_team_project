"""F7 無解與邊界測試（F 負責部分）：禁止時段、選修數量上限。

對象為 E 已完成的 find_schedules，不是 TDD；測試失敗時記為缺陷交由 E 修正。
測試資料用 tests/f7_data.py（規格書 V4.0 第 2.3.2 節）。
"""
from __future__ import annotations

from f7_data import COURSES, make_catalog, request

from campus_planner.data_manager import SchoolCatalog, add_course
from campus_planner.models import Course, TimeSlot
from campus_planner.schedule_search import find_schedules


def catalog_with_electives(count: int) -> tuple[SchoolCatalog, list[str]]:
    """範例資料再加上 count 門 1 學分、時段互不重疊的選修（星期二～六，第 5 節起）。"""
    catalog = make_catalog()
    ids = []
    for i in range(count):
        cid = f"X{i + 1:02d}"
        slot = TimeSlot(2 + i // 4, ["5", "6", "7", "8"][i % 4])
        add_course(catalog, Course(cid, f"選修{cid}", 1, False, "林老師", 30, "A101", [slot]))
        ids.append(cid)
    return catalog, ids


# ---------- 邊界案例 ----------

def test_exactly_16_electives_searches_all_subsets() -> None:
    # R42：選修剛好 16 門可以搜尋，共檢查 2^16 = 65,536 組
    catalog, ids = catalog_with_electives(16)
    result = find_schedules(catalog, request(electives=ids, min_credits=0, max_credits=25))
    assert result.problems == []
    assert result.checked == 65536
    assert len(result.plans) == 65536          # M1 3 學分加上最多 16 學分，全部在 0～25 之內


def test_all_electives_forbidden_leaves_only_required() -> None:
    # R33-5：所有選修都在禁止時段，只剩必修 3 學分，達不到最低 6 學分
    forbidden = [slot for cid in ("E1", "E2", "E3", "E4") for slot in COURSES[cid].time_slots]
    result = find_schedules(make_catalog(), request(forbidden=forbidden))
    assert result.plans == []
    assert result.checked == 0
    assert result.problems == ["無法滿足最低學分：必修 3 學分加上所有候選課程最多 3 學分，低於最低學分 6"]


def test_all_electives_forbidden_but_required_alone_is_enough() -> None:
    # 同上，但最低學分改為 3：只有必修的課表仍然可行
    forbidden = [slot for cid in ("E1", "E2", "E3", "E4") for slot in COURSES[cid].time_slots]
    result = find_schedules(make_catalog(), request(forbidden=forbidden, min_credits=3))
    assert [p.course_ids for p in result.plans] == [("M1",)]


# ---------- 錯誤案例 ----------

def test_required_course_in_forbidden_slot_reported() -> None:
    # R33-5：必修排在禁止時段，直接回報，不搜尋
    result = find_schedules(make_catalog(), request(forbidden=[TimeSlot(1, "3")]))
    assert result.plans == []
    assert result.checked == 0
    assert result.problems == ["必修 M1 範例課程M1：位於不可上課時段：星期一第 3 節"]


def test_17_electives_rejected() -> None:
    # R32、R42：選修超過 16 門時回報錯誤，不搜尋
    catalog, ids = catalog_with_electives(17)
    result = find_schedules(catalog, request(electives=ids))
    assert result.checked == 0
    assert "候選選修最多 16 門" in result.problems
