"""F8 效能實驗資料：候選選修 8、12、16 門三組（規格書 V5.0 R51）。

這個檔案只有資料，不是測試，pytest 不會收集。使用方式：

    from f8_data import SIZES, make_dataset, EXPECTED_COUNTS

    catalog, request = make_dataset(12)      # 每次呼叫都是新的資料

設計：
- 三組共用同一門必修 R1 與同一個學分範圍（9～18），只差候選選修的門數。
- 16 門選修依序分成 4 組，每組 4 門：各有 1 對衝堂；每 8 門有 1 門額滿（X08、X16），
  所以 8、12、16 門取前 8、12、16 門時，衝堂與額滿的比例相近。
- 必修 R1 與所有選修都不衝堂，F5 事先篩選只會排除額滿的課程。
- 資料固定寫在檔案中，不使用亂數，每次實驗結果可以重現。
"""
from __future__ import annotations

from campus_planner.data_manager import SchoolCatalog, add_course, add_student
from campus_planner.models import Course, Student, TimeSlot
from campus_planner.schedule_search import SearchRequest

SIZES = (8, 12, 16)
REQUIRED = ["R1"]
MIN_CREDITS, MAX_CREDITS = 9, 18
FULL = {"X08", "X16"}          # 額滿：上限 1 人，已有 1 名學生選修


def _course(course_id: str, credits: int, slots: list[tuple[int, str]], required: bool = False) -> Course:
    capacity = 1 if course_id in FULL else 30
    return Course(course_id, f"實驗課程{course_id}", credits, required, "王老師", capacity, "B201",
                  [TimeSlot(day, period) for day, period in slots])


REQUIRED_COURSE = _course("R1", 3, [(1, "3"), (1, "4")], required=True)      # 星期一第 3、4 節

ELECTIVE_POOL: list[Course] = [
    # 第 1 組：X01 與 X02 在星期二第 2 節衝堂
    _course("X01", 3, [(2, "1"), (2, "2")]),
    _course("X02", 2, [(2, "2"), (2, "3")]),
    _course("X03", 3, [(3, "3"), (3, "4")]),
    _course("X04", 2, [(4, "6"), (4, "7")]),
    # 第 2 組：X06 與 X07 在星期一第 7 節衝堂；X08 額滿
    _course("X05", 3, [(5, "3"), (5, "4")]),
    _course("X06", 2, [(1, "6"), (1, "7")]),
    _course("X07", 2, [(1, "7"), (1, "8")]),
    _course("X08", 3, [(3, "6"), (3, "7")]),
    # 第 3 組：X10 與 X11 在星期四第 2 節衝堂
    _course("X09", 3, [(2, "6"), (2, "7")]),
    _course("X10", 2, [(4, "1"), (4, "2")]),
    _course("X11", 3, [(4, "2"), (4, "3")]),
    _course("X12", 2, [(5, "6"), (5, "7")]),
    # 第 4 組：X14 與 X15 在星期五第 2 節衝堂；X16 額滿
    _course("X13", 2, [(3, "1"), (3, "2")]),
    _course("X14", 3, [(5, "1"), (5, "2")]),
    _course("X15", 2, [(5, "2"), (2, "8")]),
    _course("X16", 3, [(4, "8"), (4, "9")]),
]


def elective_ids(size: int) -> list[str]:
    """前 size 門候選選修的代號（size 為 8、12 或 16）。"""
    if size not in SIZES:
        raise ValueError(f"size 必須是 {SIZES} 之一")
    return [course.course_id for course in ELECTIVE_POOL[:size]]


def make_dataset(size: int) -> tuple[SchoolCatalog, SearchRequest]:
    """建立 size 門候選選修的資料與搜尋條件。每次呼叫都是新的資料。"""
    ids = elective_ids(size)
    catalog = SchoolCatalog()
    for course in [REQUIRED_COURSE, *ELECTIVE_POOL[:size]]:
        add_course(catalog, Course(course.course_id, course.name, course.credits, course.required,
                                   course.teacher, course.capacity, course.classroom, list(course.time_slots)))
    for n, cid in enumerate(sorted(FULL & set(ids)), 1):
        add_student(catalog, Student(f"S9{n:02d}", "額滿用學生", "資工系", [cid], 24))
    request = SearchRequest(required=list(REQUIRED), electives=ids,
                            min_credits=MIN_CREDITS, max_credits=MAX_CREDITS)
    return catalog, request


# ---------- 預期結果 ----------

# F5 排除額滿後實際搜尋的選修門數：8 → 7、12 → 11、16 → 14
SEARCHED = {8: 7, 12: 11, 16: 14}

# 可行解數量，以第 10 週已完成並測試過的 F7 find_schedules 計算；F8 兩種方法都必須得到相同數量
EXPECTED_COUNTS = {8: 48, 12: 713, 16: 3345}
