"""F8 比較表輸出 format_comparison（規格 R48、R50、R52；成員 D 以 TDD 開發）。

把 run_experiment（A）回傳的 list[SearchRun] 排成一張 Markdown 表格，一次搜尋一列：

| 門數 | 演算法 | 節點數 | 完整檢查組合數 | 平均時間（毫秒） | 可行解數 | 是否完成 | 解集合一致 |

- 平均時間：SearchRun.seconds 已是平均（R49），這裡只換算成毫秒、取小數 2 位。
- 是否完成：finished 為 False 標「超時」，節點數與解數照樣列出停止時的數字（R50）。
- 解集合一致：和同一門數、另一種演算法的那一列比較；兩邊都完成才比較（R48），
  否則或找不到可比較的列時標「—」。
"""
from __future__ import annotations

from collections.abc import Sequence

from .types import SearchRun

COLUMNS = ("門數", "演算法", "節點數", "完整檢查組合數", "平均時間（毫秒）", "可行解數", "是否完成", "解集合一致")
FINISHED, TIMEOUT = "完成", "超時"                       # R50
SAME, DIFFERENT, NOT_COMPARED = "一致", "不一致", "—"    # R48


def format_comparison(runs: Sequence[SearchRun]) -> str:
    """回傳比較表文字（表頭、分隔線，接著每個 run 一列，順序與輸入相同）。不修改 runs。"""
    lines = [_line(COLUMNS), "|" + "---|" * len(COLUMNS)]
    lines += [_line(_cells(run, _consistency(run, runs))) for run in runs]
    return "\n".join(lines)


def _consistency(run: SearchRun, runs: Sequence[SearchRun]) -> str:
    """與同一門數、另一種演算法的搜尋比較可行解集合；任一方超時或沒有對象時不比較。"""
    partners = [other for other in runs
                if other is not run and other.size == run.size and other.algorithm != run.algorithm]
    if not partners or not run.finished or not all(other.finished for other in partners):
        return NOT_COMPARED
    return SAME if all(other.solutions == run.solutions for other in partners) else DIFFERENT


def _cells(run: SearchRun, consistency: str) -> tuple[str, ...]:
    """一列的各欄文字。"""
    return (str(run.size), run.algorithm, str(run.nodes), str(run.checked), f"{run.seconds * 1000:.2f}",
            str(run.count), FINISHED if run.finished else TIMEOUT, consistency)


def _line(cells: Sequence[str]) -> str:
    return "| " + " | ".join(cells) + " |"
