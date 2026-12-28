# V2｜兩次人工確認工作流（規格草案，尚未實作）

## 目標與範圍
DJI Pocket 4P 家庭／旅遊素材；AI 先分析與推薦，使用者只在選片及接近完稿時確認。保留既有 Stage 作為能力與驗證合約，不增加常規人工關卡。由 AGENT_WORKFLOW.md 的剪輯總監透過 skill-registry.json 自主調度；依賴與合約仍需完整驗證，不要求八個獨立 Agent 或固定一次通過。這份文件是 V2 規格的最高優先來源；與舊腳本、範例或舊產物衝突時禁止假裝 V2 已可執行。master 舊流程不受影響。

## 執行狀態與關卡
1. Stage 0A～0D 按資料依賴自動調度（可平行、回查、重算）：客觀 metadata、必要 VAD/ASR、抽幀、事件與 AI 推薦；依證據標記不確定，不丟棄原始素材。
2. **Gate A 選片（唯一第一關）**：AI 先提出建議使用的 clip、精確候選範圍、理由、備選及建議略過。預設呈現推薦及必須檢查的疑義，其餘素材仍可按日期與篩選查閱；不強制逐支點閱。使用者可批次接受推薦、加入、排除、標 Must Keep 或調整區間，明確按「確認選片」才進入 Stage 1。未逐一檢視不得虛稱人工已審；批次接受是對整份選片計畫確認，不等於逐片評估。
3. Stage 1、1R、選用 Stage 2、Stage 3 按依賴自動調度，允許回查及修正。Stage 1 設計故事與 cut；不得採用明確 SKIP 的素材或區間，必留範圍完整保留；無法兼容時阻擋並回報同一 Gate A 的必要例外，不新增日常關卡。Stage 1R 由獨立驗證器／Reviewer 比對實際來源、範圍、順序、coverage、語意與時間軸，不得冒充人。高風險語意拼接不能確證時改用原始連續音畫或不用該拼接，不把風險延後假裝通過。Stage 2 僅技術預覽／測試選用；跳過時留 SKIPPED_OPTIONAL 紀錄，不產生虛假 PASS。Stage 3 依已驗證決策完成官方 LUT、必要技術處理、選用配樂與 QC。
4. **Gate B 完稿（唯一第二關）**：提供含實際剪輯、聲音、色彩、字幕（若有）、配樂（若有）的完整可播放審片版，附時間標記與限制；不得以 storyboard、無聲版本、未完成粗剪替代。使用者可以核准或回傳帶時間點的修改要求，修改後重驗且在同一 Gate B 複核；不能把一次修改自動視為核准。只改剪輯且未超出 Gate A 範圍，不需重做 Gate A；如需改已排除／必留區間、原始素材或候選集合，回 Gate A 重新確認受影響範圍。
5. Gate B 核准後發布正式檔；若審片已是正式規格且驗證一致，直接發布同一檔，避免二次有損編碼。若為低解析度預覽，須以相同內容、音訊、LUT、時間軸由 Original 重建 4K，驗證對應不變。技術驗證失敗阻擋發布；內容或聲色改變須回 Gate B，不擅自發布。

狀態：ANALYZING → WAITING_SELECTION → EDITING → WAITING_FINAL → EXPORTING → COMPLETE；另有 BLOCKED / FAILED，須可續跑。人只在兩種 WAITING 狀態例行操作，技術故障才要求最少必要處理。兩次是關卡種類，不保證有修改要求仍一次即通過。

## 合約與版本
在當前 project root 的 project-output 下保存下列檔案；所有時間以秒，clip_id 穩定且與 source sha256 對應；禁止無證據填入 PASS。
- stage0d_master_review/selection_plan.json：project_id、schema_version=2、media_manifest_sha256、revision、candidates（clip_id / source_sha256 / start / end / evidence / reason）、suggested_skip、uncertain、各來源的含括狀態。
- stage0d_master_review/selection_approval.json：project_id、selection_plan_sha256、human_review_sha256、media_manifest_sha256、approved_selection（clip_id、source_sha256、allowed_ranges、must_keep_ranges、excluded_ranges）、decision=APPROVED/CHANGES_REQUESTED、actor=user、approved_at UTC。只有真實使用者事件產生；空清單/未決疑義不能自動核准。仍保存原 AI 與 Human review，不互相覆寫。
- stage1_output/edit_decisions.json、story_plan.json、coverage_gaps.json、stage1_validation_report.json：以 project_id 與 selection_approval_sha256 綁定；stable shot_id、來源內容 hash、合法範圍／速度／音訊策略、timeline duration。Stage 1 的「核准」指自動驗證通過，非使用者完稿核准。
- stage1_review/storyboard_validation_report.json：同一 selection/decision/story/coverage hashes、實際檢查證據、overall；不需要也不得偽造 storyboard_human_review.json。可視預覽及有風險時的可聽證據仍保留。
- stage2_output/stage2_status.json：EXECUTED + execution/validation hashes，或 SKIPPED_OPTIONAL + 原因及 decision hash。
- stage3_output/finishing_plan.json：色彩、音訊、音樂（來源 hash/合法權限）、包裝、輸出設定，綁定 decision hash；stage3_output/final_review_manifest.json：project_id、revision、selection_approval、decision/story/coverage、finishing_plan、review_video、QC report 的 SHA-256，審片影片相對路徑與實際規格。
- stage3_output/final_approval.json：project_id、final_review_manifest_sha256、review_video_sha256、decision=APPROVED/CHANGES_REQUESTED、actor=user、approved_at UTC、revision；具時間點的修改請求另存 revision，不能覆寫舊批准。final_delivery_manifest.json 另記 actual final sha256、核准 hash、輸出檢查及對應證據。

任何依賴改變均使下游核准／快取失效；腳本不得自行寫入 actor=user。獨立驗證使用 PASS、PASS_WITH_WARNINGS（已驗證的非阻擋問題）、FAIL、NOT_VERIFIED、NOT_APPLICABLE。未驗證關鍵項目阻擋進階或發布；聽查未做不得宣稱已聽。對無音軌素材或 mute 使用等長靜音軌；音訊長度不等同同步。不得默默夾短、改順序、捏造對話或跳過。

## Mac mini 輸出與素材
預設技術 LUT-only、自然原音，無額外創意調色；Pocket 4P Color Follows 逐支原始 MP4/MOV 讀 DJI 私有 ColorGammaSxS（FFprobe／ExifTool），確認機型與 D-Log／D-Log2 後選對應官方 LUT；Normal/Rec.709 不套；unknown、衝突或未支援 profile 的選入鏡頭須自動回查，仍不可確認則 BLOCKED，不猜測、不當成 Rec.709。已還原 proxy 僅供審片，正式渲染由原片套用一次。還原後同場景相鄰鏡頭有證據顯示明顯色彩／曝光跳變時允許保守技術補償（可停用），不強制不同場景統一、不做創意 look；保存前後檢視與參數。完整保存輸入 range/matrix/transfer/primaries、原始 rotation/FPS；明確處理 YUV↔RGB、正確輸出 Rec.709 SDR（BT.709 primaries/transfer/matrix、limited range），不能只改標籤。優先 4K 10-bit HEVC/hvc1 + AAC 48kHz，依專案主要素材選 30/60fps 或其他明確設定；不同長寬比等比例處理，不拉伸。VideoToolbox 優先並實測支援，不支援須明確回報及選定備援；不可把 CPU 濾鏡宣稱 GPU 加速。Mac/iPhone 首次測試含白天、室內、膚色，比對 ffprobe 與 QuickTime/照片；不同播放器 Gamma 差異不靠強制標籤解決。BGM 預設關閉，可在專案選用使用者有權使用或生成的資源；保留對話、笑聲，禁止自動下載／補造現場音。

## 實作狀態
本分支先交付規格、驗收合約、獨立 DJI metadata helper（engine/dji_color_probe.py）與 project-local Skills（見 AGENT_WORKFLOW.md）；既有 Python 腳本（含硬編碼的旅行資料、舊 Gate、1080p、8-bit 及固定 BGM）是舊版 implementation/example，不能依 V2 文檔直接宣稱支援。下一步先建立通用 engine、驗證器與回歸測試，再擴充 GUI；未實作功能記 TODO。不要將原始素材、人物、GPS、私人音樂、審片及輸出上傳 GitHub。
