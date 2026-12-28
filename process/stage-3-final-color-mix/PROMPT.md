# Prompt｜Stage 3 Final Color & Mix

Stage 3 依 Gate A 與 Stage 1/1R 已驗證決策、選用 Stage 2 狀態，從 Original 重建完整審片版；Technical LUT-only 優先、原音、選用合法 BGM。Gate B 確認完稿後才發布正式影片。

## 輸入自動解析
只讀當前 project root 的 selection_approval、edit_decisions、story_plan、coverage_gaps、Stage 1/1R validation 與 stage2_status.json；若 Stage 2 EXECUTED 核對 log/report，SKIPPED_OPTIONAL 不要求 rough cut。禁止以檔名猜原片。

## Stage 3 專案資源
本 repository 的 `process/stage-3-final-color-mix/assets/` 為 Stage 3 正式資源目錄。優先檢查以下資源：

### BGM
選用資源範例（預設不啟用）：
`process/stage-3-final-color-mix/assets/bgm/2026-09-13_06_01_09.wav`

BGM 預設關閉；只有使用者允許且來源具有合法使用權時，依專案設定及 Story Section 決定使用區段。現有資源非強制預設。

### BGM 預分析與 Stage 1 交接
同目錄的 `2026-09-13_06_01_09.beats.json` 保存拍點、BPM、相對能量區段與音檔 SHA-256。使用前核對 source.sha256；相同音檔與分析設定直接重用，音檔/方法變動才用 `assets/bgm/analyze_bgm.py` 重建。不得把能量 high 當成副歌或已確認的情緒高潮。

若 Stage 1 story_plan 有 `music_sections` 與 Shot 的 `beat_alignment`，必須依其音樂來源、source range、timeline_start 與 playback_speed 混音；使用 timeline_start + (source_beat - source_start) / playback_speed 驗證對拍。不可自行改音樂起點/速度破壞已核准對拍，也不可為拍點修改畫面切點。有衝突回 Stage 1。Stage 1 未指定音樂段且專案允許合法配樂時，可依 BGM Strategy 選段配樂，但不得藉此重新剪輯。

記錄採用的分析檔、音檔雜湊、music_sections、選用範圍的聽查結果與對拍偏差；Final QC 檢查音樂時間映射及畫面內容完整性。僅有自動分析 JSON 不代表已完成聽查。對含 music_sections 的專案，核准與 execution log 另保存 story_plan 的 SHA-256，避免決策檔未變但音樂計畫已變。

### Technical LUT
本專案提供兩個 DJI OSMO Pocket 4P Technical LUT：

1. `process/stage-3-final-color-mix/assets/lut/DJI OSMO Pocket 4P D-Log2 to Rec.709 V1.0 size65.cube`
   - 僅在素材輸入 profile 被可靠確認為 **D-Log2** 時使用。

2. `process/stage-3-final-color-mix/assets/lut/DJI OSMO Pocket 4P D-Log to Rec.709 V2.0 size33.cube`
   - 僅在素材輸入 profile 被可靠確認為 **D-Log** 時使用。

重要：
- LUT 是「可用 technical conversion resource」，不是創意濾鏡。
- 不得因為素材來自 DJI / OSMO Pocket 就直接套 LUT。
- 不得依 LUT 檔名反推素材 profile。
- ffprobe 顯示 bt709 不足以證明素材就是 Rec.709，也不足以決定 D-Log / D-Log2。
- Profile 判定優先：Camera/DJI metadata > user project override > reliable sidecar/known shooting setting > visual appearance 僅輔助。
- 若 `color_profile=unknown`，兩個 LUT 都不得使用；選入鏡頭須先自動重新探測或以可靠證據解決，仍未知則 BLOCKED，不把未知 Log 當 Rec.709 交付。
- 同一支素材只能使用與其已確認輸入 profile 相符的 LUT。
- Execution Log 必須記錄每支套用 LUT 的 source clip、確認的 input profile、使用的 LUT filename 與判定依據。

## 外部資源
BGM 僅限專案授權資源，不主動下載；沒有配樂則保持原音。GPS/Location 為 optional。

## 開始前 Gate
Gate A、Stage 1、1R 與 Stage 2 狀態須符合 V2 合約，Original 可讀；不額外詢問普通選擇。

Stage 3 啟動時先回報資源偵測狀態：
- Default BGM：FOUND / MISSING
- D-Log2 LUT：FOUND / MISSING
- D-Log LUT：FOUND / MISSING

未使用的資源缺失不阻擋；若已選入 Clip 確認需要特定 technical LUT 而該 LUT 不存在，必須記錄 `TECHNICAL_LUT_MISSING` 並阻擋正式輸出，不得拿另一個 LUT 替代。

## Timeline Integrity
完全依 edit_decisions 重建 Shot Order、cut_start/end、speed、reframe、audio strategy。允許極少 technical frame cleanup、audio fade、J/L cut smoothing，但不得新增/刪除/重排 Shot 或大幅改 cut point。若發現故事拖沓或 Shot 應更換，記錄 `EDITORIAL_REVIEW_REQUIRED`，不自行重剪。

## Final Output
依專案設定預設輸出 4K 10-bit HEVC/hvc1 + AAC 48kHz，主要素材 FPS、Rec.709 SDR、limited range，優先 VideoToolbox 實測；等比例保持構圖。審片可用相同正式規格避免重編碼，或提供內容一致的低解析度預覽。

## Color Profile Safety
ffprobe bt709 tag 不等於素材真實 Rec.709。Profile 判定優先：Camera/DJI metadata > user project override > reliable sidecar/known shooting setting > visual appearance 僅輔助。無法可靠確認就 `color_profile=unknown`，不得猜。

只有確認 D-Log/D-Log2 才可使用上述對應 Technical LUT。禁止「所有 DJI 影片套同一 LUT」。Unknown、相機型號未確認、證據衝突、HLG/D-Log M 等未支援 profile 不套上述 LUT；選入鏡頭無可信轉換路徑則 BLOCKED。未選入素材僅列 warning。

### Color Follows / 逐檔路由
逐 Shot 以 source SHA-256 對應 Stage 0A 原始 gamma 及型號證據，按 source 選 LUT：`D-Log2`→V1.0 size65，`D-Log`→V2.0 size33，`Rec.709`→不套還原 LUT。兩個 LUT 為 Pocket 4P 專用，查實際檔案/hash，缺失阻擋需該 LUT 的選入鏡頭。不能用 1x/3x 或標準 bt709 代替 gamma，亦不需知道 Color Follows 開關。
- 在實際確認輸入 matrix/range 後，轉高精度 RGB、套正確 LUT（tetrahedral）、轉 Rec.709 YUV limited，明確輸出 BT.709 primaries/transfer/matrix/range；不得用 setparams/標籤取代像素轉換。來源 range/matrix 不明或不支援則不硬套固定假設，記錄阻擋原因；先以實際機型檔測試 Mac/iPhone 顯示。
- finishing_plan 逐來源保存 gamma raw evidence、source hash、LUT filename/hash、input signal、pixel conversion、輸出 signaling、工具版本；每 shot 另記 transform history、技術補償與證據。預覽已還原不可再次套 LUT；正式渲染從 Original 一次套用，快取依色彩路由與完整參數失效。

## Final Color
逐 Shot 檢查 exposure、white balance、contrast、saturation、skin tone、高光、黑位；使用 waveform/IRE 輔助。Black 約 0–10 IRE、midtone 約 30–70、自然膚色常約 50–75、避免高光長時間卡 100；這些是參考不是死值。水族館暗場保留氛圍，不要硬拉成白天。室內暖光、戶外環境色可保留自然感。

預設只使用正確官方 Technical LUT；同一場景相鄰鏡頭還原後若實際檢視確認有明顯曝光／WB／對比跳變，可預設自動作保守技術補償（專案可停用），額外創意調色仍須由專案設定啟用。不因 1x/3x 差異就強制調色。色彩實際轉換與 metadata/QC 詳見 WORKFLOW_V2.md；未知 profile 不猜。

## Shot Matching 執行證據
每個 Scene 選具代表性的參考 Shot，優先檢查相鄰 1x/3x 且同一場景、相近光線與主體的畫面；實際看還原後的影格、波形及膚色／高光，逐鏡記錄參考 shot/timecode、曝光/WB/對比調整參數、前後差異或無需調整的理由。無可比證據時保留 LUT-only；發現過度調整／剪裁／色偏則回退，不以平均亮度自動硬配。不同室內/戶外/夜間可採不同基準，不把全片壓到同一 IRE/Gamma；保留場景原有明暗與光色差異。技術 LUT 仍依可靠 profile 證據選擇，不能以分群推定 profile。

## Audio Cleanup
可做 clip gain、low cut/rumble removal、輕度 noise reduction、level matching、gentle compression、limiter、短 audio fade。不要過度降噪或把環境音全部消掉；家庭 Vlog 要保留現場感。重要 Dialogue 音量清楚且 Scene 間一致。檢查 pop/click、clipping、audio sync。

## 選配人聲修復
只有實際難以聽清的片段才評估人聲隔離/去殘響，工具可用時保存原音、處理參數及前後试听結果。檢查兒童語音、笑聲、環境音與金屬/水聲等處理偽影；效果較差就降低強度或回退。不得承諾還原不存在的聲音細節，也不要求購買或使用某雲端服務；工具不可用時採現有 cleanup 並記錄限制。

## BGM Strategy
優先評估專案預設 `2026-09-13_06_01_09.wav`。不要從頭到尾硬鋪一首。依 Hook、Setup、Exploration、Activity/Payoff、Ending 與 Scene 情緒安排，可用 2–4 個音樂區段；不一定是 2–4 首不同歌。同一首可重複不同段落。風格優先輕快、溫暖、家庭感、旅行感、俏皮、不搶對話；避免過度 Epic、EDM、悲情或強鼓點。

有人聲時 BGM Duck，參考降低約 6–14 dB 但以聽感決定；重要 reaction、親子自然互動、動物互動可讓 BGM 暫退甚至停，保留原聲。不要強迫全片都有音樂。Ending 用自然、輕柔收尾，可淡出並保留少量環境音。

## Ducking 與音訊時間軸驗收
先使對話音量穩定，再依實際語音/重要 reaction 區段安排 BGM gain envelope 或 sidechain；記錄 threshold/attack/release/hold 或等效控制點。短停頓避免音樂瞬間湧起，段落結束平滑恢復；不使用固定 15%/60% 作為通用音量規格，也不單靠原音能量把風噪當對話觸發。

實際聽查對話可懂度、笑聲保留、音樂抽動與 clipping，記錄檢查時間範圍及 loudness/peak 測量值；測量不能取代试听。完整保留 Stage 1 核准的 audio_segments 來源與時間，Stage 3 可 cleanup/mix，不可藉此重寫對話或 J/L 編輯。

## Final Cache 與版本
本階段可沿用 Stage 2 的快取驗證方法建立獨立 final cache，但不得直接使用 rough cut/Stage 2 畫面快取作 final source。只有由 Original Source 依本階段完整參數產生的快取可用；key 另含 LUT 檔案雜湊、逐鏡調色、音訊處理、BGM 與包裝設定等實際依賴。順序變動須重新評估 shot matching、轉場與整體混音；音樂/ducking 改動至少重建受影響音軌。

比對 Gate A、Stage 1/1R 及 Stage 2 狀態之 hash；執行 cache 仍須完整 QC。

## Visual Packaging
只有可靠 GPS/Timeline/使用者確認/可讀招牌才可做具名 Location Card；新主要 Scene 第一次出現時顯示約 2–3 秒即可。禁止從畫面猜景點。不做全程逐字字幕；只允許地點、日期、必要說明。Transitions 以 Direct Cut 為主，必要才 short dissolve/fade/audio transition，避免花俏。

地點卡的地名、時間分別保存證據及時區/時間匹配；無可靠地點可省略，不得由 GPS 推論「溫馨晚餐」等情緒文案。滑入動畫僅選配，需避免遮擋人物與關鍵動作。封面/SEO/Stage 4、9:16 衍生版與家庭跨專案記憶庫不屬本次 Stage 3 必做輸出。

## 包裝計畫與燒錄前預檢
Final render 前先產生 `packaging_plan.json`。所有 caption、日期／地點卡、其他文字、圖示與選配 SFX 各自記錄：`element_id`、`type`、`timeline_start`、`timeline_end`、`content_or_asset`、`evidence`、`purpose`、`safe_area`、`subject_or_action_collision`、`subtitle_collision`、`dialogue_overlap`、`preview_status`。SFX 另記 gain、fade 與是否覆蓋語音；沒有包裝元素時仍輸出空 items 並標 `status=NOT_APPLICABLE`，不得為了填計畫硬加元素。

對所有非空項目產生低解析局部影片、contact sheet 或等效可視／可聽預覽，再檢查文字可讀時間、手機安全區、是否遮住臉／主體／關鍵動作、圖卡彼此或與字幕重疊、SFX 是否蓋住對話及元素密度。發現衝突先調整包裝位置、長度或音量；不得修改核准 Shot、cut point 或對話來遷就包裝。未完成預覽的元素不得進 Final Master。

音訊診斷或自動建議濾鏡只可作候選。Execution Log 應保存實際分析區間、是否使用 VAD／語音區分、工具與參數、測量限制，以及重要對話、兒童語音、笑聲和環境聲的處理前後聽查結果；不得用固定噪音門檻或單一短區間分析直接套用全片濾鏡。

## Ending
保持 Stage 1 已驗證 Ending，不得自行放回排除素材。

## 輸出
`stage3_output/` 至少：
- `final_review.mp4`（含全部後製、等待 Gate B）
- `packaging_plan.json`
- `stage3_execution_log.json`
- `stage3_validation_report.json`
- `temp/`（如需）
Gate B 核准後發布 `final_vlog_4k_master.mp4` 或依專案設定命名；必須保存 finishing_plan、final_review_manifest、final_approval、final_delivery_manifest，詳見 WORKFLOW_V2.md。

## Execution Log 至少記錄
Total Shots、Source Files、LUT Applied Clips、LUT Filename、Confirmed Input Profile、Profile Evidence、Unknown Color Clips、Exposure Adjusted Shots、WB Adjusted Shots、Shot Matching Adjustments、Dialogue Processed Shots、Audio Diagnostic Scope/Limitations、Before/After Audition、BGM Tracks Used + File Paths、BGM Sections、Ducking Sections、Location Cards、Packaging Elements/Preview Status、Transitions、Final Runtime、Codec、Bitrate。

## Final QC
另驗收 shot matching 對比、對話/笑聲保留、ducking 平滑、decision hash 與 cache provenance；未執行的選配修復標 NOT_APPLICABLE，不假報 PASS。若有上游 `review_cases.json`，針對本階段相關的蓋音、截斷或畫質案例回查成片，記錄原片與成片時間、檢查方式及結果；未解決的重要問題需 FAIL 或退回負責 Stage，不能只用工具執行成功代替品質合格。

Video：black frame、decode error、freeze、frame jump、crop/reframe error、over/under exposure、skin tone、LUT mismatch、shot color jump。
Audio：sync、dialogue clarity、BGM level、pop/click、NR artifact、scene level jump、ending fade、clipping。
Timeline：Final Shot Count=Approved Shot Count、Final Shot Order=Approved Order、no unapproved editorial change。

Validation 至少：`stage1_validation`、`stage2_validation`、`original_source_rebuild`、`timeline_integrity`、`color_profile_safety`、`technical_color`、`lut_profile_match`、`shot_matching`、`exposure_qc`、`white_balance_qc`、`audio_cleanup`、`audio_diagnostic_limitations`、`dialogue_leveling`、`bgm_mix`、`ducking`、`audio_sync`、`packaging_plan_integrity`、`packaging_preview_complete`、`graphics_safety`、`sfx_dialogue_safety`、`ending_integrity`、`final_video_qc`、`final_audio_qc`、`overall`。

## Autonomous Execution Rule
前階段 QA 通過就自動製作完整審片版；缺必要來源、關鍵驗證未通過或工具無法執行才 BLOCKED。

完成審片版與 QC 後 WAITING_FINAL。使用者按確認完稿才寫 final_approval.json；若有修改回相關 Stage 並在同一 Gate B 複核。批准同一檔案可直接發布，重建正式規格則驗證相同內容與色音；失敗禁止發布。

## Repository Data Structure / Path Mapping
執行前必讀 `process/README.md` 與 `process/WORKSPACE_RULES.md`。
- Stage 1 approved decisions：`process/workspace/project-output/stage1_output/`
- Storyboard Gate：`process/workspace/project-output/stage1_review/`
- Stage 2 Rough Cut / logs：`process/workspace/project-output/stage2_output/`
- Original Video：`process/workspace/media/`（Final 必須從此處 Original Source rebuild）
- Original Photos：`process/workspace/media/`（只有 approved timeline 明確包含 photo item 時才可納入）
- GPS / Timeline：`process/workspace/gps/`（Location Card 可查此處，但必須遵守 evidence safety）
- Stage 3 專屬 BGM：`process/stage-3-final-color-mix/assets/bgm/`
- Stage 3 專屬 LUT：`process/stage-3-final-color-mix/assets/lut/`
- 本階段正式輸出：`process/workspace/project-output/stage3_output/`
- 暫存：`process/workspace/temp/`

本 Prompt 內 `stage3_output/` 在 Repo 模式映射為 `process/workspace/project-output/stage3_output/`。Stage 3 專屬 BGM/LUT 不搬到 workspace；它們跟著 Stage 3 存放。Rough Cut 只作 reference，Final Source 必須回到 `workspace/media/`。若上述資源可自動發現，不要要求使用者重複提供路徑。
