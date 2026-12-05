from __future__ import annotations

import json
from datetime import datetime

from flask import Blueprint, Response, abort, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import select

from ..ai.schedule import evaluate_interval
from ..auth.decorators import require_officer
from ..campus_themes import campus_theme, theme_style
from ..extensions import db
from ..models import Club, Event, EventRsvp, Membership
from ..services import availability_windows, campus_club_ids, ensure_preferences
from ..utils import is_htmx
from .calendar import calendar_links, google_calendar_url, ics_bytes


events_bp = Blueprint("events", __name__, url_prefix="/events")


def _event_or_404(event_id: int) -> Event:
    event = db.session.get(Event, event_id)
    if not event:
        abort(404)
    return event


def _campus_forbidden(event: Event) -> bool:
    preferences = current_user.preferences
    return bool(
        preferences
        and preferences.campus_locked
        and event.club.campus != preferences.campus
    )


def _visible_events(scope: str = "upcoming", club_id: int | None = None):
    now = datetime.now()
    statement = select(Event).order_by(Event.start_at)
    if scope == "past":
        statement = statement.where(Event.end_at < now).order_by(Event.end_at.desc())
    else:
        statement = statement.where(Event.end_at >= now)
    if club_id:
        statement = statement.where(Event.club_id == club_id)
    events = list(db.session.scalars(statement).all())
    if scope == "mine":
        my_club_ids = set(current_user.member_club_ids)
        my_event_ids = {rsvp.event_id for rsvp in current_user.rsvps}
        events = [e for e in events if e.club_id in my_club_ids or e.id in my_event_ids]
    return events


@events_bp.get("/")
@login_required
def index():
    preferences = ensure_preferences(current_user)
    campus_ids = campus_club_ids(preferences.campus)
    scope = request.args.get("scope", "upcoming")
    club_id = request.args.get("club_id", type=int)
    events = _visible_events(scope, club_id)
    if campus_ids is not None:
        events = [event for event in events if event.club_id in campus_ids]
    fits = {
        event.id: evaluate_interval(event.start_at, event.end_at, availability_windows(current_user))
        for event in events
    }
    links = {event.id: calendar_links(event) for event in events}
    clubs = list(db.session.scalars(select(Club).order_by(Club.name)).all())
    if campus_ids is not None:
        clubs = [club for club in clubs if club.id in campus_ids]
    return render_template(
        "events/list.html",
        events=events,
        fits=fits,
        links=links,
        clubs=clubs,
        selected_club=club_id,
        scope=scope,
    )


@events_bp.get("/<int:event_id>")
@login_required
def detail(event_id: int):
    event = _event_or_404(event_id)
    if _campus_forbidden(event):
        abort(404)
    if not event.club.is_approved and not current_user.is_admin and not current_user.is_member_of(event.club.id):
        abort(404)
    fit = evaluate_interval(event.start_at, event.end_at, availability_windows(current_user))
    google_url, ics_url = calendar_links(event)
    return render_template(
        "events/detail.html",
        event=event,
        fit=fit,
        google_url=google_url,
        ics_url=ics_url,
        officer_view=current_user.is_officer_of(event.club_id),
    )


@events_bp.get("/<int:event_id>/flyer")
@login_required
def flyer(event_id: int):
    event = _event_or_404(event_id)
    if _campus_forbidden(event):
        abort(404)
    require_officer(event.club_id)
    flyer_theme = campus_theme(event.club.campus)
    return render_template(
        "events/flyer.html",
        event=event,
        flyer_theme=flyer_theme,
        flyer_style=theme_style(flyer_theme),
    )


@events_bp.post("/<int:event_id>/rsvp")
@login_required
def rsvp(event_id: int):
    event = _event_or_404(event_id)
    if _campus_forbidden(event):
        abort(404)
    existing = db.session.scalar(
        select(EventRsvp).where(EventRsvp.event_id == event.id, EventRsvp.user_id == current_user.id)
    )
    if existing:
        db.session.delete(existing)
        message = "Your RSVP was removed."
    else:
        db.session.add(EventRsvp(event_id=event.id, user_id=current_user.id))
        message = "You're going! The event was added to your schedule."
    db.session.commit()
    if is_htmx():
        return (
            render_template("events/_rsvp.html", event=event),
            200,
            {"HX-Trigger": json.dumps({"toast": {"type": "success", "message": message}})},
        )
    return redirect(request.referrer or url_for("events.index"))


@events_bp.get("/<int:event_id>/calendar.ics")
@login_required
def download_ics(event_id: int):
    event = _event_or_404(event_id)
    if _campus_forbidden(event):
        abort(404)
    data = ics_bytes(event)
    filename = f"clubhub-{event.id}.ics"
    return Response(
        data,
        content_type="text/calendar; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@events_bp.get("/<int:event_id>/google-calendar")
@login_required
def google_calendar(event_id: int):
    event = _event_or_404(event_id)
    if _campus_forbidden(event):
        abort(404)
    return redirect(google_calendar_url(event))
