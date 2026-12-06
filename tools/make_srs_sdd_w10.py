"""產生第 10 週團隊繳交的「系統需求設計規格書 V4.0（Iteration 4，F7 最佳課表搜尋）」PDF。

用法：python tools/make_srs_sdd_w10.py
輸出：docs/03_週報/第10週_系統需求設計規格書.pdf

R32～R43 已經團隊確認；TDD 紀錄、Iteration Review 與會議紀錄依目前進度填寫。
B 的 credits.py 尚未提交時（git 未追蹤），自動化測試以 PYTEST_ADDOPTS 排除 test_f7_credits.py，並在文中註明。
版面與共用函式沿用 make_srs_sdd.py 與 make_srs_sdd_w8.py。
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
from reportlab.graphics.shapes import Drawing, Ellipse, Line, Rect  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.platypus import KeepTogether, NextPageTemplate, PageBreak, Spacer  # noqa: E402
from reportlab.platypus.tableofcontents import TableOfContents  # noqa: E402

ROOT = base.ROOT
OUTPUT = ROOT / "docs" / "03_週報" / "第10週_系統需求設計規格書.pdf"
PHOTO = ROOT / "docs" / "05_會議" / "第10週_團隊討論照片.jpg"
DATE = "2026/12/06"
w8.WEEK_SINCE = "2026-11-21"

# B 的 Green 尚未提交時，學分上下限的測試仍在 Red（找不到模組，整個 pytest 會中斷），先排除並註明
CREDITS_PENDING = not subprocess.run(["git", "ls-files", "campus_planner/search/credits.py"], cwd=ROOT,
                                     capture_output=True, encoding="utf-8").stdout.strip()
PYTEST_NOTE = ""
if CREDITS_PENDING:
    os.environ["PYTEST_ADDOPTS"] = "--ignore=tests/test_f7_credits.py"
    PYTEST_NOTE = "（B 的 test_f7_credits.py 仍在 Red、尚未有實作，以下結果暫不包含該檔的 3 項測試）"


# ---------- 圖 ----------

def use_case_diagram() -> Drawing:
    d = Drawing(FRAME_W, 240)
    d.add(Rect(70, 6, 330, 228, rx=14, ry=14, fillColor=BLUE_BG, strokeColor=colors.HexColor("#1F3864")))
    _text(d, 235, 220, "多條件最佳課表搜尋（F7）", 8, font="JHB")
    left = {"輸入搜尋條件": 190, "搜尋可行課表": 145, "檢視推薦課表與分數": 100, "調整偏好權重": 55}
    for name, y in left.items():
        _uc(d, 150, y, name, 110)
    right = {"可行性檢查（F5）": 190, "檢查必要條件": 135, "計算偏好分數": 80, "說明無解原因": 30}
    for name, y in right.items():
        _uc(d, 325, y, name, 105)
    black = colors.black
    for src, dst in (("輸入搜尋條件", "可行性檢查（F5）"), ("搜尋可行課表", "檢查必要條件"),
                     ("搜尋可行課表", "計算偏好分數"), ("搜尋可行課表", "說明無解原因"), ("調整偏好權重", "計算偏好分數")):
        y0, y1 = left[src], right[dst]
        _arrow(d, 205, y0, 272, y1 + (4 if y1 > y0 else -4 if y1 < y0 else 0), dashed=True, color=black)
    _text(d, 238, 182, "«include»", 6.5)
    _actor(d, 28, 110, "學生")
    for y in left.values():
        _arrow(d, 38, 122, 95, y)
    return d


def architecture_diagram() -> Drawing:
    d = Drawing(FRAME_W, 350)
    d.add(Rect(30, 6, 400, 300, rx=18, ry=18, fillColor=colors.HexColor("#FBE4D5"), strokeColor=colors.HexColor("#C55A11")))
    _text(d, 230, 296, "campus_planner 核心（可獨立測試的純函式）", 7.5, font="JHB")
    _actor(d, 10, 326, "使用者")
    _box(d, 230, 328, 200, 28, "命令列介面 v1.1", "main.py ＋ cli.py（新增 F7 選項）", colors.HexColor("#5B9BD5"))
    orange, green, yellow = colors.HexColor("#F4B183"), colors.HexColor("#A9D18E"), colors.HexColor("#FFD966")
    _box(d, 230, 262, 230, 34, "F7 最佳課表搜尋（新增）", "schedule_search.py：限制檢查、統計、評分、搜尋", orange)
    for x, title, sub in ((80, "F2 選課檢查", "時段比對"), (180, "F3 個人課表", "空堂定義"),
                          (280, "F4 活動與教室", "activities.py"), (380, "F5 課程篩選", "可行性檢查")):
        _box(d, x, 205, 90, 32, title, sub, yellow)
    _box(d, 230, 148, 200, 32, "F1 資料管理", "data_manager.py（SchoolCatalog、剩餘名額）", yellow)
    _box(d, 160, 92, 110, 28, "資料驗證", "validation.py", green)
    _box(d, 300, 92, 110, 28, "資料模型", "models.py（PERIOD_ORDER）", green)
    _box(d, 230, 36, 200, 30, "F6 資料儲存", "storage.py ＋ data_store.py", yellow)
    cx, cy = 465, 36
    d.add(Rect(cx - 26, cy - 18, 52, 34, fillColor=colors.HexColor("#C9C9F0"), strokeColor=colors.black, strokeWidth=0.8))
    d.add(Ellipse(cx, cy + 16, 26, 5, fillColor=colors.HexColor("#DADAF7"), strokeColor=colors.black, strokeWidth=0.8))
    d.add(Ellipse(cx, cy - 18, 26, 5, fillColor=colors.HexColor("#C9C9F0"), strokeColor=colors.black, strokeWidth=0.8))
    _text(d, cx, cy - 1, "JSON／CSV", 7, font="JHB")
    _arrow(d, 22, 328, 128, 328)
    _arrow(d, 230, 314, 230, 280)
    for x in (80, 180, 380):
        _arrow(d, 230 + (x - 230) * 0.5, 245, x, 222, color=colors.HexColor("#C55A11"))
    for x in (80, 180, 280, 380):
        _arrow(d, x, 189, 230 + (x - 230) * 0.5, 165)
    _arrow(d, 190, 132, 165, 107)
    _arrow(d, 270, 132, 295, 107)
    _arrow(d, 230, 132, 230, 52)
    _arrow(d, 330, 36, 439, 36)
    return d


def wbs_diagram() -> Drawing:
    d = Drawing(FRAME_W, 250)
    root_y = 228
    _box(d, FRAME_W / 2, root_y, 210, 24, "F7 最佳課表搜尋與系統 v1.1（Iteration 4）", "", BLUE_BG)
    branches = [
        ("需求分析", ["架構檢視", "F7 規格 R32～R43", "評分公式與權重", "人工預期解"]),
        ("功能設計", ["資料結構", "函式介面", "系統架構圖", "TDD 案例分配"]),
        ("TDD 實作", ["學分／禁止時段", "限制檢查", "課表統計", "評分函式", "搜尋與排序"]),
        ("整合測試", ["選單 v1.1", "回歸測試", "TDD 紀錄", "Iteration Review"]),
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
    ["檢視項目", "現況（期中 v1.0）", "F7 的做法"],
    ["時段衝突", "F2 以 TimeSlot（星期＋節次）比對，validation 有 check_slot_list_conflict", "沿用同一套比對，不另寫一套衝突判斷"],
    ["空堂定義", "F3 timetable_stats：同一天第一節到最後一節之間沒課的節數；但只能算已選課的學生", "D 新增 schedule_stats，直接計算一組候選課程，空堂定義與 F3 相同"],
    ["事先篩選", "F5 filter_courses 已排除額滿、禁止時段、與必修衝堂的課程，並做可行性檢查", "F7 先呼叫 F5 縮小候選範圍；F5 列出的問題直接作為無解原因"],
    ["剩餘名額", "F1 remaining_seats 依實際選修人數計算（缺陷 D1 已修正）", "額滿判斷沿用，不另外計算"],
    ["節次順序", "models.PERIOD_ORDER 為唯一定義", "早八、空堂、偏好時段都以 PERIOD_ORDER 計算"],
    ["資料與介面", "核心函式不修改資料、不使用全域變數；只有 cli.py 處理輸入輸出", "F7 為純函式，不修改 catalog；選單只負責輸入與顯示"],
    ["後續 F8", "第 11 週要比較窮舉與回溯", "限制檢查、統計、評分拆成獨立函式，F8 兩種搜尋可共用，並比對解集合"],
    ["測試資料", "範例資料任兩門課時段都不重疊（D8）", "F7 測試使用 B 準備的小資料與人工預期解，不依賴範例資料"],
]

INPUT_FMT = [
    ["欄位", "型別", "預設", "說明"],
    ["required", "list[str]", "[]", "必修課程代號，必須全部排入"],
    ["electives", "list[str]", "[]", "候選選修課程代號，最多 16 門；同時出現在必修的視為必修"],
    ["min_credits／max_credits", "int", "0／25", "總學分上下限（含上下限）"],
    ["forbidden", "list[TimeSlot]", "[]", "不可上課時段"],
    ["favorites", "list[str]", "[]", "偏好課程，用來計算偏好課程比例"],
    ["preferred_periods", "list[str]", "[]", "希望上課的節次（例如下午 5～8 節）；空清單代表不計"],
    ["weights", "Weights", "見 R37", "各偏好項目的權重，必須為 0 以上的數字"],
]

RULES = [
    ["編號", "規則", "採用做法", "狀態"],
    ["R32", "輸入檢查", "課程代號必須存在；最低學分不可大於最高學分；學分、權重不可為負；選修超過 16 門回報錯誤。輸入錯誤時不搜尋，直接回報原因", "已確認"],
    ["R33", "必要條件", "可行課表必須同時符合：(1) 任兩門課沒有相同的星期＋節次；(2) 必修全部排入；(3) 總學分介於上下限之間（含）；"
                        "(4) 不含剩餘名額為 0 的課程；(5) 沒有任何時段落在不可上課時段", "已確認"],
    ["R34", "搜尋範圍", "必修全部排入，再搜尋選修的所有子集合；只考慮輸入條件，不納入學生已選課程與活動，也不修改任何資料", "已確認"],
    ["R35", "課表表示", "以排序後的課程代號 tuple 表示一個課表，與加入順序無關；相同課表只列一次", "已確認"],
    ["R36", "偏好統計", "到校天數：有課的星期數。空堂：每天第一節到最後一節之間沒課的節數總和（同 F3）。早八：有第 1 節課的天數。"
                        "偏好時段外：不在 preferred_periods 的節數（未設定時為 0）。偏好課程比例：排入的偏好課程數 ÷ 偏好課程總數（未設定時為 0）", "已確認"],
    ["R37", "評分公式", "分數 = 100 − 10 × 到校天數 − 5 × 空堂 − 8 × 早八 − 2 × 偏好時段外 ＋ 20 × 偏好課程比例；"
                        "10、5、8、2、20 為預設權重，使用者可調整，分數越高越好", "已確認"],
    ["R38", "排序與同分", "依分數由高到低；同分時依序比較到校天數少、空堂少、學分多，最後以課程代號字典序，確保結果固定", "已確認"],
    ["R39", "輸出內容", "回傳全部可行課表（已排序）、每個課表的學分、分數與各項統計（到校天數、空堂、早八、偏好時段外、偏好課程比例），以及檢查過的組合數；選單顯示前 3 名。扣分可由各項統計乘上權重推得，不另外輸出明細（第 10 週修改）", "已確認"],
    ["R40", "無解原因", "F5 可行性檢查有問題時直接列出（條件矛盾、必修衝堂或額滿、必修在禁止時段、學分無法滿足）；"
                        "F5 可行但搜尋不到時，列出被排除組合的原因統計（衝堂、學分不足、學分超過）", "已確認"],
    ["R41", "權重影響", "調整權重後重新排序，並以範例說明推薦結果如何改變（見 2.3.2）", "已確認"],
    ["R42", "規模限制", "選修最多 16 門（最多 65,536 個子集合），與 F8 的 8、12、16 門實驗一致", "已確認"],
    ["R43", "開發方式", "R32～R42 的每個函式都先寫測試（Red）、再實作（Green）、再重構（Refactor），並重跑全部測試（Regression）", "已確認"],
]

EXAMPLE_COURSES = [
    ["課程", "類別", "學分", "時段", "說明"],
    ["M1", "必修", "3", "星期一第 3、4 節", ""],
    ["E1", "選修", "3", "星期二第 1、2 節", "早八"],
    ["E2", "選修", "3", "星期三第 3、4 節", ""],
    ["E3", "選修", "2", "星期一第 6、7 節", "與 M1 同一天，中間空第 5 節"],
    ["E4", "選修", "2", "星期二第 2、3 節", "與 E1 在星期二第 2 節衝堂"],
    ["E5", "選修", "2", "星期四第 3、4 節", "已額滿，F5 事先排除"],
]

EXAMPLE_RESULT = [
    ["名次", "課表", "學分", "天數", "空堂", "早八", "分數（預設）", "分數（偏好 E1）"],
    ["1", "M1、E2", "6", "2", "0", "0", "80", "80（第 3）"],
    ["2", "M1、E2、E3", "8", "2", "1", "0", "75", "75（第 4）"],
    ["3", "M1、E3、E4", "7", "2", "1", "0", "75", "75（第 5）"],
    ["4", "M1、E1", "6", "2", "0", "1", "72", "92（第 1）"],
    ["5", "M1、E2、E4", "8", "3", "0", "0", "70", "70（第 6）"],
    ["6", "M1、E1、E3", "8", "2", "1", "1", "67", "87（第 2）"],
]

INTERFACE = [
    ["函式", "說明", "負責（TDD）"],
    ["credits_within(courses, low, high) → bool", "總學分是否介於上下限之間（R33-3）", "B"],
    ["hits_forbidden(courses, forbidden) → list[TimeSlot]", "落在不可上課時段的時段（R33-5）", "F"],
    ["violations(catalog, courses, required) → list[str]", "衝堂、缺必修、額滿（R33-1、2、4），沿用 F2 時段比對與 F1 剩餘名額", "C"],
    ["schedule_stats(courses, preferred_periods, favorites) → ScheduleStats", "到校天數、空堂、早八、偏好時段外、偏好課程比例（R36）", "D"],
    ["score(stats, weights) → float", "R37 分數；權重省略時用預設值（寫在 search/violations.py）", "C"],
    ["find_schedules(catalog, request) → SearchResult", "輸入檢查、F5 事先篩選、搜尋、排序、無解原因（R32、R34、R35、R38～R40）", "E"],
    ["format_search_result(result, top=3) → str", "文字輸出；cli.py 新增 F7 選單選項（R39）", "A"],
]

FILES = [
    ["檔案", "內容", "負責", "狀態"],
    ["campus_planner/search/types.py", "共用資料結構 Weights、SearchRequest、ScheduleStats、Plan、SearchResult", "A", "已完成"],
    ["campus_planner/schedule_search.py", "F7 對外入口；find_schedules（E）、format_search_result（A）", "A、E", "已完成"],
    ["tests/f7_data.py", "2.3.2 範例資料（M1、E1～E5）與人工預期解，供各測試共用", "B", "已完成"],
    ["search/credits.py ＋ tests/test_f7_credits.py", "credits_within", "B", "Red 已提交，待 Green"],
    ["search/forbidden.py ＋ tests/test_f7_forbidden.py", "hits_forbidden", "F", "已完成（TDD）"],
    ["search/violations.py ＋ tests/test_f7_violations.py", "violations", "C", "已完成（TDD）"],
    ["search/violations.py ＋ tests/test_f7_score.py", "score", "C", "已完成（TDD）"],
    ["search/stats.py ＋ tests/test_f7_stats.py", "schedule_stats", "D", "已完成（TDD）"],
    ["tests/test_f7_search.py", "find_schedules 搜尋與排序", "E", "已完成（TDD）"],
    ["tests/test_f7_menu.py", "format_search_result 與選單選項 10", "A", "已完成（TDD）"],
    ["tests/test_f7_edge_c.py", "無解與邊界情境（非 TDD）", "C", "已完成"],
    ["tests/test_f7_edge_f.py", "無解與邊界情境（非 TDD）", "F", "已完成"],
    ["tests/test_f7_types.py", "資料結構預設值（4 項）", "A", "已完成"],
]

TDD_PLAN = [
    ["成員", "TDD 案例", "對應規則", "第一個測試（先寫、應失敗）"],
    ["A", "F7 接入選單", "R39", "預先寫好的輸入執行選單，輸出前 3 名課表與分數"],
    ["B", "學分上下限", "R33-3", "6 學分、上下限 6～8 → True；5 學分 → False；9 學分 → False"],
    ["C", "限制檢查", "R33-1、2、4", "M1＋E1＋E4 回傳「E1 與 E4 星期二第 2 節衝堂」"],
    ["D", "課表統計", "R36", "M1＋E3：到校天數 1、空堂 1、早八 0"],
    ["E", "可行課表搜尋", "R34、R35、R38", "2.3.2 範例共 6 個可行課表，第一名為 M1、E2"],
    ["F", "禁止時段", "R33-5", "禁止星期二第 1 節時，M1＋E1 回傳 [星期二第 1 節]"],
]

TDD_RECORDS = [
    ["成員", "TDD 案例（規則）", "Red（只含測試）", "Green（實作）", "Refactor", "狀態"],
    ["A", "F7 接入選單（R39）", "c4fb193：test_f7_menu 16 項", "f004269", "5c73c23：抽出 _ask_search_request、_plan_lines", "完成，附 Red／Green／回歸截圖"],
    ["B", "學分上下限（R33-3）", "4644a46：test_f7_credits 3 項", "尚未提交", "—", "Red"],
    ["C", "限制檢查（R33-1、2、4）", "df37b5b：test_f7_violations", "10c39d9", "ce84bd8：拆成各項檢查函式", "完成"],
    ["C", "評分函式（R37）", "b2658b5：test_f7_score", "a195eb9", "62ca990：抽出扣分計算", "完成"],
    ["D", "課表統計（R36）", "0e03fc8：test_f7_stats", "d02b18e", "0951548", "完成"],
    ["E", "可行課表搜尋（R34、R35、R38）", "2a79bd9：test_f7_search 17 項", "c807ea8", "16d7697：拆分內部函式", "完成"],
    ["F", "禁止時段（R33-5）", "0f7fbcd：test_f7_forbidden 8 項（含空函式）", "df55332", "eea2b4b", "完成；commit 名稱誤設為 memberA"],
]

MEETING = [
    ["日期／地點", "2026/12/01（二）18:00｜科研大樓一樓"],
    ["出席", "A、B、C、D、E、F（全員出席）"],
    ["討論事項", "1. 第 10 週 F7 最佳課表搜尋的範圍與期中架構檢視。\n2. 導入 TDD：Red、Green、Refactor 分別 commit 並保留執行結果。\n"
                "3. 每人的 TDD 案例與 Code Review 對象。\n4. 新成員 F 的工作銜接。"],
    ["工作分配", "A：F7 介面與骨架、規格書 V4.0、F7 接入選單、回歸測試。\nB：F7 測試資料、學分上下限。\n"
                "C：限制檢查、評分函式、無解與邊界測試。\nD：課表統計。\nE：可行課表搜尋與排序、範例資料補重疊課程（D8）。\n"
                "F：禁止時段、無解與邊界測試。"],
    ["決議", "1. F7 各項檢查分成 campus_planner/search/ 底下的獨立模組，每人一個檔案，避免上傳時互相覆蓋。\n"
            "2. Code Review 對象：A→F、B→C、C→D、D→E、E→A、F→B。"],
    ["下週目標", "第 11 週 F8 搜尋演算法比較；完成本週剩餘的 TDD 與 Code Review。"],
]

CHANGES = [
    ["日期", "項目", "修改前（第 8 週）", "修改後（第 10 週）", "原因"],
    ["2026/12/04", "新增模組", "無", "schedule_search.py（F7）", "F7 最佳課表搜尋"],
    ["2026/12/04", "課表統計", "timetable_stats 只能計算已選課的學生", "新增 schedule_stats 計算任意一組課程，空堂定義不變", "F7 需要評估尚未選的候選課表"],
    ["2026/12/04", "開發方式", "先實作再補測試", "新增功能採 TDD", "作業規範第 10 週起"],
    ["2026/12/04", "分工", "五人", "六人（F 加入，F9、F10 移回 F）", "第 8 週新成員加入"],
    ["2026/12/05", "評分函式介面", "score 回傳分數與扣分明細", "score 只回傳分數；輸出改列各項統計，扣分由統計乘上權重推得（R39）", "實作時團隊決定簡化介面，統計已足以說明扣分原因"],
]

FEATURES = [
    ["功能", "狀態", "說明"],
    ["F1 課程與學生資料管理", "測試通過", "Code Review 第 2～7 項尚待 B 修正"],
    ["F2 多層次衝堂與選課檢查", "測試通過", "F7 沿用時段比對"],
    ["F3 個人課表與空閒時段", "測試通過", "F7 沿用空堂定義；C 的 Review 2 項待 D 回應"],
    ["F4 校園活動與教室配置", "測試通過", ""],
    ["F5 多條件課程篩選", "測試通過", "F7 用於事先篩選與無解原因"],
    ["F6 資料儲存與系統測試", "測試通過", "全部自動化測試 169 項（F7 開始前的回歸基準）"],
    ["F7 最佳課表搜尋", "開發中", "搜尋、評分與選單選項 10 可執行；6 組 TDD 完成 5 組，B 的學分上下限待 Green"],
    ["F8 搜尋演算法比較", "未開始", "第 11 週"],
    ["F9 校園移動路徑規劃", "未開始", "第 12 週（F）"],
    ["F10 動態事件與重新規劃", "未開始", "第 14 週（F）"],
    ["F11 AI 輔助測試與品質改善", "未開始", "第 15 週"],
]

DEFECTS = [
    ["編號", "問題", "狀態", "處理方式／負責"],
    ["D5", "新增課程不檢查教室是否存在、不比較人數與教室容量", "部分處理", "活動已在 F4 檢查；課程仍待決定；C、D"],
    ["D8", "範例資料任兩門課時段都不重疊，無法直接示範衝堂", "已處理", "E（8d986de）：CS106、GE102 調整時段，加入兩組重疊課程"],
    ["D9", "星期 1.0 通過 F1 驗證", "部分處理", "F3 已擋下；F1 驗證待 B"],
    ["D12", "課表文字表格標題與內容不對齊；已選課程不存在時無聲略過", "未處理", "C 的 Code Review，待 D 回應"],
]


# ---------- 內容 ----------

def cover() -> list:
    story = [Spacer(1, 70), P("校園選課與課表規劃系統", "cover_title"), Spacer(1, 26),
             P("系統需求設計規格書 V 4.0", "cover_sub"), Spacer(1, 10),
             P("Software Requirements Specification (SRS)", "cover_en"),
             P("Software Design Document (SDD)", "cover_en"), Spacer(1, 30),
             P("第 10 週 Iteration 4：F7 多條件最佳課表搜尋（系統 v1.1，導入 TDD）", "cover_member"),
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
        P("本文件為 V4.0，描述第 10 週（Iteration 4）的 F7 多條件最佳課表搜尋：重新檢視期中架構、定義 F7 需求規格與評分函式，"
          "並自本週起以 TDD 開發新增功能。F1～F6 見 V1.0～V3.0。"),
        P("目前完成階段 1：架構檢視與規格 R32～R43 已經團隊確認（含評分權重、集中上課時段的定義、不納入已選課程與活動），接著依第 3.2 節的分配進行 TDD 實作。"),
        P("1.2 系統名稱 (Identification)", "h2"),
        P("校園選課與課表規劃系統（Campus Course Registration and Timetable Planning System），套件 campus_planner，本週版本 v1.1。"),
        P("1.3 概觀 (Overview)", "h2"),
        P("學生輸入必修課、候選選修課、學分上下限、不可上課時段與偏好條件後，系統搜尋所有符合必要條件的課表，"
          "依自訂評分函式排序並說明扣分原因；找不到可行課表時說明原因。使用者可以調整權重，比較推薦結果的變化。"),
        PageBreak(),
    ]


def section_system() -> list:
    return [
        P("2 系統 (System)", "h1"),
        P("2.1 系統描述 (System Description)", "h2"),
        P("v1.1 在 v1.0 的架構上新增 F7 schedule_search.py。F7 不另外建立資料，直接使用 F1 的 SchoolCatalog；"
          "時段衝突沿用 F2、空堂定義沿用 F3、事先篩選與可行性檢查沿用 F5。"),
        P("2.1.1 期中架構檢視 (Architecture Review)", "h3"),
        P("依作業要求，開始 F7 前先重新檢視期中架構，確認哪些既有函式可以直接沿用、哪些需要調整："),
        table(ARCH_REVIEW, [14, 44, 42]), Spacer(1, 6),
        P("2.1.2 使用案例模型 (Use Case Model)", "h3"),
        use_case_diagram(),
        P("圖一、系統使用案例圖（F7）", "caption"),
        P("F7 Use Case 描述：搜尋最佳課表", "h4"),
        *items(["Use Case ID：UC-F7-01　主要參與者：學生",
                "主要流程：輸入必修、候選選修、學分上下限、不可上課時段、偏好課程與偏好節次 → 系統檢查輸入並以 F5 事先篩選 → "
                "搜尋所有可行課表 → 依分數排序，顯示前 3 名的課程、學分、統計與扣分明細。",
                "替代流程：調整權重後重新排序，比較推薦結果。",
                "例外流程：輸入錯誤時列出原因、不搜尋；找不到可行課表時列出 F5 的問題或被排除組合的原因統計。"]),
        P("2.1.3 系統架構圖 (System Architecture Diagram)", "h3"),
        architecture_diagram(),
        P("圖二、系統架構圖（v1.1）", "caption"),
        P("2.2 系統資料 (System Data)", "h2"),
        P("2.2.1 資料格式 (Data Format)", "h3"),
        P("課程、學生、教室、活動的 JSON／CSV 格式與 V3.0 相同。F7 新增搜尋條件 SearchRequest："),
        table(INPUT_FMT, [24, 15, 11, 50]), Spacer(1, 6),
        P("2.3 需求規格 (Requirements)", "h2"),
        P("2.3.1 F7 細部規格 (Detailed Rules)", "h3"),
        P("作業只規定必要條件與偏好方向，評分公式、權重、同分處理與無解輸出由團隊訂定。以下規則已經團隊確認："),
        table(RULES, [8, 13, 67, 12]), Spacer(1, 6),
        P("2.3.2 範例與人工預期解 (Worked Example)", "h3"),
        P("必修 M1，候選選修 E1～E5，學分上下限 6～8，未設定不可上課時段與偏好節次："),
        table(EXAMPLE_COURSES, [10, 10, 8, 30, 42]), Spacer(1, 6),
        P("E5 額滿，由 F5 事先排除。其餘 16 種選修組合中，有 6 個符合必要條件；M1＋E1＋E4 因衝堂排除，其他因學分不在 6～8 之間排除。"
          "依 R37 預設權重的結果如下，最後一欄為把 E1 設為偏好課程後的分數與名次："),
        table(EXAMPLE_RESULT, [8, 20, 8, 8, 8, 8, 18, 22]), Spacer(1, 6),
        P("權重影響（R41）：", "label"),
        *items(["預設權重下第一名是 M1、E2（2 天、無空堂、無早八）。",
                "把 E1 設為偏好課程後，含 E1 的課表加 20 分，M1、E1 升到第一名（92 分），M1、E1、E3 升到第二名。",
                "若同時把早八權重從 8 提高到 30，M1、E1 降為 70 分，第一名回到 M1、E2；M1、E1 與 M1、E2、E4 同為 70 分，"
                "依 R38 到校天數少者在前（2 天比 3 天），M1、E1 排第 4。",
                "第 2、3 名同為 75 分、2 天、1 節空堂，依 R38 學分多者（8 學分）在前。"]),
        P("此範例同時作為 B 的測試資料與 E 的第一個 TDD 測試的預期結果。", "item"),
        P("2.3.3 需求／設計修改紀錄 (Change Log)", "h3"),
        table(CHANGES, [14, 12, 24, 30, 20]),
        PageBreak(),
    ]


def section_design() -> list:
    rows, summary = w8.test_table()
    return [
        P("3. 軟體設計 (Software Design)", "h1"),
        P("3.1 函式功能介面 (Functionality Interface)", "h2"),
        P("F7 的各項檢查分成 campus_planner/search/ 底下的獨立模組，每位成員的 TDD 案例各寫一個檔案，"
          "避免多人同時修改同一個檔案、上傳時互相覆蓋。資料結構放在 search/types.py，由 schedule_search.py 對外提供："),
        code_block('''@dataclass
class Weights:                 # R37 預設權重
    days: float = 10; gaps: float = 5; early: float = 8; outside: float = 2; favorite: float = 20

@dataclass
class SearchRequest:           # 見 2.2.1
    required: list[str]; electives: list[str]; min_credits: int = 0; max_credits: int = 25
    forbidden: list[TimeSlot]; favorites: list[str]; preferred_periods: list[str]; weights: Weights

@dataclass
class ScheduleStats:           # R36
    days: int; gaps: int; early: int; outside: int; favorite_ratio: float

@dataclass
class Plan:                    # 一個可行課表
    course_ids: tuple[str, ...]; credits: int; stats: ScheduleStats; score: float; reasons: list[str]

@dataclass
class SearchResult:
    plans: list[Plan]; problems: list[str]; checked: int'''),
        Spacer(1, 6),
        table(INTERFACE, [42, 46, 12]), Spacer(1, 6),
        P("檔案配置：", "label"),
        table(FILES, [36, 40, 9, 15]), Spacer(1, 6),
        P("使用範例（預計）", "label"),
        code_block('''request = SearchRequest(required=["M1"], electives=["E1", "E2", "E3", "E4", "E5"],
                        min_credits=6, max_credits=8)
result = find_schedules(catalog, request)
print(len(result.plans))                 # 6
print(result.plans[0].course_ids)        # ('E2', 'M1')
print(result.plans[0].score)             # 80'''),
        P("3.2 測試案例設計 (Test case design)", "h2"),
        P("TDD 案例分配：每人至少一組自己實際參與的 Requirement → Test → Red → Green → Refactor → Regression。"
          "Red、Green、Refactor 分別 commit，並保留測試失敗與通過的執行結果。"),
        table(TDD_PLAN, [8, 16, 16, 60]), Spacer(1, 6),
        P("F7 測試另需涵蓋的情境（C、F 協助）：必修本身衝堂、必修額滿、學分範圍不可能達成、所有選修都在禁止時段、"
          "沒有選修、選修 16 門的上限、權重為負數、同分排序。", "item"),
        P(f"目前的自動化測試統計：{esc(summary)}。F7 開始前的回歸基準為 169 項{esc(PYTEST_NOTE)}。", "item"),
        table(rows, [40, 15, 15, 15, 15]), Spacer(1, 6),
        P("3.3 專案審查 (Iteration Review 4)", "h2"),
        P("本次 Iteration 完成了哪些功能？（Completed Work）", "label"),
        *items([
            "1. 檢視期中架構，訂定 F7 規格 R32～R43、評分公式與人工預期解，經團隊確認。",
            "2. F7 各項檢查（限制、禁止時段、課表統計、評分）與可行課表搜尋、排序，均以 TDD 開發。",
            "3. 系統 v1.1：互動式選單新增選項 10「最佳課表搜尋」，可調整偏好權重。",
            "4. 無解與邊界測試：必修衝堂、必修額滿、學分上下限相同、同分排序、全部選修在禁止時段、選修 16 門上限。",
            "5. 範例資料加入重疊課程（D8 已處理）。",
        ]),
        P("哪些工作尚未完成？（Incomplete Work）", "label"),
        *items([
            "1. B 的學分上下限 TDD 只完成 Red，Green 與 Refactor 尚未提交。",
            "2. 本週 Code Review 尚未完成。",
        ]),
        P("本次 Iteration 遇到哪些問題？（Problems）", "label"),
        *items([
            "1. 多人用網頁上傳同一個檔案會互相覆蓋，因此把 F7 拆成每人一個模組。",
            "2. 部分成員的 Red、Green、Refactor commit 只相隔幾秒，難以證明確實先寫測試；改以附上 Red 失敗畫面補充證據。",
            "3. 只含測試、尚未有實作的 commit 會讓整個 pytest 在收集階段中斷；建議 Red 階段先放只丟出 NotImplementedError 的空函式。",
            "4. 選單測試輸入錯誤後，多餘的輸入被當成「8 儲存資料」，在專案根目錄寫出 CSV；已修正測試（d40d465）。",
            "5. E 的 find_schedules 自行計算統計與分數，與 D 的 schedule_stats、C 的 score 重複。",
        ]),
        P("下一次 Iteration 如何改善？（Improvements）", "label"),
        *items([
            "1. Red、Green、Refactor 依實際進度分次提交，並保留每一步的執行畫面。",
            "2. find_schedules 改為呼叫 schedule_stats 與 score，移除重複的計算。",
            "3. 統一 git 使用者名稱，讓 commit 紀錄能對應到正確成員。",
        ]),
        PageBreak(),
    ]


def section_pm() -> list:
    def task(no, title, desc, days, owner):
        return P(esc(f"{no} {title}：{desc}預估工作量：{days} 人天。負責人：{owner}。"), "item")
    member_rows = [["組員", "擔任角色", "本週主要工作", "TDD 案例／檢視"],
                   ["A", "組長／整合", "架構檢視、F7 介面、規格書 V4.0、選單 v1.1、回歸測試", "F7 接入選單／檢視 F"],
                   ["B", "資料管理", "F7 小資料與人工預期解", "學分上下限／檢視 C"],
                   ["C", "選課限制", "限制檢查、評分函式、無解與邊界測試", "限制檢查／檢視 D"],
                   ["D", "課表活動", "候選課表統計", "課表統計／檢視 E"],
                   ["E（副組長）", "搜尋效能", "可行課表搜尋與排序；範例資料補重疊課程（D8）", "可行課表搜尋／檢視 A"],
                   ["F", "路徑與事件", "禁止時段檢查、協助 F7 測試、整理校園地點資料", "禁止時段／檢視 B"]]
    return [
        P("4. 專案管理 (Project Management)", "h1"),
        P("4.1 工作分解表 (Work Breakdown Structure)", "h2"),
        P("4. F7 最佳課表搜尋與系統 v1.1", "label"),
        task("4.1", "架構檢視與規格", "檢視期中架構，訂定 R32～R43、評分公式與人工預期解。", 1, "A（全員確認）"),
        task("4.2", "測試資料", "小資料與人工預期解。", 1, "B"),
        task("4.3", "限制與統計", "學分、禁止時段、限制檢查、課表統計，均以 TDD 開發。", 2, "B、F、C、D"),
        task("4.4", "評分與搜尋", "評分函式、可行課表搜尋與排序，以 TDD 開發。", 3, "C、E"),
        task("4.5", "整合", "選單 v1.1、回歸測試、Code Review、TDD 紀錄與 Iteration Review。", 2, "A"),
        Spacer(1, 8),
        table(member_rows, [13, 14, 43, 30]),
        Spacer(1, 10),
        KeepTogether([wbs_diagram(), P("圖三、工作分解結構圖（Iteration 4）", "caption")]),
        P("4.2 版本控管 (Version Control)", "h2"),
        P("Git Repository：https://github.com/0mago0/programing_team_project"),
        P("本週主要 Commit 與負責成員：", "label"),
        table(w8.week_commits(), [13, 15, 10, 62]),
        PageBreak(),
    ]


def section_end() -> list:
    glossary = [["名詞", "說明"],
                ["可行課表", "同時符合 R33 五個必要條件的一組課程。"],
                ["偏好分數", "依 R37 評分公式計算，越高越符合偏好。"],
                ["權重", "每個偏好項目在分數中的比重，可由使用者調整。"],
                ["TDD", "測試驅動開發：先寫會失敗的測試，再寫剛好通過的程式，最後重構並重跑全部測試。"],
                ["Red／Green／Refactor", "TDD 的三個階段：測試失敗、測試通過、在測試保護下整理程式。"],
                ["回歸測試", "修改後重新執行既有測試，確認原有功能沒有被破壞。"]]
    refs = ["[1] 1151 計算機程式設計團體作業規範（docs/00_老師作業/assignment.pdf）。",
            "[2] 系統需求設計規格書 V1.0～V3.0（docs/03_週報/）。",
            "[3] 六人分工表（docs/02_分工與規劃/六人分工表.md）。",
            "[4] Python 3.11 官方文件：itertools、dataclasses。https://docs.python.org/3.11/"]
    photo = ([w8._photo(PHOTO), P("第 10 週團隊討論（2026/12/01，科研大樓一樓）", "caption")]
             if PHOTO.exists() else [P("（第 10 週團隊討論照片待補）", "caption")])
    return [
        P("Glossary", "h1"), table(glossary, [24, 76]), PageBreak(),
        P("References", "h1"), *items(refs), PageBreak(),
        P("Appendix", "h1"),
        P("A. 功能完成表", "label"), table(FEATURES, [26, 14, 60]), Spacer(1, 8),
        P("B. 問題與缺陷紀錄", "label"), table(DEFECTS, [13, 47, 11, 29]), Spacer(1, 8),
        P("C. TDD 紀錄", "label"), table(TDD_RECORDS, [7, 18, 23, 11, 23, 18]), Spacer(1, 4),
        P("各成員的 Red 失敗與 Green 通過畫面收錄於個人報告。", "item"), Spacer(1, 8),
        P("D. Code Review 紀錄", "label"),
        P("本週檢視對象為 A→F、B→C、C→D、D→E、E→A、F→B，截至本版尚未完成，完成後補入。"), Spacer(1, 8),
        P("E. 自動化測試結果（回歸測試）", "label"),
        *([P(esc(PYTEST_NOTE), "item")] if PYTEST_NOTE else []),
        terminal_block("$ python -m pytest -q\n" + run(["-m", "pytest", "-q", "-p", "no:cacheprovider"])),
        Spacer(1, 8),
        P("F. 團隊會議紀錄與討論照片", "label"),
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
    doc.title = "系統需求設計規格書 V4.0"
    doc.multiBuild(story)
    print(f"已產生：{OUTPUT}")


if __name__ == "__main__":
    build()
