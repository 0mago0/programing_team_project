"""打包第 10 週繳交檔（新版團體作業繳交格式）。

用法：python tools/package_submission_w10.py
輸出（deliverables/）：
  第15組_第10週_Group.zip          只含 Group/，給組員放進自己的資料夾，確保 Group 內容完全一致
  第15組_111590042_張庭瑄.zip      組別_學號_姓名/ 底下 Personal/ 與 Group/

程式碼由 git HEAD 取出（git archive），本機未提交的檔案（例如組員尚未提交的暫代程式）不會被打包。
"""
from __future__ import annotations

import io
import shutil
import subprocess
import tarfile
from pathlib import Path

from package_group_submission import OUT, ROOT, TOP, WEEK, zip_dir

CODE = ["main.py", "pytest.ini", "requirements.txt", "campus_planner", "data", "tests"]
PERSONAL = ROOT / "docs" / "04_個人紀錄" / "成員A"
SCREENSHOTS = ["第10週_TDD_Red.png", "第10週_TDD_Green.png", "第10週_TDD_Regression.png", "第10週_F7整合回歸測試.png"]

RUN_NOTE = """校園選課與課表規劃系統 v1.1｜第 15 組｜第 10 週（Iteration 4）F7 多條件最佳課表搜尋

環境：Python 3.11 以上，測試需要 pytest（pip install -r requirements.txt）

在本資料夾執行：
  python main.py           互動式選單，選項 10 為最佳課表搜尋（F7）
  python main.py --demo    依序示範 F1～F6
  python -m pytest -q      執行全部自動化測試
{pending}
F7 主要檔案：
  campus_planner/schedule_search.py   find_schedules 搜尋與排序（E）、format_search_result 輸出（A）
  campus_planner/search/types.py      共用資料結構（A）
  campus_planner/search/violations.py 限制檢查與評分函式（C）
  campus_planner/search/stats.py      課表統計（D）
  campus_planner/search/forbidden.py  禁止時段（F）
  campus_planner/cli.py               選單 v1.1（A）
  tests/f7_data.py                    F7 測試資料與人工預期解（B）
  tests/test_f7_*.py                  F7 各成員的 TDD 測試與無解、邊界測試
"""
PENDING = """
注意：B 的學分上下限（campus_planner/search/credits.py）目前只提交了測試（TDD Red），
tests/test_f7_credits.py 找不到模組會讓整個 pytest 在收集階段中斷。執行其餘測試請用：
  python -m pytest -q --ignore=tests/test_f7_credits.py
"""


def export_code(dest: Path) -> bool:
    """從 git HEAD 取出程式碼；回傳 B 的 credits.py 是否尚未提交。"""
    data = subprocess.run(["git", "archive", "--format=tar", "HEAD", *CODE], cwd=ROOT, capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        tar.extractall(dest, filter="data")
    pending = not (dest / "campus_planner" / "search" / "credits.py").exists()
    (dest / "執行說明.txt").write_text(RUN_NOTE.format(pending=PENDING if pending else ""), encoding="utf-8")
    return pending


def build() -> Path:
    base = OUT / TOP
    if base.exists():
        shutil.rmtree(base)
    group, personal = base / "Group", base / "Personal"
    code, other = group / "程式碼", group / "其他檔案"
    for d in (code, other, personal / "TDD截圖"):
        d.mkdir(parents=True)

    shutil.copy2(WEEK / "第10週_系統需求設計規格書.pdf", group / "第15組_第10週_系統需求設計規格書V4.0.pdf")
    if export_code(code):
        print("提醒：credits.py 尚未提交，執行說明已註明排除 test_f7_credits.py")
    shutil.copy2(ROOT / "docs" / "05_會議" / "第10週_團隊討論照片.jpg", other / "團隊討論照片.jpg")

    shutil.copy2(PERSONAL / "第10週_個人紀錄.pdf", personal / "111590042_張庭瑄_第10週個人工作報告.pdf")
    for name in SCREENSHOTS:
        shutil.copy2(PERSONAL / name, personal / "TDD截圖" / name.removeprefix("第10週_"))
    return base


def main() -> None:
    base = build()
    zip_dir(base / "Group", OUT / "第15組_第10週_Group.zip", base)
    zip_dir(base, OUT / f"{TOP}.zip", base.parent)


if __name__ == "__main__":
    main()
