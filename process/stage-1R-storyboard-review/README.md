# Stage 1R｜Storyboard 自動 QA

## 目的
以原始影格獨立自動檢查 Stage 1 決策及 Gate A 核准範圍，不等待人工。

## 本目錄可放
- `PROMPT.md`
- Storyboard 產生腳本
- Frame extraction / contact strip 工具
- Human review schema
- QA checklist 與錯誤案例

## 核心
Stage 1R = 防選錯。FAIL 時回 Stage 1 修正，Stage 1R 本身不得修改 edit decisions。

## Repo 資料結構
執行前讀 `process/README.md` 與 `process/WORKSPACE_RULES.md`。
- Stage 1：`process/workspace/project-output/stage1_output/`
- 原始影片：`process/workspace/media/`
- 原始照片：`process/workspace/media/`
- 正式輸出：`process/workspace/project-output/stage1_review/storyboard/`
- 暫存：`process/workspace/temp/`

保存 storyboard_validation_report.json 與完整證據/hash。通過才繼續；不可偽造 Human PASS。