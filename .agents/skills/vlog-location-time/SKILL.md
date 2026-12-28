---
name: vlog-location-time
description: Derive capture time and place evidence from media metadata and user-provided location data, keeping UTC as the time basis and naming only user-confirmed places.
---

# 地點與時間

本 skill 為 repo 專屬操作規格，不是已安裝的雲端工具或完成的 Python 引擎。先遵守根目錄 WORKFLOW_V2.md、AGENT_WORKFLOW.md 及當前 project root；禁止偽造核准、假報能力或使用未授權素材。

需要正式欄位時，讀取 `process/stage-0A-local-pre-analysis/PROMPT.md` 與 `process/stage-0C-event-fusion-validation/PROMPT.md`；只載入本次所需章節。

## 時間
- 影片以 container `creation_time`（UTC）為基準做排序與 GPS 配對，不用檔名時間或 timecode。顯示時依已確認時區換算；`project.json` 的時區只是預設值，未確認拍攝地前要標明。
- 照片 EXIF 常無時區；沒有可靠 offset 時不假設是 UTC，不硬與影片交錯排序。
- 天數與日期由素材資料計算，不憑印象寫；不用資料夾名稱推定拍攝日。

## 地點
- 來源優先序：使用者確認的名稱 → 使用者提供的 Timeline／GPX／KML → 素材內可用 GPS → 畫面招牌等線索（僅候選）。
- 座標全 0、工具讀不懂的 telemetry 格式都記 UNKNOWN／NOT_VERIFIED，不等於沒有 GPS，也不補猜。
- 有座標沒名稱時不自行命名店家或景點。使用者指定粗略名稱時照用，不自行細化。
- 每個事件的地點記 `source`、配對方式、時間差與 `needs_confirmation`。時間窗跨日、夾在另一地點中間等弱配對必標。
- 地點字卡只用使用者確認過的名稱。名稱確認併入 Gate A 介面或既有對話，不另設關卡。

## 原檔與隱私
原檔唯讀：GPS 與地點寫入 project-output 的 sidecar，不寫回原始媒體。舊腳本 `process/shared-resources/scripts/gps_tag_videos.py` 僅供參考，使用前確認它不會改到原檔。座標、行程不上傳、不 commit；對外查地名需使用者同意。
