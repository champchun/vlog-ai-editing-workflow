# 通用引擎（待實作）

規格先行。將舊腳本中的旅行資料移到各 project JSON，由可重用 media_probe/color_pipeline/renderer/audio_mixer/validator/runner 執行；不得將該旅遊的個人資料寫到共用程式。Python 套件在隔離 venv，FFmpeg/ExifTool 版本與能力 preflight。影音處理以 Original 為源；按內容 hash、完整參數、工具版本建快取、原子輸出、失敗重跑。

依 WORKFLOW_V2.md 實作：混合幀率/方向、明確 LUT/range/色彩標籤、Apple VideoToolbox、原聲/靜音/變速、精確區段，任何 unsupported 設定 fail closed。獨立驗證器重算來源與範圍、同步與內容版本；未驗證必須如實記錄。先在少量實際素材測試，再批量跑 4K。

V2.1：實作 AGENT_WORKFLOW.md 的 capability adapter、依賴 DAG、project state/lock、有限重試及增量失效；skill-registry.json 只有規格路由，不是 executable tools。視覺 adapter 必須回傳可追溯實際影格／區段證據；音訊不可假裝聽查。先以少量素材及 mock failure 驗證，再跑 Apple Silicon 批次。

## 已加入的獨立 metadata helper
`dji_color_probe.py` 可唯讀批次掃描明確指定的原始影片，讀 FFprobe 與 ExifTool（兩者任一可提供證據，若共同有結果則檢查衝突），以 Pocket 4P PP-041 + DJI gamma 選正確 LUT 名稱或 bypass，未支援/缺證據/缺 LUT 則 BLOCKED。JSON stdout；任一 BLOCKED exit=1。不要把整份輸出上傳 GitHub（包含影片路徑與拍攝 metadata）。此工具僅回傳路由與訊號標籤，完整 inventory adapter 仍需加入 hash、工具版本、驗證來源、實際像素轉換／渲染與 QC。
