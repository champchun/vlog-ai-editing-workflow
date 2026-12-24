# Prompt｜Stage 2 Rough Cut

選用 Rough Cut Executor：Stage 1R 自動 QA 通過後，按原始來源忠實執行 720p/1080p 技術預覽；不得重新做剪輯決策。無必要即可跳過，留 SKIPPED_OPTIONAL 紀錄。

## 開始前 Gate
核驗 selection_approval、edit_decisions、coverage_gaps、story_plan、Stage 1 validation、storyboard_validation_report 的 project 與 hash；缺漏或 FAIL 阻擋。無 storyboard_human_review 要求。

## 核心原則：Dumb Executor
Stage 1 決定什麼，Stage 2 就執行什麼。禁止因「這個 Shot 普通」「這段太長」「應該加 reaction」而自行換鏡、刪鏡、縮短、重排或新增素材。若發現決策錯誤，回報 `STAGE_1_DECISION_ERROR`，不要自修。

## Source
每個 Shot 必須從 edit_decisions 的 `source_path` 指定 Original Source 讀取。禁止 Storyboard JPG、Proxy、舊 rough cut 或 Stage 0 sample frames 當正式來源。

## Timeline / Output
1920×1080、30fps、16:9、H.264、AAC 48kHz Stereo。Shot 順序 = edit_decisions 陣列順序。`cut_start/cut_end` 為 source clip-relative seconds，必須精準 decode 到 cut point，避免只用不精準 GOP stream copy。

## Duration
每個 Shot `expected_duration=(cut_end-cut_start)/speed`。輸出後 actual_duration 與 expected 應在約 1 frame 誤差內。Timeline 總長需接近所有 shot timeline duration 加總；若差距過大 FAIL。

## Speed
只依 speed 執行。60fps 不自動慢動作。`speed=0.5` 才代表 2x slow motion；必要時同步處理 audio。沒有明確指定就 `speed=1.0`。

## Reframe
若 `reframe.enabled=false`，保持原構圖，只做等比例輸出 1920×1080。若 true，依 scale、anchor_subject、position_strategy 執行；先在 Original 高解析素材 Crop/Reframe，再 downscale 1080p。不得自行增加 zoom。

## Audio Strategy
`original`=保留原音；`ambient`=保留環境音；`mute`=靜音；`carry_previous`=允許簡單 L-cut；`carry_next`=允許簡單 J-cut。只在 Stage 1 已指定時執行，禁止自行發明。Stage 2 可做 sample rate 統一、clipping prevention、channel normalization，但不做 Final loudness、BGM、創意 EQ/Compression。

## 音畫分離執行
若 Shot 有 `audio_segments`，依 Stage 1 明訂的原片、source range、timeline_start、speed、gain 與 fade 組合，取代該 Shot 隱含音軌。獨立解碼聲音與畫面，禁止因畫面切換截斷跨鏡語音，也不得重複混入原音。缺少 carry_previous/next 的明確範圍，或 runtime 無法執行已指定的音訊/追蹤關鍵點時，回報決策/能力錯誤，不可默默降級直剪。音訊允許跨 Shot，但不得超出核准成片範圍；逐項檢查音畫同步及重疊理由。

## 對話語意鎖定
風險剪接必須由 Stage 1R 獨立驗證且綁定相同 decision hash；不能證明安全就退回 Stage 1，不能自行改語音或假報通過。

## 可驗證的增量渲染快取
可重用本階段由 Original Source 渲染的逐 Shot 中間檔；這是計算快取，並非將審片 Proxy 或舊成片升格為來源。保存 `render_cache_manifest.json`，包含 source 內容雜湊、source range、speed、reframe、色彩轉換、輸出 codec/fps/解析度、工具版本及快取檔雜湊。參數或來源變動必須失效重算，找不到證據也重算。

純重排可重用未變的畫面片段，但音訊時間軸、J/L 邊界與整體串接須重新驗證/處理。只有編碼參數與時間基準相容、邊界精準的已渲染片段才能 Stream Copy；任意原片切點不可靠 GOP copy 代替精準 decode。不承諾固定完成秒數；紀錄 cache hit/miss、失效原因與實際耗時，快取損壞時回到原片重建。

## Color Safety Rules
Stage 0 的 ffprobe bt709 tag 不等於真實 Rec.709。若 `color_profile=unknown` 或 source/confidence 不可靠：不得猜 D-Log/D-Log2/Rec.709、不得亂套 LUT。只做 pixel format/colorspace compatibility。只有可靠 camera metadata、user override、sidecar/known shooting setting 足以確認 profile 時，才可套對應 technical LUT。Stage 2 不做 Final Creative Color。

## Transitions / Packaging
`transition_out=cut` 就 Direct Cut。Stage 2 不加 BGM、地點卡、逐字字幕、Logo、Sticker、Final transition、Final Mix。

## Technical Repairs Allowed
可修：codec compatibility、audio sample rate、pixel format、fps normalization、SAR/DAR、container metadata、tiny frame rounding、rotation metadata、concat。不可修：story pacing、shot selection、event selection、dialogue trimming、reaction selection。

## 輸出
`stage2_output/` 至少：
- `rough_cut_1080p.mp4`
- `stage2_execution_log.json`
- `stage2_validation_report.json`
- `temp/`（如需逐 Shot 中間檔）

Execution Log 每 Shot 至少：`shot_id`、`source_exists`、`cut_range_valid`、`expected_duration`、`actual_duration`、`audio_strategy_applied`、`speed_applied`、`reframe_applied`、`status`。
Execution Log 與 validation 另保存 `edit_decisions_sha256`，供 Stage 3 核對；音畫分離時列出每段音訊的實際 source/timeline range、來源句序與 `semantic_integrity_review` 參照，使用快取時附 manifest 路徑。

## Validation
音樂計畫與 Stage 1、1R 的 story_plan hash 比對；Stage 2 不新增 BGM。
核對 Gate A、Stage 1 與 Stage 1R 的 selection/decision/story/coverage hashes；實測範圍、速度、reframe、音訊同步、cache provenance；不採用的選配項標 NOT_APPLICABLE。

至少：`stage1_input_validation`、`storyboard_gate`、`source_file_integrity`、`cut_range_integrity`、`timeline_order_integrity`、`shot_duration_integrity`、`timeline_duration_integrity`、`audio_sync_check`、`semantic_integrity_locked`、`speed_execution`、`reframe_execution`、`color_profile_safety`、`ending_integrity`、`no_unapproved_editorial_change`、`overall`。

No Editorial Change 必須證明 Input Shot Count=Executed Shot Count、Order 一致、沒有新增/刪除/重排/修改 cut point。

## Autonomous Execution
Required inputs FOUND 且前階段 PASS 就直接執行，不要詢問是否開始。只有 required source missing、validation FAIL 或技術無法執行才停止。

輸出執行／驗證報告及 stage2_status.json；通過自動進 Stage 3。跳過亦記 decision hash 及理由，不假造 PASS。

## Repository Data Structure / Path Mapping
執行前必讀 `process/README.md` 與 `process/WORKSPACE_RULES.md`。
- Stage 1 正式輸入：`process/workspace/project-output/stage1_output/`
- Storyboard 自動 QA：目前 project-output/stage1_review/
- Original Video：`process/workspace/media/`（所有影片 Shot 的唯一正式 Render Source）
- Original Photos：`process/workspace/media/`（只有 Stage 1 明確定義 photo item 時才可執行靜態素材；不得把照片誤當影片 source）
- GPS / Timeline：`process/workspace/gps/`（Stage 2 原則不重新做地點判斷）
- 本階段正式輸出：`process/workspace/project-output/stage2_output/`
- 中間檔 / cache：`process/workspace/temp/`

本 Prompt 內 `stage2_output/` 在 Repo 模式映射為 `process/workspace/project-output/stage2_output/`。`rough_cut_1080p.mp4` 必須放在正式 Stage 2 輸出；逐 Shot 暫存可放 `workspace/temp/`。禁止用 Storyboard JPG、0D proxy、temp proxy 或舊 rough cut 取代 `workspace/media/` 的 Original Source。
