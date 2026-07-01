"""Contacts CRUD routes."""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from backend import database as db

router = APIRouter(prefix="/api/contacts", tags=["contacts"])


class ContactIn(BaseModel):
    name: str
    birthday: str  # YYYY-MM-DD or MM-DD
    category: Optional[str] = "Family"
    phone: Optional[str] = ""
    landline: Optional[str] = ""
    social: Optional[dict] = {}
    notes: Optional[str] = ""
    timezone: Optional[str] = "Asia/Kolkata"


class ContactUpdate(BaseModel):
    name: Optional[str] = None
    birthday: Optional[str] = None
    category: Optional[str] = None
    phone: Optional[str] = None
    landline: Optional[str] = None
    social: Optional[dict] = None
    notes: Optional[str] = None
    timezone: Optional[str] = None


@router.get("")
async def list_contacts(search: str = "", category: str = ""):
    contacts = await db.get_contacts(search=search, category=category)
    # Sort by next upcoming birthday
    from datetime import datetime
    now = datetime.now()
    this_year = now.year

    def next_birthday(c):
        parts = c["birthday"].split("-")
        if len(parts) == 3:
            mm, dd = int(parts[1]), int(parts[2])
        else:
            mm, dd = int(parts[0]), int(parts[1])
        d = datetime(this_year, mm, dd)
        # Use date comparison (ignore time) — if birthday is today, keep it today
        if d.date() < now.date():
            d = datetime(this_year + 1, mm, dd)
        # Calculate age if year known
        if len(parts) == 3:
            c["turning_age"] = d.year - int(parts[0])
        return d

    for c in contacts:
        c["social"] = _parse_social(c.get("social"))
    contacts.sort(key=next_birthday)
    for c in contacts:
        c["days_until"] = (next_birthday(c).date() - now.date()).days
    return contacts


@router.post("")
async def add_contact(body: ContactIn):
    return await db.create_contact(body.model_dump())


@router.get("/{contact_id}")
async def get_contact(contact_id: str):
    c = await db.get_contact(contact_id)
    if not c:
        return {"error": "Not found"}, 404
    c["social"] = _parse_social(c.get("social"))
    return c


@router.put("/{contact_id}")
async def update_contact(contact_id: str, body: ContactUpdate):
    c = await db.update_contact(contact_id, body.model_dump(exclude_none=True))
    if not c:
        return {"error": "Not found"}, 404
    return c


@router.delete("/{contact_id}")
async def delete_contact(contact_id: str):
    ok = await db.delete_contact(contact_id)
    return {"success": ok}


def _parse_social(s):
    import json
    if isinstance(s, str):
        try:
            return json.loads(s) if s else {}
        except json.JSONDecodeError:
            return {}
    return s or {}