from pathlib import Path

from PIL import Image
from sqlalchemy import select

from app.campus_images import CAMPUS_PHOTO_CREDITS
from app.cuny import CUNY_CAMPUSES, UNDERGRADUATE_CAMPUS_CODES
from app.extensions import db
from app.models import Club, UserPreference
from app.seed import CLUB_IMAGE_OVERRIDES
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


def test_seeded_clubs_have_no_emoji_values(app):
    with app.app_context():
        clubs = db.session.scalars(select(Club)).all()
        assert clubs
        assert all(not (club.emoji or "") for club in clubs)


def test_club_logo_overrides(app):
    assert len(CLUB_IMAGE_OVERRIDES) == 19
    with app.app_context():
        for (campus, name), image in CLUB_IMAGE_OVERRIDES.items():
            club = db.session.scalar(
                select(Club).where(Club.campus == campus, Club.name == name)
            )
            assert club is not None, f"{campus}: {name}"
            assert club.image == image
            assert (Path(app.root_path) / "static" / image).exists(), image


def test_campus_picker_markup(member_client):
    response = member_client.get("/")
    assert response.status_code == 200
    assert b"data-campus-picker" in response.data
    assert b'aria-haspopup="listbox"' in response.data
    assert b"Select your CUNY college" in response.data
    assert b"All CUNY" not in response.data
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
    assert "ALL" not in CUNY_CAMPUSES
    assert "BMCC" in CUNY_CAMPUSES
    assert "YORK" in CUNY_CAMPUSES
    assert len(CUNY_CAMPUSES) == 19


def test_all_campus_is_rejected(member_client, app):
    response = member_client.post(
        "/profile/campus",
        data={"campus": "ALL", "next": "/"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Choose a valid CUNY college." in response.data
    with app.app_context():
        preference = db.session.scalar(select(UserPreference).where(UserPreference.user_id == 2))
        assert preference.campus == "BMCC"


def test_dashboard_uses_selected_campus_photo(member_client):
    member_client.post("/profile/campus", data={"campus": "HUNTER", "next": "/"})
    response = member_client.get("/")
    assert response.status_code == 200
    assert b"images/campuses/hunter.jpg" in response.data
    assert b"images/campuses/bmcc.jpg" not in response.data

    member_client.post("/profile/campus", data={"campus": "LEHMAN", "next": "/"})
    response = member_client.get("/")
    assert response.status_code == 200
    assert b"images/campuses/lehman.jpg" in response.data
    assert b"images/campuses/hunter.jpg" not in response.data


def test_campus_photo_assets_are_landscape(app):
    photo_dir = Path(app.root_path) / "static" / "images" / "campuses"
    assert len(CAMPUS_PHOTO_CREDITS) == 19
    for code, photo in CAMPUS_PHOTO_CREDITS.items():
        path = photo_dir / photo["file"]
        assert path.exists(), code
        with Image.open(path) as image:
            assert image.width > image.height, code
            assert image.width >= 1200, code


def test_photo_credits_page(member_client):
    response = member_client.get("/credits")
    assert response.status_code == 200
    assert b"Photo credits" in response.data
    assert b"Wikimedia Commons" in response.data
    assert b"Tony Hisgett" in response.data
    assert b"Nkabouris" in response.data
    assert b"CC BY-SA 4.0" in response.data
