---
name: vlog-preference-learning
description: Learn candidate editorial preferences from actual selection and final-review decisions without inventing preferences, automatically changing approvals, or exposing family data.
---

# 個人偏好

本 skill 為 repo 專屬操作規格，不是已安裝的雲端工具或完成的 Python 引擎。先遵守根目錄 WORKFLOW_V2.md、AGENT_WORKFLOW.md 及當前 project root；禁止偽造核准、假報能力或使用未授權素材。

讀本機 user-approved editorial_preferences.json（無則用 config/editorial_preferences.example.json 的非拘束建議），從 Gate A 實際保留/排除及 Gate B 意見分析差異；區分 explicit preference、單次情境與 uncertain hypothesis，未審片不視為略過。提出可追溯 preference_proposal，包含證據、日期、影響及原值/新值；只在既有 Gate A 或 Gate B 介面附選用設定，不增加第三個確認。未明確接受不更新個人長期設定，不覆寫已核准 revision；新設定只在下一專案或重新核准時適用。僅本機保存，不上傳家庭名單、影片或行程。
