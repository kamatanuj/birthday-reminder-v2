"""Telegram notification sender."""

import os
import httpx

async def send_telegram(message: str, chat_id: str = "", bot_token: str = ""):
    """Send a message via Telegram Bot API."""
    token = bot_token or os.getenv("TELEGRAM_BOT_TOKEN", "")
    chat = chat_id or os.getenv("TELEGRAM_CHAT_ID", "")
    if not token or not chat:
        print("[notify] Telegram not configured — skipping")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, json={
            "chat_id": chat,
            "text": message,
            "parse_mode": "Markdown",
        })
    if resp.status_code != 200:
        print(f"[notify] Telegram error: {resp.status_code} {resp.text}")
        return False
    return True