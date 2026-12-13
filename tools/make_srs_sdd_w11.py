"""產生第 11 週團隊繳交的「系統需求設計規格書 V5.0（Iteration 5A，F8 搜尋演算法比較）」PDF。

用法：python tools/make_srs_sdd_w11.py
輸出：docs/03_週報/第11週_系統需求設計規格書.pdf

R44～R53 已於第 11 週會議確認；TDD 紀錄、效能實驗（讀取 docs/03_週報/第11週_效能實驗結果.md）、
Iteration Review 與會議紀錄依目前進度填寫。
版面與共用函式沿用 make_srs_sdd.py、make_srs_sdd_w8.py。
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_srs_sdd as base  # noqa: E402
import make_srs_sdd_w8 as w8  # noqa: E402
from make_srs_sdd import (  # noqa: E402
    BLUE_BG, FRAME_W, P, SpecDoc, _actor, _arrow, _box, _text, _uc,
    code_block, esc, items, run, table, terminal_block,
)
from reportlab.graphics.charts.barcharts import VerticalBarChart  # noqa: E402
from reportlab.graphics.charts.legends import Legend  # noqa: E402
from reportlab.graphics.shapes import Drawing, Ellipse, Line, Rect, String  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.platypus import KeepTogether, NextPageTemplate, PageBreak, Spacer  # noqa: E402
from reportlab.platypus.tableofcontents import TableOfContents  # noqa: E402

ROOT = base.ROOT
OUTPUT = ROOT / "docs" / "03_週報" / "第11週_系統需求設計規格書.pdf"
PHOTO = ROOT / "docs" / "05_會議" / "第11週_團隊討論照片.jpg"
DATE = "2026/12/13"
w8.WEEK_SINCE = "2026-12-07"
STATUS = "已確認"

# B 的 credits.py 還沒進到本機的 git 時，學分上下限的測試找不到模組，先排除並註明
CREDITS_PENDING = not subprocess.run(["git", "ls-files", "campus_planner/search/credits.py"], cwd=ROOT,
                                     capture_output=True, encoding="utf-8").stdout.strip()
PYTEST_NOTE = ""
RESULTS = ROOT / "docs" / "03_週報" / "第11週_效能實驗結果.md"
if CREDITS_PENDING:
    os.environ["PYTEST_ADDOPTS"] = "--ignore=tests/test_f7_credits.py"
    PYTEST_NOTE = "（B 的 credits.py 尚未合併進本版，以下結果暫不包含 test_f7_credits.py）"


def experiment_rows() -> tuple[list[str], list[list[str]], list[str]]:
    """讀取 tools/run_f8_experiment.py 輸出的結果檔：回傳（說明行, 表格列含表頭, 原始表格行）。"""
    lines = RESULTS.read_text(encoding="utf-8").splitlines()
    notes = [line[2:] for line in lines if line.startswith("- ")]
    table_lines = [line for line in lines if line.startswith("|") and not line.startswith("|---")]
    rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in table_lines]
    return notes, rows, table_lines


def _by_algorithm(rows: list[list[str]], column: int) -> dict[str, list[float]]:
    data: dict[str, list[float]] = {}
    for row in rows[1:]:
        data.setdefault(row[1], []).append(float(row[column]))
    return data


def bar_chart(rows: list[list[str]], column: int, title: str, unit: str) -> Drawing:
    """門數 vs 指定欄位的長條圖（窮舉與回溯並排，R52）。"""
    sizes = list(dict.fromkeys(row[0] for row in rows[1:]))
    data = _by_algorithm(rows, column)
    d = Drawing(FRAME_W / 2 - 6, 190)
    chart = VerticalBarChart()
    chart.x, chart.y, chart.width, chart.height = 42, 38, FRAME_W / 2 - 70, 118
    chart.data = list(data.values())
    chart.categoryAxis.categoryNames = [f"{size} 門" for size in sizes]
    chart.categoryAxis.labels.fontName = chart.valueAxis.labels.fontName = "KAI"
    chart.categoryAxis.labels.fontSize = chart.valueAxis.labels.fontSize = 7
    chart.valueAxis.valueMin = 0
    chart.barLabelFormat = "%g"
    chart.barLabels.fontName, chart.barLabels.fontSize, chart.barLabels.nudge = "KAI", 6, 6
    for i, color in enumerate((colors.HexColor("#C55A11"), colors.HexColor("#5B9BD5"))):
        chart.bars[i].fillColor = color
    d.add(chart)
    d.add(String((FRAME_W / 2 - 6) / 2, 176, title, fontName="JHB", fontSize=9, textAnchor="middle"))
    d.add(String(4, 162, unit, fontName="KAI", fontSize=7))
    legend = Legend()
    legend.x, legend.y, legend.fontName, legend.fontSize = 70, 14, "KAI", 7
    legend.alignment, legend.columnMaximum, legend.dx, legend.dy = "right", 1, 8, 6
    legend.colorNamePairs = [(chart.bars[i].fillColor, name) for i, name in enumerate(data)]
    d.add(legend)
    return d


def experiment_findings(rows: list[list[str]]) -> list[str]:
    nodes, times = _by_algorithm(rows, 2), _by_algorithm(rows, 4)
    (ex_name, ex_nodes), (bt_name, bt_nodes) = nodes.items()
    ex_t, bt_t = times[ex_name], times[bt_name]
    sizes = list(dict.fromkeys(row[0] for row in rows[1:]))
    ratio = "、".join(f"{s} 門 {b / e:.0%}" for s, e, b in zip(sizes, ex_nodes, bt_nodes))
    speed = "、".join(f"{s} 門 {e / b:.1f} 倍" for s, e, b in zip(sizes, ex_t, bt_t))
    same = all(row[7] == "一致" for row in rows[1:])
    return [
        f"1. 兩種方法在三組資料的可行解數相同，解集合比對結果{'全部一致' if same else '有不一致'}（R48）。",
        f"2. 窮舉節點數固定為 2^(n+1) - 1，門數每多 4 門約變為 16 倍；回溯的節點數只有窮舉的 {ratio}，門數越多剪掉的比例越大。",
        f"3. 回溯的平均時間比窮舉快：{speed}。時間的成長趨勢與節點數一致。",
        "4. 16 門窮舉也遠低於 10 秒上限，本次實驗沒有超時；超時處理已用假時鐘（A）與 time_limit = 0（C 的邊界測試）驗證。",
        "5. 時間為同一台電腦的實測值，每次執行會有少許差異；節點數與可行解數每次都相同。",
    ]


# ---------- 圖 ----------

def use_case_diagram() -> Drawing:
    d = Drawing(FRAME_W, 220)
    d.add(Rect(70, 6, 330, 208, rx=14, ry=14, fillColor=BLUE_BG, strokeColor=colors.HexColor("#1F3864")))
    _text(d, 235, 200, "搜尋演算法比較（F8）", 8, font="JHB")
    left = {"執行效能實驗": 165, "檢視比較表與圖表": 110, "檢查解集合是否一致": 55}
    for name, y in left.items():
        _uc(d, 150, y, name, 110)
    right = {"窮舉搜尋": 175, "回溯搜尋": 125, "計時與節點計數": 75, "超時處理": 28}
    for name, y in right.items():
        _uc(d, 325, y, name, 100)
    black = colors.black
    for src, dst in (("執行效能實驗", "窮舉搜尋"), ("執行效能實驗", "回溯搜尋"), ("執行效能實驗", "計時與節點計數"),
                     ("執行效能實驗", "超時處理"), ("檢查解集合是否一致", "計時與節點計數")):
        y0, y1 = left[src], right[dst]
        _arrow(d, 205, y0, 275, y1 + (4 if y1 > y0 else -4 if y1 < y0 else 0), dashed=True, color=black)
    _text(d, 240, 182, "«include»", 6.5)
    _actor(d, 28, 100, "開發團隊")
    for y in left.values():
        _arrow(d, 38, 112, 95, y)
    return d


def architecture_diagram() -> Drawing:
    d = Drawing(FRAME_W, 350)
    d.add(Rect(30, 6, 400, 300, rx=18, ry=18, fillColor=colors.HexColor("#FBE4D5"), strokeColor=colors.HexColor("#C55A11")))
    _text(d, 230, 296, "campus_planner 核心（可獨立測試的純函式）", 7.5, font="JHB")
    _actor(d, 10, 326, "使用者")
    _box(d, 140, 328, 150, 28, "命令列介面 v1.1", "main.py ＋ cli.py", colors.HexColor("#5B9BD5"))
    _box(d, 330, 328, 150, 28, "效能實驗（新增）", "search/experiment.py", colors.HexColor("#5B9BD5"))
    orange, green, yellow = colors.HexColor("#F4B183"), colors.HexColor("#A9D18E"), colors.HexColor("#FFD966")
    _box(d, 130, 262, 170, 34, "F7 最佳課表搜尋", "find_schedules、評分與排序", yellow)
    _box(d, 330, 262, 170, 34, "F8 窮舉／回溯（新增）", "exhaustive.py、backtrack.py → SearchRun", orange)
    for x, title, sub in ((80, "限制檢查", "violations（C）"), (180, "剪枝判斷", "pruning.py（C，新增）"),
                          (280, "解集合比對", "compare.py（B，新增）"), (380, "比較表", "report.py（D，新增）")):
        _box(d, x, 205, 90, 32, title, sub, orange if "新增" in sub else yellow)
    _box(d, 230, 148, 200, 32, "F5 事先篩選＋F1 資料管理", "filter_courses、SchoolCatalog", yellow)
    _box(d, 160, 92, 110, 28, "資料驗證", "validation.py", green)
    _box(d, 300, 92, 110, 28, "資料模型", "models.py", green)
    _box(d, 230, 36, 200, 30, "F6 資料儲存", "storage.py ＋ data_store.py", yellow)
    cx, cy = 465, 36
    d.add(Rect(cx - 26, cy - 18, 52, 34, fillColor=colors.HexColor("#C9C9F0"), strokeColor=colors.black, strokeWidth=0.8))
    d.add(Ellipse(cx, cy + 16, 26, 5, fillColor=colors.HexColor("#DADAF7"), strokeColor=colors.black, strokeWidth=0.8))
    d.add(Ellipse(cx, cy - 18, 26, 5, fillColor=colors.HexColor("#C9C9F0"), strokeColor=colors.black, strokeWidth=0.8))
    _text(d, cx, cy - 1, "JSON／CSV", 7, font="JHB")
    _arrow(d, 22, 328, 65, 328)
    _arrow(d, 140, 314, 130, 280)
    _arrow(d, 330, 314, 330, 280)
    _arrow(d, 330, 245, 80, 222, color=colors.HexColor("#C55A11"))
    _arrow(d, 330, 245, 180, 222, color=colors.HexColor("#C55A11"))
    _arrow(d, 345, 314, 280, 222, color=colors.HexColor("#C55A11"))
    _arrow(d, 400, 314, 380, 222, color=colors.HexColor("#C55A11"))
    _arrow(d, 130, 245, 80, 222)
    _arrow(d, 250, 245, 230, 165)
    _arrow(d, 190, 132, 165, 107)
    _arrow(d, 270, 132, 295, 107)
    _arrow(d, 230, 132, 230, 52)
    _arrow(d, 330, 36, 439, 36)
    return d


def _side_by_side(left: Drawing, right: Drawing) -> Drawing:
    d = Drawing(FRAME_W, max(left.height, right.height))
    d.add(left)
    right.translate(FRAME_W / 2 + 6, 0)
    d.add(right)
    return d


def wbs_diagram() -> Drawing:
    d = Drawing(FRAME_W, 250)
    root_y = 228
    _box(d, FRAME_W / 2, root_y, 210, 24, "F8 搜尋演算法比較（Iteration 5A）", "", BLUE_BG)
    branches = [
        ("需求分析", ["架構檢視", "F8 規則 R44～R53", "節點與時間定義", "人工預期解"]),
        ("功能設計", ["SearchRun 結構", "函式介面", "實驗資料規格", "TDD 案例分配"]),
        ("TDD 實作", ["剪枝判斷", "窮舉搜尋", "回溯搜尋", "解集合比對", "比較表輸出"]),
        ("效能實驗", ["8／12／16 門", "計時與超時", "比較表與圖表", "回歸測試"]),
    ]
    col_w = FRAME_W / 4
    d.add(Line(col_w / 2, 196, FRAME_W - col_w / 2, 196))
    d.add(Line(FRAME_W / 2, root_y - 12, FRAME_W / 2, 196))
    for i, (title, children) in enumerate(branches):
        cx = col_w * i + col_w / 2
        d.add(Line(cx, 196, cx, 186))
        _box(d, cx, 174, 90, 22, title, "", BLUE_BG)
        x_line = cx - 40
        y = 140
        d.add(Line(x_line, 163, x_line, y - 30 * (len(children) - 1)))
        for child in children:
            d.add(Line(x_line, y, x_line + 8, y))
            _box(d, cx + 8, y, 88, 20, child, "", BLUE_BG)
            y -= 30
    return d


# ---------- 資料表 ----------

ARCH_REVIEW = [
    ["檢視項目", "現況（v1.1）", "F8 的做法"],
    ["F7 搜尋方式", "find_schedules 用 itertools.combinations 列出全部選修子集合，逐一檢查，本身就是窮舉", "窮舉版沿用同一套檢查；回溯版改為逐門決定選或不選，遇到違反就不往下"],
    ["輸入檢查與事先篩選", "R32 輸入檢查、F5 事先排除額滿與禁止時段，寫在 find_schedules 內部", "E 抽出成共用函式，F7、窮舉、回溯三者都先經過同一步，候選選修完全相同"],
    ["必要條件", "_exclusion_reason 檢查學分與衝堂；C 的 violations 檢查衝堂、缺必修、額滿", "窮舉檢查完整組合；回溯在加入每一門課時用 C 的 can_extend 檢查部分課表"],
    ["課表表示", "R35：排序後的課程代號 tuple", "可行解集合直接用這種 tuple 的 set，兩種方法可以直接比較"],
    ["重複程式", "find_schedules 自行計算統計與分數，與 D 的 schedule_stats、C 的 score 重複（第 10 週 Iteration Review）", "本週由 E 改為呼叫 D、C 的函式"],
    ["規模", "R42 選修最多 16 門", "實驗用 8、12、16 門；16 門時窮舉 65,536 組，仍設時間上限以防資料過大"],
    ["測試資料", "tests/f7_data.py 為 F7 小範例（M1、E1～E5）", "F8 小範例沿用它當人工預期解；8、12、16 門的實驗資料由 B 另外建立"],
]

RUN_FMT = [
    ["欄位", "型別", "預設", "說明"],
    ["algorithm", "str", "—", "「窮舉」或「回溯」（常數 EXHAUSTIVE、BACKTRACK）"],
    ["size", "int", "0", "候選選修門數（F5 篩選前），實驗的 8、12、16"],
    ["solutions", "set[tuple[str, ...]]", "空集合", "可行解集合，每個課表為排序後的課程代號（R35）"],
    ["nodes", "int", "0", "決策樹上走訪的狀態數，含起點（R45、R46）"],
    ["checked", "int", "0", "走到底、完整檢查的組合數"],
    ["seconds", "float", "0.0", "搜尋本身的執行時間（R49）"],
    ["finished", "bool", "True", "False 代表超過時間上限而停止（R50）"],
    ["problems", "list[str]", "[]", "R32 輸入錯誤或 F5 的問題；不為空時不搜尋"],
    ["count（屬性）", "int", "—", "可行解數量 = len(solutions)"],
]

RULES = [
    ["編號", "規則", "採用做法", "狀態"],
    ["R44", "共同前處理", "兩種方法的輸入都是 SearchRequest；搜尋前都先做 R32 輸入檢查與 F5 事先篩選，搜尋的候選選修與順序完全相同。"
                        "前處理不計入搜尋時間與節點", STATUS],
    ["R45", "窮舉搜尋", "必修全部排入，依候選選修的順序逐門決定「選／不選」，走完整棵決策樹，不提早排除；每個走到底的組合用 R33 完整檢查。"
                       "n 門選修時節點數為 2^(n+1) - 1，完整檢查 2^n 組", STATUS],
    ["R46", "回溯搜尋", "同一棵決策樹，但每次要加入一門課前先用 can_extend 檢查：(1) 與已選的課衝堂、(2) 加入後超過學分上限，任一成立就不走「選」這條路；"
                       "另外 (3) 目前學分加上剩下的選修全部選也達不到下限時，整個分支直接停止。走到底的組合即為可行解", STATUS],
    ["R47", "可行解", "以 R35 的課程代號 tuple 表示，收集成 set；可行解數為集合大小。F8 只比較可行解，不排序、不計分（排序與評分仍由 F7 負責）", STATUS],
    ["R48", "一致性驗證", "同一輸入下兩種方法的可行解集合必須完全相同；不同時列出只出現在一邊的課表。兩邊都完成（未超時）才比較", STATUS],
    ["R49", "計時方式", "用 time.perf_counter 量搜尋本身的時間；每組資料、每種方法重複 3 次，取平均", STATUS],
    ["R50", "時間上限", "每次搜尋預設上限 10 秒，超過就停止並標 finished = False，記下停止時的節點數與已找到的解數，報告標「超時」，不推估完整時間", STATUS],
    ["R51", "實驗資料", "候選選修 8、12、16 門三組，另加可人工驗證的小資料（2.3.2）；三組使用同一組必修與學分範圍，衝堂與額滿課程的比例相近，資料固定寫在檔案中、不用亂數", STATUS],
    ["R52", "實驗輸出", "比較表欄位：門數、演算法、節點數、完整檢查組合數、平均時間（毫秒）、可行解數、是否完成、兩種方法解集合是否一致；另畫「門數 vs 時間」與「門數 vs 節點數」圖", STATUS],
    ["R53", "開發方式", "R45～R52 的函式依第 3.2 節分配，以 TDD 開發；效能實驗本身（實際量時間）不用 TDD，但計時與超時的邏輯用假時鐘測試", STATUS],
]

BT_TRACE = """#1  M1 (3)
├ #2  M1、E1 (6)
│ ├ X 加 E2：超過 8 學分（剪枝 2）
│ └ #3  M1、E1 (6)
│   ├ #4  M1、E1、E3 (8)
│   │ ├ X 加 E4：超過 8 學分（剪枝 2）
│   │ └ #5  M1、E1、E3 (8)  可行
│   └ #6  M1、E1 (6)
│     ├ X 加 E4：與 E1 衝堂（剪枝 1）
│     └ #7  M1、E1 (6)  可行
└ #8  M1 (3)
  ├ #9  M1、E2 (6)
  │ ├ #10 M1、E2、E3 (8)
  │ │ ├ X 加 E4：超過 8 學分（剪枝 2）
  │ │ └ #11 M1、E2、E3 (8)  可行
  │ └ #12 M1、E2 (6)
  │   ├ #13 M1、E2、E4 (8)  可行
  │   └ #14 M1、E2 (6)  可行
  └ #15 M1 (3)
    ├ #16 M1、E3 (5)
    │ ├ #17 M1、E3、E4 (7)  可行
    │ └ #18 M1、E3 (5)  剩 0 門，到不了 6（剪枝 3）
    └ #19 M1 (3)  剩 E4 2 學分，最多 5（剪枝 3）"""

EXAMPLE_RESULT = [
    ["方法", "節點數", "完整檢查組合數", "可行解數", "剪枝次數"],
    ["窮舉", "31（= 2^5 - 1）", "16（= 2^4）", "6", "0"],
    ["回溯", "19", "6", "6", "衝堂 1、超過上限 3、達不到下限 2"],
]

INTERFACE = [
    ["函式", "說明", "負責（TDD）"],
    ["can_extend(chosen, course, max_credits) → bool", "course 能不能加入目前的部分課表：不與 chosen 衝堂、加入後不超過上限（R46 (1)(2)）；search/pruning.py", "C"],
    ["exhaustive_search(catalog, request, time_limit=10) → SearchRun", "窮舉搜尋（R44、R45、R50）；search/exhaustive.py", "F"],
    ["backtrack_search(catalog, request, time_limit=10) → SearchRun", "回溯搜尋，使用 can_extend（R44、R46、R50）；search/backtrack.py", "E"],
    ["compare_solutions(a, b) → tuple[set, set]", "回傳（只在 a 的課表, 只在 b 的課表），兩個都空代表一致（R48）；search/compare.py", "B"],
    ["format_comparison(runs) → str", "比較表文字輸出，超時標「超時」（R52）；search/report.py", "D"],
    ["run_experiment(datasets, time_limit=10, repeat=3, clock=perf_counter) → list[SearchRun]", "依序跑每組資料的兩種方法、重複取平均、超時處理（R49～R51）；clock 可換成假時鐘測試；search/experiment.py", "A"],
]

FILES = [
    ["檔案", "內容", "負責", "狀態"],
    ["campus_planner/search/types.py", "新增 SearchRun、DEFAULT_TIME_LIMIT、EXHAUSTIVE／BACKTRACK", "A", "已完成"],
    ["tests/test_f8_types.py", "SearchRun 預設值（4 項）", "A", "已完成"],
    ["tests/f8_data.py", "8、12、16 門實驗資料（R51）", "B", "已完成"],
    ["search/pruning.py ＋ tests/test_f8_pruning.py", "can_extend", "C", "已完成"],
    ["search/exhaustive.py ＋ tests/test_f8_exhaustive.py", "exhaustive_search", "F", "已完成"],
    ["search/backtrack.py ＋ tests/test_f8_backtrack.py", "backtrack_search", "E", "已完成"],
    ["search/compare.py ＋ tests/test_f8_compare.py", "compare_solutions", "B", "介面修正中（見 3.4）"],
    ["search/report.py ＋ tests/test_f8_report.py", "format_comparison", "D", "已完成"],
    ["search/experiment.py ＋ tests/test_f8_experiment.py", "run_experiment", "A", "已完成"],
    ["tests/test_f8_edge_c.py", "無解、0 門選修、超時等邊界情境（非 TDD）", "C", "已完成"],
    ["tools/run_f8_experiment.py", "實際執行效能實驗，輸出比較表（非 TDD，R53）", "A", "已完成"],
]

TDD_PLAN = [
    ["成員", "TDD 案例", "對應規則", "第一個測試（先寫、應失敗）"],
    ["A", "效能實驗執行", "R49～R51", "假時鐘每次前進 0.5 秒、重複 3 次：平均時間為 0.5 秒；上限 1 秒時第 3 次超時，finished 為 False"],
    ["B", "解集合比對", "R48", "a 比 b 多一個 (E2, M1)：回傳 ({(E2, M1)}, 空集合)；內容相同、加入順序不同：兩個都空"],
    ["C", "剪枝判斷", "R46 (1)(2)", "已選 M1、E1，加 E4 → False（衝堂）；已選 M1、E1（6 學分），上限 8 加 E2 → False（超過）"],
    ["D", "比較表輸出", "R52", "一筆窮舉 31 節點、6 解，一筆回溯 19 節點、6 解：輸出兩列且最後標「一致」；未完成的一列標「超時」"],
    ["E", "回溯搜尋", "R46", "2.3.2 範例：nodes 19、6 個可行解與 EXPECTED_PLANS 的課表相同"],
    ["F", "窮舉搜尋", "R45", "2.3.2 範例：nodes 31、checked 16、6 個可行解與 EXPECTED_PLANS 的課表相同"],
]

TDD_RECORDS = [
    ["成員", "TDD 案例（規則）", "Red（只含測試）", "Green（實作）", "Refactor", "狀態"],
    ["A", "效能實驗執行（R49～R51）", "334e770：test_f8_experiment 13 項（含空函式）", "382303c", "0f802de：拆出 _measure、_summary", "完成"],
    ["B", "解集合比對（R48）", "42e0697：test_f8_compare（未放空函式，收集中斷）", "297af92、bc84908", "—", "介面與規格不符，修正中"],
    ["C", "剪枝判斷（R46）", "e8f14e3：test_f8_pruning 6 項（未放空函式，收集中斷）", "68917d5", "92f82d7：拆出各項判斷函式", "完成"],
    ["D", "比較表輸出（R52）", "0d1ac7c：test_f8_report 11 項（含空函式）", "8174366", "b082abc", "完成"],
    ["E", "回溯搜尋（R46）", "7f435e9：test_f8_backtrack 12 項", "7898f09", "b81e15f", "完成"],
    ["F", "窮舉搜尋（R45）", "b932724：test_f8_exhaustive 24 項", "27f856b", "3353477", "完成"],
]

MEETING_QUESTIONS = [
    "1. 節點的算法（R45、R46）：兩種方法都算決策樹上的狀態數，窮舉固定是 2^(n+1) - 1；另外記「完整檢查的組合數」。這樣定義可以嗎？",
    "2. 時間上限 10 秒、每組重複 3 次取平均（R49、R50），要不要調整？",
    "3. 回溯的剪枝只用衝堂、超過上限、達不到下限三種（R46）；額滿與禁止時段已由 F5 事先排除，不再重複檢查。大家同不同意？",
    "4. F8 只比較可行解集合，不排序、不計分（R47），排名仍交給 F7。",
]

MEETING = [
    ["日期／地點", "2026/12/08（二）18:00｜科研大樓一樓"],
    ["出席", "A、B、C、D、E、F（全員出席）"],
    ["討論事項", "1. 第 11 週 F8 搜尋演算法比較：窮舉與回溯的範圍、節點與時間的定義。\n"
                "2. 規則 R44～R53 草案與 3.1 節的 4 個待確認問題。\n3. 每人的 TDD 函式與非 TDD 檔案。"],
    ["工作分配", "A：SearchRun 介面、規格書 V5.0、run_experiment（TDD）、效能實驗、回歸測試。\n"
                "B：f8_data.py 實驗資料、compare_solutions（TDD）。\nC：can_extend（TDD）、邊界與錯誤測試。\n"
                "D：format_comparison（TDD）。\nE：prepare_search 共用前處理、backtrack_search（TDD）。\n"
                "F：exhaustive_search（TDD）。"],
    ["決議", "1. R44～R53 依草案通過：節點含起點、另記完整檢查組合數；時間上限 10 秒、每組重複 3 次取平均。\n"
            "2. 剪枝以衝堂、超過上限、達不到下限為主；F8 只比較可行解集合，不排序、不計分。\n"
            "3. Red 階段先放只丟出 NotImplementedError 的空函式，避免 pytest 收集中斷。\n"
            "4. Code Review 對象沿用 A→F、B→C、C→D、D→E、E→A、F→B。"],
    ["下週目標", "第 12 週 F9 校園移動路徑規劃；完成 compare_solutions 介面修正、回溯改用 C 的 can_extend 與本週 Code Review。"],
]

REVIEW_A = [
    ["#", "A 檢視 F：search/exhaustive.py", "建議／處理狀態"],
    ["1", "節點數 2^(n+1) - 1、完整檢查 2^n 組，與 2.3.2 範例（31、16）及 8／12／16 門資料一致；24 項測試通過。", "無需修改。"],
    ["2", "time_limit 預設為 None（不限時），與 3.1 介面「time_limit=10」及 R50 不同。run_experiment 一律傳入上限，實驗不受影響。", "建議預設改為 DEFAULT_TIME_LIMIT；待 F 回應。"],
    ["3", "commit 作者名稱顯示為 memberA，與 A 的帳號容易混淆。", "建議 F 設定自己的 git user.name。"],
]

CHANGES = [
    ["日期", "項目", "修改前（第 10 週）", "修改後（第 11 週）", "原因"],
    ["2026/12/11", "資料結構", "只有 F7 的 SearchResult", "新增 SearchRun（可行解集合、節點數、時間、是否完成）", "F8 兩種方法要記錄並比較同樣的數據"],
    ["2026/12/11", "搜尋前處理", "R32 檢查與 F5 篩選寫在 find_schedules 內", "抽出共用，F7、窮舉、回溯都使用（R44，E 負責）", "確保三者搜尋的候選完全相同"],
    ["2026/12/12", "剪枝判斷", "can_extend 只檢查衝堂與學分上限", "C 另加禁止時段與額滿檢查，可傳入 SearchRequest 或學分上限", "單獨使用時也安全；F8 流程中已由 F5 排除，不影響結果"],
    ["2026/12/13", "實驗執行", "—", "run_experiment 以 run_experiment 自己的時鐘計時，一次超時就不再重複", "R49、R50；時間不受搜尋內部計時方式影響"],
]

FEATURES = [
    ["功能", "狀態", "說明"],
    ["F1 課程與學生資料管理", "測試通過", ""],
    ["F2 多層次衝堂與選課檢查", "測試通過", ""],
    ["F3 個人課表與空閒時段", "測試通過", ""],
    ["F4 校園活動與教室配置", "測試通過", ""],
    ["F5 多條件課程篩選", "測試通過", "F8 的共同前處理（R44）"],
    ["F6 資料儲存與系統測試", "測試通過", ""],
    ["F7 最佳課表搜尋", "測試通過", "系統 v1.1 選單選項 10"],
    ["F8 搜尋演算法比較", "測試通過", "兩種搜尋、剪枝、比較表、效能實驗完成；compare_solutions 介面修正中"],
    ["F9 校園移動路徑規劃", "設計中", "F 本週設計 Graph 資料與介面，第 12 週實作"],
    ["F10 動態事件與重新規劃", "未開始", "第 14 週（F）"],
    ["F11 AI 輔助測試與品質改善", "未開始", "第 15 週"],
]


# ---------- 內容 ----------

def cover() -> list:
    story = [Spacer(1, 70), P("校園選課與課表規劃系統", "cover_title"), Spacer(1, 26),
             P("系統需求設計規格書 V 5.0", "cover_sub"), Spacer(1, 10),
             P("Software Requirements Specification (SRS)", "cover_en"),
             P("Software Design Document (SDD)", "cover_en"), Spacer(1, 30),
             P("第 11 週 Iteration 5A：F8 搜尋演算法比較（窮舉與回溯）", "cover_member"),
             Spacer(1, 130)]
    for _, name, sid, mail in w8.MEMBERS_W8:
        story.append(P(esc(f"{name}　{sid}　{mail}"), "cover_member"))
    story += [Spacer(1, 50), P("計算機程式設計團體作業｜第 15 組", "cover_member"),
              P("Department of Computer Science &amp; Information Engineering", "cover_en"),
              P("National Taipei University of Technology", "cover_en"), Spacer(1, 30), P(DATE, "cover_en")]
    return story


def section_intro() -> list:
    return [
        P("1. 簡介 (Introduction)", "h1"),
        P("1.1 目標 (Purpose)", "h2"),
        P("本文件為 V5.0，描述第 11 週（Iteration 5A）的 F8 搜尋演算法比較：以相同輸入分別用窮舉搜尋與回溯搜尋找出全部可行課表，"
          "記錄搜尋節點數、執行時間與可行解數量，驗證兩者的可行解集合一致，並比較候選課程 8、12、16 門時的效能。F1～F7 見 V1.0～V4.0。"),
        P("規則 R44～R53 已於 12/08 會議確認，各成員依第 3.2 節的分配以 TDD 完成實作；第 3.3 節為 8、12、16 門的效能實驗結果。"),
        P("1.2 系統名稱 (Identification)", "h2"),
        P("校園選課與課表規劃系統（Campus Course Registration and Timetable Planning System），套件 campus_planner，目前版本 v1.1。"),
        P("1.3 概觀 (Overview)", "h2"),
        P("F7 已能找出所有可行課表並排序。F8 不改變 F7 的結果，而是比較兩種找出可行課表的方法：窮舉法檢查每一種組合；"
          "回溯法在組合還沒完成時，一發現衝堂或學分超過就放棄這條路。兩者找到的課表必須相同，差別在節點數與時間。"),
        PageBreak(),
    ]


def section_system() -> list:
    return [
        P("2 系統 (System)", "h1"),
        P("2.1 系統描述 (System Description)", "h2"),
        P("F8 新增在 campus_planner/search/ 底下，每位成員一個模組。兩種搜尋共用 F7 的輸入格式 SearchRequest、R32 輸入檢查與 F5 事先篩選，"
          "結果都以新的 SearchRun 回傳，再由比對、比較表與效能實驗使用。"),
        P("2.1.1 架構檢視 (Architecture Review)", "h3"),
        P("開始 F8 前檢視 v1.1 的 F7 搜尋，確認哪些可以沿用、哪些要調整："),
        table(ARCH_REVIEW, [16, 42, 42]), Spacer(1, 6),
        P("2.1.2 使用案例模型 (Use Case Model)", "h3"),
        use_case_diagram(),
        P("圖一、系統使用案例圖（F8）", "caption"),
        P("F8 Use Case 描述：比較搜尋演算法", "h4"),
        *items(["Use Case ID：UC-F8-01　主要參與者：開發團隊",
                "主要流程：選擇實驗資料（8、12、16 門）→ 對每組資料分別執行窮舉與回溯，各重複 3 次 → "
                "記錄節點數、完整檢查組合數、平均時間、可行解數 → 比對兩者的可行解集合 → 輸出比較表與圖表。",
                "例外流程：搜尋超過時間上限時停止，記錄停止當下的數據並標示「超時」；輸入錯誤或 F5 判斷不可行時不搜尋，列出原因。"]),
        P("2.1.3 系統架構圖 (System Architecture Diagram)", "h3"),
        architecture_diagram(),
        P("圖二、系統架構圖（F8 新增部分以橘色表示）", "caption"),
        P("2.2 系統資料 (System Data)", "h2"),
        P("2.2.1 資料格式 (Data Format)", "h3"),
        P("輸入沿用 F7 的 SearchRequest（V4.0 第 2.2.1 節）。F8 新增一次搜尋的紀錄 SearchRun："),
        table(RUN_FMT, [20, 22, 10, 48]), Spacer(1, 6),
        P("2.3 需求規格 (Requirements)", "h2"),
        P("2.3.1 F8 細部規格 (Detailed Rules)", "h3"),
        P("作業要求實作窮舉與回溯、記錄節點數、時間與可行解數、驗證解集合一致、比較 8／12／16 門，並在窮舉過久時設定時間上限。"
          "節點與時間的算法、剪枝條件、上限秒數由團隊訂定："),
        table(RULES, [8, 13, 67, 12]), Spacer(1, 6),
        P("會議討論的問題（12/08 會議均依草案通過，見附錄 E）：", "label"),
        *items(MEETING_QUESTIONS),
        P("2.3.2 範例與人工預期解 (Worked Example)", "h3"),
        P("沿用 V4.0 的範例：必修 M1，候選選修 E1～E5，學分 6～8。E5 額滿由 F5 事先排除，剩 E1～E4 四門，依此順序決定選或不選。"
          "回溯搜尋走訪的決策樹如下（括號內為目前學分，X 為被剪掉、沒有走訪的「選」分支）："),
        code_block(BT_TRACE), Spacer(1, 6),
        P("兩種方法的預期結果："),
        table(EXAMPLE_RESULT, [14, 20, 22, 14, 30]), Spacer(1, 6),
        *items(["兩者的可行解集合相同，都是 V4.0 2.3.2 的 6 個課表（R48）。",
                "窮舉不剪枝，走完整棵樹：5 層共 31 個節點，最底層 16 個組合逐一完整檢查。",
                "回溯少走 12 個節點；最底層只到達 6 個，正好都是可行解，被排除的 10 組在中途就停下。",
                "此範例作為 F（窮舉）與 E（回溯）TDD 測試的預期結果，也是 C、B、D 測試的資料來源。兩人的測試都與 tests/f7_data.py 的 EXPECTED_PLANS 比對，不互相等待；兩者的解集合是否一致由 B 的 compare_solutions 與效能實驗檢查。"]),
        P("2.3.3 需求／設計修改紀錄 (Change Log)", "h3"),
        table(CHANGES, [14, 12, 24, 30, 20]),
        PageBreak(),
    ]


def section_design() -> list:
    rows, summary = w8.test_table()
    exp_notes, exp_rows, _ = experiment_rows()
    return [
        P("3. 軟體設計 (Software Design)", "h1"),
        P("3.1 函式功能介面 (Functionality Interface)", "h2"),
        P("F8 沿用第 10 週的做法，每位成員的 TDD 案例各寫一個模組，避免上傳時互相覆蓋。共用資料結構寫在 search/types.py（已完成）："),
        code_block('''DEFAULT_TIME_LIMIT = 10.0              # R50
EXHAUSTIVE, BACKTRACK = "窮舉", "回溯"

@dataclass
class SearchRun:                       # 見 2.2.1
    algorithm: str; size: int = 0
    solutions: set[tuple[str, ...]]    # 可行解集合（R35 表示）
    nodes: int = 0; checked: int = 0; seconds: float = 0.0
    finished: bool = True; problems: list[str]
    count -> int                       # len(solutions)'''),
        Spacer(1, 6),
        table(INTERFACE, [44, 46, 10]), Spacer(1, 6),
        P("檔案配置：", "label"),
        table(FILES, [38, 38, 9, 15]), Spacer(1, 6),
        P("使用範例", "label"),
        code_block('''request = SearchRequest(required=["M1"], electives=["E1", "E2", "E3", "E4", "E5"],
                        min_credits=6, max_credits=8)
a = exhaustive_search(catalog, request)      # a.nodes == 31, a.checked == 16, a.count == 6
b = backtrack_search(catalog, request)       # b.nodes == 19, b.count == 6
compare_solutions(a, b)                      # (set(), set())：一致
print(format_comparison([a, b]))'''),
        P("3.2 測試案例設計 (Test case design)", "h2"),
        P("TDD 案例分配：每人一組 Requirement → Test → Red → Green → Refactor → Regression，Red、Green、Refactor 分別 commit，"
          "並保留失敗與通過的執行畫面。Red 階段先放只丟出 NotImplementedError 的空函式，避免整個 pytest 在收集階段中斷（第 10 週的教訓）。"),
        table(TDD_PLAN, [8, 16, 14, 62]), Spacer(1, 6),
        P("F8 測試另需涵蓋的情境（C 協助，非 TDD）：沒有可行解、0 門選修、必修本身已超過上限、時間上限極小時兩種方法都回報未完成、"
          "16 門選修的上限。", "item"),
        P(f"目前的自動化測試統計：{esc(summary)}{esc(PYTEST_NOTE)}。", "item"),
        table(rows, [40, 15, 15, 15, 15]), Spacer(1, 6),
        P("3.3 效能實驗（初稿）(Performance Experiment)", "h2"),
        P("依 R49～R52，用 run_experiment 對 tests/f8_data.py 的 8、12、16 門資料各跑兩種方法 3 次，"
          "再以 format_comparison 輸出比較表（執行：python tools/run_f8_experiment.py）。"),
        *items(exp_notes),
        table(exp_rows, [8, 9, 11, 14, 16, 11, 11, 13]), Spacer(1, 6),
        KeepTogether([
            _side_by_side(bar_chart(exp_rows, 4, "門數 vs 平均時間", "毫秒"),
                          bar_chart(exp_rows, 2, "門數 vs 節點數", "節點")),
            P("圖三、效能比較（左：平均時間；右：節點數）", "caption"),
        ]),
        P("分析：", "label"),
        *items(experiment_findings(exp_rows)),
        P("3.4 專案審查 (Iteration Review 5A)", "h2"),
        P("本次 Iteration 完成了哪些功能？（Completed Work）", "label"),
        *items([
            "1. 檢視 F7 架構，訂定 F8 規則 R44～R53、SearchRun 與人工預期解，經 12/08 會議確認。",
            "2. 窮舉搜尋（F）、回溯搜尋（E）、剪枝判斷（C）、比較表輸出（D）、效能實驗執行（A）以 TDD 完成。",
            "3. 共用前處理 prepare_search（E）：F7、窮舉、回溯三者的候選選修完全相同。",
            "4. 8、12、16 門實驗資料（B）與邊界、錯誤測試（C）；效能實驗結果見 3.3，兩種方法解集合一致。",
        ]),
        P("哪些工作尚未完成？（Incomplete Work）", "label"),
        *items([
            "1. B 上傳的 compare_solutions 參數為課程清單、回傳 bool，與 3.1 的介面（兩個 SearchRun → 兩個差集）不符；"
            "本版的回歸測試使用依 3.1 介面修正後的版本，待 B 更新上傳。",
            "2. E 的回溯搜尋仍使用自己的 _can_extend（C 的 pruning.py 當時尚未上傳），下週改用 C 的 can_extend。",
            "3. 本週 Code Review 尚未全部完成。",
        ]),
        P("本次 Iteration 遇到哪些問題？（Problems）", "label"),
        *items([
            "1. B、C 的 Red 只上傳測試、沒有空函式，pytest 在收集階段中斷，其他人的測試也無法執行（B 的情形持續約 25 分鐘）。",
            "2. 網頁上傳時曾把檔案放錯資料夾（tests/compare.py、campus_planner/compare.py），之後刪除。",
            "3. 16 門窮舉也只需約 0.1 秒，實驗資料無法自然觸發超時；超時邏輯改以假時鐘與 time_limit = 0 測試。",
        ]),
        P("下一次 Iteration 如何改善？（Improvements）", "label"),
        *items([
            "1. 上傳前先對照規格書 3.1 的函式介面，並在本機跑一次全部測試。",
            "2. Red 一定附上只丟出 NotImplementedError 的空函式。",
            "3. 若要觀察超時，可加入 20 門以上的資料；目前 R42 上限為 16 門，暫不調整。",
        ]),
        PageBreak(),
    ]


def section_pm() -> list:
    def task(no, title, desc, days, owner):
        return P(esc(f"{no} {title}：{desc}預估工作量：{days} 人天。負責人：{owner}。"), "item")
    member_rows = [["組員", "擔任角色", "本週主要工作", "TDD 案例／檢視"],
                   ["A", "組長／整合", "F8 介面與規則、規格書 V5.0、效能實驗與紀錄、回歸測試", "效能實驗執行／檢視 F"],
                   ["B", "資料管理", "8、12、16 門實驗資料；比對完整解集合、協助計時", "解集合比對／檢視 C"],
                   ["C", "選課限制", "剪枝判斷；檢查限制與剪枝是否正確；邊界測試", "剪枝判斷／檢視 D"],
                   ["D", "課表活動", "比較表與課表結果顯示", "比較表輸出／檢視 E"],
                   ["E（副組長）", "搜尋效能", "回溯與節點計數；抽出共同前處理；find_schedules 改用 D、C 的函式", "回溯搜尋／檢視 A"],
                   ["F", "路徑與事件", "窮舉與節點計數；F9 校園 Graph 資料（至少 10 棟建築、15 條路線）與介面設計", "窮舉搜尋／檢視 B"]]
    return [
        P("4. 專案管理 (Project Management)", "h1"),
        P("4.1 工作分解表 (Work Breakdown Structure)", "h2"),
        P("5. F8 搜尋演算法比較（Iteration 5A）", "label"),
        task("5.1", "架構檢視與規格", "檢視 F7 搜尋，訂定 R44～R53、SearchRun 與人工預期解。", 1, "A（全員確認）"),
        task("5.2", "實驗資料", "8、12、16 門三組資料。", 1, "B"),
        task("5.3", "剪枝與比對", "剪枝判斷、解集合比對，以 TDD 開發。", 1, "C、B"),
        task("5.4", "兩種搜尋", "窮舉、回溯與節點計數，以 TDD 開發。", 3, "F（窮舉）、E（回溯）"),
        task("5.5", "實驗與整合", "比較表、效能實驗、回歸測試、Code Review、規格書 V5.0。", 3, "D、A"),
        Spacer(1, 8),
        table(member_rows, [13, 14, 43, 30]),
        Spacer(1, 10),
        KeepTogether([wbs_diagram(), P("圖四、工作分解結構圖（Iteration 5A）", "caption")]),
        P("4.2 版本控管 (Version Control)", "h2"),
        P("Git Repository：https://github.com/0mago0/programing_team_project"),
        P("本週主要 Commit 與負責成員：", "label"),
        table(w8.week_commits(), [13, 15, 10, 62]),
        PageBreak(),
    ]


def section_end() -> list:
    glossary = [["名詞", "說明"],
                ["窮舉搜尋", "列出所有可能的組合，逐一檢查是否符合條件。"],
                ["回溯搜尋", "逐步建立組合，一發現目前的部分已經不可能成立就退回上一步，不再往下。"],
                ["剪枝", "回溯搜尋中放棄某個分支，不再走訪它底下的節點。"],
                ["決策樹", "每一層決定一門選修「選或不選」所形成的樹；n 門選修共 2^(n+1) - 1 個節點。"],
                ["節點", "決策樹上的一個狀態（目前已決定的部分課表）。"],
                ["可行解集合", "所有符合 R33 必要條件的課表，以排序後的課程代號表示。"],
                ["TDD", "測試驅動開發：先寫會失敗的測試，再寫剛好通過的程式，最後重構並重跑全部測試。"]]
    refs = ["[1] 1151 計算機程式設計團體作業規範（docs/00_老師作業/assignment.pdf）。",
            "[2] 系統需求設計規格書 V1.0～V4.0（docs/03_週報/）。",
            "[3] 六人分工表（docs/02_分工與規劃/六人分工表.md）。",
            "[4] Python 3.11 官方文件：itertools、time.perf_counter、dataclasses。https://docs.python.org/3.11/"]
    photo = ([w8._photo(PHOTO), P("第 11 週團隊討論", "caption")]
             if PHOTO.exists() else [P("（第 11 週團隊討論照片待補）", "caption")])
    return [
        P("Glossary", "h1"), table(glossary, [24, 76]), PageBreak(),
        P("References", "h1"), *items(refs), PageBreak(),
        P("Appendix", "h1"),
        P("A. 功能完成表", "label"), table(FEATURES, [26, 14, 60]), Spacer(1, 8),
        P("B. TDD 紀錄", "label"), table(TDD_RECORDS, [6, 18, 30, 14, 18, 14]), Spacer(1, 4),
        P("各成員的 Red 失敗與 Green 通過畫面收錄於個人報告。", "item"), Spacer(1, 8),
        P("C. Code Review 紀錄", "label"),
        P("本週檢視對象為 A→F、B→C、C→D、D→E、E→A、F→B。A 檢視 F 的窮舉搜尋如下；其他成員完成後補入。"),
        table(REVIEW_A, [6, 44, 50]), Spacer(1, 8),
        P("D. 自動化測試結果（回歸測試）", "label"),
        *([P(esc(PYTEST_NOTE), "item")] if PYTEST_NOTE else []),
        terminal_block("$ python -m pytest -q\n" + run(["-m", "pytest", "-q", "-p", "no:cacheprovider"])),
        Spacer(1, 8),
        P("E. 團隊會議紀錄與討論照片", "label"),
        table(MEETING, [18, 82], header=False), Spacer(1, 8),
        KeepTogether(photo),
    ]


def build() -> None:
    toc = TableOfContents(dotsMinLevel=0)
    toc.levelStyles = [
        ParagraphStyle("t0", fontName="JHB", fontSize=11, leading=18, leftIndent=0),
        ParagraphStyle("t1", fontName="KAI", fontSize=11, leading=17, leftIndent=18),
        ParagraphStyle("t2", fontName="KAI", fontSize=10.5, leading=16, leftIndent=36),
    ]
    story = [*cover(), NextPageTemplate("front"), PageBreak(),
             P("目錄 (Table of Contents)", "toc_title"), toc,
             NextPageTemplate("body"), PageBreak(),
             *section_intro(), *section_system(), *section_design(), *section_pm(), *section_end()]
    doc = SpecDoc(str(OUTPUT))
    doc.title = "系統需求設計規格書 V5.0"
    doc.multiBuild(story)
    print(f"已產生：{OUTPUT}")


if __name__ == "__main__":
    build()
