# 通用引擎（待實作）

規格先行。將舊腳本中的旅行資料移到各 project JSON，由可重用 media_probe/color_pipeline/renderer/audio_mixer/validator/runner 執行；不得將該旅遊的個人資料寫到共用程式。Python 套件在隔離 venv，FFmpeg/ExifTool 版本與能力 preflight。影音處理以 Original 為源；按內容 hash、完整參數、工具版本建快取、原子輸出、失敗重跑。

依 WORKFLOW_V2.md 實作：混合幀率/方向、明確 LUT/range/色彩標籤、Apple VideoToolbox、原聲/靜音/變速、精確區段，任何 unsupported 設定 fail closed。獨立驗證器重算來源與範圍、同步與內容版本；未驗證必須如實記錄。先在少量實際素材測試，再批量跑 4K。

V2.1：實作 AGENT_WORKFLOW.md 的 capability adapter、依賴 DAG、project state/lock、有限重試及增量失效；skill-registry.json 只有規格路由，不是 executable tools。視覺 adapter 必須回傳可追溯實際影格／區段證據；音訊不可假裝聽查。先以少量素材及 mock failure 驗證，再跑 Apple Silicon 批次。

## 已加入的獨立 metadata helper
`dji_color_probe.py` 可唯讀批次掃描明確指定的原始影片，讀 FFprobe 與 ExifTool（兩者任一可提供證據，若共同有結果則檢查衝突），以 Pocket 4P PP-041 + DJI gamma 選正確 LUT 名稱或 bypass，未支援/缺證據/缺 LUT 則 BLOCKED。JSON stdout；任一 BLOCKED exit=1。不要把整份輸出上傳 GitHub（包含影片路徑與拍攝 metadata）。此工具僅回傳路由與訊號標籤，完整 inventory adapter 仍需加入 hash、工具版本、驗證來源、實際像素轉換／渲染與 QC。

## 兩關流程腳本（2026-12-28，家庭專案實跑過一次）

一律從 repo 根目錄執行；`P=projects/<project_id>`。素材判斷放在專案內的 JSON，腳本本身不含任何家庭內容。

| 順序 | 指令 | 輸入 / 產出 |
|---|---|---|
| 0 | `engine.media_inventory`、`local_audio_analysis`、`local_visual_analysis` | 盤點、轉錄、本機看圖 |
| 1 | `python3 -m engine.build_selection $P` | 讀 `project-output/agent/picks.json`（實際看過素材後才寫）；產生選片計畫、LUT 預覽、清單頁 |
| 2 | `python3 -m engine.validate_selection $P` | 通過後停在 `WAITING_SELECTION` |
| 3 | `python3 -m engine.swipe_review $P` | 滑片頁（影片每個候選片段一張卡）：右 A-roll、左 B-roll、下不要、上回上一個 |
| 4 | `python3 -m engine.record_selection $P marks.txt [--user-confirmation "原話"]` | 沒有使用者確認只存草稿 |
| 5 | `python3 -m engine.build_timeline $P` | 讀 `project-output/agent/cuts.json` |
| 6 | `python3 -m engine.render_review $P` | 1080p 審片版、鏡頭編號版、QC |
| 7 | `python3 -m engine.mix_bgm $P [曲目]` | 僅在使用者要配樂時；加 `--from <shot_id>` 只配該鏡頭到片尾 |
| 8 | `python3 -m engine.render_master $P --user-confirmation "原話"` | 核准後做 4K 並比對 |

`picks.json`：`events`、`clips`（影片序號 → `[等級, [[起, 訖, 理由]], 備註]`）、`photos`、`rotate`（序號 → `[濾鏡, 角度]`）、`place_candidate`。序號依檔名排序。`cuts.json`：`shots`（`[標籤, 起, 訖, 內容]`）與 `gaps`。

照片設定檔：`project.json` 加 `photo_profile`（`dcp` 絕對路徑、`sha256`、`camera_model`）時，DNG 由 `engine/photo_develop.py` 經 `rawtherapee-cli` 套該 DCP；沒設定則用 `sips`。

限制：只支援 Pocket 4P D-Log／D-Log2 加本機 Mac 硬體編碼；`render_review` 假設來源可取第一條音軌；聲音沒有聽查能力；`mix_bgm` 不能在同一專案重複改版（`r1` 只保存第一版）。
