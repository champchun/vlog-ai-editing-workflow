---
name: vlog-footage-selection
description: Combine actual visual and audio evidence into ranked family-memory clip intervals and alternatives for Gate A; preserve all originals and show uncertainties rather than silently rejecting them.
---

# 推薦選片

本 skill 為 repo 專屬操作規格，不是已安裝的雲端工具或完成的 Python 引擎。先遵守根目錄 WORKFLOW_V2.md、AGENT_WORKFLOW.md 及當前 project root；禁止偽造核准、假報能力或使用未授權素材。

需要正式欄位與詳細驗收時，讀取 repo 根目錄相對路徑 `process/stage-0D-master-footage-review/PROMPT.md`；只載入本次所需章節。舊腳本僅 implementation reference，不能冒稱支援 V2。

先讀 Stage 0C event fusion 與 Stage 0D 合約。按家庭回憶、互動／對話、旅程事件、代表景物、技術品質排序；偏好為建議，非淘汰門檻。依同一事件保留反應、動作及前後文；不推測所謂第一次或重要意義。每個候選給 source hash、精確 start/end、證據引用、推薦理由、畫質與不確定性、原音價值。全部 clips 列入 Master，推薦／待釐清／建議略過分組；對未檢視、低信心、聲音可能重要者不可直接標安全略過。使用者批次選片、必留、排除、區間修正及回看完整清單。產生 selection_plan.json、master review 與 QA，交總監等待 Gate A；本 skill 不能寫入人類核准。
