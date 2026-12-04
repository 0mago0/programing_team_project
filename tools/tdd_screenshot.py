"""TDD 紀錄截圖：實際執行指令，把輸出畫成終端機畫面的 PNG。

用法：python tools/tdd_screenshot.py <輸出.png> <標題> -- <指令…>
例：  python tools/tdd_screenshot.py docs/04_個人紀錄/成員A/第10週_TDD_Red.png "R39 Red" -- python -m pytest tests/test_f7_menu.py -q

畫面上方記錄執行時間與當下的 git commit，輸出內容不經修改（過長時只保留最後 40 行）。需要 Pillow 與 Windows 字型。
"""
from __future__ import annotations

import datetime as dt
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(r"C:\Windows\Fonts")
MAX_LINES = 40
BG, FG, DIM = "#1E1E1E", "#E6E6E6", "#8C8C8C"
COLORS = {"passed": "#7EE787", "PASSED": "#7EE787", "failed": "#FF7B72", "FAILED": "#FF7B72",
          "Error": "#FF7B72", "ERROR": "#FF7B72"}


def _font(size: int, cjk: bool) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / ("msjh.ttc" if cjk else "consola.ttf")), size)


def _draw(d: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, fill: str, size: int = 22) -> None:
    """英數用等寬字型、中文用微軟正黑體，逐字繪製。"""
    x, y = xy
    mono, cjk = _font(size, False), _font(size, True)
    for ch in text:
        f = cjk if ord(ch) > 0x2E7F else mono
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f)


def capture(command: list[str]) -> tuple[str, int]:
    proc = subprocess.run(command, cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace",
                          env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    return (proc.stdout + proc.stderr).rstrip(), proc.returncode


def render(out: Path, title: str, command: list[str], output: str, code: int) -> None:
    head = subprocess.run(["git", "log", "-1", "--format=%h %s"], cwd=ROOT, capture_output=True,
                          encoding="utf-8").stdout.strip()
    lines = output.splitlines()
    if len(lines) > MAX_LINES:
        lines = [f"…（省略前 {len(lines) - MAX_LINES} 行）"] + lines[-MAX_LINES:]
    width, line_h = 1500, 32
    height = 150 + line_h * (len(lines) + 2)
    img = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(img)
    for cx, c in ((30, "#FF5F56"), (60, "#FFBD2E"), (90, "#27C93F")):
        d.ellipse([cx - 9, 16, cx + 9, 34], fill=c)
    _draw(d, (120, 12), title, FG, 24)
    _draw(d, (30, 55), f"執行時間 {dt.datetime.now():%Y/%m/%d %H:%M:%S}｜當下 commit：{head}", DIM, 20)
    _draw(d, (30, 105), "$ " + " ".join(command), "#FFD866")
    y = 105 + line_h
    for line in lines:
        color = next((c for key, c in COLORS.items() if key in line), FG)
        _draw(d, (30, y), line, color)
        y += line_h
    _draw(d, (30, y + 8), f"（結束代碼 {code}）", DIM, 20)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)


def main() -> None:
    if "--" not in sys.argv or len(sys.argv) < 5:
        raise SystemExit(__doc__)
    sep = sys.argv.index("--")
    out, title, command = Path(sys.argv[1]), sys.argv[2], sys.argv[sep + 1:]
    output, code = capture(command)
    render(out if out.is_absolute() else ROOT / out, title, command, output, code)
    print(output)
    print(f"已產生：{out}")


if __name__ == "__main__":
    main()
