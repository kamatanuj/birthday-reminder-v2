"""Settings routes — get/update app configuration."""

import os
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from backend import database as db

router = APIRouter(prefix="/api/settings", tags=["settings"])


class SettingsUpdate(BaseModel):
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    whatsapp_phone_number_id: Optional[str] = None
    whatsapp_access_token: Optional[str] = None
    email_to: Optional[str] = None
    default_timezone: Optional[str] = None
    default_lead_days: Optional[str] = None
    ai_enabled: Optional[str] = None


@router.get("")
async def get_settings():
    raw = await db.get_all_settings()
    return {
        "telegram_bot_token": _mask(raw.get("telegram_bot_token", os.getenv("TELEGRAM_BOT_TOKEN", ""))),
        "telegram_chat_id": raw.get("telegram_chat_id", os.getenv("TELEGRAM_CHAT_ID", "")),
        "whatsapp_phone_number_id": raw.get("whatsapp_phone_number_id", os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")),
        "whatsapp_access_token": _mask(raw.get("whatsapp_access_token", os.getenv("WHATSAPP_ACCESS_TOKEN", ""))),
        "email_to": raw.get("email_to", os.getenv("EMAIL_TO", "")),
        "default_timezone": raw.get("default_timezone", os.getenv("SCHEDULER_TIMEZONE", "Asia/Kolkata")),
        "default_lead_days": raw.get("default_lead_days", "0,1,7"),
        "ai_enabled": raw.get("ai_enabled", "true"),
    }


@router.post("")
async def update_settings(body: SettingsUpdate):
    updates = body.model_dump(exclude_none=True)
    for key, value in updates.items():
        if value is not None:
            # Don't overwrite with masked value
            if value == "***masked***":
                continue
            await db.set_setting(key, str(value))
    return {"success": True}


@router.get("/sent-log")
async def sent_log(limit: int = 50):
    return await db.get_sent_log(limit=limit)


def _mask(val: str) -> str:
    if not val:
        return ""
    if len(val) <= 6:
        return "***masked***"
    return val[:3] + "***" + val[-3:]