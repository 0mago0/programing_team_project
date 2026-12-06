# 專案工具

- `python tools/package_submission.py [資料夾名稱]`：將 deliverables 中的繳交資料夾打包成同名 ZIP（未指定時為第 5 週），不重建或覆寫個人紀錄。例：`python tools/package_submission.py A_第6週繳交包_五人版`。
- `split_submission_records.py`：將合併紀錄拆成教師指定項目的一次性遷移工具，已於 2026-10-09 執行完成，之後交付包已改為 PDF。現在預設拒絕執行；即使加上 `--run-migration`，也會在遷移來源不存在時停止，且不會覆寫任何既有檔案。請直接編輯 deliverables 內現有文件。
- `python tools/make_report_pdf.py`：由 docs/03_週報/第5週報告.md 產生同名 PDF。
- `python tools/make_formal_report_pdf.py`：由 docs/03_週報/第5週報告_正式版.md 產生同名 PDF。
- `python tools/make_personal_pdf.py <個人紀錄.md>`：把個人紀錄 Markdown 轉成與第 5 週個人繳交相同版面的 PDF（輸出在同資料夾、同檔名）。需要 reportlab 與微軟正黑體。
- `python tools/make_srs_sdd.py`：產生第 6 週「系統需求設計規格書（SRS／SDD）」PDF 到 docs/03_週報/。成員姓名改檔案開頭的 MEMBERS；附錄的執行結果、測試結果與 git log 在產生時實際執行取得。
- `python tools/make_srs_sdd_w7.py`：產生第 7 週「系統需求設計規格書 V2.0」PDF，版面與共用函式沿用 make_srs_sdd.py；本週 Commit 依 git log 自動列出，會議日期地點改檔案中的 MEETING。
- `python tools/make_srs_sdd_w8.py`：產生第 8 週「系統需求設計規格書 V3.0」PDF；測試分類表即時產生，會議資訊改檔案中的 MEETING，照片放在 docs/05_會議/第8週_團隊討論照片.jpg。
- `python tools/test_report_data.py`：統計各測試檔的正常、邊界、錯誤案例數並執行全部測試。
- `python tools/make_video_assets.py`：產生影片 I 的 1920×1080 畫面圖片到 docs/03_週報/影片I素材/；程式碼取自 git 歷史，終端機畫面為實際執行結果；I-4 畫面只引用個人紀錄中的 Prompt 原文。
- `python tools/make_video_pptx.py`：把影片 I 畫面組成 docs/03_週報/第8週_影片I投影片.pptx（講稿放在每頁備忘稿）與同名 PDF（需要 python-pptx）。

PDF 工具需另外安裝 reportlab，使用 Windows 中文字型。舊報告 PDF 已刪除，需產生時請依最新 Markdown 重新生成並檢查版面。
舊產檔與補紀錄腳本已刪除，避免覆蓋已填入的姓名與副組長資訊。
- `python tools/package_group_submission.py <影片檔.mp4>`：依新版團體作業格式（組別_學號_姓名/Personal、Group）產生第 8 週繳交 ZIP 到 deliverables/。
- `python tools/package_submission_w10.py`：產生第 10 週繳交 ZIP（程式碼由 git HEAD 取出，本機未提交的檔案不會打包）。
- `python tools/make_srs_sdd_w10.py`：產生第 10 週規格書 V4.0（F7 規格 R32～R43 已確認；TDD 紀錄與會議紀錄完成後補上）。
- `python tools/tdd_screenshot.py <輸出.png> <標題> -- <指令…>`：實際執行指令（例如 pytest），把輸出畫成終端機畫面 PNG，標註執行時間與當下 commit，用於 TDD 紀錄。
