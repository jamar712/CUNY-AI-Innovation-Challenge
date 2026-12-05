from sqlalchemy import select

from app.auth.security_questions import verify_answer
from app.extensions import db
from app.models import User


REGISTER_DATA = {
    "campus": "HUNTER",
    "question_1": "favorite_color",
    "answer_1": "Blue",
    "question_2": "favorite_book",
    "answer_2": "Dune",
    "question_3": "favorite_food",
    "answer_3": "Pizza",
}


def test_anonymous_redirected_to_login(client):
    response = client.get("/")
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_login_uses_bmcc_campus_photo(client):
    response = client.get("/auth/login")
    assert response.status_code == 200
    assert b"images/campuses/bmcc.jpg" in response.data
    assert b"campus-hero.svg" not in response.data
    assert b"Kidfly182" in response.data
    assert b"CC BY 4.0" in response.data
    assert b"Demo accounts" not in response.data
    assert b"data-fill-username" not in response.data


def test_login_uses_username_not_email(member_client):
    response = member_client.get("/")
    assert response.status_code == 200
    assert b"Welcome back" in response.data


def test_login_rejects_bad_password(client):
    response = client.post(
        "/auth/login", data={"username": "member", "password": "wrong"}
    )
    assert response.status_code == 200
    assert b"Invalid username or password" in response.data


def test_registration_has_no_email_field(client):
    response = client.get("/auth/register")
    assert response.status_code == 200
    assert b'name="email"' not in response.data


def test_registration_creates_member_account(client, app):
    response = client.post(
        "/auth/register",
        data={
            "display_name": "New Student",
            "username": "newstudent",
            "password": "Password123!",
            "confirm_password": "Password123!",
            **REGISTER_DATA,
        },
        follow_redirects=False,
    )
    assert response.status_code == 302
    with app.app_context():
        user = db.session.scalar(select(User).where(User.username_key == "newstudent"))
        assert user is not None
        assert user.display_name == "New Student"
        assert user.preferences is not None
        assert user.preferences.campus == "HUNTER"
        assert user.preferences.campus_locked is True
        assert len(user.security_answers) == 3
        assert all(answer.answer_hash != "Blue" for answer in user.security_answers)
        assert verify_answer(user.security_answers[0], "blue")
        assert user.notification_preference is not None


def test_duplicate_username_case_insensitive(client):
    response = client.post(
        "/auth/register",
        data={
            "display_name": "Copy",
            "username": "MEMBER",
            "password": "Password123!",
            "confirm_password": "Password123!",
            **REGISTER_DATA,
        },
    )
    assert response.status_code == 200
    assert b"already taken" in response.data


def test_short_password_rejected(client, app):
    response = client.post(
        "/auth/register",
        data={
            "display_name": "Short",
            "username": "shortpass",
            "password": "short",
            "confirm_password": "short",
            **REGISTER_DATA,
        },
    )
    assert response.status_code == 200
    with app.app_context():
        assert db.session.scalar(
            select(User).where(User.username_key == "shortpass")
        ) is None


def test_member_cannot_create_officer_content(member_client, app):
    assert member_client.get("/officer/events/new").status_code == 403
    assert member_client.post(
        "/officer/events/new",
        data={
            "club_id": 1,
            "title": "Nope",
            "start_at": "2026-12-20T18:00",
            "end_at": "2026-12-20T20:00",
        },
    ).status_code == 403
    with app.app_context():
        from app.models import Event

        assert db.session.scalar(select(Event).where(Event.title == "Nope")) is None
    assert member_client.post(
        "/clubs/1/announcements", data={"title": "Nope", "body": "No access"}
    ).status_code == 403
    assert member_client.get("/officer/tools").status_code == 403
    assert member_client.get("/analytics").status_code == 403


def test_officer_can_open_tools(officer_client):
    assert officer_client.get("/officer/tools").status_code == 200
    assert officer_client.get("/analytics").status_code == 200
