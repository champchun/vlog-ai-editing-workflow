# Family Video Studio｜本機 GUI 規格（尚未實作）

沿用 Stage 0D Python HTTP server + HTML/JS prototype，不重寫桌面 App；優先本機 browser，後續需要可遷移 FastAPI。操作繁中，無須 DaVinci Resolve。

## 三個頁面
- 專案管理：選本機資料夾、建立 project_id、設定輸出解析度/FPS/色彩/BGM opt-in；顯示當前狀態、進度、日誌、斷點續跑。
- Gate A AI 選片：推薦優先、建議區段與理由、低信心待確認；全部素材可查，按日期／狀態篩選、搜尋、播放／seek、LUT 前後預覽、簡單拖曳區段、必留與排除、批次接受、Autosave。顯示 AI 與人工分開；只在明確確認後產生 selection_approval.json。
- Gate B 完稿：播放完整含色彩及音訊的 final_review.mp4、顯示 QC/限制、支援時間點意見、修訂版比較；只有真實按核准才產生 final_approval.json。未核准不得輸出正式交付檔。

## API/資料安全
建議 GET /api/projects、/api/status、/api/review、/api/final-review；POST /api/selection/draft、/api/selection/approve、/api/final/changes、/api/final/approve、/api/jobs；皆綁 project_id、revision、expected hash。伺服器重算 hash，防止陳舊畫面核准；核准及 autosave 原子寫入／鎖定，禁止跨 project 或 path traversal；拒絕過期版本與未授權路徑。現有 app.py 不是上述 API 的完成品。預設只監聽 127.0.0.1；手機 LAN 版需明確 opt-in、驗證存取、CSRF 保護與安全檔案路由。禁止公開家庭素材。

## 驗收
每支來源可查；批次核准不假造逐片審查；重新啟動保留草稿；修改使對應 hash 失效；無第三個人工關卡；正式成品必須與 Gate B 核准的內容相同。必要失敗顯示原因、修復建議及重跑入口，不能偷偷延續。

V2.1 GUI 額外呈現實際影片檢視證據／限制（時間點、候選理由）、總監 job state 與 BLOCKED 原因。偏好變更建議只附在既有 Gate A/B，不新增必要人工確認。路由與 API 仍待實作。
