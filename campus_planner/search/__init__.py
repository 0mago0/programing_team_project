"""F7 最佳課表搜尋的各個檢查與統計函式（規格 R32～R43）。

每個成員的 TDD 案例各自一個模組，避免同時修改同一個檔案：
- credits.py      B：學分上下限 credits_within（R33-3）
- forbidden.py    F：禁止時段 hits_forbidden（R33-5）
- violations.py   C：衝堂、缺必修、額滿 violations（R33-1、2、4）
- stats.py        D：課表統計 schedule_stats（R36）
共用的資料結構放在 types.py；搜尋與輸出放在 campus_planner/schedule_search.py。

F8 搜尋演算法比較（規格 R44～R53，規格書 V5.0）同樣每人一個模組：
- pruning.py      C：回溯的剪枝判斷 can_extend（R46）
- exhaustive.py   E：窮舉搜尋 exhaustive_search（R45）
- backtrack.py    E：回溯搜尋 backtrack_search（R46）
- compare.py      B：解集合比對 compare_solutions（R48）
- report.py       D：比較表輸出 format_comparison（R52）
- experiment.py   A：效能實驗 run_experiment（R49～R51）
兩種搜尋都回傳 types.py 的 SearchRun。
"""
