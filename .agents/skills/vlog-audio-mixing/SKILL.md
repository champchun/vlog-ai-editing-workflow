---
name: vlog-audio-mixing
description: Preserve approved family speech and original ambience, implement silence and speed accurately, and optionally mix lawfully available background music without masking dialogue.
---

# 音訊與混音

本 skill 為 repo 專屬操作規格，不是已安裝的雲端工具或完成的 Python 引擎。先遵守根目錄 WORKFLOW_V2.md、AGENT_WORKFLOW.md 及當前 project root；禁止偽造核准、假報能力或使用未授權素材。

需要正式欄位與詳細驗收時，讀取 repo 根目錄相對路徑 `process/stage-3-final-color-mix/PROMPT.md`；只載入本次所需章節。舊腳本僅 implementation reference，不能冒稱支援 V2。

保留核准原音，對應 timeline/source ranges；mute 或無音軌用等長靜音，變速音訊需與畫面對齊。預設不加 BGM，僅專案啟用且有權使用的音檔或使用者提供合法素材；不從網路抓取音樂。需要原創音樂時依當前平台批准的音樂工具；沒有能力不臨時重建既有音樂。控制 clipping、loudness、淡入出與必要 ducking，不遮蓋孩子聲音；實際聽查與數值量測分開。記錄 audio_plan、來源及 hash、混音設定與 evidence；不能聽查不宣稱對話清晰或同步。
