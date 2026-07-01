"""SQLite database layer — async, with auto-migration from JSON."""

import os
import json
import aiosqlite
from pathlib import Path

DB_PATH = os.getenv("DATABASE_PATH", "./data/birthdays.db")


def _ensure_dir():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)


async def init_db():
    """Create tables if not exist, migrate from JSON if present."""
    _ensure_dir()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript("""
            CREATE TABLE IF NOT EXISTS contacts (
                id          TEXT PRIMARY KEY,
                name        TEXT NOT NULL,
                birthday    TEXT NOT NULL,
                category    TEXT DEFAULT 'Family',
                phone       TEXT DEFAULT '',
                landline    TEXT DEFAULT '',
                social      TEXT DEFAULT '{}',
                notes       TEXT DEFAULT '',
                timezone    TEXT DEFAULT 'Asia/Kolkata',
                created_at  TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS reminders (
                id          TEXT PRIMARY KEY,
                contact_id  TEXT NOT NULL,
                lead_days   INTEGER DEFAULT 0,
                channel     TEXT DEFAULT 'telegram',
                active      INTEGER DEFAULT 1,
                snoozed     INTEGER DEFAULT 0,
                created_at  TEXT NOT NULL,
                FOREIGN KEY (contact_id) REFERENCES contacts(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS settings (
                key   TEXT PRIMARY KEY,
                value TEXT
            );

            CREATE TABLE IF NOT EXISTS sent_log (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                contact_id  TEXT NOT NULL,
                reminder_id TEXT,
                channel     TEXT,
                sent_at     TEXT NOT NULL,
                message     TEXT
            );
        """)
        await db.commit()

    # Auto-migrate from old JSON
    json_path = os.getenv("MIGRATE_FROM_JSON", "./birthdays-data.json")
    if os.path.exists(json_path):
        await _migrate_json(json_path)


async def _migrate_json(path: str):
    """One-time migration from birthdays-data.json → SQLite."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT COUNT(*) FROM contacts")
        count = (await cursor.fetchone())[0]
        if count > 0:
            return  # already has data, skip

        with open(path) as f:
            data = json.load(f)

        for c in data.get("contacts", []):
            await db.execute(
                """INSERT OR IGNORE INTO contacts
                   (id, name, birthday, category, phone, landline, social, notes, timezone, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    c["id"],
                    c["name"],
                    c["birthday"],
                    c.get("category", "Family"),
                    c.get("phone", ""),
                    c.get("landline", ""),
                    json.dumps(c.get("social", {})),
                    c.get("notes", ""),
                    c.get("timezone", "Asia/Kolkata"),
                    c.get("createdAt", ""),
                ),
            )

        for r in data.get("reminders", []):
            await db.execute(
                """INSERT OR IGNORE INTO reminders
                   (id, contact_id, lead_days, channel, active, snoozed, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    r["id"],
                    r["contactId"],
                    r.get("lead_days", 0),
                    r.get("type", "telegram"),
                    int(r.get("active", True)),
                    int(r.get("snoozed", False)),
                    r.get("createdAt", ""),
                ),
            )

        await db.commit()
        print(f"[migrate] Migrated {len(data.get('contacts', []))} contacts, {len(data.get('reminders', []))} reminders from JSON")


# ─── Contact CRUD helpers ──────────────────────────────

async def get_contacts(search: str = "", category: str = ""):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        q = "SELECT * FROM contacts"
        conditions = []
        params = []
        if search:
            conditions.append("(name LIKE ? OR phone LIKE ? OR notes LIKE ?)")
            params += [f"%{search}%"] * 3
        if category and category != "all":
            conditions.append("category = ?")
            params.append(category)
        if conditions:
            q += " WHERE " + " AND ".join(conditions)
        q += " ORDER BY name COLLATE NOCASE"
        cursor = await db.execute(q, params)
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]


async def get_contact(contact_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM contacts WHERE id = ?", (contact_id,))
        row = await cursor.fetchone()
        return dict(row) if row else None


async def create_contact(data: dict):
    import time
    contact_id = str(int(time.time() * 1000))
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO contacts (id, name, birthday, category, phone, landline, social, notes, timezone, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                contact_id,
                data["name"],
                data["birthday"],
                data.get("category", "Family"),
                data.get("phone", ""),
                data.get("landline", ""),
                json.dumps(data.get("social", {})),
                data.get("notes", ""),
                data.get("timezone", "Asia/Kolkata"),
                _now(),
            ),
        )
        await db.commit()
    return await get_contact(contact_id)


async def update_contact(contact_id: str, data: dict):
    async with aiosqlite.connect(DB_PATH) as db:
        fields = []
        params = []
        for key in ("name", "birthday", "category", "phone", "landline", "notes", "timezone"):
            if key in data:
                fields.append(f"{key} = ?")
                params.append(data[key])
        if "social" in data:
            fields.append("social = ?")
            params.append(json.dumps(data["social"]))
        if not fields:
            return None
        params.append(contact_id)
        await db.execute(f"UPDATE contacts SET {', '.join(fields)} WHERE id = ?", params)
        await db.commit()
    return await get_contact(contact_id)


async def delete_contact(contact_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM reminders WHERE contact_id = ?", (contact_id,))
        cursor = await db.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
        await db.commit()
        return cursor.rowcount > 0


# ─── Reminder CRUD helpers ──────────────────────────────

async def get_reminders(contact_id: str = ""):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        if contact_id:
            cursor = await db.execute("SELECT * FROM reminders WHERE contact_id = ?", (contact_id,))
        else:
            cursor = await db.execute("SELECT * FROM reminders ORDER BY created_at DESC")
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]


async def create_reminder(data: dict):
    import time
    reminder_id = str(int(time.time() * 1000))
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO reminders (id, contact_id, lead_days, channel, active, snoozed, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                reminder_id,
                data["contact_id"],
                int(data.get("lead_days", 0)),
                data.get("channel", "telegram"),
                1,
                0,
                _now(),
            ),
        )
        await db.commit()
    return {"id": reminder_id, **data, "active": True, "snoozed": False}


async def delete_reminder(reminder_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))
        await db.commit()
        return cursor.rowcount > 0


async def snooze_reminder(reminder_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE reminders SET snoozed = 1 WHERE id = ?", (reminder_id,))
        await db.commit()


# ─── Settings helpers ──────────────────────────────────

async def get_setting(key: str, default: str = ""):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = await cursor.fetchone()
        return row[0] if row else default


async def set_setting(key: str, value: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))
        await db.commit()


async def get_all_settings():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM settings")
        rows = await cursor.fetchall()
        return {r["key"]: r["value"] for r in rows}


# ─── Sent log ──────────────────────────────────────────

async def log_sent(contact_id: str, reminder_id: str, channel: str, message: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO sent_log (contact_id, reminder_id, channel, sent_at, message) VALUES (?, ?, ?, ?, ?)",
            (contact_id, reminder_id or "", channel, _now(), message),
        )
        await db.commit()


async def get_sent_log(limit: int = 50):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT s.*, c.name as contact_name FROM sent_log s LEFT JOIN contacts c ON s.contact_id = c.id ORDER BY s.sent_at DESC LIMIT ?",
            (limit,),
        )
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]


# ─── Utility ───────────────────────────────────────────

def _now():
    from datetime import datetime, timezone as tz
    return datetime.now(tz.utc).isoformat()