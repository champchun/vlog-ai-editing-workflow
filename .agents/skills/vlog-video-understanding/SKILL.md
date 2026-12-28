---
name: vlog-video-understanding
description: Actually inspect timestamped visual frames or available video windows, including family interactions, motion, story context, and highlight candidates; never infer viewed footage from transcripts alone.
---

# 影片理解

本 skill 為 repo 專屬操作規格，不是已安裝的雲端工具或完成的 Python 引擎。先遵守根目錄 WORKFLOW_V2.md、AGENT_WORKFLOW.md 及當前 project root；禁止偽造核准、假報能力或使用未授權素材。

需要正式欄位與詳細驗收時，讀取 repo 根目錄相對路徑 `process/stage-0B-ai-visual-review/PROMPT.md`；只載入本次所需章節。舊腳本僅 implementation reference，不能冒稱支援 V2。

## 實際看過的證據
- 若環境提供 Video Understanding／多模態影片工具且素材可授權存取，使用它查看實際視覺內容；不假設 ChatGPT 的影片技能可由本機 Agent 或 API 自動呼叫。否則由 FFmpeg 抽取帶 source time 的影格或時序 proxy，交給有視覺能力的模型實際查看。OpenCV 僅提供技術提示，不算語意檢視。
- 每支影片先依時長分布抽樣，短片可取開頭、中段、結尾；長片優先按場景變化及均勻時間取樣。取樣密度、時間間距與檢視限制必須記錄；不能聲稱看過未取樣的整個區段。重要／不確定／快速反應區段再密集取樣或播放短片，查看前後文。抽幀不等於連續看完；若無法看影片，標 NOT_VERIFIED 並列原因。
- 以客觀所見為主：人物動作、自然表情、互動、場景、鏡頭穩定度；不能猜身分或內心。保留普通日常、反應及有回憶價值的音聲候選。
- 記錄 visual_evidence.json：project_id、clip_id、source_sha256、實際工具／模型、inspected_intervals、frame_times、sample_mode、證據引用、observations、confidence、unreviewed_intervals、limitations。產出 Stage 0B 正式相容 artifacts；有實際查看才能標 REVIEWED。ASR 不能代替畫面，畫面不能代替聲音。

色彩檢視：優先使用依原片可信 gamma 技術還原、具時間映射與 transform provenance 的預覽；不得對已 Rec.709 還原預覽再套 LUT。未能安全還原時標記限制，不因 Log 原始灰色畫面直接判定曝光／色彩問題。
