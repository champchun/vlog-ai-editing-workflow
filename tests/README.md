# V2 回歸測試計畫（待實作）

- Gate A 不需逐支確認，但未人工明確批准不能進 Stage 1；排除／必留與區段、來源 hash 一致。
- Stage 1R 自動 QA 不可假造 Human PASS；Stage 2 跳過可正常進 Stage 3，關鍵 FAIL 不可進。
- Gate B 必須為實際完整審片版；改檔/設定/來源/核准 hash 失效；核准後相同內容發布；未核准不可發布。
- Render：正常/變速/靜音/缺音軌、旋轉、直橫混合、混合 fps、含撇號/中文路徑、時間軸 frame/audio sample 對齊、範圍非法拒絕、重疊與缺漏檢查。
- Color：D-Log、D-Log2、Normal、unknown；8/10-bit、不同 range/matrix；正確像素轉換及輸出標籤；Mac QuickTime/iPhone/VLC 實測。使用授權或自行拍攝的測試素材，不 commit 私人影片。
- QC 失敗、NOT_VERIFIED、decode error、無效/過期快取、同時 autosave、跨專案路徑拒絕、重啟續跑、原始素材不寫入。
未執行測試不能聲稱通過。
