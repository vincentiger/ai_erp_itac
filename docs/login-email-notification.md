# ITAC 登入 Email 通知設定

客戶成功登入 `/api/rt/login` 後，系統會在背景寄送一封通知信。SMTP 寄信失敗只寫入 backend log，不會阻擋登入。

請在客戶主機的 `.env` 設定以下值；`.env` 不要放進 Git 或 `release.zip`：

```ini
ITAC_LOGIN_EMAIL_ENABLED=1
ITAC_LOGIN_EMAIL_TO=your-email@example.com
ITAC_LOGIN_EMAIL_FROM=itac@example.com
ITAC_SMTP_HOST=smtp.example.com
ITAC_SMTP_PORT=587
ITAC_SMTP_USER=itac@example.com
ITAC_SMTP_PASSWORD=由郵件服務提供的密碼或應用程式密碼
ITAC_SMTP_STARTTLS=1
ITAC_SMTP_SSL=0
ITAC_SMTP_TIMEOUT=10
```

若郵件服務使用 SSL 465 port，改成：

```ini
ITAC_SMTP_PORT=465
ITAC_SMTP_STARTTLS=0
ITAC_SMTP_SSL=1
```

通知內容包含帳號、姓名、登入時間、來源 IP、主機名稱及瀏覽器資訊，不包含密碼。
