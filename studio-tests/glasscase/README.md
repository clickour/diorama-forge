# 3D 轉圖測試：玻璃櫃攤車

把 3D 模型用共用風格檔算成 8 方向 sprite sheet，並和 Diorama 程式繪製的道具並排對照。

- 風格檔：studio/styles/night-market.style.json（鏡頭、光源、色調分界、墨色、線寬、色盤）。
- 材質對應：materials.json（模型材質名 → 色盤角色）。
- 算圖：Blender -b --python ../../studio/blender/render_sprites.py -- model.blend ../../studio/styles/night-market.style.json materials.json out_pal_x1 1 Stall_Assembled
- 對照道具：projects/night-market/src/props/steel-table.ts，主題檔由 studio/gen_theme.py 從同一份風格檔產生。
- validate.ts：用官方 runtime 讀取輸出的圖集 JSON。
- compare.html：對照頁，需先啟動檢視器（npm run view）。

模型檔和輸出圖不進版本控制。測試模型是素材庫 STL_Cart_GlassCase 的烘焙前版本（source/model.blend）。
