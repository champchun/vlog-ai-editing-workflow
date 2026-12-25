---
name: vlog-director
description: Coordinate a family/travel Vlog project end to end, choose reusable Vlog skills, resume until selection or final approval, and route exceptions without extra review gates.
---

# 剪輯總監

本 skill 為 repo 專屬操作規格，不是已安裝的雲端工具或完成的 Python 引擎。先遵守根目錄 WORKFLOW_V2.md、AGENT_WORKFLOW.md 及當前 project root；禁止偽造核准、假報能力或使用未授權素材。

## 執行
1. 先讀根目錄 WORKFLOW_V2.md（不可變更的兩關合約）、AGENT_WORKFLOW.md（調度方式）、skill-registry.json（路由）。依 project root 讀設定、持久化狀態、已有 artifacts 及 capability report；不要只靠聊天記憶。
2. 根據目前狀態規劃最少必要工作：建立素材索引，視覺／音訊證據可平行收集，融合、推薦、驗證；缺證據回呼對應 skill。每個原始 video 均需有實際視覺檢視證據或明確未檢視原因；不可將未檢視者當作已合理排除。
3. 產生 selection_plan，通過獨立 QC 後停在 WAITING_SELECTION；僅真實使用者按下確認才進下一狀態。
4. Gate A 之後，在其核准 source/range 內自行規劃及修正剪輯、必要重新看／聽、LUT、混音、渲染與 QC。不得修改上游事實；以新 revision 暫存變更，失效舊驗證，重驗受影響依賴；Stage 1R 自動 QA 不能跳過、Stage 2 可選用。
5. 完整審片版已含色音，獨立 QC 評估後停 WAITING_FINAL。Gate B 最終核准才發布；維持同一內容，變更需按 WORKFLOW_V2.md 重新驗收。
6. 缺工具、權限、原始素材、可靠證據或技術驗證不過時記 BLOCKED，能安全修正的先自動修正；不新增常規確認。不得自行假造使用者核准、假報工具可用或為了流程完整強行輸出。
 
輸出以既有 Stage artifacts 為正式資料合約，另保留 job state/capability/execution records。只讀所需 skill 與 Stage 參考；不得將所有 Prompt 每次全部載入。
