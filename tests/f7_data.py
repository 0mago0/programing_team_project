"""F7 測試共用的範例資料與人工預期解（規格書 V4.0 第 2.3.2 節）。

這個檔案只有資料，不是測試，pytest 不會收集。各測試檔這樣使用：

    from f7_data import COURSES, make_catalog, request, EXPECTED_PLANS

範例：必修 M1，候選選修 E1～E5，學分上下限 6～8，沒有不可上課時段與偏好節次。
E5 已額滿（上限 1 人，已有 1 名學生選修），由 F5 事先排除。
預期答案依 R33 必要條件、R36 統計、R37 預設權重、R38 同分排序，由人工逐一計算。
"""
from __future__ import annotations

from campus_planner.data_manager import SchoolCatalog, add_course, add_student
from campus_planner.models import Course, Student, TimeSlot
from campus_planner.schedule_search import SearchRequest, Weights


def _course(course_id: str, credits: int, slots: list[tuple[int, str]], required: bool = False,
            capacity: int = 30) -> Course:
    return Course(course_id, f"範例課程{course_id}", credits, required, "林老師", capacity, "A101",
                  [TimeSlot(day, period) for day, period in slots])


# ---------- 範例課程 ----------

COURSES: dict[str, Course] = {
    "M1": _course("M1", 3, [(1, "3"), (1, "4")], required=True),   # 星期一第 3、4 節
    "E1": _course("E1", 3, [(2, "1"), (2, "2")]),                   # 星期二第 1、2 節（早八）
    "E2": _course("E2", 3, [(3, "3"), (3, "4")]),                   # 星期三第 3、4 節
    "E3": _course("E3", 2, [(1, "6"), (1, "7")]),                   # 星期一第 6、7 節（與 M1 中間空第 5 節）
    "E4": _course("E4", 2, [(2, "2"), (2, "3")]),                   # 星期二第 2、3 節（與 E1 在第 2 節衝堂）
    "E5": _course("E5", 2, [(4, "3"), (4, "4")], capacity=1),       # 星期四第 3、4 節（已額滿）
}

REQUIRED = ["M1"]
ELECTIVES = ["E1", "E2", "E3", "E4", "E5"]
MIN_CREDITS, MAX_CREDITS = 6, 8


def make_catalog() -> SchoolCatalog:
    """建立含 M1、E1～E5 的資料；S900 已選 E5，使 E5 額滿。每次呼叫都是新的資料。"""
    catalog = SchoolCatalog()
    for course in COURSES.values():
        add_course(catalog, Course(course.course_id, course.name, course.credits, course.required,
                                   course.teacher, course.capacity, course.classroom, list(course.time_slots)))
    add_student(catalog, Student("S900", "額滿用學生", "資工系", ["E5"], 24))
    return catalog


def courses(*course_ids: str) -> list[Course]:
    """依代號取出課程，例如 courses("M1", "E1")。"""
    return [COURSES[cid] for cid in course_ids]


def request(**changes) -> SearchRequest:
    """範例的搜尋條件；可用關鍵字參數覆寫，例如 request(favorites=["E1"])。"""
    base = dict(required=list(REQUIRED), electives=list(ELECTIVES),
                min_credits=MIN_CREDITS, max_credits=MAX_CREDITS)
    base.update(changes)
    return SearchRequest(**base)


# ---------- 人工預期解 ----------

# E1～E4 的 16 種組合中，可行的 6 個（E5 額滿不列入）。
# 欄位：課表（排序後的代號）、學分、到校天數、空堂、早八、預設權重分數
EXPECTED_PLANS: list[tuple[tuple[str, ...], int, int, int, int, float]] = [
    (("E2", "M1"), 6, 2, 0, 0, 80),
    (("E2", "E3", "M1"), 8, 2, 1, 0, 75),   # 與下一筆同分、同天數、同空堂，學分多者在前（R38）
    (("E3", "E4", "M1"), 7, 2, 1, 0, 75),
    (("E1", "M1"), 6, 2, 0, 1, 72),
    (("E2", "E4", "M1"), 8, 3, 0, 0, 70),
    (("E1", "E3", "M1"), 8, 2, 1, 1, 67),
]

# 其餘 10 個被排除的組合與原因（必修 M1 一定在內）。
# 同時衝堂又學分超過時，依「先查衝堂、再查學分」只記衝堂；若 E 的實作採不同順序，請一併修改這裡。
# R40 的原因統計：衝堂 4、學分不足 3、學分超過 3。
EXPECTED_REJECTED: dict[tuple[str, ...], str] = {
    ("M1",): "學分不足（3）",
    ("E3", "M1"): "學分不足（5）",
    ("E4", "M1"): "學分不足（5）",
    ("E1", "E2", "M1"): "學分超過（9）",
    ("E1", "E2", "E3", "M1"): "學分超過（11）",
    ("E2", "E3", "E4", "M1"): "學分超過（10）",
    ("E1", "E4", "M1"): "衝堂：星期二第 2 節",
    ("E1", "E2", "E4", "M1"): "衝堂：星期二第 2 節",
    ("E1", "E3", "E4", "M1"): "衝堂：星期二第 2 節",
    ("E1", "E2", "E3", "E4", "M1"): "衝堂：星期二第 2 節",
}

# 把 E1 設為偏好課程（favorites=["E1"]）後的排序與分數
EXPECTED_WITH_FAVORITE_E1: list[tuple[tuple[str, ...], float]] = [
    (("E1", "M1"), 92),
    (("E1", "E3", "M1"), 87),
    (("E2", "M1"), 80),
    (("E2", "E3", "M1"), 75),
    (("E3", "E4", "M1"), 75),
    (("E2", "E4", "M1"), 70),
]

# 偏好 E1，且早八權重提高到 30（weights=Weights(early=30)）後的排序與分數
EARLY_HEAVY = Weights(early=30)
EXPECTED_WITH_FAVORITE_E1_EARLY_30: list[tuple[tuple[str, ...], float]] = [
    (("E2", "M1"), 80),
    (("E2", "E3", "M1"), 75),
    (("E3", "E4", "M1"), 75),
    (("E1", "M1"), 70),        # 與下一筆同分，到校天數 2 天比 3 天少，排在前面（R38）
    (("E2", "E4", "M1"), 70),
    (("E1", "E3", "M1"), 65),
]
