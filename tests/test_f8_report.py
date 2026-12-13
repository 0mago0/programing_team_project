"""F8 比較表輸出 format_comparison 單元測試（規格 R48、R50、R52；TDD 成員 D）。

輸入是 A 的 run_experiment 回傳的 list[SearchRun]（seconds 已是平均時間），輸出 Markdown 表格文字。
欄位（R52）：門數、演算法、節點數、完整檢查組合數、平均時間（毫秒）、可行解數、是否完成、解集合是否一致。
- 未完成（finished 為 False）的一列在「是否完成」標「超時」（R50）。
- 同一門數的窮舉與回溯都完成才比較解集合（R48），否則標「—」。
範例數字取自規格書 V5.0 2.3.2：窮舉 31 節點、檢查 16 組；回溯 19 節點、檢查 6 組；都是 6 個可行解。
"""
from __future__ import annotations

from f7_data import EXPECTED_PLANS

from campus_planner.search.report import format_comparison
from campus_planner.search.types import BACKTRACK, EXHAUSTIVE, SearchRun

SOLUTIONS = {plan[0] for plan in EXPECTED_PLANS}
HEADER = "| 門數 | 演算法 | 節點數 | 完整檢查組合數 | 平均時間（毫秒） | 可行解數 | 是否完成 | 解集合一致 |"


def exhaustive(size: int = 5, solutions=None, **kwargs) -> SearchRun:
    return SearchRun(EXHAUSTIVE, size=size, solutions=set(SOLUTIONS if solutions is None else solutions),
                     nodes=31, checked=16, **kwargs)


def backtrack(size: int = 5, solutions=None, **kwargs) -> SearchRun:
    return SearchRun(BACKTRACK, size=size, solutions=set(SOLUTIONS if solutions is None else solutions),
                     nodes=19, checked=6, **kwargs)


def rows(text: str) -> list[list[str]]:
    """把表格的資料列拆成欄位（略過表頭與分隔線）。"""
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in text.splitlines()[2:]]


# ---------- 正常案例 ----------

def test_example_two_rows_marked_consistent() -> None:
    """TDD 第一個測試（規格書 V5.0 3.2 節）：窮舉 31 節點、6 解，回溯 19 節點、6 解 → 兩列，最後一欄都是「一致」。"""
    table = rows(format_comparison([exhaustive(), backtrack()]))
    assert len(table) == 2
    assert [row[-1] for row in table] == ["一致", "一致"]


def test_header_and_separator() -> None:
    lines = format_comparison([exhaustive()]).splitlines()
    assert lines[0] == HEADER
    assert lines[1] == "|" + "---|" * 8


def test_row_values() -> None:
    """每一列依序是門數、演算法、節點數、完整檢查組合數、平均時間（毫秒，小數 2 位）、可行解數、是否完成、一致。"""
    table = rows(format_comparison([exhaustive(seconds=0.0015), backtrack(seconds=0.0004)]))
    assert table[0] == ["5", "窮舉", "31", "16", "1.50", "6", "完成", "一致"]
    assert table[1] == ["5", "回溯", "19", "6", "0.40", "6", "完成", "一致"]


def test_different_solutions_marked_inconsistent() -> None:
    """R48：同一門數兩種方法的解集合不同 → 兩列都標「不一致」。"""
    table = rows(format_comparison([exhaustive(), backtrack(solutions=SOLUTIONS - {("E2", "M1")})]))
    assert [row[-1] for row in table] == ["不一致", "不一致"]
    assert table[1][5] == "5"


def test_keeps_input_order_and_compares_within_same_size() -> None:
    """列的順序與輸入相同；只和同一門數的另一種方法比較。"""
    runs = [exhaustive(8), backtrack(8), exhaustive(12), backtrack(12, solutions=set())]
    table = rows(format_comparison(runs))
    assert [(row[0], row[1]) for row in table] == [("8", "窮舉"), ("8", "回溯"), ("12", "窮舉"), ("12", "回溯")]
    assert [row[-1] for row in table] == ["一致", "一致", "不一致", "不一致"]


def test_does_not_modify_runs() -> None:
    runs = [exhaustive(), backtrack()]
    format_comparison(runs)
    assert len(runs) == 2 and runs[0].solutions == SOLUTIONS and runs[1].nodes == 19


# ---------- 邊界案例 ----------

def test_unfinished_run_marked_timeout() -> None:
    """R50：沒跑完的一列標「超時」，照樣列出停止時的節點數與解數。"""
    table = rows(format_comparison([exhaustive(16, solutions={("M1",)}, finished=False, seconds=10.0),
                                    backtrack(16)]))
    assert table[0] == ["16", "窮舉", "31", "16", "10000.00", "1", "超時", "—"]
    assert table[1][6] == "完成"


def test_timeout_skips_consistency_check() -> None:
    """R48：任一方超時就不比較，兩列的一致欄都是「—」，不寫「不一致」。"""
    table = rows(format_comparison([exhaustive(16, finished=False), backtrack(16, solutions=set())]))
    assert [row[-1] for row in table] == ["—", "—"]


def test_single_run_has_nothing_to_compare() -> None:
    table = rows(format_comparison([backtrack()]))
    assert table[0][-1] == "—"


def test_zero_seconds_and_zero_solutions() -> None:
    table = rows(format_comparison([backtrack(0, solutions=set())]))
    assert table[0][0] == "0" and table[0][4] == "0.00" and table[0][5] == "0"


def test_empty_runs_gives_header_only() -> None:
    assert format_comparison([]).splitlines() == [HEADER, "|" + "---|" * 8]
