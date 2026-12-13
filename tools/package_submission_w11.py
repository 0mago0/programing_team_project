"""打包第 11 週繳交檔（新版團體作業繳交格式）。

用法：python tools/package_submission_w11.py
輸出（deliverables/）：
  第15組_第11週_Group.zip          只含 Group/，給組員放進自己的資料夾，確保 Group 內容完全一致
  第15組_111590042_張庭瑄.zip      組別_學號_姓名/ 底下 Personal/ 與 Group/

程式碼直接從本機工作目錄複製（不是 git HEAD），本機修正但尚未上傳的檔案也會打包；
略過快取與執行時產生的 CSV。打包後在解壓出的程式碼資料夾執行一次全部測試。
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from package_group_submission import OUT, ROOT, TOP, WEEK, zip_dir

CODE = ["main.py", "pytest.ini", "requirements.txt", "campus_planner", "data", "tests"]
SKIP = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache", "*.csv")
PERSONAL = ROOT / "docs" / "04_個人紀錄" / "成員A"
SCREENSHOTS = ["第11週_TDD_Red.png", "第11週_TDD_Green.png", "第11週_TDD_Refactor.png",
               "第11週_TDD_Regression.png", "第11週_效能實驗.png"]

RUN_NOTE = """校園選課與課表規劃系統 v1.1｜第 15 組｜第 11 週（Iteration 5A）F8 搜尋演算法比較

環境：Python 3.11 以上，測試需要 pytest（pip install -r requirements.txt）

在本資料夾執行：
  python main.py           互動式選單，選項 10 為最佳課表搜尋（F7）
  python main.py --demo    依序示範 F1～F6
  python -m pytest -q      執行全部自動化測試

F8 效能實驗（8、12、16 門，窮舉與回溯各 3 次）：在專案根目錄執行
  python tools/run_f8_experiment.py
本資料夾未附 tools/，可在 Python 直接呼叫：
  import sys; sys.path.insert(0, "tests")
  from f8_data import make_dataset
  from campus_planner.search.experiment import run_experiment
  from campus_planner.search.report import format_comparison
  print(format_comparison(run_experiment({n: make_dataset(n) for n in (8, 12, 16)})))

F8 主要檔案：
  campus_planner/search/types.py       SearchRun 共用資料結構（A）
  campus_planner/search/exhaustive.py  窮舉搜尋（F）
  campus_planner/search/backtrack.py   回溯搜尋（E）
  campus_planner/search/pruning.py     剪枝判斷 can_extend（C）
  campus_planner/search/compare.py     解集合比對 compare_solutions（B）
  campus_planner/search/report.py      比較表輸出 format_comparison（D）
  campus_planner/search/experiment.py  效能實驗執行 run_experiment（A）
  campus_planner/schedule_search.py    共用前處理 prepare_search（E）
  tests/f8_data.py                     8、12、16 門實驗資料（B）
  tests/test_f8_*.py                   F8 各成員的 TDD 測試與邊界測試（C）
"""


def export_code(dest: Path) -> None:
    """從本機工作目錄複製程式碼。"""
    dest.mkdir(parents=True, exist_ok=True)
    for name in CODE:
        src = ROOT / name
        if src.is_dir():
            shutil.copytree(src, dest / name, ignore=SKIP)
        else:
            shutil.copy2(src, dest / name)
    (dest / "執行說明.txt").write_text(RUN_NOTE, encoding="utf-8")


def build() -> Path:
    base = OUT / TOP
    if base.exists():
        shutil.rmtree(base)
    group, personal = base / "Group", base / "Personal"
    code, other = group / "程式碼", group / "其他檔案"
    for d in (other, personal / "TDD截圖"):
        d.mkdir(parents=True)

    shutil.copy2(WEEK / "第11週_系統需求設計規格書.pdf", group / "第15組_第11週_系統需求設計規格書V5.0.pdf")
    export_code(code)
    shutil.copy2(ROOT / "docs" / "05_會議" / "第11週_團隊討論照片.jpg", other / "團隊討論照片.jpg")
    shutil.copy2(WEEK / "第11週_效能實驗結果.md", other / "效能實驗結果.md")

    shutil.copy2(PERSONAL / "第11週_個人紀錄.pdf", personal / "111590042_張庭瑄_第11週個人工作報告.pdf")
    for name in SCREENSHOTS:
        shutil.copy2(PERSONAL / name, personal / "TDD截圖" / name.removeprefix("第11週_"))
    return base


def verify(archive: Path) -> None:
    """解壓到暫存資料夾，在程式碼資料夾執行全部測試。"""
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(archive) as z:
            z.extractall(tmp)
        code = next(Path(tmp).rglob("程式碼"))
        result = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=code,
                                capture_output=True, encoding="utf-8", errors="replace")
        print(f"{archive.name} 解壓後測試：{result.stdout.strip().splitlines()[-1]}")
        leftovers = [p.name for p in code.rglob("*.csv")]
        if result.returncode or leftovers:
            raise SystemExit(f"驗證失敗（結束代碼 {result.returncode}，多出檔案 {leftovers}）")


def main() -> None:
    base = build()
    group_zip, top_zip = OUT / "第15組_第11週_Group.zip", OUT / f"{TOP}.zip"
    zip_dir(base / "Group", group_zip, base)
    zip_dir(base, top_zip, base.parent)
    verify(group_zip)
    verify(top_zip)


if __name__ == "__main__":
    main()
