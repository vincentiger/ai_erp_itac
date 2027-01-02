# ITAC Central API - 192 主機安裝包

此 ZIP 是中央 API 的精簡部署包，不是客戶 ERP 完整程式。

## 啟動

```powershell
py -3.10 -m pip install -r central_api\requirements.txt
$env:CENTRAL_API_HOST = "0.0.0.0"
$env:CENTRAL_API_PORT = "8090"
$env:CENTRAL_API_KEY = "請更換成正式長密鑰"
$env:CENTRAL_API_ALLOW_INSECURE = "0"
py -3.10 -m central_api.app
```

或執行：

```text
run_central_api.bat
```

## 驗證

```powershell
Invoke-RestMethod http://127.0.0.1:8090/health
```

中央 API 不連客戶 SQL，也不使用客戶 `.env`。正式環境請放在 HTTPS 反向代理後方，並限制防火牆來源。
