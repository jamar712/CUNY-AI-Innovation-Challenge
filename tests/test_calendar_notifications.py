from urllib.parse import parse_qs, urlparse

from sqlalchemy import select

from app.extensions import db
from app.models import Notification, NotificationPreference


def test_ics_download(member_client):
    response = member_client.get("/events/1/calendar.ics")
    assert response.status_code == 200
    assert "text/calendar" in response.content_type
    body = response.data.decode("utf-8")
    assert "BEGIN:VCALENDAR" in body
    assert "BEGIN:VEVENT" in body
    assert "SUMMARY:BMCC Welcome Club Mixer" in body
    assert "DTSTART" in body
    assert "DTEND" in body
    assert "END:VCALENDAR" in body


def test_google_calendar_url(member_client):
    response = member_client.get("/events/1/google-calendar")
    assert response.status_code == 302
    location = response.headers["Location"]
    parsed = urlparse(location)
    assert parsed.netloc == "calendar.google.com"
    query = parse_qs(parsed.query)
    assert query["action"] == ["TEMPLATE"]
    assert "BMCC Welcome Club Mixer" in query["text"][0]
    assert "/" in query["dates"][0]


def test_notification_settings_validation(member_client):
    response = member_client.post(
        "/notifications/settings",
        data={
            "sms_opt_in": "y",
            "phone": "not-a-phone",
            "calendar_email_opt_in": "y",
            "email": "not-an-email",
            "event_alerts": "y",
            "announcement_alerts": "y",
        },
    )
    assert response.status_code == 200
    assert b"valid mobile phone" in response.data or b"valid email" in response.data


def test_notification_settings_save(member_client, app):
    response = member_client.post(
        "/notifications/settings",
        data={
            "sms_opt_in": "y",
            "phone": "(212) 555-0199",
            "calendar_email_opt_in": "y",
            "email": "maya@example.com",
            "event_alerts": "y",
            "announcement_alerts": "y",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    with app.app_context():
        preference = db.session.scalar(
            select(NotificationPreference).where(NotificationPreference.user_id == 2)
        )
        assert preference.sms_opt_in is True
        assert preference.phone == "+12125550199"
        assert preference.calendar_email_opt_in is True
        assert preference.email == "maya@example.com"


def test_clear_all_notifications(member_client, app):
    with app.app_context():
        assert db.session.scalar(select(Notification).where(Notification.user_id == 2).limit(1))

    response = member_client.post("/notifications/clear-all", follow_redirects=True)
    assert response.status_code == 200
    assert b"All notifications cleared." in response.data

    with app.app_context():
        remaining = db.session.scalars(
            select(Notification).where(Notification.user_id == 2)
        ).all()
        assert remaining == []

    response = member_client.get("/notifications/")
    assert response.status_code == 200
    assert b"No notifications" in response.data

    response = member_client.get("/notifications/")
    assert response.status_code == 200
    assert b"No notifications" in response.data
    with app.app_context():
        assert db.session.scalars(select(Notification).where(Notification.user_id == 2)).all() == []


def test_read_all_keeps_history(member_client, app):
    with app.app_context():
        note = db.session.scalar(
            select(Notification)
            .where(Notification.user_id == 2)
            .order_by(Notification.created_at.desc())
        )
        title = note.title

    response = member_client.post("/notifications/read-all", follow_redirects=True)
    assert response.status_code == 200
    assert b"All notifications marked as read." in response.data

    with app.app_context():
        notes = db.session.scalars(
            select(Notification).where(Notification.user_id == 2)
        ).all()
        assert notes
        assert all(note.read_at is not None for note in notes)

    panel = member_client.get("/notifications/panel")
    assert panel.status_code == 200
    assert b"You're all caught up." in panel.data

    history = member_client.get("/notifications/")
    assert history.status_code == 200
    assert title.encode() in history.data
