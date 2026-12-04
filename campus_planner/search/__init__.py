"""F7 最佳課表搜尋的各個檢查與統計函式（規格 R32～R43）。

每個成員的 TDD 案例各自一個模組，避免同時修改同一個檔案：
- credits.py      B：學分上下限 credits_within（R33-3）
- forbidden.py    F：禁止時段 hits_forbidden（R33-5）
- violations.py   C：衝堂、缺必修、額滿 violations（R33-1、2、4）
- stats.py        D：課表統計 schedule_stats（R36）
共用的資料結構放在 types.py；搜尋與輸出放在 campus_planner/schedule_search.py。
"""
