"""F8 窮舉搜尋 exhaustive_search（成員 F，TDD：RED 階段）。

目前是 RED 的空殼：不搜尋，直接回傳一個空結果，
讓測試因為「輸出值不對」而失敗（例如 assert 0 == 8），而不是因為例外。

行為規格（由測試反推，GREEN 階段要實作）：
- 先呼叫 prepare_search（R44 共同前處理）；problems 非空就直接回傳，nodes == 0，不搜尋。
- 決策樹逐門決定每門候選選修「選或不選」，不剪枝：
  n 門選修 → nodes = 2^(n+1) - 1（含根節點）、checked = 2^n（每個葉節點完整檢查一次）。
- 葉節點才檢查：學分在 [min_credits, max_credits]（含邊界）且時段不衝堂，才算可行解。
- 解以「排序後的課程代號 tuple」存入 solutions（set），與加入順序無關（R35）。
- 搜尋結束時 finished=True；超過 time_limit 秒（含 0）則 finished=False 並提早停止。
- 記錄 seconds（> 0）；不修改 catalog。
"""
from __future__ import annotations

from ..data_manager import SchoolCatalog
from .types import EXHAUSTIVE, SearchRequest, SearchRun


def exhaustive_search(catalog: SchoolCatalog, request: SearchRequest,
                      time_limit: float | None = None) -> SearchRun:
    """RED：回傳刻意錯誤的結果，讓每個測試都因輸出值不對而失敗。"""
    return SearchRun(
        algorithm=EXHAUSTIVE,
        size=-1,
        solutions={("RED",)},     # 非空，且不含 R1，不會被「空真」蒙混
        nodes=-1,
        checked=-1,
        finished=True,            # 與 time_limit=0 的預期 False 相反
        problems=[],
        seconds=0.0,
    )