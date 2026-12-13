"""F8 效能實驗（成員 A，規格 R49～R52）：跑 8、12、16 門資料，輸出比較表。

用法：python tools/run_f8_experiment.py [輸出檔.md]
預設輸出 docs/03_週報/第11週_效能實驗結果.md；效能實驗本身不用 TDD（R53）。
"""
from __future__ import annotations

import platform
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from f8_data import SIZES, make_dataset  # noqa: E402

from campus_planner.search.experiment import run_experiment  # noqa: E402
from campus_planner.search.report import format_comparison  # noqa: E402
from campus_planner.search.types import DEFAULT_TIME_LIMIT  # noqa: E402

REPEAT = 3
DEFAULT_OUT = ROOT / "docs" / "03_週報" / "第11週_效能實驗結果.md"


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    runs = run_experiment({size: make_dataset(size) for size in SIZES},
                          time_limit=DEFAULT_TIME_LIMIT, repeat=REPEAT)
    table = format_comparison(runs)
    text = "\n".join([
        "# 第 11 週 F8 效能實驗結果",
        "",
        f"- 執行時間：{datetime.now():%Y/%m/%d %H:%M}",
        f"- 環境：Python {platform.python_version()}，{platform.system()} {platform.release()}，"
        f"{platform.processor() or platform.machine()}",
        f"- 資料：tests/f8_data.py 候選選修 {'、'.join(map(str, SIZES))} 門（R51）",
        f"- 方法：每組資料、每種方法重複 {REPEAT} 次取平均；時間上限 {DEFAULT_TIME_LIMIT:g} 秒（R49、R50）",
        "",
        table,
        "",
    ])
    out.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
