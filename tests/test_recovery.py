from sqlalchemy import select

from app.extensions import db
from app.models import Club, User


def _register(client, username="recoveryuser", campus="HUNTER"):
    return client.post(
        "/auth/register",
        data={
            "display_name": "Recovery User",
            "username": username,
            "campus": campus,
            "password": "Password123!",
            "confirm_password": "Password123!",
            "question_1": "favorite_color",
            "answer_1": "Blue",
            "question_2": "favorite_book",
            "answer_2": "Blue",
            "question_3": "favorite_food",
            "answer_3": "Blue",
        },
        follow_redirects=False,
    )


def test_registration_locks_campus_and_blocks_other_campus(client, app):
    response = _register(client)
    assert response.status_code == 302
    with app.app_context():
        user = db.session.scalar(select(User).where(User.username_key == "recoveryuser"))
        assert user.preferences.campus == "HUNTER"
        assert user.preferences.campus_locked is True
        bmcc_club = db.session.scalar(select(Club).where(Club.campus == "BMCC"))
        hunter_club = db.session.scalar(select(Club).where(Club.campus == "HUNTER"))
        bmcc_club_id = bmcc_club.id
        hunter_club_id = hunter_club.id

    dashboard = client.get("/")
    assert b"campus-picker-locked" in dashboard.data
    assert b"data-campus-picker" not in dashboard.data

    response = client.post("/profile/campus", data={"campus": "BMCC", "next": "/"})
    assert response.status_code == 302
    client.post(
        "/profile/preferences",
        data={
            "interests": "Technology",
            "free_text": "",
            "commitment": "3",
            "meeting_style": "Either",
            "campus": "BMCC",
        },
    )
    with app.app_context():
        user = db.session.scalar(select(User).where(User.username_key == "recoveryuser"))
        assert user.preferences.campus == "HUNTER"

    assert client.get(f"/clubs/{bmcc_club_id}").status_code == 404
    assert client.get(f"/clubs/{hunter_club_id}").status_code == 200
    assert client.get("/events/1").status_code == 404


def test_password_recovery_is_case_insensitive(client, app):
    assert _register(client).status_code == 302
    client.post("/auth/logout")

    response = client.post("/auth/forgot-password", data={"username": "recoveryuser"})
    assert response.status_code == 302
    assert "/auth/recover/question" in response.headers["Location"]

    response = client.post("/auth/recover/question", data={"answer": "BLUE"})
    assert response.status_code == 302
    assert "/auth/reset-password" in response.headers["Location"]

    response = client.post(
        "/auth/reset-password",
        data={"password": "NewPassword123!", "confirm_password": "NewPassword123!"},
    )
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]

    assert client.post(
        "/auth/login", data={"username": "recoveryuser", "password": "Password123!"}
    ).status_code == 200
    assert client.post(
        "/auth/login", data={"username": "recoveryuser", "password": "NewPassword123!"}
    ).status_code == 302


def test_recovery_question_can_refresh_once(client):
    assert _register(client).status_code == 302
    client.post("/auth/logout")
    client.post("/auth/forgot-password", data={"username": "recoveryuser"})

    response = client.post("/auth/recover/refresh", follow_redirects=True)
    assert response.status_code == 200
    assert b"Show a different question" not in response.data


def test_existing_user_can_set_security_questions(member_client, app):
    response = member_client.post(
        "/profile/security",
        data={
            "question_1": "favorite_color",
            "answer_1": "Green",
            "question_2": "favorite_book",
            "answer_2": "Dune",
            "question_3": "favorite_food",
            "answer_3": "Pizza",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    with app.app_context():
        user = db.session.scalar(select(User).where(User.username_key == "member"))
        assert len(user.security_answers) == 3
        assert all("Green" not in answer.answer_hash for answer in user.security_answers)
