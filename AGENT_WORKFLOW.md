# V2.1｜AI 剪輯總監 + Skills（架構規格，尚未實作）

## 核心
WORKFLOW_V2.md 是唯一 Gate、資料合約、核准及交付規範；本文件補充調度層，不取代它。原 0A～3 的 Stage 是可重用能力與 artifacts/驗證契約，不是要求使用者逐一呼叫 Agent 的固定日程。禁止把舊版腳本改標新名便宣稱完成。
 
入口：根目錄 AGENTS.md（Codex/支援的 Agent）或 CLAUDE.md（Claude Code）；總監從 skill-registry.json 取得能力。canonical skill 在 .agents/skills；.claude/skills 僅指向 canonical 內容，避免兩套規則。平台是否自動探索需實際確認；不支援技能探索時可直接讀指定 SKILL.md。local-editing-toolkit 只是工具橋接器，不能接管決策。
 
## 有向依賴、非硬性八步
- ANALYZING：先 inventory，視覺及聲音可平行或交錯；融合 event 後推薦並獨立 QC。不確定時由總監回呼／重抽所需範圍，只重算過期資料。所有來源可查，實際視覺與音訊證據分開。
- WAITING_SELECTION（Gate A）：推薦、待釐清、略過均可回看。收集真實選片核准。無有效核准不開始正式剪輯。
- EDITING：按選片核准產生 story/cut；可回頭查看原片、調整合法區間、修正順序與 finishing。Stage 1R 自動獨立 QA 必要；選用 Stage 2；Stage 3 原片渲染完整審片版及獨立 QC。FAIL 回負責 skill，修正建立 revision；禁止渲染未驗證的決策，禁止超出 Gate A。
- WAITING_FINAL（Gate B）：完整含色彩、原音、選用配樂及實際剪輯的影片；使用者核准或於同一 Gate 提修訂。改變選片邊界須回 Gate A；一般改剪在既有核准範圍內。
- EXPORTING/COMPLETE：核對 approval 與實際交付；同內容文件可直接發布，重建須確認一致。BLOCKED/FAILED 明列原因、必要處理、可續跑點；不要求無意義的開始／繼續確認。
 
## 能力發現與真實證據
每次 preflight 記錄本機 FFmpeg/ExifTool、影像檢視模型、音訊聽查能力、轉錄、硬體編碼、可存取來源與權限；status AVAILABLE/UNAVAILABLE/NOT_TESTED，附工具、版本或模型識別與查核方式。只使用獲授權的本機素材；上傳家庭影像／聲音至外部模型須符合使用者明確設定，未授權採本機模式或 BLOCKED。不假設 ChatGPT Video Tool 可由 Mac/Codex/Claude/Antigravity 呼叫。
 
## 狀態與修正
project-output/agent/ 保存 job_state.json（project_id、revision、phase、active tasks、dependency hashes、attempt、last_error、resume token）、capabilities.json、execution_log.jsonl。每個能力呼叫保存 input hashes、output 路徑與 hashes、工具證據、status、限制、時間；僅需要檢查的 artifact 產生，不重複寫長篇報告。使用 atomic write/lock；舊核准不可覆寫。按依賴增量失效，修正循環設定上限（建議 3 次同原因），超限 BLOCKED 而非無限使用模型。總監可決定策略但不得自己宣告獨立 QC 通過，不能偽造 actor=user。
 
## 選片：Memory First
可用偏好：家庭自然互動、孩子對話／表情、事件完整、生活細節、代表景色。技術品質僅提示，沒有真實檢視證據不得保證無價值。所有 clip 在 Master Review 中可查；推薦理由必須能定位實際像素／原音／ASR，並註明不同證據類型及不確定性。如果無影片理解能力，不能僅靠檔名輸出「AI 已看過」的建議。
 
## 本版交付與遷移
交付 11 個 project-local skills，現有 local toolkit 保留，Claude adapter 與入口規則更新。各 Stage 詳細規格、舊 Python 及 GUI prototype 保留。實際 runner、capability adapter、schema validator、渲染和 UI 仍須開發與 Mac 真實素材驗證；本版不是完整自動執行器。先實作 inventory + visual adapter + Gate A，再 story/QA/render、最後 Gate B 與終端到終端測試。
