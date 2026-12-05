# CUNY ClubHub

An AI-powered CUNY club and event discovery platform built for the CUNY AI Innovation Challenge. CUNY ClubHub helps students discover clubs, check schedule compatibility, RSVP to events, and receive SMS-first notifications. Club officers can manage clubs, publish events and announcements, extract event details from flyers with local OCR, and review engagement analytics. CUNY administrators review new club requests before clubs appear in Discover.

## Stack

| Layer | Technology |
|---|---|
| Web application | Python 3.12+, Flask 3.1 |
| Templates | Jinja2 + HTML + custom CSS + HTMX |
| Database | SQLite + Flask-SQLAlchemy + Flask-Migrate |
| Authentication | Flask-Login, Flask-WTF, Werkzeug password hashing |
| AI | Local Tesseract OCR + parser, local semantic recommendation engine, schedule compatibility, analytics |
| Notifications | Simulated SMS outbox by default; Twilio-ready sender abstraction |
| Calendar | Google Calendar template links + downloadable `.ics` files |
| Testing | pytest, Flask test client |
| Server | Waitress |

No Java, Maven, Spring, PostgreSQL, or separate AI microservice is required.

## Features

- Username + password registration and login; no email is required to create an account.
- Registration requires the student?s CUNY college and three security questions.
- New student accounts are locked to their registration campus; demo accounts remain switchable.
- Password recovery uses three hashed security answers; no email or phone is required.
- Campus-locked student accounts show their CUNY college as a read-only label; demo accounts keep the searchable picker.
- Selected college persists to the user profile and filters dashboard recommendations, Discover, and events.
- Six curated demo clubs for every undergraduate CUNY college (114 total), sourced from the CUNY Student Organizations Directory.
- Per-club roles: every account can be a **Member** of one club and an **Officer** of another.
- Global **CUNY Administrator** role for reviewing and approving club requests.
- Officer-only event creation, announcements, roster management, outbox, analytics, and printable event flyers.
- Administrator-only **Club requests** and **Approved clubs** sections with approve/deny actions, creator notifications, locations, and staff advisors.
- Non-admin club submissions collect a required staff advisor name and email.
- Instant club joining, member rosters, role promotion/demotion, and event RSVPs.
- Dashboard with live stats, personalized recommendations, events, and schedule summary.
- Recommendations use synonym-expanded TF-IDF semantic matching, interest overlap, schedule fit, commitment compatibility, and activity signals.
- Every recommendation returns structured explanations and score factors, not just a percentage.
- Schedule compatibility uses actual availability time ranges: `FIT`, `PARTIAL`, or `CONFLICT`.
- Local AI flyer extraction:
  - Upload PNG, JPEG, WEBP, or PDF (up to 10 MB).
  - OCR through Tesseract; field parser extracts title, date, start/end time, location, category, and campus.
  - Per-field confidence scores and raw OCR text.
  - Officer reviews and corrects fields before publishing an event.
- SMS primary notification preferences with optional event-only calendar email.
- Google Calendar links and `.ics` downloads work without any external API.
- Simulated SMS/calendar delivery outbox; a Twilio sender can be enabled with environment variables.
- Responsive desktop and mobile UI matching the CUNY ClubHub reference designs.
- Locally vendored Carbon Web Components, Carbon theme tokens, and IBM Plex Sans ? no runtime CDN dependency.
- Accessible forms, keyboard navigation, focus states, ARIA errors, reduced-motion support.

## Quick Start (Windows)

### 1. Install prerequisites

- Python 3.12 or newer
- Tesseract OCR

```powershell
winget install --id UB-Mannheim.TesseractOCR --exact --accept-package-agreements --accept-source-agreements
```

### 2. Install dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Run

```powershell
.\run.ps1
```

The app opens at **http://localhost:5000**. The SQLite database is created automatically at `instance/clubhub.sqlite3` and demo data is seeded on first run.

### Demo accounts

| Role | Username | Password |
|---|---|---|
| Administrator | `admin` | `Admin123!` |
| Officer | `officer` | `Officer123!` |
| Member | `member` | `Member123!` |

Additional BMCC members: `jordan` / `Member123!`, `priya` / `Member123!`.

New clubs created by non-admin users remain hidden from Discover until an administrator approves them in **Club requests**. Administrators use a dedicated Administration-only workspace.

Students configure or replace their password-recovery questions from **Preferences ? Account security**.

Every other undergraduate campus has a demo officer and member account:

- `<campus>_officer` / `Officer123!`
- `<campus>_member` / `Member123!`

Examples: `hunter_officer`, `baruch_member`, `queens_officer`, `citytech_member`.

## Quick Start (Linux/macOS)

```bash
chmod +x run.sh
./run.sh
```

Install Tesseract with your package manager (for example `sudo apt install tesseract-ocr`) and set `TESSERACT_CMD` if it is not on your PATH.

## Configuration

Copy `.env.example` to `.env` for local overrides. Never commit `.env`.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Flask session secret |
| `DATABASE_URL` | Optional SQLite/other SQLAlchemy URL |
| `TESSERACT_CMD` | Path to the Tesseract executable |
| `SMS_PROVIDER` | `simulated` (default) or `twilio` |
| `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER` | Optional Twilio SMS delivery |
| `AUTO_SEED` | Seed demo data on startup (`true` by default) |

## Testing

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Current suite: **61 passed** (auth, roles, campus selection/filtering, admin approval workflow, themes, copy, clubs, events, RSVPs, notifications, calendar, OCR, recommendations, schedule, analytics, flyer review flow).

## Project structure

```
CUNY AI Challenge/
|-- app/
|   |-- __init__.py          Flask app factory, context, CLI commands
|   |-- config.py            Environment/test configuration
|   |-- cuny.py              CUNY campus codes and picker options
|   |-- models.py            SQLite models
|   |-- forms.py             WTForms + validation
|   |-- services.py          Shared application queries
|   |-- main_routes.py       Dashboard, discover, campus, preferences, analytics
|   |-- admin_routes.py      Administrator club-request review
|   |-- schema.py            Safe SQLite schema upgrades
|   |-- auth/                Login, registration, RBAC decorators
|   |-- clubs/               Club management and memberships
|   |-- events/              Events, RSVP, ICS and Google Calendar
|   |-- notifications/       Preferences, outbox, simulated/Twilio senders
|   |-- seed_data/           Sourced CUNY demo club names
|   |-- ai/
|   |   |-- ocr.py           Local Tesseract flyer extraction
|   |   |-- recommend.py     Semantic recommendations + explanations
|   |   |-- schedule.py      Time-range compatibility
|   |   `-- analytics.py     Club health insights
|   |-- templates/           Jinja2 + HTMX UI
|   `-- static/              CSS, JS, local SVG artwork
|-- tests/                   pytest suite + sample flyer fixture
|-- docs/                    Architecture, API contracts, design, demo
|-- instance/                Generated database/uploads (gitignored)
|-- requirements.txt
|-- run.ps1 / run.sh
`-- wsgi.py
```

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [API Contracts](docs/API_CONTRACTS.md)
- [Design System](docs/DESIGN_SYSTEM.md)
- [Implementation Plan](docs/IMPLEMENTATION_PLAN.md)
- [Product Requirements](docs/PRD.md)
- [Security](docs/SECURITY.md)
- [Test Report](docs/TEST_REPORT.md)
- [Demo Script](docs/DEMO_SCRIPT.md)
- [Responsible AI](docs/RESPONSIBLE_AI.md)
- [Data Sources](docs/DATA_SOURCES.md)
- [Carbon Builder + Carbon MCP](docs/CARBON_MCP.md)
- [Carbon asset build](tools/carbon/README.md)

## Notification behavior

- **SMS is the primary channel.** Members opt in with a validated phone number.
- **Calendar email is optional and event-only.** It stores event calendar links; no external email is sent in the default demo.
- Publishing an event creates in-app records, simulated SMS records, and optional calendar-email records.
- Publishing an announcement creates in-app and simulated SMS records only.
- Officer outbox shows delivery status and recipient records.
- Twilio can be enabled later without changing notification generation logic.

## AI flyer extraction

The flyer pipeline runs locally:

1. Validate file signature and size.
2. Render PDF pages or load the image.
3. Preprocess with Pillow.
4. OCR with Tesseract.
5. Parse title, date, time range, location, category, and campus.
6. Return confidence scores and raw text.
7. Officer reviews/corrects fields, then publishes the event.

If Tesseract is unavailable or OCR fails, the UI falls back to manual event entry.

## License

MIT
