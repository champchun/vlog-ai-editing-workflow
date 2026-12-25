---
name: vlog-audio-understanding
description: Detect and inspect speech, laughter, reactions and ambient sound for family footage using local ASR/VAD and actual audio inspection when available.
---

# 聲音理解

本 skill 為 repo 專屬操作規格，不是已安裝的雲端工具或完成的 Python 引擎。先遵守根目錄 WORKFLOW_V2.md、AGENT_WORKFLOW.md 及當前 project root；禁止偽造核准、假報能力或使用未授權素材。

需要正式欄位與詳細驗收時，讀取 repo 根目錄相對路徑 `process/stage-0A-local-pre-analysis/PROMPT.md`；只載入本次所需章節。舊腳本僅 implementation reference，不能冒稱支援 V2。

以 VAD 判斷語音活動、可用 Whisper/MLX 等轉錄；只將轉錄標為 ASR evidence，不能稱已聽查。若工具／模型可實際聽音，檢視重要音聲時間段並保留聽查時點。分開記 audio_present、audio_inspected、transcript、speech windows、uncertainty、source hash 與工具版本；無音軌與無聽查能力不同。孩子笑聲、對話、反應先列候選，畫面晃動不直接淘汰；聽查不足則避免風險剪句或跨鏡拼接。將 evidence 轉接 Stage 0A transcript schema 與 0C event inputs，不捏造字幕、說話者或現場音。
