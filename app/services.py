from __future__ import annotations

from datetime import datetime
from typing import Iterable

from sqlalchemy import or_, select

from .ai.recommend import recommend_for_user
from .cuny import DEFAULT_CAMPUS, is_valid_campus
from .ai.schedule import evaluate_interval, evaluate_weekly
from .extensions import db
from .models import CLUB_APPROVED, Club, UserPreference


def ensure_preferences(user) -> UserPreference:
    if user.preferences:
        if not is_valid_campus(user.preferences.campus):
            user.preferences.campus = DEFAULT_CAMPUS
            db.session.commit()
        return user.preferences
    preference = UserPreference(
        user_id=user.id,
        interests="",
        free_text="",
        commitment=3,
        meeting_style="Either",
        timezone="America/New_York",
        campus=DEFAULT_CAMPUS,
    )
    db.session.add(preference)
    db.session.commit()
    user.preferences = preference
    return preference


def availability_windows(user) -> list:
    preferences = user.preferences
    return list(preferences.availability_windows) if preferences else []


def event_fit(event, user):
    return evaluate_interval(event.start_at, event.end_at, availability_windows(user))


def club_fit(club, user):
    return evaluate_weekly(club.meeting_day, club.meeting_start, club.meeting_end, availability_windows(user))


def upcoming_events(club_ids: Iterable[int] | None = None, limit: int | None = None):
    from .models import Event

    now = datetime.now()
    statement = select(Event).where(Event.end_at >= now).order_by(Event.start_at)
    if club_ids is not None:
        ids = list(club_ids)
        statement = statement.where(Event.club_id.in_(ids or [-1]))
    if limit:
        statement = statement.limit(limit)
    return db.session.scalars(statement).all()


def search_clubs(query: str = "", category: str = "", campus: str = "", sort: str = "match"):
    statement = select(Club).where(Club.approval_status == CLUB_APPROVED)
    query = (query or "").strip()
    category = (category or "").strip()
    campus = (campus or "").strip()
    if query:
        pattern = f"%{query}%"
        statement = statement.where(
            or_(
                Club.name.ilike(pattern),
                Club.description.ilike(pattern),
                Club.category.ilike(pattern),
                Club.campus.ilike(pattern),
            )
        )
    if category:
        statement = statement.where(Club.category == category)
    if campus:
        statement = statement.where(Club.campus == campus)
    clubs = list(db.session.scalars(statement).all())
    if sort == "name":
        clubs.sort(key=lambda club: club.name.lower())
    elif sort == "members":
        clubs.sort(key=lambda club: club.member_count, reverse=True)
    elif sort == "newest":
        clubs.sort(key=lambda club: club.created_at, reverse=True)
    return clubs


def campus_club_ids(campus: str | None):
    if not campus:
        return None
    return [
        club.id
        for club in db.session.scalars(
            select(Club).where(Club.campus == campus, Club.approval_status == CLUB_APPROVED)
        ).all()
    ]


def recommend(user, top_n: int = 6, campus: str | None = None):
    statement = select(Club).where(Club.approval_status == CLUB_APPROVED)
    if campus:
        statement = statement.where(Club.campus == campus)
    clubs = list(db.session.scalars(statement).all())
    return recommend_for_user(user, clubs, top_n=top_n)


def categories():
    return [
        "Technology",
        "AI/ML",
        "Business",
        "Arts",
        "Culture",
        "Health",
        "Service",
        "Sports",
        "Gaming",
        "Other",
    ]
