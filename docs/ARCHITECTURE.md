# Architecture

## System overview

```
┌──────────────────────────────────────────────────────────────┐
│ Browser                                                      │
│ Jinja2 HTML + custom CSS + HTMX + small vanilla JS           │
└──────────────────────────────┬───────────────────────────────┘
                               │ HTTP :5000
┌──────────────────────────────▼───────────────────────────────┐
│ Single Flask application                                     │
│                                                              │
│  Auth / Clubs / Events / Notifications / Officer blueprints  │
│                                                              │
│  ┌────────────────────┐  ┌────────────────────────────────┐  │
│  │ Business services  │  │ Integrated AI modules          │  │
│  │ SQLAlchemy models  │  │ OCR, recommendations, schedule │  │
│  │ Notification outbox│  │ analytics                      │  │
│  └─────────┬──────────┘  └────────────────────────────────┘  │
│            │                                                 │
│  ┌─────────▼──────────┐   ┌──────────────────────────────┐  │
│  │ SMS sender adapter │   │ Google Calendar / ICS        │  │
│  │ simulated | Twilio │   │ URL + file generation        │  │
│  └────────────────────┘   └──────────────────────────────┘  │
└──────────────────────────────┬───────────────────────────────┘
                               │ SQLAlchemy
┌──────────────────────────────▼───────────────────────────────┐
│ SQLite file: instance/clubhub.sqlite3                        │
│ Uploads: instance/uploads/                                   │
└──────────────────────────────────────────────────────────────┘
```

## Design decisions

- **One Python application.** The web backend, AI processing, notifications, and database access live in the same Flask app. This keeps deployment simple and guarantees consistent data access.
- **Server-rendered UI.** Jinja2 renders live database data. HTMX handles incremental updates; there is no separate frontend framework or SPA build.
- **SQLite.** Zero-setup file persistence is sufficient for the challenge demo and test suite.
- **Local AI.** OCR and semantic matching run locally. No AI API key is required.
- **Simulated notifications by default.** The outbox records deliveries, while the sender interface allows Twilio to be enabled later.
- **Calendar without credentials.** Google Calendar template links and ICS downloads are generated locally.

## Application modules

| Module | Responsibility |
|---|---|
| `app/auth` | Registration, login, logout, RBAC decorators |
| `app/clubs` | Discover, club CRUD, memberships, rosters, events, announcements |
| `app/events` | Event listing/detail, RSVP, Google Calendar, ICS |
| `app/notifications` | Preferences, notification generation, outbox, sender adapters |
| `app/ai/ocr.py` | Tesseract OCR + field parsing + confidence |
| `app/ai/recommend.py` | Synonym-expanded TF-IDF, interest overlap, explanations |
| `app/ai/schedule.py` | Time-range availability compatibility |
| `app/ai/analytics.py` | Club health and category coverage |
| `app/main_routes.py` | Dashboard, recommendations, campus selection, preferences, analytics |
| `app/cuny.py` | Canonical CUNY campus codes, short/full names, and picker options |
| `app/seed_data/cuny_clubs.py` | Sourced demo club names and category inference |
| `app/officer_routes.py` | Officer tools, flyer upload/review, outbox |

## Data model

- `User`: unique normalized username, display name, password hash, global administrator flag.
- `UserPreference`: interests, free text, commitment, meeting style, selected campus, campus lock.
- `AvailabilityWindow`: weekday + start/end time.
- `Club`: profile, campus, meeting schedule, category, imagery, staff advisor, approval status, reviewer metadata.
- `Membership`: user ↔ club, role `MEMBER`/`OFFICER`.
- `Event`: club, title, description, start/end, location, category.
- `EventRsvp`: user ↔ event.
- `Announcement`: club update with author.
- `NotificationPreference`: SMS opt-in/phone, calendar email opt-in/email, alert toggles.
- `Notification`: in-app/SMS/calendar-email delivery record with status and links.
- `SecurityAnswer`: one of three hashed recovery answers per user.
- `FlyerExtraction`: uploaded file, OCR text, parsed fields, confidence.

## Campus context

The campus picker is a Carbon-aligned, searchable dropdown in the topbar. The selection is saved to the user profile and is applied as a global context:

- Dashboard recommendations and upcoming events
- Discover club results
- Event list
- Recommendation scoring

The selected campus always filters dashboard recommendations, Discover, and events. Officer tools and analytics remain scoped to the user's actual officer clubs, not to the selected campus.

## Campus locking and password recovery

- Registrations require a CUNY college and store `campus_locked = true`.
- Locked accounts use a read-only campus label and cannot change campuses through the UI or direct POST.
- Club/event access and membership/RSVP/calendar routes reject cross-campus resources for locked accounts.
- Demo accounts remain unlocked so campus switching can be demonstrated.
- Password recovery uses three predefined security questions. Only salted hashes of normalized, case-insensitive answers are stored.
- Recovery state is kept in a short-lived signed session; no answers or plaintext reset tokens are stored in the database.

## Administrator and club approval

CUNY administrators are global users with `is_admin = true`; this is separate from per-club Member/Officer roles.

- Non-admin club submissions start as `PENDING` and remain hidden from Discover, recommendations, and event listings.
- Administrators review pending clubs in `/admin/club-requests`, where the requester's username is shown.
- Approval sets `APPROVED`; denial sets `DENIED` and keeps the club hidden.
- Both decisions create an in-app notification for the club creator.
- Admin-created clubs are automatically approved.
- Admin routes require server-side `admin_required` authorization and are hidden from non-admin navigation.
- Administrators are restricted to the Administration workspace; student/officer routes redirect them to Club requests.
- Approved clubs are tracked with meeting location and staff advisor details.

## Key flows

### Recommendation flow
1. User saves interests and availability windows.
2. `recommend_for_user` builds a document per club from its profile, announcements, and events.
3. Synonym-expanded TF-IDF cosine similarity is combined with interest overlap, schedule fit, commitment, and activity.
4. Results include a percentage, structured reasons, and factor scores.
5. Dashboard shows top 3; recommendations page shows full explanations.

### Flyer extraction flow
1. Officer uploads an image/PDF.
2. File signature and size are validated.
3. PDFs are rendered; images are preprocessed with Pillow.
4. Tesseract returns text + layout data.
5. Parser extracts date, time range, location, title, category, campus.
6. Results are stored as a draft extraction with confidence scores.
7. Officer edits and publishes; publishing creates the event and notifications.

### Notification flow
1. Officer publishes event or announcement.
2. `notify_event` / `notify_announcement` iterate club memberships.
3. Preferences decide SMS, calendar-email, and in-app records.
4. The SMS sender adapter processes each SMS record. Default is simulated.
5. Event calendar records include Google Calendar and ICS links.
6. Officer outbox and member notification center read from the same records.

### Calendar flow
- Google Calendar URL contains title, UTF dates, details, location, and timezone.
- ICS is generated with `icalendar` using `America/New_York` and downloaded with `text/calendar`.
- No OAuth, external API, or credentials are required.

## Security boundaries

- All application routes except login/registration require an authenticated session.
- Officer actions check club-level membership role server-side.
- CSRF is enforced by Flask-WTF; HTMX requests include the token in a header.
- SQLAlchemy parameterizes database access.
- Uploads are size-limited and content-validated; filenames are randomized.
- Secrets are environment variables and excluded from version control.
