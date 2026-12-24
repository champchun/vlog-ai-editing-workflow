# 通用引擎（待實作）

規格先行。將舊腳本中的旅行資料移到各 project JSON，由可重用 media_probe/color_pipeline/renderer/audio_mixer/validator/runner 執行；不得將該旅遊的個人資料寫到共用程式。Python 套件在隔離 venv，FFmpeg/ExifTool 版本與能力 preflight。影音處理以 Original 為源；按內容 hash、完整參數、工具版本建快取、原子輸出、失敗重跑。

依 WORKFLOW_V2.md 實作：混合幀率/方向、明確 LUT/range/色彩標籤、Apple VideoToolbox、原聲/靜音/變速、精確區段，任何 unsupported 設定 fail closed。獨立驗證器重算來源與範圍、同步與內容版本；未驗證必須如實記錄。先在少量實際素材測試，再批量跑 4K。
