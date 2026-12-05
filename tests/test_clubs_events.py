from datetime import datetime, timedelta

from sqlalchemy import select

from app.extensions import db
from app.models import Club, Event, EventRsvp, Membership, Notification


def test_member_can_join_and_leave(member_client, app):
    with app.app_context():
        club = db.session.get(Club, 5)
        assert club is not None
    response = member_client.post("/clubs/5/join")
    assert response.status_code == 302
    with app.app_context():
        assert db.session.scalar(
            select(Membership).where(Membership.user_id == 2, Membership.club_id == 5)
        )
    response = member_client.post("/clubs/5/leave")
    assert response.status_code == 302
    with app.app_context():
        assert not db.session.scalar(
            select(Membership).where(Membership.user_id == 2, Membership.club_id == 5)
        )


def test_rsvp_toggle(member_client, app):
    response = member_client.post("/events/3/rsvp")
    assert response.status_code == 302
    with app.app_context():
        assert db.session.scalar(select(EventRsvp).where(EventRsvp.event_id == 3, EventRsvp.user_id == 2))
    member_client.post("/events/3/rsvp")
    with app.app_context():
        assert not db.session.scalar(select(EventRsvp).where(EventRsvp.event_id == 3, EventRsvp.user_id == 2))


def test_officer_creates_event_and_notifications(officer_client, app):
    start = (datetime.now() + timedelta(days=4)).strftime("%Y-%m-%dT18:00")
    end = (datetime.now() + timedelta(days=4)).strftime("%Y-%m-%dT20:00")
    response = officer_client.post(
        "/officer/events/new",
        data={
            "club_id": 1,
            "title": "Integration Test Event",
            "description": "Event created by the test suite.",
            "start_at": start,
            "end_at": end,
            "location": "N-402",
            "category": "Technology",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Integration Test Event" in response.data
    assert b"Printable flyer" in response.data
    with app.app_context():
        event = db.session.scalar(select(Event).where(Event.title == "Integration Test Event"))
        assert event is not None
        assert db.session.query(Notification).filter_by(event_id=event.id, channel="SMS").count() >= 1
        assert db.session.query(Notification).filter_by(event_id=event.id, channel="CALENDAR_EMAIL").count() >= 1


def test_officer_can_print_event_flyer(officer_client, app):
    response = officer_client.get("/events/1/flyer")
    assert response.status_code == 200
    assert b"BMCC Welcome Club Mixer" in response.data
    assert b"Print flyer" in response.data
    with app.app_context():
        assert db.session.get(Event, 1) is not None

    detail = officer_client.get("/events/1")
    assert b"Printable flyer" in detail.data


def test_member_cannot_print_event_flyer(member_client):
    response = member_client.get("/events/1/flyer")
    assert response.status_code == 403
    detail = member_client.get("/events/1")
    assert b"Printable flyer" not in detail.data


def test_officer_creates_announcement(officer_client, app):
    response = officer_client.post(
        "/clubs/1/announcements",
        data={"title": "Integration Announcement", "body": "A test announcement from the suite."},
        follow_redirects=True,
    )
    assert response.status_code == 200
    with app.app_context():
        assert db.session.query(Notification).filter_by(kind="announcement", channel="SMS").count() >= 1


def test_last_officer_cannot_leave(officer_client, app):
    with app.app_context():
        club = db.session.get(Club, 2)
        officer_membership = [m for m in club.memberships if m.user.username_key == "officer"][0]
        membership_id = officer_membership.id
    assert officer_client.post(f"/clubs/2/members/{membership_id}/remove").status_code in (302, 403)
    assert officer_client.post("/clubs/2/leave").status_code == 302
    with app.app_context():
        assert db.session.scalar(
            select(Membership).where(Membership.user_id == 1, Membership.club_id == 2)
        )
