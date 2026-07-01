"""AI birthday message generation via local Ollama."""

import os
import json
import httpx
from datetime import datetime


async def generate_birthday_message(name: str, turning_age: int = None, category: str = "", notes: str = "") -> str:
    """Generate a personalized birthday greeting using local Ollama."""
    host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL", "ornith:9b")

    age_hint = f" who is turning {turning_age} years old" if turning_age else ""
    cat_hint = f" (relationship: {category})" if category else ""
    notes_hint = f" Additional context: {notes}" if notes else ""

    prompt = f"""Write a warm, heartfelt birthday greeting for {name}{age_hint}{cat_hint}.
Keep it personal and genuine — 2-3 sentences, not overly formal. Use first name only.
Do not include emojis in the greeting.{notes_hint}

Greeting:"""

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{host}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.8, "num_predict": 100},
                },
            )
            if resp.status_code == 200:
                data = resp.json()
                text = data.get("response", "").strip()
                # Clean up any quotes or trailing newlines
                text = text.strip('"').strip("'").strip()
                if text:
                    return text
    except Exception as e:
        print(f"[ai] Ollama error: {e}")

    # Fallback: simple template
    age_str = f" turning {turning_age}" if turning_age else ""
    return f"Happy Birthday, {name}! Wishing you a fantastic day{age_str}. May this year bring you joy, health, and success."