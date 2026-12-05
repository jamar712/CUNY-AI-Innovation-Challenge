# Demo Script

**Duration:** about 5 minutes  
**URL:** `http://localhost:5000`

## Demo accounts

| Role | Username | Password |
|---|---|---|
| Administrator | `admin` | `Admin123!` |
| Officer | `officer` | `Officer123!` |
| Member | `member` | `Member123!` |

## 1. Sign in (30 seconds)

1. Open the login page.
2. Click the **member** demo account, then **Sign in**.
3. Point out the username/password model: no email address is required to sign in.

## 2. CUNY campus picker (30 seconds)

1. Click the **Campus** dropdown in the topbar.
2. Search for a college, for example **Hunter**, and select it.
3. Show how the dashboard and Discover filter to Hunter clubs.
4. Reopen the picker and choose a different college to show the dashboard update.
5. Reload the page to prove the selection persists.

## 3. Student dashboard (60 seconds)

- Welcome hero with interest pills and CUNY stats.
- **Recommended for You** cards show match percentages and reasons.
- **Upcoming Events** cards show a schedule-fit badge.
- Right rail shows quick actions and weekly schedule counts.

Talking point:
> Recommendations are computed locally with synonym-expanded TF-IDF, interest overlap, schedule compatibility, and commitment fit.

## 4. Discover and join (45 seconds)

1. Open **Discover**.
2. Search or filter by category/campus.
3. Click **Join** on a club. The card updates without a full page reload.
4. Open **My Clubs** to show the membership.

## 4b. Club approval (45 seconds)

1. Sign in as `member` and create a club from **Create Club**.
2. Point out the pending-approval notice and that the club is absent from Discover.
3. Sign in as `admin`; the account opens directly to the Administration-only workspace. Open **Club requests** and approve the club.
4. Open **Approved clubs** to show tracked campus, location, and staff advisor details.
4. Return to the member account and show the approval notification and the club now appearing in Discover.

## 5. RSVP and calendar (45 seconds)

1. Open **Events**.
2. RSVP to an event; the button changes to **Going**.
3. Click **Add to Calendar** to show the Google Calendar link.
4. Download the `.ics` file.
5. Point out the schedule-fit result (FIT/PARTIAL/CONFLICT) based on saved availability.

## 6. Notification settings (45 seconds)

1. Open **Notifications → Notification settings**.
2. Show **SMS notifications** as the primary channel with phone validation.
3. Show optional **Calendar email** as event-only.
4. Save. The page updates via HTMX.
5. Note that delivery is simulated by default and the outbox records each delivery.

## 7. Officer flow + AI flyer (90 seconds)

1. Sign out and sign in as `officer`.
2. Open **Officer Tools → Upload Flyer (AI)**.
3. Upload `tests/fixtures/sample_flyer.png` (or a PDF flyer).
4. Show the review page:
   - Pre-filled title, date, time, location, category.
   - Confidence chips.
   - Raw OCR text.
5. Correct a field if needed and **Publish event**.
6. Show the event on the club page.
7. Open **Outbox (Simulated)** to show SMS and calendar-email records.
8. Open **Analytics** for engagement health and category coverage.

## 8. Mobile view (20 seconds)

Resize to a phone width or open devtools device mode:
- Sidebar becomes a drawer.
- Bottom navigation appears.
- Cards stack and the hero shortens.
- Notifications, events, and clubs remain fully usable.

## Closing

> CUNY ClubHub is one responsive Flask application with local AI, role-based club management, calendar-ready events, and an SMS-first notification architecture that can swap in Twilio without changing the workflow.
