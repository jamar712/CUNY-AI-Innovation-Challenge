from sqlalchemy import select

from app.cuny import CUNY_CAMPUSES, UNDERGRADUATE_CAMPUS_CODES
from app.extensions import db
from app.models import Club, UserPreference
from app.seed_data.cuny_clubs import CUNY_CLUB_NAMES


BMCC_REQUIRED = {
    "Business and Entrepreneurship Club",
    "Economics, Equality and Environment Academic Club",
    "Anime Club",
}


def test_undergraduate_campus_seed_counts(app):
    assert len(UNDERGRADUATE_CAMPUS_CODES) == 19
    with app.app_context():
        for code in UNDERGRADUATE_CAMPUS_CODES:
            clubs = db.session.scalars(select(Club).where(Club.campus == code)).all()
            assert len(clubs) == 6, code
            assert len({club.name for club in clubs}) == 6, code
        bmcc_names = {club.name for club in db.session.scalars(select(Club).where(Club.campus == "BMCC"))}
        assert BMCC_REQUIRED <= bmcc_names
        assert len(CUNY_CLUB_NAMES["BMCC"]) == 6


def test_campus_picker_markup(member_client):
    response = member_client.get("/")
    assert response.status_code == 200
    assert b"data-campus-picker" in response.data
    assert b'aria-haspopup="listbox"' in response.data
    assert b"Select your CUNY college" in response.data
    assert b"All CUNY" in response.data
    assert b"Search colleges" in response.data


def test_campus_theme_follows_selection(member_client):
    response = member_client.get("/")
    assert response.status_code == 200
    assert b'data-campus="BMCC"' in response.data
    assert b'data-campus-code="BMCC"' in response.data

    member_client.post("/profile/campus", data={"campus": "CCNY", "next": "/"})
    response = member_client.get("/")
    assert response.status_code == 200
    assert b'data-campus="CCNY"' in response.data


def test_campus_selection_persists(member_client, app):
    response = member_client.post(
        "/profile/campus",
        data={"campus": "HUNTER", "next": "/discover"},
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/discover")
    with app.app_context():
        preference = db.session.scalar(select(UserPreference).where(UserPreference.user_id == 2))
        assert preference.campus == "HUNTER"


def test_invalid_campus_is_rejected(member_client, app):
    response = member_client.post(
        "/profile/campus",
        data={"campus": "NOT_A_COLLEGE", "next": "/discover"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    with app.app_context():
        preference = db.session.scalar(select(UserPreference).where(UserPreference.user_id == 2))
        assert preference.campus == "BMCC"


def test_campus_redirect_is_safe(member_client):
    response = member_client.post(
        "/profile/campus",
        data={"campus": "QUEENS", "next": "//evil.example"},
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert response.headers["Location"] == "/"


def test_discover_filters_to_selected_campus(member_client, app):
    member_client.post("/profile/campus", data={"campus": "HUNTER", "next": "/discover"})
    response = member_client.get("/discover")
    assert response.status_code == 200
    assert b"Girls Who Code" in response.data
    assert b"Business and Entrepreneurship Club" not in response.data
    assert b"Hunter College" in response.data


def test_all_cuny_shows_multiple_campuses(member_client):
    member_client.post("/profile/campus", data={"campus": "ALL", "next": "/discover"})
    response = member_client.get("/discover")
    assert response.status_code == 200
    assert b"Girls Who Code" in response.data
    assert b"Business and Entrepreneurship Club" in response.data


def test_events_filter_to_selected_campus(member_client, app):
    member_client.post("/profile/campus", data={"campus": "QUEENS", "next": "/events/"})
    response = member_client.get("/events/")
    assert response.status_code == 200
    assert b"Queens Club Fair" in response.data
    assert b"BMCC Welcome Club Mixer" not in response.data


def test_dashboard_filters_to_selected_campus(member_client):
    member_client.post("/profile/campus", data={"campus": "LEHMAN", "next": "/"})
    response = member_client.get("/")
    assert response.status_code == 200
    assert b"Lehman Club Fair" in response.data
    assert b"BMCC Welcome Club Mixer" not in response.data
    assert b"Lehman" in response.data


def test_recommendations_filter_to_selected_campus(member_client):
    member_client.post("/profile/campus", data={"campus": "MACAULAY", "next": "/recommendations"})
    response = member_client.get("/recommendations")
    assert response.status_code == 200
    assert b"Macaulay Business Club" in response.data
    assert b"Business and Entrepreneurship Club" not in response.data


def test_campus_codes_are_complete():
    assert "ALL" in CUNY_CAMPUSES
    assert "BMCC" in CUNY_CAMPUSES
    assert "YORK" in CUNY_CAMPUSES
    assert len(CUNY_CAMPUSES) == 20


def test_preferences_form_accepts_all_campus(member_client, app):
    member_client.post("/profile/campus", data={"campus": "ALL", "next": "/"})
    response = member_client.post(
        "/profile/preferences",
        data={
            "interests": "AI, Design",
            "free_text": "Creative technology",
            "commitment": "3",
            "meeting_style": "Either",
            "campus": "ALL",
        },
        follow_redirects=False,
    )
    assert response.status_code == 302
    with app.app_context():
        preference = db.session.scalar(select(UserPreference).where(UserPreference.user_id == 2))
        assert preference.campus == "ALL"
