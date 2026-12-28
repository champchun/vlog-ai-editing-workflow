---
name: vlog-quality-control
description: Independently recalculate source, approval, timeline, render and technical evidence for Vlog stages; detect false PASS and prevent unapproved delivery.
---

# 獨立品質驗證

本 skill 為 repo 專屬操作規格，不是已安裝的雲端工具或完成的 Python 引擎。先遵守根目錄 WORKFLOW_V2.md、AGENT_WORKFLOW.md 及當前 project root；禁止偽造核准、假報能力或使用未授權素材。

讀 WORKFLOW_V2.md 和 review/VALIDATION_REVIEW_PROMPT.md，依目前檢查項目讀對應 Stage 合約。驗證器獨立讀實際 artifacts/source/media/hash，不信任產生者的 PASS；具實際量測、證據引用及限制。檢查 Gate A 範圍、must_keep/skip、source ID/hash、cut/time 與音訊對齊、語意、色彩 metadata 與實際轉換、QC、Gate B review manifest 與正式檔相同內容。Stage 1R 為必要自動 QA，不能代替人工。關鍵缺證據 NOT_VERIFIED 阻擋，FAIL 回 responsible skill；非阻擋 WARN 具理由。影片時長一致不是音畫同步。只有使用者可核准；不得修改被檢查產物再宣告 PASS，回總監生成新版並重驗。

Pocket 4P Color Follows：獨立核對每個選入來源的 DJI gamma/型號、LUT hash 與輸入色彩訊號、轉換順序、成片標籤；檢查同場景相鄰鏡頭的前後對照與補償理由，拒絕 unknown 猜測、錯 LUT、雙重 LUT 或只改標籤。異常由總監回修，不新增例行人工 Gate。
