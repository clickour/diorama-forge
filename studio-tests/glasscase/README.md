# 3D 轉圖測試：玻璃櫃攤車

把 3D 模型用 Diorama 的鏡頭、光源、三階色調和外輪廓算成 8 方向 sprite sheet。

- style.json：從主題檔抄出來的風格參數（傾角、高度拉伸、光源、色調分界、墨色、線寬）。
- render.py：無頭 Blender 腳本。用法：Blender -b --python render.py -- 模型.glb 輸出資料夾 倍率 是否套風格(1/0)
- validate.ts：用官方 runtime 讀取輸出的圖集 JSON。
- compare.html：對照頁，需先啟動檢視器（npm run view）。

模型檔和輸出圖不進版本控制。測試模型來自素材庫的 STL_Cart_GlassCase。
