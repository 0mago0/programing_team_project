"""F8 比較表輸出 format_comparison（規格 R52；成員 D 以 TDD 開發）。"""
from __future__ import annotations

from collections.abc import Sequence

from .types import SearchRun


def format_comparison(runs: Sequence[SearchRun]) -> str:
    lines = ["| 門數 | 演算法 | 節點數 | 完整檢查組合數 | 平均時間（毫秒） | 可行解數 | 是否完成 | 解集合一致 |",
             "|" + "---|" * 8]
    for run in runs:
        mark = "—"
        for other in runs:
            if other is not run and other.size == run.size and other.algorithm != run.algorithm:
                if run.finished and other.finished:
                    mark = "一致" if run.solutions == other.solutions else "不一致"
        done = "完成" if run.finished else "超時"
        lines.append(f"| {run.size} | {run.algorithm} | {run.nodes} | {run.checked} | "
                     f"{run.seconds * 1000:.2f} | {run.count} | {done} | {mark} |")
    return "\n".join(lines)
