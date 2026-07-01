"""Scheduler — daily birthday check + multi-channel notification dispatch."""

import os
import asyncio
from datetime import datetime, timezone as tz
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from backend import database as db
from backend.notifications import telegram, whatsapp, email as email_sender
from backend.ai import generate_birthday_message


async def check_and_send():
    """Daily job: find birthdays matching today (or lead_days ahead) and send notifications."""
    now = datetime.now()
    today_md = f"{now.month}-{now.day}"  # M-D format
    print(f"[scheduler] Running check for {today_md}...")

    contacts = await db.get_contacts()
    reminders = await db.get_reminders()

    # Group active, non-snoozed reminders by contact
    reminder_map: dict[str, list] = {}
    for r in reminders:
        if r["active"] and not r["snoozed"]:
            reminder_map.setdefault(r["contact_id"], []).append(r)

    # Default reminders: on-day (lead_days=0) if no explicit reminders exist
    # Check each contact
    for c in contacts:
        parts = c["birthday"].split("-")
        if len(parts) == 3:
            mm, dd = int(parts[1]), int(parts[2])
            birth_year = int(parts[0])
        else:
            mm, dd = int(parts[0]), int(parts[1])
            birth_year = None

        contact_reminders = reminder_map.get(c["id"], [])
        # If no explicit reminders, use default (on-day)
        if not contact_reminders:
            contact_reminders = [{"lead_days": 0, "channel": "telegram", "id": "default"}]

        turning_age = None
        if birth_year:
            turning_age = now.year - birth_year

        for r in contact_reminders:
            lead_days = r.get("lead_days", 0)
            # Calculate target date: birthday this year minus lead_days
            birthday_this_year = datetime(now.year, mm, dd)
            target_date = birthday_this_year.replace(year=now.year)
            from datetime import timedelta
            target_date = birthday_this_year - timedelta(days=lead_days)

            if target_date.month == now.month and target_date.day == now.day:
                channel = r.get("channel", "telegram")
                await _send_notification(c, channel, turning_age, r.get("id", ""))
            # Also check if birthday itself is today (always send on the day regardless of lead)
            elif lead_days > 0 and mm == now.month and dd == now.day:
                channel = r.get("channel", "telegram")
                await _send_notification(c, channel, turning_age, r.get("id", ""))


async def _send_notification(contact: dict, channel: str, turning_age: int, reminder_id: str):
    """Send a birthday notification via the specified channel."""
    name = contact["name"]
    category = contact.get("category", "")
    notes = contact.get("notes", "")
    phone = contact.get("phone", "")

    # Generate AI message
    ai_enabled = os.getenv("AI_ENABLED", "true").lower() == "true"
    if ai_enabled:
        message = await generate_birthday_message(name, turning_age, category, notes)
    else:
        age_str = f" turning {turning_age}" if turning_age else ""
        message = f"🎂 Happy Birthday, {name}! Wishing you a fantastic day{age_str}."

    header = f"🎂 *{name}*'s Birthday Today!\n"
    if turning_age:
        header += f"Turning {turning_age} years old.\n"
    if category:
        header += f"Category: {category}\n"
    full_message = header + "\n" + message

    sent = False
    if channel == "telegram":
        sent = await telegram.send_telegram(full_message)
    elif channel == "whatsapp":
        sent = await whatsapp.send_whatsapp(full_message.replace("*", ""), phone)
    elif channel == "email":
        subject = f"🎂 Birthday Reminder: {name} today!"
        sent = await email_sender.send_email(subject, full_message.replace("*", ""))

    # Also try fallback channels if primary fails
    if not sent:
        # Try Telegram as universal fallback
        sent = await telegram.send_telegram(full_message)

    # Log
    await db.log_sent(contact["id"], reminder_id, channel, message)
    print(f"[scheduler] Sent to {name} via {channel}: {'OK' if sent else 'FAILED'}")


def start_scheduler():
    """Start the APScheduler for daily birthday checks."""
    scheduler = AsyncIOScheduler()

    minute = int(os.getenv("SCHEDULER_CRON_MINUTE", "30"))
    hour = int(os.getenv("SCHEDULER_CRON_HOUR", "3"))
    tz_name = os.getenv("SCHEDULER_TIMEZONE", "Asia/Kolkata")

    scheduler.add_job(
        check_and_send,
        CronTrigger(hour=hour, minute=minute, timezone=tz_name),
        id="birthday_check",
        replace_existing=True,
    )
    scheduler.start()
    print(f"[scheduler] Started — runs daily at {hour:02d}:{minute:02d} {tz_name}")
    return scheduler