# Stage 0C｜Event Fusion & Validation

V2 自動執行：依 `WORKFLOW_V2.md` 與當前 project root 解析輸入／輸出；保留全素材客觀證據、原始時間／色彩與不確定性。通過獨立 QA 後交下一 Stage，不增加人工關卡；失敗記 BLOCKED／FAIL。

## 目的
把 Stage 0A/0B 的 metadata、transcript、visual review 與可靠 GPS/Timeline 融合成正式 Stage 0 Event 層。

## 本目錄可放
- `PROMPT.md`
- Event schema / fusion rules
- GPS/Timeline mapping 工具
- Validation scripts
- 測試案例與錯誤紀錄

## 邊界
建立 Event，但不做 Story Planning、Scene Coverage、Event Selection、Shot Selection 或 Render。

## Repo 資料結構
執行前讀 `process/README.md` 與 `process/WORKSPACE_RULES.md`。
- Stage 0A：`process/workspace/project-output/stage0a_output/`
- Stage 0B：`process/workspace/project-output/stage0b_output/`
- 原始影片：`process/workspace/media/`
- 原始照片：`process/workspace/media/`
- GPS/Timeline：`process/workspace/gps/`
- 正式輸出：`process/workspace/project-output/stage0c_output/`
- 暫存：`process/workspace/temp/`

GPS/Timeline 是本階段重要輔助資料，但具名地點仍必須通過同日/時間與可靠證據限制；照片與 GPS 的 provenance 必須和影片視覺證據分開。