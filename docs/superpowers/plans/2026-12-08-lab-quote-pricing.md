# Lab Quote Pricing Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 讓 manager 維護檢查項目預設單價，委託單自動帶價且可修改，並產生 Word 報價單。

**Architecture:** 在既有 lab_workflow blueprint 新增價格主檔 API 與 Word 報價單匯出 API；前端在報價維護頁提供價格設定，在委託單報價區顯示選取項目與可編輯單價。既有 `quote_amount` 保留為人工可調總價，`quote_items` 保存價格快照。

**Tech Stack:** Flask、SQL Server、Vue 3、Element Plus、python-docx、Vite。

**Spec:** `docs/superpowers/specs/2026-12-08-lab-quote-pricing.md`

## Global Constraints

- 只有 `staff.dep_manager=1` 或既有主管 authority 可設定及修改報價。
- 每一選取檢查項目固定計價一次，不乘樣品數量。
- 不修改既有 QET／機械性質檢驗表模板。
- 不覆蓋工作區既有未提交變更。

## Review Focus

- 非 manager 直接呼叫 API 必須被拒絕。
- 單價變更後，既有委託單的 `quote_items` 不得被重算。
- 同一檢查項目只出現一筆，不得因樣品數量倍增。
- 未設定單價時不能靜默產生錯誤總價。
- 報價單匯出失敗時要回傳可讀錯誤，不留下半成品下載連結。

---

### Task 1: 價格主檔 API 與資料表

**Files:**
- Modify: `backend/routes/lab_workflow.py`
- Create: `SQL/tables/dbo.lab_quote_item_price.sql`

**Interfaces:**
- `GET /lab/quote/prices?currency=TWD`
- `PUT /lab/quote/prices` with `{item_id,item_name,currency,unit_price,active}`

- [ ] 新增 SQL Server table migration and manager guard.
- [ ] Add failing route/helper test or compile-level test before implementation.
- [ ] Implement idempotent table creation and upsert.
- [ ] Verify with Python compile and route-source assertions.

### Task 2: 前端價格設定與委託單帶價

**Files:**
- Modify: `frontend/src/views/lab.vue`
- Modify: `frontend/src/views/lab_quote_manage.vue`

**Interfaces:**
- `form.quote_items` is the saved price snapshot.
- `form.quote_amount` is the editable total override.

- [ ] Add manager-only price setting view and editable per-item defaults.
- [ ] Add selected-item quote lines, automatic default loading, editable line prices and total.
- [ ] Make non-manager quote fields read-only/hidden.
- [ ] Verify with `npm run build` and source checks.

### Task 3: Word 報價單匯出

**Files:**
- Modify: `backend/routes/lab_workflow.py`
- Create: `backend/services/lab_quote_docx.py`
- Modify: `frontend/src/views/lab.vue`

- [ ] Add manager-only `POST /lab/instances/<form_id>/quote-docx`.
- [ ] Generate a standard DOCX from saved quote snapshot.
- [ ] Add frontend download action.
- [ ] Verify with `py_compile`, `npm run build`, and DOCX package inspection.

### Task 4: Final verification

- [ ] Run full frontend build.
- [ ] Run Python compile for changed backend files.
- [ ] Review diff without touching unrelated existing changes.
- [ ] Generate release package only after verification.
