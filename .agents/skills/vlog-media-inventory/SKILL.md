---
name: vlog-media-inventory
description: Scan and probe user-authorized local family video and photo originals, produce stable source manifests, metadata, technical quality hints, and safe proxy mappings.
---

# 素材盤點

本 skill 為 repo 專屬操作規格，不是已安裝的雲端工具或完成的 Python 引擎。先遵守根目錄 WORKFLOW_V2.md、AGENT_WORKFLOW.md 及當前 project root；禁止偽造核准、假報能力或使用未授權素材。

需要正式欄位與詳細驗收時，讀取 repo 根目錄相對路徑 `process/stage-0A-local-pre-analysis/PROMPT.md`；只載入本次所需章節。舊腳本僅 implementation reference，不能冒稱支援 V2。

使用 FFprobe、ExifTool、可用本機工具。遞迴列出每支 video/photo，保留 stable clip_id、source sha256、原始路徑、時長、時間 UTC/當地時區證據、解析度/fps、rotation、codec、色彩 profile 及 range/matrix/transfer/primaries、音軌資訊。不同 project 不混用；原檔唯讀。辨識重複來源、失焦、晃動或曝光問題僅作候選標記；不直接排除回憶。proxy 必須保存可核對 1:1 時間映射，僅作檢視，不作正式渲染。輸出原有 Stage 0A metadata_catalog、manifest 與工具版本；失敗明確列出 source 及錯誤，不把漏讀算完成。

## DJI Pocket 4P / Color Follows
- 每支原始 MP4/MOV 讀取 DJI QuickTime Keys `com.dji.camera.ColorGammaSxS`（FFprobe）與 `DjiCameraColorGammaSxS`（ExifTool，Keys/QuickTime）；使用 `python3 engine/dji_color_probe.py <original1> <original2> ...` 逐檔取得候選路由。掃描多檔不等於全片套同個 LUT。
- 依實際 gamma 而非焦段、Color Follows 開關、檔名、灰度或標準 BT.709 判別。1x/3x 切換在錄影停止時，單一原始 clip 可用檔案級 gamma；實際 conflict 或非原始／重編碼來源不假定單一 gamma。
- 分開保存 gamma 原始值、工具與版本、相機型號、鏡頭、WB／曝光指數（若有，保留重複值與原始單位）、來源 SHA-256、輸入訊號 matrix/range/trc/primaries，以及 profile 判斷、LUT route、異常與證據。`PP-041` 是已知型號證據；未知機型不可直接借用 Pocket 4P LUT。缺失或矛盾資料由總監自動再探測；仍不明確標 unknown/BLOCKED，不當作 Normal。
- 將可信路由交給 vlog-color-management；只對實際需檢視的 proxy/frames 作正確技術還原，保存原始時間映射與 transform/LUT hash。原片不修改；無法還原的檢視須揭露限制。詳細合約見 `process/stage-0A-local-pre-analysis/PROMPT.md` 的 DJI Color Follows 小節。
