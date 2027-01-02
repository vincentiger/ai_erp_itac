# ITAC Central API（第一階段）

## 目的

中央 API 放在我方主機（之後可搬到 `192`），不連客戶 SQL Server，也不使用客戶 `.env`。
客戶端只傳經過授權的報告 JSON，中央 API 回傳 DOCX。

## 目前端點

- `GET /health`：健康檢查，不需 API Key。
- `GET /v1/capabilities`：需要 `X-ITAC-API-Key`。
- `POST /v1/lab/mech/docx`：需要 `X-ITAC-API-Key`，接收 `report` 與模板名稱，回傳 DOCX。

## 安全規則

- 不把客戶 `.env`、SQL 密碼、簽名檔放到中央 API。
- 生產環境必須設定 `CENTRAL_API_KEY`，不可啟用 `CENTRAL_API_ALLOW_INSECURE`。
- API 應部署在 HTTPS 與反向代理後方。
- 第一階段不修改客戶端流程，先完成本機驗證，再改客戶端指定流程切換 API。

## 啟動

```powershell
$env:CENTRAL_API_KEY = "change-this-key"
py -3.10 -m central_api.app
```

預設監聽 `127.0.0.1:8090`。搬到 `192` 時再將 `CENTRAL_API_HOST` 改成對外可連線的介面，並設定防火牆與 HTTPS。
