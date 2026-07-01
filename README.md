# 🎂 Birthday Reminder

A responsive web app + installable PWA for tracking birthdays and sending automated reminders via Telegram, WhatsApp, and Email. Features AI-generated personalized greetings via local Ollama.

## Features

### Core
- **Contacts CRUD** — name, birthday (YYYY-MM-DD or MM-DD), category, phone, landline, social links, notes, timezone
- **Reminders** — per-contact reminders with lead days (0 = on the day, 1 = day before, 7 = week before) and channel selection
- **Smart Dashboard** — upcoming birthdays sorted by proximity, "today" highlight, stats cards
- **Calendar View** — month grid with birthday markers
- **Stats Page** — category breakdown, sent notification log
- **Settings Page** — configure Telegram, WhatsApp, Email, AI, timezone — all from the UI

### Notifications
- **Telegram** — Bot API (`sendMessage` with Markdown formatting)
- **WhatsApp** — Meta Cloud API (text messages)
- **Email** — SMTP (HTML + plain text)
- **Fallback** — if primary channel fails, tries Telegram as universal fallback
- **AI Greetings** — personalized messages generated via local Ollama (`ornith:9b` default)

### Data
- **SQLite** storage (async via aiosqlite)
- **Auto-migration** from old `birthdays-data.json` on first run
- **CSV import/export**
- **vCard (.vcf) import/export**

### PWA
- **Installable** on phone/home screen
- **Offline support** via service worker (cached pages + assets)
- **Responsive** mobile-first design with dark/light theme toggle
- **Bottom navigation** — Home, Contacts, Calendar, Stats, Settings

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python FastAPI |
| Database | SQLite (aiosqlite) |
| Scheduler | APScheduler (daily cron) |
| HTTP Client | httpx (async) |
| Frontend | Vanilla HTML/CSS/JS (no frameworks) |
| PWA | manifest.json + service worker |
| AI | Ollama (local) |
| Container | Docker + docker-compose |

## Quick Start

### Local Development
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Copy env template
cp .env.example .env
# Edit .env with your Telegram bot token, WhatsApp credentials, SMTP settings

# 3. Run
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000

# 4. Open
# http://localhost:8000
```

### Docker
```bash
docker-compose up -d
# http://localhost:8000
```

## Configuration

All settings can be configured via `.env` file **or** via the Settings page in the UI.

| Env Var | Description | Default |
|---------|-------------|---------|
| `APP_HOST` | Server host | `0.0.0.0` |
| `APP_PORT` | Server port | `8000` |
| `DATABASE_PATH` | SQLite DB path | `./data/birthdays.db` |
| `MIGRATE_FROM_JSON` | Old JSON file to migrate on first run | `./birthdays-data.json` |
| `TELEGRAM_BOT_TOKEN` | Telegram Bot API token | — |
| `TELEGRAM_CHAT_ID` | Default Telegram chat ID | — |
| `WHATSAPP_ACCESS_TOKEN` | Meta WhatsApp Cloud API token | — |
| `WHATSAPP_PHONE_NUMBER_ID` | Meta phone number ID | — |
| `WHATSAPP_API_VERSION` | Meta API version | `21.0` |
| `SMTP_HOST` | SMTP server host | — |
| `SMTP_PORT` | SMTP server port | `587` |
| `SMTP_USER` | SMTP username | — |
| `SMTP_PASS` | SMTP password | — |
| `EMAIL_FROM` | Sender email | = SMTP_USER |
| `EMAIL_TO` | Default recipient email | — |
| `OLLAMA_HOST` | Ollama API URL | `http://localhost:11434` |
| `OLLAMA_MODEL` | Ollama model for greeting generation | `ornith:9b` |
| `AI_ENABLED` | Use AI for greeting generation | `true` |
| `SCHEDULER_CRON_HOUR` | Daily check hour (24h) | `3` (3 AM) |
| `SCHEDULER_CRON_MINUTE` | Daily check minute | `30` |
| `SCHEDULER_TIMEZONE` | Scheduler timezone | `Asia/Kolkata` |

## API Endpoints

### Contacts
| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/contacts` | List all contacts (sorted by next birthday) |
| `GET` | `/api/contacts?search=rahul&category=Friend` | Search/filter |
| `POST` | `/api/contacts` | Add contact |
| `GET` | `/api/contacts/{id}` | Get one contact |
| `PUT` | `/api/contacts/{id}` | Update contact |
| `DELETE` | `/api/contacts/{id}` | Delete contact |

### Reminders
| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/reminders` | List all reminders |
| `GET` | `/api/reminders?contact_id=X` | List for one contact |
| `POST` | `/api/reminders` | Add reminder |
| `DELETE` | `/api/reminders/{id}` | Delete reminder |
| `POST` | `/api/reminders/{id}/snooze` | Snooze reminder |

### Import/Export
| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/io/export/csv` | Export CSV |
| `POST` | `/api/io/import/csv` | Import CSV (multipart) |
| `GET` | `/api/io/export/vcard` | Export vCard |
| `POST` | `/api/io/import/vcard` | Import vCard (multipart) |

### Settings
| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/settings` | Get all settings (tokens masked) |
| `POST` | `/api/settings` | Update settings |
| `GET` | `/api/settings/sent-log` | Notification send log |

## Project Structure

```
birthday-reminder/
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry
│   ├── database.py          # SQLite + JSON migration
│   ├── scheduler.py         # APScheduler daily job
│   ├── ai.py                # Ollama greeting gen
│   ├── routes/
│   │   ├── contacts.py      # Contacts CRUD
│   │   ├── reminders.py      # Reminders CRUD
│   │   ├── import_export.py  # CSV + vCard
│   │   └── settings.py       # Config endpoints
│   └── notifications/
│       ├── telegram.py
│       ├── whatsapp.py
│       └── email.py
├── frontend/
│   ├── index.html           # Dashboard
│   ├── contacts.html        # Contacts CRUD
│   ├── calendar.html        # Calendar view
│   ├── stats.html           # Stats + sent log
│   ├── settings.html        # Settings page
│   ├── manifest.json        # PWA manifest
│   ├── sw.js                # Service worker
│   ├── css/
│   │   └── style.css         # Responsive + themes
│   └── js/
│       ├── app.js           # Shared utilities
│       ├── dashboard.js
│       ├── contacts.js
│       ├── calendar.js
│       ├── stats.js
│       └── settings.js
├── data/                    # SQLite DB (auto-created)
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## License

MIT