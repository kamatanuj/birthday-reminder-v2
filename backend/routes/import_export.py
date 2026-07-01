"""Import/Export routes — CSV + vCard."""

import csv
import io
import json
from fastapi import APIRouter, UploadFile, File, Response
from backend import database as db

router = APIRouter(prefix="/api/io", tags=["import-export"])


@router.get("/export/csv")
async def export_csv():
    contacts = await db.get_contacts()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["name", "birthday", "category", "phone", "landline", "notes", "timezone"])
    for c in contacts:
        writer.writerow([
            c["name"], c["birthday"], c.get("category", ""),
            c.get("phone", ""), c.get("landline", ""),
            c.get("notes", ""), c.get("timezone", ""),
        ])
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=birthdays.csv"},
    )


@router.post("/import/csv")
async def import_csv(file: UploadFile = File(...)):
    content = await file.read()
    text = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    added = 0
    for row in reader:
        if not row.get("name") or not row.get("birthday"):
            continue
        await db.create_contact({
            "name": row["name"],
            "birthday": row["birthday"],
            "category": row.get("category", "Family"),
            "phone": row.get("phone", ""),
            "landline": row.get("landline", ""),
            "notes": row.get("notes", ""),
            "timezone": row.get("timezone", "Asia/Kolkata"),
        })
        added += 1
    return {"imported": added}


@router.get("/export/vcard")
async def export_vcard():
    contacts = await db.get_contacts()
    lines = []
    for c in contacts:
        lines.append("BEGIN:VCARD")
        lines.append("VERSION:3.0")
        lines.append(f"FN:{c['name']}")
        lines.append(f"BDAY:{c['birthday']}")
        if c.get("phone"):
            lines.append(f"TEL:{c['phone']}")
        if c.get("notes"):
            lines.append(f"NOTE:{c['notes']}")
        lines.append(f"CATEGORIES:{c.get('category', 'Family')}")
        lines.append("END:VCARD")
    return Response(
        content="\n".join(lines),
        media_type="text/vcard",
        headers={"Content-Disposition": "attachment; filename=birthdays.vcf"},
    )


@router.post("/import/vcard")
async def import_vcard(file: UploadFile = File(...)):
    content = await file.read()
    text = content.decode("utf-8")
    added = 0
    current = {}
    for line in text.strip().splitlines():
        line = line.strip()
        if line == "BEGIN:VCARD":
            current = {}
        elif line == "END:VCARD":
            if current.get("name") and current.get("birthday"):
                await db.create_contact(current)
                added += 1
        elif ":" in line:
            key, _, val = line.partition(":")
            if key == "FN":
                current["name"] = val
            elif key == "BDAY":
                current["birthday"] = val
            elif key == "TEL":
                current["phone"] = val
            elif key == "NOTE":
                current["notes"] = val
            elif key == "CATEGORIES":
                current["category"] = val
    return {"imported": added}