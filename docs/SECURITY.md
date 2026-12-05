# Security

## Authentication

- Flask-Login session authentication.
- Usernames are normalized to lowercase for uniqueness; passwords are hashed with Werkzeug’s password hashing (scrypt by default).
- No email is required for account creation or login.
- Students select a CUNY college at registration; new accounts are locked to that campus.
- Password recovery uses three predefined security questions. Answers are case-insensitive and stored only as salted hashes.
- Recovery sessions expire after 10 minutes and allow at most five incorrect answers.
- Login failures use a generic error message.
- Session cookie: `HttpOnly`, `SameSite=Lax`. Set `Secure` and a production secret in deployment.

## Authorization

- Every club officer action checks the current user’s `Membership.role` for that specific club.
- Decorators/helpers: `officer_required`, `require_officer`, `admin_required`.
- Administrators are restricted to the Administration workspace.
- Locked-campus accounts cannot access other-campus clubs/events or change their campus server-side.
- UI hiding is not sufficient; member requests receive `403` in tests.
- Club creators become the first officer.
- The last officer cannot be removed or demoted/leave the club.

## CSRF

- Flask-WTF CSRF protection is enabled globally.
- HTML forms include `csrf_token`.
- HTMX requests add `X-CSRFToken` from the page meta tag.
- Tests disable CSRF only in the isolated test config.

## Input validation

- WTForms validates usernames, passwords, email/phone when enabled, dates, times, event ranges, and club fields.
- Phone numbers are validated and normalized with `phonenumbers`.
- Calendar email is optional and validated only when enabled.
- HTTP requests are size-limited to 10 MB.

## Uploads / OCR

- Officer-only upload routes.
- Allowlist by extension and magic bytes (PNG, JPEG, WEBP, PDF).
- Random stored filenames; stored under `instance/uploads` (gitignored).
- OCR runs locally with a timeout-capable Tesseract invocation.
- No uploaded files are exposed publicly; preview requires ownership.
- Manual-entry fallback if extraction fails.

## Database

- SQLAlchemy parameterized queries.
- SQLite file outside version control.
- Demo seed command can reset local data.
- No secrets in seed data.

## Notifications

- Simulated delivery is the default; no external network calls.
- Twilio credentials are only read from environment variables.
- Notification content is limited/truncated; opt-in is required for SMS.
- Calendar links are generated locally; no OAuth tokens stored.

## Secrets

- `.env` is gitignored; `.env.example` documents variables.
- Do not commit API keys, Twilio credentials, or session secrets.
- Uploaded flyers, SQLite databases, and logs are excluded.

## Known limitations

- Simulated SMS/email shows records rather than sending messages.
- No rate limiting in the demo; add for a public deployment.
- Recovery has no email/phone fallback; users without configured questions must sign in and configure them.
- No rate limiting on public auth routes in the local demo.
- SQLite is not intended for high-concurrency production use.

## Checklist before deployment

- [ ] Set a strong `SECRET_KEY`
- [ ] Set `SESSION_COOKIE_SECURE=True`
- [ ] Run behind HTTPS
- [ ] Configure real SMS/SMTP only with environment credentials
- [ ] Add rate limiting and security headers
- [ ] Move to a production database if needed
- [ ] Review upload storage and malware scanning
