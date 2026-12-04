"""F7 接入選單：format_search_result 與選單選項 10（規格 R39、R41；TDD 成員 A）。

測試資料與預期結果用 tests/f7_data.py（規格書 V4.0 第 2.3.2 節）。
"""
from __future__ import annotations

from f7_data import make_catalog, request

from campus_planner.cli import run_menu
from campus_planner.data_manager import SchoolCatalog
from campus_planner.schedule_search import SearchResult, find_schedules, format_search_result


def run(catalog: SchoolCatalog, inputs: list[str]) -> str:
    answers = iter(inputs)
    output: list[str] = []
    run_menu(catalog, ask=lambda _: next(answers), say=output.append)
    return "\n".join(output)


def f7_inputs(required: str = "M1", electives: str = "E1 E2 E3 E4 E5", low: str = "6", high: str = "8",
              forbidden: str = "", favorites: str = "", periods: str = "", weights: str = "") -> list[str]:
    """選單選項 10 的輸入順序：必修、候選選修、最低、最高學分、不可上課時段、偏好課程、偏好節次、權重。"""
    return ["10", required, electives, low, high, forbidden, favorites, periods, weights, "0"]


# ---------- 正常案例 ----------

def test_format_shows_count_and_top_three() -> None:
    text = format_search_result(find_schedules(make_catalog(), request()))
    assert "可行課表 6 個（檢查 16 組），顯示前 3 名" in text
    assert "第 1 名｜80 分｜E2、M1｜6 學分" in text
    assert "第 3 名｜75 分｜E3、E4、M1｜7 學分" in text
    assert "第 4 名" not in text


def test_format_shows_stats_of_each_plan() -> None:
    text = format_search_result(find_schedules(make_catalog(), request()))
    assert "到校 2 天｜空堂 0 節｜早八 0 天" in text


def test_menu_option_10_prints_top_three() -> None:
    text = run(make_catalog(), f7_inputs())
    assert "第 1 名｜80 分｜E2、M1｜6 學分" in text
    assert "第 2 名｜75 分｜E2、E3、M1｜8 學分" in text


def test_menu_favorite_course_changes_ranking() -> None:
    text = run(make_catalog(), f7_inputs(favorites="E1"))
    assert "第 1 名｜92 分｜E1、M1｜6 學分" in text


def test_menu_weights_change_ranking() -> None:
    # R41：偏好 E1，但早八權重提高到 30，第一名回到 E2、M1
    text = run(make_catalog(), f7_inputs(favorites="E1", weights="10 5 30 2 20"))
    assert "第 1 名｜80 分｜E2、M1｜6 學分" in text


def test_menu_lists_option_10() -> None:
    text = run(make_catalog(), ["0"])
    assert "10. 最佳課表搜尋" in text


# ---------- 邊界案例 ----------

def test_format_top_larger_than_plan_count_shows_all() -> None:
    text = format_search_result(find_schedules(make_catalog(), request()), top=10)
    assert "可行課表 6 個（檢查 16 組），顯示前 6 名" in text
    assert "第 6 名｜67 分｜E1、E3、M1｜8 學分" in text


def test_format_top_one() -> None:
    text = format_search_result(find_schedules(make_catalog(), request()), top=1)
    assert "第 1 名" in text and "第 2 名" not in text


def test_menu_blank_weights_use_defaults() -> None:
    text = run(make_catalog(), f7_inputs(weights=""))
    assert "第 1 名｜80 分｜E2、M1｜6 學分" in text


def test_menu_preferred_periods_counted() -> None:
    text = run(make_catalog(), f7_inputs(periods="3 4"))
    assert "時段外" in text


# ---------- 錯誤案例 ----------

def test_format_no_plan_lists_problems() -> None:
    result = SearchResult(problems=["找不到可行課表：檢查 1 組，衝堂 1 組、學分不足 0 組、學分超過 0 組"])
    text = format_search_result(result)
    assert "找不到可行課表" in text
    assert "第 1 名" not in text


def test_menu_unknown_course_reported() -> None:
    text = run(make_catalog(), f7_inputs(electives="E1 X99"))
    assert "課程 X99 不存在" in text


def test_menu_credit_range_contradiction_reported() -> None:
    text = run(make_catalog(), f7_inputs(low="9", high="6"))
    assert "最低學分 9 大於最高學分 6" in text


def test_menu_non_number_credits_rejected() -> None:
    # 輸入錯誤後回到主選單，所以只給到出錯的那一項就離開；多餘的輸入會被當成其他選項（例如 8 儲存資料）
    text = run(make_catalog(), ["10", "M1", "E1 E2 E3 E4 E5", "六", "0"])
    assert "輸入有誤" in text


def test_menu_wrong_weight_count_rejected() -> None:
    text = run(make_catalog(), f7_inputs(weights="10 5"))
    assert "輸入有誤" in text
    assert "權重需輸入 5 個數字" in text


def test_menu_negative_weight_reported() -> None:
    text = run(make_catalog(), f7_inputs(weights="10 5 -8 2 20"))
    assert "權重不可為負數" in text
