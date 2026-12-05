from sqlalchemy import select

from app.extensions import db
from app.models import CLUB_APPROVED, CLUB_DENIED, CLUB_PENDING, Club, Notification, User


def _club_payload(name: str) -> dict:
    return {
        "name": name,
        "category": "Technology",
        "campus": "BMCC",
        "description": "A student organization created by the test suite for approval testing.",
        "meeting_day": "2",
        "meeting_start": "18:00",
        "meeting_end": "20:00",
        "location": "Room 101",
        "contact_email": "club@example.com",
        "advisor_name": "Dr. Ada Lovelace",
        "advisor_email": "ada@cuny.edu",
        "advisor_department": "Computer Science",
        "accent": "#0058A4",
    }


def _create_pending_club(member_client, name: str):
    response = member_client.post("/clubs/create", data=_club_payload(name), follow_redirects=True)
    assert response.status_code == 200
    assert b"submitted for review" in response.data
    return response


def test_non_admins_cannot_access_admin_features(member_client, officer_client):
    assert member_client.get("/admin/club-requests").status_code == 403
    assert officer_client.get("/admin/club-requests").status_code == 403
    assert member_client.get("/admin/approved-clubs").status_code == 403
    assert officer_client.get("/admin/approved-clubs").status_code == 403
    assert member_client.post("/admin/club-requests/1/approve").status_code == 403
    assert officer_client.post("/admin/club-requests/1/deny").status_code == 403

    assert b"Club Requests" not in member_client.get("/").data
    assert b"Club Requests" not in officer_client.get("/").data


def test_club_form_collects_staff_advisor(member_client):
    response = member_client.get("/clubs/create")
    assert response.status_code == 200
    assert b"Staff advisor" in response.data
    assert b'name="advisor_name"' in response.data
    assert b'name="advisor_email"' in response.data
    assert b'name="advisor_department"' in response.data


def test_non_admin_club_is_pending_and_hidden_from_discover(member_client, app):
    _create_pending_club(member_client, "Pending Robotics Club")
    with app.app_context():
        club = db.session.scalar(select(Club).where(Club.name == "Pending Robotics Club"))
        assert club.approval_status == CLUB_PENDING
        assert club.creator.username == "member"

    response = member_client.get("/discover")
    assert b"Pending Robotics Club" not in response.data


def test_admin_can_approve_club_and_creator_is_notified(member_client, admin_client, app):
    _create_pending_club(member_client, "Approvable Robotics Club")
    with app.app_context():
        club = db.session.scalar(select(Club).where(Club.name == "Approvable Robotics Club"))
        club_id = club.id
        creator_id = club.created_by_id

    response = admin_client.get("/admin/club-requests")
    assert response.status_code == 200
    assert b"Approvable Robotics Club" in response.data
    assert b"member" in response.data
    assert b"Dr. Ada Lovelace" in response.data
    assert b"ada@cuny.edu" in response.data
    assert b"Room 101" in response.data

    response = admin_client.post(
        f"/admin/club-requests/{club_id}/approve", follow_redirects=True
    )
    assert response.status_code == 200
    assert b"approved" in response.data

    with app.app_context():
        club = db.session.get(Club, club_id)
        assert club.approval_status == CLUB_APPROVED
        assert club.reviewer.username_key == "admin"
        note = db.session.scalar(
            select(Notification).where(
                Notification.user_id == creator_id,
                Notification.kind == "club",
                Notification.title == "Club approved: Approvable Robotics Club",
            )
        )
        assert note is not None

    approved = admin_client.get("/admin/approved-clubs")
    assert approved.status_code == 200
    assert b"Approvable Robotics Club" in approved.data
    assert b"Dr. Ada Lovelace" in approved.data
    assert b"ada@cuny.edu" in approved.data
    assert b"Room 101" in approved.data

    assert b"Approvable Robotics Club" in member_client.get("/discover").data
    assert b"Club approved: Approvable Robotics Club" in member_client.get("/notifications/").data


def test_admin_can_deny_club_and_creator_is_notified(member_client, admin_client, app):
    _create_pending_club(member_client, "Denied Robotics Club")
    with app.app_context():
        club = db.session.scalar(select(Club).where(Club.name == "Denied Robotics Club"))
        club_id = club.id
        creator_id = club.created_by_id

    response = admin_client.post(
        f"/admin/club-requests/{club_id}/deny", follow_redirects=True
    )
    assert response.status_code == 200
    assert b"denied" in response.data

    with app.app_context():
        club = db.session.get(Club, club_id)
        assert club.approval_status == CLUB_DENIED
        note = db.session.scalar(
            select(Notification).where(
                Notification.user_id == creator_id,
                Notification.kind == "club",
                Notification.title == "Club not approved: Denied Robotics Club",
            )
        )
        assert note is not None

    assert b"Denied Robotics Club" not in member_client.get("/discover").data
    assert b"Club not approved: Denied Robotics Club" in member_client.get("/notifications/").data


def test_admin_is_restricted_to_administration(admin_client):
    for path in ("/", "/discover", "/events/", "/notifications/", "/clubs/create"):
        response = admin_client.get(path)
        assert response.status_code == 302
        assert "/admin/club-requests" in response.headers["Location"]

    assert admin_client.get("/admin/club-requests").status_code == 200
    assert admin_client.get("/admin/approved-clubs").status_code == 200


def test_admin_account_is_seeded(app):
    with app.app_context():
        admin = db.session.scalar(select(User).where(User.username_key == "admin"))
        assert admin is not None
        assert admin.is_admin is True
