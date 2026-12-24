# Stage 3｜Final Color & Mix

## 目的
依已驗證 Timeline 從 Original 建立含 LUT、原音、選用 BGM 的完整審片版。Gate B 核准後發布正式影片，預設 4K HEVC 10-bit，詳見 WORKFLOW_V2.md。

## 本目錄可放
- `PROMPT.md`
- `assets/bgm/`：Stage 3 可用 BGM
- `assets/lut/`：Technical LUT
- Color / audio / BGM scripts
- LUT 與 color profile 規則說明
- Final QC checklist
- Execution log / validation schema
- 測試輸出與版本紀錄

## 本專案指定資源
### BGM
`assets/bgm/2026-09-13_06_01_09.wav`

BGM 預設關閉；僅在專案允許且使用權確認後使用此或其他合法資源。

### Technical LUT
`assets/lut/DJI OSMO Pocket 4P D-Log2 to Rec.709 V1.0 size65.cube`

僅用於已可靠確認為 D-Log2 的素材。

`assets/lut/DJI OSMO Pocket 4P D-Log to Rec.709 V2.0 size33.cube`

僅用於已可靠確認為 D-Log 的素材。

不可因素材來自 DJI 就自動套 LUT；`color_profile=unknown` 時不得使用上述 LUT。

## 核心
Stage 3 只做 finishing，不重新做導演或剪輯決策；Rough Cut 只能作 reference，不可成為 Final Source。

## Repo 資料結構
執行前讀 `process/README.md` 與 `process/WORKSPACE_RULES.md`。
- Stage 1：`process/workspace/project-output/stage1_output/`
- Storyboard Gate：`process/workspace/project-output/stage1_review/`
- Stage 2：`process/workspace/project-output/stage2_output/`
- 原始影片：`process/workspace/media/`
- 原始照片：`process/workspace/media/`
- GPS/Timeline：`process/workspace/gps/`
- Stage 3 BGM：`process/stage-3-final-color-mix/assets/bgm/`
- Stage 3 LUT：`process/stage-3-final-color-mix/assets/lut/`
- 正式輸出：`process/workspace/project-output/stage3_output/`
- 暫存：`process/workspace/temp/`

BGM/LUT 是 Stage 3 專屬資源，維持在本 Stage 的 `assets/`，不搬到 workspace。Final Master 必須從 Original Video rebuild；Rough Cut 只作 reference。