---
name: vlog-people
description: Keep a local, user-confirmed list of who appears in the footage, mark unconfirmed people as candidates, and never infer identity or relationships from appearance.
---

# 人物名單

本 skill 為 repo 專屬操作規格，不是已安裝的雲端工具或完成的 Python 引擎。先遵守根目錄 WORKFLOW_V2.md、AGENT_WORKFLOW.md 及當前 project root；禁止偽造核准、假報能力或使用未授權素材。

## 原則
- 不做人臉辨識，不從長相、年齡或穿著推定姓名、性別、親屬關係。視覺與 ASR 只能產生外觀描述的候選（例如「穿某色外套的小孩」）。
- 只有使用者明確指認後才寫入 `project-output/agent/people_confirmed.json`：穩定 person_id、使用者給的稱呼、本次適用的外觀線索、確認時間與來源。
- 穿著對應只在同一拍攝日／場景有效；換裝、背影、遮臉、戴面具時回到候選或請使用者確認。
- 同一批素材有多人稱呼不明時一次問完，附代表影格與 clip ID；併入 Gate A 介面或既有對話，不另設關卡。
- 未確認者與路人不命名、不列入人物 coverage。是否避開清楚拍到的陌生人由使用者決定，skill 只標記。
- ASR 聽到的名字不能直接當作畫面中人物或說話者。

## 下游使用
推薦選片與故事剪輯可用已確認名單檢查每位家人的出現情形，只作建議，不是淘汰門檻。

## 隱私
名單、人名、代表影格僅本機保存，不寫進 skill、不 commit、不上傳；跨專案沿用稱呼需使用者同意，且外觀線索要重新確認。
