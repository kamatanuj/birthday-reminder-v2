"""WhatsApp notification sender via Meta Cloud API."""

import os
import httpx

async def send_whatsapp(message: str, phone: str = ""):
    """Send a text message via Meta WhatsApp Cloud API."""
    token = os.getenv("WHATSAPP_ACCESS_TOKEN", "")
    phone_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")
    api_ver = os.getenv("WHATSAPP_API_VERSION", "21.0")
    if not token or not phone_id:
        print("[notify] WhatsApp not configured — skipping")
        return False

    # Clean phone number (remove +, spaces, dashes)
    clean_phone = phone.replace("+", "").replace(" ", "").replace("-", "") if phone else ""
    if not clean_phone:
        print("[notify] WhatsApp: no phone number for contact — skipping")
        return False

    url = f"https://graph.facebook.com/v{api_ver}/{phone_id}/messages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": clean_phone,
        "type": "text",
        "text": {"body": message},
    }
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, headers=headers, json=payload)
    if resp.status_code != 200:
        print(f"[notify] WhatsApp error: {resp.status_code} {resp.text}")
        return False
    return True