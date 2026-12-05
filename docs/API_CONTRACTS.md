# API Contracts

CUNY ClubHub is server-rendered. “API contracts” cover browser pages, HTMX fragment endpoints, form validation, internal AI functions, notification senders, and calendar formats. There is no separate AI microservice HTTP API.

Base URL: `http://localhost:5000`
Authentication: Flask session cookie. All pages except `/auth/login` and `/auth/register` require login.
CSRF: Flask-WTF. HTML forms include `csrf_token`; HTMX sends `X-CSRFToken`.

## Browser pages

| Method | Path | Purpose | Access |
|---|---|---|---|
| GET | `/` | Dashboard with stats, recommendations, events | Authenticated |
| GET | `/discover` | Club search/filter page; returns grid partial for HTMX | Authenticated |
| GET | `/recommendations` | Personalized recommendation explanations | Authenticated |
| GET/POST | `/profile/preferences` | Interests, commitment, meeting style, CUNY college | Authenticated |
| POST | `/profile/campus` | Save selected CUNY college; validates code and safe `next` redirect | Authenticated |
| POST | `/profile/availability` | Add availability window | Authenticated |
| POST | `/profile/availability/{id}/delete` | Remove availability window | Owner |
| GET | `/analytics` | Officer club health and category coverage | Officer |
| GET/POST | `/auth/login` | Username/password login | Public |
| GET/POST | `/auth/register` | Username/password registration | Public |
| POST | `/auth/logout` | End session | Authenticated |
| GET | `/clubs/{id}` | Club detail | Authenticated |
| GET/POST | `/clubs/create` | Create club with staff advisor; non-admin submissions are pending approval | Authenticated |
| GET/POST | `/clubs/{id}/edit` | Edit club | Officer of club |
| POST | `/clubs/{id}/delete` | Delete club | Officer of club |
| POST | `/clubs/{id}/join` | Join club | Authenticated |
| POST | `/clubs/{id}/leave` | Leave club (officers cannot leave) | Member |
| POST | `/clubs/{id}/members` | Add member by username | Officer |
| POST | `/clubs/{id}/members/{membershipId}/remove` | Remove member | Officer |
| POST | `/clubs/{id}/members/{membershipId}/role` | Toggle member/officer | Officer |
| GET/POST | `/officer/events/new` | Create event for an officer club + notifications | Officer |
| POST | `/clubs/{id}/announcements` | Post announcement + SMS | Officer |
| GET | `/events/` | Upcoming/my/past events | Authenticated |
| GET | `/events/{id}` | Event detail | Authenticated |
| POST | `/events/{id}/rsvp` | Toggle RSVP | Authenticated |
| GET | `/events/{id}/calendar.ics` | Download ICS | Authenticated |
| GET | `/events/{id}/google-calendar` | Redirect to Google Calendar template | Authenticated |
| GET | `/events/{id}/flyer` | Printable officer event flyer | Officer |
| GET | `/notifications/` | Notification history, optional `?kind=event|announcement`; club decisions appear in All | Owner |
| GET | `/notifications/panel` | Bell dropdown fragment | Owner |
| POST | `/notifications/{id}/read` | Mark one read | Owner |
| POST | `/notifications/read-all` | Mark all notifications read while keeping history | Owner |
| POST | `/notifications/clear-all` | Delete all notifications | Owner |
| GET/POST | `/notifications/settings` | SMS/calendar-email preferences | Owner |
| GET | `/officer/tools` | Officer dashboard | Officer |
| GET | `/admin/club-requests` | Pending club-request queue | Administrator |
| POST | `/admin/club-requests/{id}/approve` | Approve club and notify creator | Administrator |
| POST | `/admin/club-requests/{id}/deny` | Deny club and notify creator | Administrator |
| GET | `/admin/approved-clubs` | Approved clubs, locations, and staff advisors | Administrator |
| GET/POST | `/officer/flyers` | Upload flyer for OCR | Officer |
| GET/POST | `/officer/flyers/{id}` | Review extraction and publish | Owning officer |
| GET | `/officer/flyers/{id}/preview` | Preview uploaded source file | Owning officer |
| POST | `/officer/flyers/{id}/discard` | Discard extraction | Owning officer |
| GET | `/officer/outbox` | Simulated SMS/calendar delivery records | Officer |

## HTMX contracts

HTMX endpoints accept the normal request and return a fragment; full-page GETs remain available.

| Interaction | Trigger | Target | Response root |
|---|---|---|---|
| Discover search/filter | `GET /discover` | `#clubResults` | `clubs/_grid.html` |
| Join/leave | `POST /clubs/{id}/join|leave` | `#membership-{id}` | `clubs/_membership.html` |
| RSVP | `POST /events/{id}/rsvp` | `#rsvp-{id}` | `events/_rsvp.html` |
| Notification bell | `GET /notifications/panel` | `#notificationPanel` | `notifications/_panel.html` |
| Mark read | `POST /notifications/{id}/read` | `#notificationPanel` | `notifications/_panel.html` |
| Save settings | `POST /notifications/settings` | `#settingsCard` | `notifications/_settings_form.html` |

Response conventions:
- Success HTML with `200`.
- Validation errors re-render the form fragment with `422` where applicable.
- Auth expiry: `401` + `HX-Redirect: /auth/login`.
- Forbidden: `403`; HTMX response includes an error toast via `HX-Trigger`.
- Toast event shape: `{"toast": {"type": "success|info|error", "message": "..."}}`.
- Out-of-band updates refresh `#navMyClubsCount` and notification badges after mutations.

## Form contracts

### Register
Fields: `username` (3–20 chars, letters/numbers/_/-), `password` (min 8), `confirm_password`, optional `display_name`.
- Username is unique case-insensitively and is the login identifier.
- No email field is required.

### Campus selection
`POST /profile/campus` fields: `campus`, `next`.
- Valid codes are the 19 undergraduate colleges.
- `next` must be a safe relative path.
- Selection persists to `UserPreference.campus`.
- Locked accounts reject campus changes server-side.
- Dashboard, Discover, recommendations, and events filter to the selected campus.
- Direct access to other-campus clubs, events, RSVPs, and calendar routes is blocked for locked accounts.

### Password recovery
- `POST /auth/forgot-password` ? start recovery by username.
- `GET/POST /auth/recover/question` ? answer one randomly selected question.
- `POST /auth/recover/refresh` ? show a different question once.
- `GET/POST /auth/reset-password` ? set a new password after verification.
- `GET/POST /profile/security` ? configure or replace three recovery questions.
- Recovery session state is temporary; answers are never stored in the session.
- Recovery sessions expire after 10 minutes and allow at most 5 incorrect answers.

### Login
Fields: `username`, `password`, optional `remember`.

### Notification settings
Fields: `sms_opt_in`, `phone`, `calendar_email_opt_in`, `email`, `event_alerts`, `announcement_alerts`.
- Phone required and validated when SMS opt-in is enabled.
- Email required and validated when calendar email opt-in is enabled.
- Phone stored in E.164 format.
- Calendar email is event-only.

### Flyer upload
`multipart/form-data`: `club_id`, `file` (PNG/JPEG/WEBP/PDF, max 10 MB).

### Event
`title`, `description`, `start_at`, `end_at`, `location`, `category`. End must be after start. Officer event creation requires a `club_id` selected from clubs the user officiates.

### Club approval
- Clubs store `advisor_name`, `advisor_email`, and optional `advisor_department`.
- Non-admin submissions start with `approval_status = PENDING`.
- Admin-created clubs start with `approval_status = APPROVED`.
- Approve/deny sets `reviewed_at` and `reviewed_by_id`.
- Pending and denied clubs are excluded from Discover, recommendations, and public event listings.
- Approve/deny creates an in-app notification with `kind = club` for the club creator.

## Internal AI contracts

### OCR: `app.ai.ocr.extract_flyer(data, filename, tesseract_cmd=None)`

```json
{
  "fields": {
    "title": "string",
    "event_date": "YYYY-MM-DD",
    "start_time": "HH:MM",
    "end_time": "HH:MM",
    "location": "string",
    "category": "string",
    "campus": "string",
    "description": "string"
  },
  "confidence": {
    "title": 0.9, "date": 0.9, "start_time": 0.9, "end_time": 0.9,
    "location": 0.9, "category": 0.9, "description": 0.6, "ocr": 0.8
  },
  "warnings": ["low-confidence-field"],
  "raw_text": "string"
}
```

Raises `ExtractionError` for invalid files, unavailable OCR, or unreadable content.

### Recommendations: `app.ai.recommend.recommend_for_user(user, clubs, top_n)`

Returns `Recommendation` objects:
- `club`
- `score` (0–1)
- `percent` (5–99)
- `reasons`: list of human-readable explanations
- `factors`: `{Semantic match, Interest overlap, Schedule fit, Commitment fit, Club activity}`
- `schedule_label`, `schedule_reason`

### Schedule: `app.ai.schedule.evaluate_interval(start, end, windows)`

Returns status `FIT`, `PARTIAL`, `CONFLICT`, or `NOT_SET`, plus overlap/conflict minutes, score, and reason.

## Notification sender contract

```python
class SmsSender(Protocol):
    def send(self, notification) -> tuple[str, str]:
        """Return (status, provider_message_id)."""
```

- `SimulatedSmsSender`: returns `SIMULATED`, `sim-{id}`.
- `TwilioSmsSender`: enabled when `SMS_PROVIDER=twilio` and Twilio env vars are configured.

## Calendar formats

- JSON not used; Google Calendar is a URL redirect.
- ICS content type: `text/calendar; charset=utf-8`.
- ICS includes `VCALENDAR`, `VEVENT`, `UID`, `DTSTAMP`, `DTSTART`, `DTEND`, `SUMMARY`, `DESCRIPTION`, `LOCATION`, `URL`.
- Timezone: `America/New_York`.
