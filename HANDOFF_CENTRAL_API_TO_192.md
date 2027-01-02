# 中央 API 交接給 192 主機 CODEX

建立日期：2026-12-30  
來源工作區：`D:\ai_erp_itac`（筆電）  
目標：在 `192` 主機建立並啟動中央 API

## 重要前提

筆電與 192 主機的程式碼目前不一致。

不可直接把整個 `D:\ai_erp_itac` 覆蓋到 192，也不可覆蓋 192 的：

- `.env`
- nginx 設定
- nginx SSL 憑證與私鑰
- 客戶 SQL 連線設定
- 客戶 uploads 資料
- 客戶端現有 backend

開始前必須先在 192 主機備份目前專案與設定。

## 筆電已完成的中央 API

中央 API 目前是獨立程式，不讀客戶資料庫、不使用客戶 `.env`：

- `central_api/__init__.py`
- `central_api/app.py`
- `central_api/.gitignore`
- `central_api/outputs/.gitkeep`
- `run_central_api.bat`
- `docs/central-api-architecture.md`

Git commit：

```text
f6b334e  add first central API for mechanical DOCX export
6391924  ignore central API generated documents
```

分支：`agent/rt-login-pyd-fix`

## API 目前功能

```text
GET  /health
GET  /v1/capabilities
POST /v1/lab/mech/docx
```

`POST /v1/lab/mech/docx`：

- 需要 `X-ITAC-API-Key`
- 接收報告 JSON
- 使用中央主機上的模板產生 DOCX
- 檔名使用 `entrust_no`（委託單編號）
- 回傳 DOCX 檔案

## 192 精簡 ZIP

已產生專用搬移包：

```text
D:\ai_erp_itac\central-api-192.zip
```

這個 ZIP 只包含中央 API 執行所需內容：

- `central_api/`：API 程式、requirements、192 說明
- `backend/services/lab_mech_docx.py`：DOCX 填值服務
- `templates/QET-01-01.docx`
- `templates/lab_mech_template.docx`
- `run_central_api.bat`

不包含：

- 客戶完整 backend
- 客戶 SQL 或 SQL 備份
- 客戶 `.env`
- nginx、SSL 憑證與私鑰
- 客戶 uploads、簽名檔、歷史匯出資料

將 ZIP 解壓到 192 主機的獨立資料夾後，先安裝：

```powershell
py -3.10 -m pip install -r central_api\requirements.txt
```

再依 `central_api\README-192.md` 設定 `CENTRAL_API_KEY` 並啟動服務。

## 192 主機執行步驟

### 1. 先確認目前位置與版本

```powershell
Get-Location
git status --short
git branch --show-current
git log -5 --oneline
```

先不要執行整包 `git pull` 後覆蓋客戶程式。先將目前版本與 `.env` 備份。

### 2. 只取得中央 API 檔案

若 192 主機有同一個 Git repository：

```powershell
git fetch origin agent/rt-login-pyd-fix
git show origin/agent/rt-login-pyd-fix:central_api/app.py
```

確認內容後，只取出以下檔案；不要整個 checkout 其他檔案：

```text
central_api/
run_central_api.bat
docs/central-api-architecture.md
```

若 192 沒有 Git repository，從 GitHub 取得上述檔案，或從筆電複製這些檔案；不要複製整個專案。

### 3. 設定中央 API

在 192 主機建立獨立設定，不要使用客戶 `.env`：

```powershell
$env:CENTRAL_API_HOST = "0.0.0.0"
$env:CENTRAL_API_PORT = "8090"
$env:CENTRAL_API_KEY = "請產生新的長隨機密鑰"
$env:CENTRAL_API_ALLOW_INSECURE = "0"
$env:CENTRAL_TEMPLATE_DIR = "D:\ai_erp_itac\uploads\templates"
$env:CENTRAL_OUTPUT_DIR = "D:\ai_erp_itac\central_api\outputs"
```

實際模板路徑依 192 主機位置調整。中央 API 必須有自己的模板目錄，不能依賴客戶 C 槽路徑。

### 4. 啟動與驗證

```powershell
py -3.10 -m central_api.app
```

另開 PowerShell：

```powershell
Invoke-RestMethod http://127.0.0.1:8090/health
```

預期：

```json
{"ok":true,"service":"itac-central-api","version":"1"}
```

確認 API Key 保護：

```powershell
Invoke-WebRequest http://127.0.0.1:8090/v1/capabilities -UseBasicParsing
```

沒有 API Key 必須回 `401`。

### 5. 網路與 HTTPS

在 192 主機本機驗證成功後，才設定：

- 防火牆允許必要來源連線到 8090
- nginx 或其他反向代理轉發到 8090
- 使用正式 HTTPS 憑證
- 不使用客戶 nginx SSL 私鑰

不可直接把 8090 暴露到公網而沒有 API Key 與 HTTPS。

## 客戶端切換規則

目前客戶端仍使用本機 API，尚未切換到中央 API。

後續切換時，前端可使用：

```text
VITE_API_ORIGIN=https://中央API網域
```

但不能一次把所有 API 切走。第一個切換目標是機械性質 DOCX 匯出，確認成功後再評估其他模組。

## 不可搬到中央 API 的資料

- 客戶 SQL Server 密碼
- 客戶 `.env`
- `staff` 權限資料
- 客戶簽名檔
- 客戶 uploads 內容
- 客戶 nginx SSL 私鑰

## 交接完成條件

- 192 主機已備份原始專案與設定
- `/health` 回應正常
- 無 API Key 時受 `401` 保護
- 帶正確 API Key 可產生測試 DOCX
- 測試資料不寫入客戶 SQL
- 尚未修改客戶端 nginx、SSL 或 `.env`
