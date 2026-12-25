---
name: vlog-story-editing
description: Plan chronological or simple story edits within approved clip ranges and preserve family dialogue, events, original meaning, and must-keep intervals.
---

# 故事與剪輯決策

本 skill 為 repo 專屬操作規格，不是已安裝的雲端工具或完成的 Python 引擎。先遵守根目錄 WORKFLOW_V2.md、AGENT_WORKFLOW.md 及當前 project root；禁止偽造核准、假報能力或使用未授權素材。

需要正式欄位與詳細驗收時，讀取 repo 根目錄相對路徑 `process/stage-1-story-edit-decisions/PROMPT.md`；只載入本次所需章節。舊腳本僅 implementation reference，不能冒稱支援 V2。

Gate A 有效後才建立正式 timeline。依核准區間、偏好、事件 coverage 與素材實際證據決定順序及 cut；預設自然順剪，不強制電影式情節、卡點或固定成片長。保留親子自然對話、笑聲與必留範圍；不對話拼接造意。需要複查時呼叫影片／聲音 skill，不直接假設。建立 edit_decisions/story_plan/coverage_gaps，穩定 shot IDs、source ranges、timeline ranges、速度、rotation、audio_strategy 與 provenance，綁 selection approval hash。用獨立 QC 檢驗重疊、時間、語意與 coverage；範圍內可自主修正，新 revision 及重驗；超出核准範圍返回同一 Gate A。
