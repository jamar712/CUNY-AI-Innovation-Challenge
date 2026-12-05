# AI Agent Build Log

This log records the major AI-assisted implementation decisions for the challenge.

## Initial scaffold

- Created repository structure, documentation suite, CI, and launchers.
- The original scaffold used a Java Spring Boot + FastAPI + PostgreSQL + Carbon direction.
- Documentation covered product requirements, architecture, API contracts, responsible AI, user research, and demo planning.

## Replatform to Flask

Based on project requirements, the technical stack was replaced:

- Removed Java/Maven, Spring Boot, the separate FastAPI service, PostgreSQL references, and Carbon-specific implementation guidance.
- Added a single Flask application with blueprints, SQLAlchemy/SQLite, Flask-Login, Flask-WTF, and Jinja2/HTMX/custom CSS.
- Preserved and updated product/research documentation.

## Implemented features

- Username/password auth with no email requirement.
- Per-club Member/Officer roles and server-side officer authorization.
- Club discovery/search, membership, roster management, events, RSVPs, announcements.
- SMS-primary notification preferences, optional calendar email, simulated outbox, Twilio adapter.
- Google Calendar links and ICS downloads.
- Local Tesseract flyer extraction with confidence review.
- Local semantic recommendations with explanations and actual time-range schedule compatibility.
- Club health analytics.
- Responsive CUNY ClubHub UI matching the supplied references.
- pytest suite with 26 passing tests.

## Current status

The app runs locally with seeded demo data. External SMS/email/calendar APIs are intentionally optional; simulated delivery is the reliable default.

## Campus selection and Carbon alignment

- Added all 19 undergraduate CUNY colleges.
- Implemented a custom Carbon-aligned searchable dropdown in the topbar.
- Persisted campus selection to user preferences with an idempotent SQLite schema upgrade.
- Filtered the dashboard, Discover, recommendations, and events by selected campus.
- Seeded six clubs from the CUNY Student Organizations Directory for each undergraduate college.
- Added campus officer/member accounts, events, announcements, and supporting tests.

## Copy and grammar pass

- Corrected grammar, punctuation, and awkward phrasing across the UI and docs.
- Added pluralization for dynamic counts such as clubs, events, members, and availability windows.
- Rewrote AI recommendation reasons for natural language and proper acronym formatting.
- Normalized directory-sourced club display names while preserving source notes.
- Repaired documentation encoding and added copy/UTF-8 tests.

## Carbon Builder installation

- Installed Carbon Builder skill v1.3.1 project-scoped.
- Configured the hosted Carbon MCP server in `opencode.json`.
- Added usage, authentication, update, and verification documentation.
- IBMid OAuth remains a user-completed browser step.

## Carbon Web Components adoption

- Disabled the hosted Carbon MCP server and retained Carbon Builder as a manual static reference.
- Vendored Carbon Web Components and Carbon theme tokens from the public Carbon repository.
- Added IBM Plex Sans locally and Carbon skip-to-content.
- Migrated key buttons to Carbon Web Components and verified form/modal submission.
