# 客戶國家 Combo Box 設計

## 目的

將新增客戶頁的「國家」欄位由原生下拉選單改為可搜尋的 Combo Box，讓使用者能輸入關鍵字快速找到國家。

## 範圍與限制

- 僅修改前端新增客戶頁。
- 國家選項仍由既有 `options.country` API 資料提供。
- 不允許自由新增國家，送出的值仍維持既有國家 `id`。
- 不修改後端、資料庫或 nginx。

## 方案

- 原生 `<select>`：不支援搜尋，不採用。
- 可自由輸入的 Combo Box：可能產生不一致國家名稱，不採用。
- Element Plus `el-select` + `filterable` + `clearable`：保留既有值格式並提供搜尋，採用此方案。

## 驗證

- `npm run build` 必須成功。
- 建置產物必須包含更新後的 CustomerCreate 元件。
