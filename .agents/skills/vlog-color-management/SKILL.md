---
name: vlog-color-management
description: Plan and validate camera-specific official technical LUTs and Apple-friendly Rec.709 SDR color metadata for DJI footage without arbitrary creative grading.
---

# 色彩還原

本 skill 為 repo 專屬操作規格，不是已安裝的雲端工具或完成的 Python 引擎。先遵守根目錄 WORKFLOW_V2.md、AGENT_WORKFLOW.md 及當前 project root；禁止偽造核准、假報能力或使用未授權素材。

需要正式欄位與詳細驗收時，讀取 repo 根目錄相對路徑 `process/stage-3-final-color-mix/PROMPT.md`；只載入本次所需章節。舊腳本僅 implementation reference，不能冒稱支援 V2。

預設不做創意調色。從相機 metadata 與使用者提供證據確認 D-Log/D-Log2；Normal 不套、unknown 不猜。確認 LUT 適用型號、profile、檔案 hash 及合法取得，明確處理輸入 YUV matrix/range→高精度 RGB→LUT→Rec.709 YUV limited，不能只改標籤。保存 finishing plan 中逐來源 profile evidence、LUT hash、pixel conversion、輸出 primaries/trc/matrix/range 及工具版本。4K 10-bit HEVC/hvc1 優先；用實際測試素材檢查 ffprobe、QuickTime/iPhone，Apple Gamma shift 不宣稱固定標籤必能消除。沒有正確 LUT 或關鍵色彩證據則阻擋需要 LUT 的正式輸出，並標原因。
