"""Reminders CRUD routes."""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from backend import database as db

router = APIRouter(prefix="/api/reminders", tags=["reminders"])


class ReminderIn(BaseModel):
    contact_id: str
    lead_days: Optional[int] = 0  # 0 = on the day, 1 = day before, 7 = week before
    channel: Optional[str] = "telegram"  # telegram | whatsapp | email


@router.get("")
async def list_reminders(contact_id: str = ""):
    return await db.get_reminders(contact_id=contact_id)


@router.post("")
async def add_reminder(body: ReminderIn):
    return await db.create_reminder(body.model_dump())


@router.delete("/{reminder_id}")
async def delete_reminder(reminder_id: str):
    ok = await db.delete_reminder(reminder_id)
    return {"success": ok}


@router.post("/{reminder_id}/snooze")
async def snooze_reminder(reminder_id: str):
    await db.snooze_reminder(reminder_id)
    return {"success": True}