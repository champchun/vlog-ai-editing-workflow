---
name: vlog-video-rendering
description: Execute validated editorial and finishing decisions deterministically from original local sources using FFmpeg and available Apple Silicon hardware encoding.
---

# 影片渲染

本 skill 為 repo 專屬操作規格，不是已安裝的雲端工具或完成的 Python 引擎。先遵守根目錄 WORKFLOW_V2.md、AGENT_WORKFLOW.md 及當前 project root；禁止偽造核准、假報能力或使用未授權素材。

需要正式欄位與詳細驗收時，讀取 repo 根目錄相對路徑 `process/stage-2-rough-cut/PROMPT.md`；只載入本次所需章節。舊腳本僅 implementation reference，不能冒稱支援 V2。

依核准／驗證的 hashes 與 current project config 讀 source 及 cut range。Stage 2 選用低解析技術預覽；跳過留 SKIPPED_OPTIONAL。Stage 3 依 finishing plan 從原始素材渲染、先產完整審片版。預設 4K 10-bit HEVC/hvc1、Rec.709 SDR、AAC 48kHz、適合來源 fps，優先實測 VideoToolbox；備援明確回報。統一 streams/time base、等比例構圖、旋轉、精確 cut/變速/靜音，不支援則阻擋，不默默拉伸或裁掉。逐段原子輸出、快取 key 包含 source/LUT hash、參數及工具版本；concat 前驗證相容，避免二次編碼。核准前不得發布正式檔；Gate B 後可直接發布已核准同一檔，或重新渲染後驗證內容一致。
