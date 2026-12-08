# 客戶國家 Combo Box Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 將新增客戶頁的國家欄位改為可搜尋、不可自由新增的 Combo Box。

**Architecture:** 使用既有 Element Plus 元件庫，在 `CustomerCreate.vue` 將原生 select 替換為 `el-select` 與 `el-option`。沿用 `options.country` 和 `form.country`，不改後端資料介面。

**Tech Stack:** Vue 3、Element Plus、Vite。

**Spec:** `docs/superpowers/specs/2026-11-18-customer-country-combobox-design.md`

## Global Constraints

- 國家選項來源維持既有 `options.country`。
- 不允許自由新增國家。
- 儲存值維持既有國家 `id`。
- 不修改後端、資料庫或 nginx。

## Review Focus

- 關鍵字搜尋：應可篩選國家名稱。
- 清除選取：應可回到空值。
- 既有資料回填：既有國家 `id` 應正常顯示。
- 空白選項：未選取時仍顯示「請選擇」。
- 建置相容性：Vite 編譯必須成功。

### Task 1: 替換國家欄位

**Files:**
- Modify: `frontend/src/views/CustomerCreate.vue`

- [x] **Step 1: 確認既有欄位與資料來源**
  `form.country` 與 `options.country` 已存在，沿用不變。

- [x] **Step 2: 將原生 select 替換為 `el-select`**
  設定 `filterable`、`clearable`、`placeholder="請選擇"`，並以 `el-option` 綁定 `o.label` 與 `o.value`。

- [x] **Step 3: 執行前端建置**
  執行 `npm run build`，確認 exit code 為 0。

- [x] **Step 4: 檢查差異與產物**
  確認只有國家欄位與必要文件變更，且建置產物已更新。

- [x] **Step 5: 重新生成 release.zip**
  以既有 D 版發布內容重新打包，不納入 `.env` 或客戶簽名檔。
