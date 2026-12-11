from __future__ import annotations

import os
import smtplib
import socket
import threading
from datetime import datetime
from email.message import EmailMessage
from typing import Any


def _truthy(value: str | None) -> bool:
    return str(value or "").strip().lower() in {"1", "true", "yes", "y", "on"}


def login_email_enabled() -> bool:
    return _truthy(os.getenv("ITAC_LOGIN_EMAIL_ENABLED", "0")) and bool(
        str(os.getenv("ITAC_LOGIN_EMAIL_TO", "")).strip()
    )


def _build_message(user: dict[str, Any], remote_addr: str, user_agent: str) -> EmailMessage:
    account = str(user.get("account") or "").strip()
    name = str(user.get("name") or "").strip()
    now = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    host = socket.gethostname()
    message = EmailMessage()
    message["Subject"] = f"[ITAC] 客戶登入通知：{name or account}"
    sender = str(os.getenv("ITAC_LOGIN_EMAIL_FROM") or os.getenv("ITAC_SMTP_USER") or "").strip()
    recipient = str(os.getenv("ITAC_LOGIN_EMAIL_TO") or "").strip()
    if sender:
        message["From"] = sender
    message["To"] = recipient
    message.set_content(
        "ITAC 系統有成功登入事件。\n\n"
        f"帳號：{account}\n"
        f"姓名：{name}\n"
        f"時間：{now}\n"
        f"來源 IP：{remote_addr}\n"
        f"主機：{host}\n"
        f"瀏覽器：{user_agent}\n"
    )
    return message


def send_login_email(user: dict[str, Any], remote_addr: str = "", user_agent: str = "", logger=None) -> None:
    """Send a login notification without making the login request wait on SMTP."""
    if not login_email_enabled():
        return
    try:
        message = _build_message(user, remote_addr, user_agent)
        host = str(os.getenv("ITAC_SMTP_HOST") or "").strip()
        if not host:
            raise RuntimeError("ITAC_SMTP_HOST is not configured")
        port = int(str(os.getenv("ITAC_SMTP_PORT") or "587").strip())
        username = str(os.getenv("ITAC_SMTP_USER") or "").strip()
        password = str(os.getenv("ITAC_SMTP_PASSWORD") or "")
        timeout = float(str(os.getenv("ITAC_SMTP_TIMEOUT") or "10").strip())
        use_ssl = _truthy(os.getenv("ITAC_SMTP_SSL", "0"))
        starttls = _truthy(os.getenv("ITAC_SMTP_STARTTLS", "1")) and not use_ssl

        smtp_cls = smtplib.SMTP_SSL if use_ssl else smtplib.SMTP
        with smtp_cls(host, port, timeout=timeout) as smtp:
            if starttls:
                smtp.starttls()
            if username:
                smtp.login(username, password)
            smtp.send_message(message)
        if logger:
            logger.info("login notification email sent account=%s", user.get("account"))
    except Exception:
        if logger:
            logger.exception("login notification email failed account=%s", user.get("account"))


def notify_login_async(user: dict[str, Any], remote_addr: str = "", user_agent: str = "", logger=None) -> None:
    if not login_email_enabled():
        return
    threading.Thread(
        target=send_login_email,
        args=(user, remote_addr, user_agent, logger),
        daemon=True,
        name="itac-login-email",
    ).start()
