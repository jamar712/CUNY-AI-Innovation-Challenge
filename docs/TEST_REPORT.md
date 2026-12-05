# Test Report

## Current result

```powershell
.\.venv\Scripts\python.exe -m pytest -q
# 61 passed
```

Coverage run:

```powershell
.\.venv\Scripts\python.exe -m pytest -q --cov=app --cov-report=term-missing
```

## Test areas

| Area | Examples |
|---|---|
| Campus selection | 19 undergraduate campuses, 6 clubs each, picker markup, persistence, validation, safe redirects, campus filtering, selected-campus hero photo, photo credits, club logo overrides |
| Campus themes | 19 campus palettes, token completeness, WCAG contrast, sidebar tint, theme changes and fallback |
| Copy and grammar | Pluralization, normalized club names, readable AI reasons, UTF-8 file integrity |
| Authentication | Anonymous redirect, login/logout, bad password, registration without email, short password, duplicate username |
| Authorization | Member blocked from officer event/announcement/tools/analytics; officer access allowed; non-admins blocked from admin routes |
| Administration | Administration-only access, pending club requests, requester usernames, approve/deny, approvals list, locations, staff advisors, approval notifications, hidden pending clubs |
| Clubs | Join/leave, membership persistence, last-officer protection |
| Events | RSVP toggle, officer-only event creation, printable flyer, announcement creation |
| Notifications | Settings validation, E.164 normalization, read-all history, clear-all persistence, SMS/calendar records generated |
| Calendar | ICS structure, Google Calendar URL, timezone and encoded fields |
| AI | Fit/partial/conflict schedule windows, weekly fit, recommendation ranking/explanations, analytics, OCR field extraction |
| Flyer flow | Upload, extraction draft, review page, publish event, status transition |
| OCR | Sample flyer extraction and file-signature validation (Tesseract-dependent test) |

## Test structure

```
tests/
├── conftest.py                     app, client, member, officer fixtures
├── fixtures/sample_flyer.png       OCR/review fixture
├── test_auth_and_roles.py          auth, registration, RBAC
├── test_campus.py                  campus data, picker, persistence, filtering
├── test_clubs_events.py            memberships, events, announcements, RSVP
├── test_calendar_notifications.py  ICS, Google URL, settings, outbox behavior
└── test_ai.py                      schedule, recommendations, analytics, OCR, flyer flow
```

## Manual verification

- Demo login as `officer` and `member`.
- Campus picker: search, select Hunter, verify topbar/dashboard/Discover/events filter and Hunter hero photo; reload and confirm persistence.
- Photo credits page lists campus photos, authors, licenses, and Wikimedia Commons source links.
- Dashboard, discover, recommendations, events, notifications, preferences, officer tools, analytics.
- Officer creates an event/announcement; notifications generated.
- Member joins/leaves and RSVPs.
- Notification settings save; SMS is primary; calendar email is optional.
- ICS downloads and Google Calendar links open correctly.
- Flyer upload → OCR → review → publish.
- Desktop and mobile responsive layouts, including the mobile campus selector sheet.

## Known limitations

- SMS/email delivery is simulated by default. Twilio adapter is implemented but requires credentials.
- OCR accuracy varies with flyer layout; review form is mandatory.
- The OCR smoke test is skipped if Tesseract is not installed.
- No automated browser E2E suite yet; core behavior is covered through Flask test-client integration tests.
- The 114-club seed dataset makes tests slower but exercises campus filtering realistically.

## Recommended next tests

- Playwright flows for HTMX interactions, keyboard campus navigation, and mobile navigation.
- Twilio adapter with a mocked HTTP client.
- More OCR fixtures with stylized flyers.
- Cross-browser accessibility audit.
