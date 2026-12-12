"""F8 無解與邊界情境（成員 C，非 TDD；規格書 V5.0 R44～R50）。

窮舉（F）與回溯（E）用同一組測試各跑一次。兩人的模組還沒上傳時，對應的測試會顯示 skipped，不會讓 pytest 中斷。
"""
from __future__ import annotations

import importlib

import pytest

from f7_data import make_catalog, request
from f8_data import EXPECTED_COUNTS, SIZES, make_dataset

ALGORITHMS = [("exhaustive", "exhaustive_search"), ("backtrack", "backtrack_search")]


@pytest.fixture(params=ALGORITHMS, ids=["窮舉", "回溯"])
def search(request):
    module_name, func_name = request.param
    try:
        module = importlib.import_module(f"campus_planner.search.{module_name}")
    except ModuleNotFoundError:
        pytest.skip(f"search/{module_name}.py 尚未上傳")
    return getattr(module, func_name)


# ---------- 邊界案例 ----------

def test_no_elective_gives_required_only(search) -> None:
    """0 門選修：只有必修 M1 一個可行解，決策樹只有起點。"""
    run = search(make_catalog(), request(electives=[], min_credits=3, max_credits=8))
    assert run.solutions == {("M1",)}
    assert run.nodes == 1 and run.finished is True


def test_no_feasible_schedule(search) -> None:
    """F5 判斷可行，但 E1、E4 衝堂且單獨加任一門都不到 8 學分：沒有可行解，但搜尋正常完成。"""
    run = search(make_catalog(), request(electives=["E1", "E4"], min_credits=8, max_credits=8))
    assert run.count == 0
    assert run.problems == [] and run.finished is True


def test_time_limit_zero_stops_search(search) -> None:
    """時間上限為 0 秒：16 門資料一定跑不完，必須回報未完成（R50）。"""
    catalog, req = make_dataset(16)
    run = search(catalog, req, time_limit=0)
    assert run.finished is False


@pytest.mark.parametrize("size", SIZES)
def test_experiment_sizes_match_f7(search, size: int) -> None:
    """8、12、16 門（R42 上限 16）：可行解數量與 F7 find_schedules 相同，且在預設上限內跑完。"""
    catalog, req = make_dataset(size)
    run = search(catalog, req)
    assert run.finished is True
    assert run.count == EXPECTED_COUNTS[size]


# ---------- 錯誤案例 ----------

def test_required_over_max_credits_is_not_searched(search) -> None:
    """必修 M1 已有 3 學分，最高只到 2：F5 直接回報，不搜尋（R44）。"""
    run = search(make_catalog(), request(electives=["E2"], min_credits=0, max_credits=2))
    assert run.problems == ["必修學分 3 已超過最高學分 2"]
    assert run.count == 0 and run.nodes == 0


def test_unknown_course_is_not_searched(search) -> None:
    """課程不存在：R32 輸入檢查失敗，不搜尋。"""
    run = search(make_catalog(), request(electives=["E1", "ZZZ"]))
    assert run.problems == ["課程 ZZZ 不存在"]
    assert run.count == 0 and run.nodes == 0
