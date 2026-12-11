"""F7、F8 共用的資料結構（規格書 V4.0 第 2.2.1、3.1 節；V5.0 第 2.2.1、3.1 節）。只有資料，不含判斷邏輯。"""
from __future__ import annotations

from dataclasses import dataclass, field

from ..models import TimeSlot

MAX_ELECTIVES = 16          # R42：候選選修最多 16 門
DEFAULT_TIME_LIMIT = 10.0   # R50：F8 每次搜尋的時間上限（秒）
EXHAUSTIVE, BACKTRACK = "窮舉", "回溯"   # R45、R46：SearchRun.algorithm 的值


@dataclass
class Weights:
    """R37 評分權重：分數 = 100 − days×天數 − gaps×空堂 − early×早八 − outside×偏好時段外 ＋ favorite×偏好課程比例。"""

    days: float = 10
    gaps: float = 5
    early: float = 8
    outside: float = 2
    favorite: float = 20


@dataclass
class SearchRequest:
    """搜尋條件。同時出現在 required 與 electives 的課程視為必修（R32）。"""

    required: list[str] = field(default_factory=list)
    electives: list[str] = field(default_factory=list)
    min_credits: int = 0
    max_credits: int = 25
    forbidden: list[TimeSlot] = field(default_factory=list)
    favorites: list[str] = field(default_factory=list)
    preferred_periods: list[str] = field(default_factory=list)   # 空清單代表不計「偏好時段外」
    weights: Weights = field(default_factory=Weights)


@dataclass
class ScheduleStats:
    """R36 偏好統計。"""

    days: int = 0               # 有課的星期數
    gaps: int = 0               # 每天第一節到最後一節之間沒課的節數總和（同 F3）
    early: int = 0              # 有第 1 節課的天數
    outside: int = 0            # 不在偏好節次的節數
    favorite_ratio: float = 0   # 排入的偏好課程數 ÷ 偏好課程總數


@dataclass
class Plan:
    """一個可行課表。course_ids 為排序後的課程代號，與加入順序無關（R35）。"""

    course_ids: tuple[str, ...]
    credits: int
    stats: ScheduleStats
    score: float
    reasons: list[str] = field(default_factory=list)   # 扣分與加分明細


@dataclass
class SearchResult:
    """搜尋結果。plans 已依 R38 排序；problems 非空代表輸入錯誤或無解原因（R40）。"""

    plans: list[Plan] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
    checked: int = 0            # 檢查過的組合數

    @property
    def feasible(self) -> bool:
        return bool(self.plans)


@dataclass
class SearchRun:
    """F8 一次搜尋的紀錄（R47～R50）。窮舉與回溯都回傳這個結構，方便比對與製表。"""

    algorithm: str                                                     # EXHAUSTIVE 或 BACKTRACK
    size: int = 0                                                      # 候選選修門數（F5 篩選前）
    solutions: set[tuple[str, ...]] = field(default_factory=set)       # 可行解集合，課表表示同 R35
    nodes: int = 0              # 決策樹上走訪的狀態數，含起點（R45、R46）
    checked: int = 0            # 走到底、完整檢查的組合數
    seconds: float = 0.0        # 搜尋本身的執行時間（R49）
    finished: bool = True       # False：超過時間上限而停止，solutions 只是停止前找到的部分（R50）
    problems: list[str] = field(default_factory=list)                  # R32 輸入錯誤或 F5 的問題

    @property
    def count(self) -> int:
        """可行解數量。"""
        return len(self.solutions)
