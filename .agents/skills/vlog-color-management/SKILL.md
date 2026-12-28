---
name: vlog-color-management
description: Plan and validate camera-specific official technical LUTs and Apple-friendly Rec.709 SDR color metadata for DJI footage without arbitrary creative grading.
---

# 色彩還原

本 skill 為 repo 專屬操作規格，不是已安裝的雲端工具或完成的 Python 引擎。先遵守根目錄 WORKFLOW_V2.md、AGENT_WORKFLOW.md 及當前 project root；禁止偽造核准、假報能力或使用未授權素材。

需要正式欄位與詳細驗收時，讀取 repo 根目錄相對路徑 `process/stage-3-final-color-mix/PROMPT.md`；只載入本次所需章節。舊腳本僅 implementation reference，不能冒稱支援 V2。

預設不做創意調色。從相機 metadata 與使用者提供證據確認 D-Log/D-Log2；Normal 不套、unknown 不猜。確認 LUT 適用型號、profile、檔案 hash 及合法取得，明確處理輸入 YUV matrix/range→高精度 RGB→LUT→Rec.709 YUV limited，不能只改標籤。保存 finishing plan 中逐來源 profile evidence、LUT hash、pixel conversion、輸出 primaries/trc/matrix/range 及工具版本。4K 10-bit HEVC/hvc1 優先；用實際測試素材檢查 ffprobe、QuickTime/iPhone，Apple Gamma shift 不宣稱固定標籤必能消除。沒有正確 LUT 或關鍵色彩證據則阻擋需要 LUT 的正式輸出，並標原因。

## Color Follows：逐來源技術色彩
採 Stage 0A 的逐檔 gamma 證據（FFprobe / ExifTool）；使用既有 Pocket 4P D-Log2→Rec.709 V1.0 size65 或 D-Log→Rec.709 V2.0 size33 LUT，Rec.709 bypass。未知、衝突、HLG、D-Log M、機型未確認、必要 LUT 不存在則不猜、不替代、不放行不明色彩的選入鏡頭。未選入素材異常只列 warning。參考 Stage 3 Prompt 的 Technical LUT / Color Profile Safety。
- 技術還原後才比較相鄰同場景 1x/3x：以實際影格、波形、相同主體/光線、膚色和高光為證據，不以鏡頭或平均亮度硬配全片。預設原味 LUT-only；明顯且可證明的同場景色彩跳變允許自動輕微技術補償（曝光、WB、對比），不強制統一不同場景光線、不新增創意 look。可由專案停用。無可靠比較、過曝剪裁或調整造成劣化則保留 LUT-only，記理由與限制；有重大問題交 QC 回修。
- 逐 shot 記錄是否調整、參考鏡頭/timecode、量測/目視證據、前後差異、參數、LUT hash 及 input→output 訊號轉換；禁止只改 metadata 或雙重套 LUT。審片 proxy 若已轉 Rec.709 則不再套 LUT，正式成片從原片套一次。此流程不設第三個人工關卡。
