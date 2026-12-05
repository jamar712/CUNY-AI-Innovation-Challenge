from __future__ import annotations

from datetime import datetime, timedelta

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import select

from .ai.analytics import category_coverage, club_health
from .campus_images import CAMPUS_PHOTO_CREDITS
from .cuny import campus_full_name, campus_label, is_valid_campus, resolved_campus
from .extensions import db
from .auth.security_questions import set_security_answers
from .forms import AvailabilityForm, ProfilePreferencesForm, ProfileSecurityForm
from .models import AvailabilityWindow, Club, EventRsvp
from .services import (
    availability_windows,
    campus_club_ids,
    categories,
    event_fit,
    ensure_preferences,
    recommend,
    search_clubs,
    upcoming_events,
)
from .utils import is_htmx, safe_next_url


main_bp = Blueprint("main", __name__)


@main_bp.get("/")
@login_required
def dashboard():
    preferences = ensure_preferences(current_user)
    selected = resolved_campus(preferences.campus)
    campus_ids = campus_club_ids(selected)
    recommendations = recommend(current_user, top_n=3, campus=selected)
    upcoming = upcoming_events(campus_ids, limit=6)
    fits = {event.id: event_fit(event, current_user) for event in upcoming}
    my_events = upcoming_events(
        [club_id for club_id in current_user.member_club_ids if campus_ids is None or club_id in campus_ids],
        limit=4,
    )
    rsvp_count = sum(
        1
        for rsvp in current_user.rsvps
        if rsvp.event and rsvp.event.end_at >= datetime.now()
    )
    week_end = datetime.now() + timedelta(days=7)
    week_events = [
        event for event in upcoming_events(
            [club_id for club_id in current_user.member_club_ids if campus_ids is None or club_id in campus_ids]
        )
        if event.start_at <= week_end
    ]
    return render_template(
        "dashboard.html",
        recommendations=recommendations,
        upcoming_events=upcoming,
        event_fits=fits,
        my_events=my_events,
        rsvp_count=rsvp_count,
        week_event_count=len(week_events),
        preferences=preferences,
    )


@main_bp.get("/discover")
@login_required
def discover():
    preferences = ensure_preferences(current_user)
    query = request.args.get("q", "")
    category = request.args.get("category", "")
    campus = resolved_campus(preferences.campus)
    campus_filter = campus
    sort = request.args.get("sort", "match")
    only_mine = request.args.get("my") == "1"
    clubs = search_clubs(query, category, campus_filter, sort)
    if only_mine:
        clubs = [club for club in clubs if current_user.is_member_of(club.id)]
    recommendation_map = {
        item.club.id: item for item in recommend(current_user, top_n=250, campus=campus)
    }
    if sort == "match":
        clubs.sort(key=lambda club: recommendation_map.get(club.id).score if recommendation_map.get(club.id) else 0, reverse=True)
    if is_htmx():
        return render_template(
            "clubs/_grid.html",
            clubs=clubs,
            recommendation_map=recommendation_map,
        )
    return render_template(
        "discover.html",
        clubs=clubs,
        recommendation_map=recommendation_map,
        categories=categories(),
        selected_category=category,
        selected_campus=campus,
        query=query,
        sort=sort,
        only_mine=only_mine,
    )


@main_bp.get("/recommendations")
@login_required
def recommendations():
    preferences = ensure_preferences(current_user)
    results = recommend(current_user, top_n=8, campus=resolved_campus(preferences.campus))
    return render_template(
        "recommendations.html",
        recommendations=results,
        preferences=preferences,
    )


@main_bp.route("/profile/preferences", methods=["GET", "POST"])
@login_required
def preferences():
    preferences = ensure_preferences(current_user)
    form = ProfilePreferencesForm(obj=preferences)
    availability_form = AvailabilityForm()
    if form.validate_on_submit():
        preferences.interests = form.interests.data or ""
        preferences.free_text = form.free_text.data or ""
        preferences.commitment = form.commitment.data
        preferences.meeting_style = form.meeting_style.data
        if not preferences.campus_locked and is_valid_campus(form.campus.data):
            preferences.campus = form.campus.data
        db.session.commit()
        flash("Preferences saved. Your recommendations have been refreshed.", "success")
        return redirect(url_for("main.recommendations"))
    return render_template(
        "preferences.html",
        form=form,
        availability_form=availability_form,
        preferences=preferences,
    )


@main_bp.post("/profile/campus")
@login_required
def set_campus():
    preferences = ensure_preferences(current_user)
    if preferences.campus_locked:
        flash("Your CUNY college is locked to your registration campus.", "error")
        return redirect(safe_next_url(request.form.get("next")))
    campus = (request.form.get("campus") or "").strip()
    next_url = safe_next_url(request.form.get("next"))
    if not is_valid_campus(campus):
        flash("Choose a valid CUNY college.", "error")
        return redirect(next_url)
    preferences.campus = campus
    db.session.commit()
    flash(f"Campus changed to {campus_full_name(campus)}.", "success")
    return redirect(next_url)


@main_bp.route("/profile/security", methods=["GET", "POST"])
@login_required
def account_security():
    form = ProfileSecurityForm()
    if request.method == "GET":
        for index, answer in enumerate(current_user.security_answers, start=1):
            getattr(form, f"question_{index}").data = answer.question_key
    if form.validate_on_submit():
        set_security_answers(
            current_user,
            [form.question_1.data, form.question_2.data, form.question_3.data],
            [form.answer_1.data, form.answer_2.data, form.answer_3.data],
        )
        db.session.commit()
        flash("Your password recovery questions were updated.", "success")
        return redirect(url_for("main.preferences"))
    return render_template("security.html", form=form)


@main_bp.get("/credits")
@login_required
def credits():
    photos = [
        {
            "code": code,
            "label": campus_label(code),
            "full": campus_full_name(code),
            **photo,
        }
        for code, photo in CAMPUS_PHOTO_CREDITS.items()
    ]
    return render_template("credits.html", photos=photos)


@main_bp.post("/profile/availability")
@login_required
def add_availability():
    preferences = ensure_preferences(current_user)
    form = AvailabilityForm()
    if form.validate_on_submit():
        db.session.add(
            AvailabilityWindow(
                preference_id=preferences.id,
                day_of_week=form.day_of_week.data,
                start_time=form.start_time.data,
                end_time=form.end_time.data,
            )
        )
        db.session.commit()
        flash("Availability window added.", "success")
    else:
        for errors in form.errors.values():
            for error in errors:
                flash(error, "error")
    return redirect(url_for("main.preferences"))


@main_bp.post("/profile/availability/<int:window_id>/delete")
@login_required
def delete_availability(window_id: int):
    preferences = ensure_preferences(current_user)
    window = db.session.get(AvailabilityWindow, window_id)
    if window and window.preference_id == preferences.id:
        db.session.delete(window)
        db.session.commit()
        flash("Availability window removed.", "info")
    return redirect(url_for("main.preferences"))


@main_bp.get("/analytics")
@login_required
def analytics():
    officer_clubs = [
        club for club in db.session.scalars(select(Club).order_by(Club.name)).all()
        if current_user.is_officer_of(club.id)
    ]
    if not officer_clubs:
        abort(403)
    health = [club_health(club) for club in officer_clubs]
    coverage = category_coverage(officer_clubs)
    return render_template(
        "analytics.html",
        health=health,
        coverage=coverage,
    )
