# Product Requirements Document

## Product

**CUNY ClubHub** — an AI-powered club management and event discovery platform for CUNY students, club members, and club officers.

## Problem

Club information is scattered across flyers, emails, and campus websites. Students miss relevant communities and events, while officers spend time manually promoting events and managing rosters.

## Users

| User | Needs |
|---|---|
| Student member | Discover relevant clubs, join, RSVP, manage schedule and notifications |
| Club officer | Manage club profile, roster, events, announcements, flyer extraction, analytics |
| Prospective student | Understand club opportunities and find communities |

## Goals

1. Surface relevant clubs with meaningful explanations and schedule compatibility.
2. Convert flyers into structured event drafts with local AI.
3. Make event information calendar-ready with one click.
4. Give officers simple engagement analytics.
5. Keep notifications reliable and opt-in, starting with SMS.

## Core features

### Accounts
- Unique username + password; no email required for login.
- Students select their CUNY college at registration and are locked to that campus.
- Three security questions provide password recovery without email or phone collection.
- Global CUNY Administrator role for club-request review.
- The selected CUNY college is stored on the user profile.
- Case-insensitive username uniqueness.
- Optional display name, phone, and calendar email.
- Per-club Member/Officer roles.

### Club governance
- Non-admin club submissions remain pending until approved by a CUNY administrator.
- Administrators see requester usernames in **Club requests** and can approve or deny.
- Approval/rejection sends an in-app notification to the creator.
- Administrators have a dedicated Administration-only workspace with Club requests and Approved clubs.
- Club creation collects a staff advisor name, email, and optional department.
- Pending and denied clubs stay hidden from Discover and recommendations.

### Account recovery
- Three predefined questions are configured at signup and can be replaced from Account security.
- Answers are case-insensitive and stored only as salted hashes.
- Users may answer one random question, with a one-time question refresh.
- Five failed attempts or a 10-minute expiry ends the recovery session.

### Discovery
- Carbon-aligned CUNY college picker with all 19 undergraduate colleges.
- Selected college persists and filters dashboard recommendations, Discover, and events.
- Search and filter by category/campus.
- Personalized match percentage and explanation factors.
- Schedule fit using actual availability time ranges.
- Join/leave instantly.

### Events
- Officers create events with validation.
- Members RSVP/un-RSVP.
- Google Calendar link and `.ics` download.
- Schedule-fit badge per event.

### Announcements
- Officers post updates.
- Members see announcements and optional SMS alerts.

### Notifications
- SMS primary, opt-in with phone validation.
- Optional calendar email for events only.
- Event alerts and announcement alerts toggles.
- Simulated outbox as default; Twilio-ready architecture.
- In-app notification center.

### AI flyer extraction
- Officer uploads image/PDF.
- Local OCR extracts title, date, start/end time, location, category, campus.
- Confidence scores highlight uncertain fields.
- Officer edits and publishes.

### Analytics
- Officer-only.
- Engagement score from membership, events, RSVPs, announcements.
- Category coverage.

## Non-functional requirements

- Responsive one-web-app UI for desktop and mobile.
- WCAG-conscious semantics and contrast.
- CSRF protection and server-side authorization.
- SQLite persistence with a clean seed/reset command.
- No hard dependency on external AI, SMS, or calendar credentials.
- Tests for core flows.

## Out of scope

- Real SMS/email delivery without provider credentials.
- Google OAuth / direct calendar insertion.
- Payment/ticketing, chat, QR check-in.
- Native mobile apps.
- CUNYfirst integration.

## Success measures

- Students can find and join a relevant club in under two minutes.
- Officers can turn a flyer into a published event in under three minutes.
- Every event has working calendar links.
- Recommendations display understandable reasons and score factors.
- Officer-only actions are blocked for members in tests.
