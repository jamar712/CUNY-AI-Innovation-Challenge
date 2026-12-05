from __future__ import annotations

import json

from datetime import datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import select

from ..ai.schedule import evaluate_interval
from ..auth.decorators import get_club_or_404, require_officer
from ..events.calendar import calendar_links
from ..extensions import db
from ..forms import AddMemberForm, AnnouncementForm, ClubForm
from ..models import (
    CLUB_APPROVED,
    CLUB_PENDING,
    ROLE_MEMBER,
    ROLE_OFFICER,
    Announcement,
    Club,
    Membership,
    User,
)
from ..notifications.service import notify_announcement
from ..services import availability_windows, ensure_preferences
from ..utils import is_htmx


clubs_bp = Blueprint("clubs", __name__, url_prefix="/clubs")


def _campus_forbidden(club: Club) -> bool:
    preferences = current_user.preferences
    return bool(
        preferences
        and preferences.campus_locked
        and club.campus != preferences.campus
    )


def _club_detail_context(club: Club) -> dict:
    now = datetime.now()
    events = sorted(
        [event for event in club.events if event.end_at >= now],
        key=lambda event: event.start_at,
    )
    windows = availability_windows(current_user)
    event_fits = {event.id: evaluate_interval(event.start_at, event.end_at, windows) for event in events}
    membership = current_user.membership_for(club.id)
    return {
        "club": club,
        "events": events,
        "event_fits": event_fits,
        "membership": membership,
        "announcement_form": AnnouncementForm(),
        "member_form": AddMemberForm(),
        "calendar_links": {event.id: calendar_links(event) for event in events},
    }


@clubs_bp.get("/")
@login_required
def index():
    return redirect(url_for("main.discover"))


@clubs_bp.route("/create", methods=["GET", "POST"])
@login_required
def create():
    form = ClubForm()
    if request.method == "GET":
        preferred = ensure_preferences(current_user).campus
        valid_codes = {code for code, _ in form.campus.choices}
        form.campus.data = preferred if preferred in valid_codes else "BMCC"
    if form.validate_on_submit():
        preferences = ensure_preferences(current_user)
        campus = preferences.campus if preferences.campus_locked else form.campus.data
        club = Club(
            name=form.name.data.strip(),
            category=form.category.data,
            campus=campus,
            description=form.description.data.strip(),
            meeting_day=form.meeting_day.data,
            meeting_start=form.meeting_start.data,
            meeting_end=form.meeting_end.data,
            location=(form.location.data or "").strip(),
            contact_email=(form.contact_email.data or "").strip(),
            advisor_name=(form.advisor_name.data or "").strip(),
            advisor_email=(form.advisor_email.data or "").strip(),
            advisor_department=(form.advisor_department.data or "").strip(),
            accent=(form.accent.data or "#0b63f6").strip(),
            created_by_id=current_user.id,
            approval_status=CLUB_APPROVED if current_user.is_admin else CLUB_PENDING,
        )
        db.session.add(club)
        db.session.flush()
        db.session.add(Membership(user_id=current_user.id, club_id=club.id, role=ROLE_OFFICER))
        db.session.commit()
        if current_user.is_admin:
            flash(f"{club.name} was created and approved.", "success")
        else:
            flash(
                f"{club.name} was submitted for review. A CUNY administrator must approve it before it appears in Discover.",
                "success",
            )
        return redirect(url_for("clubs.detail", club_id=club.id))
    return render_template("clubs/form.html", form=form, club=None)


@clubs_bp.get("/<int:club_id>")
@login_required
def detail(club_id: int):
    club = get_club_or_404(club_id)
    if _campus_forbidden(club):
        abort(404)
    if not club.is_approved and not current_user.is_admin and not current_user.is_member_of(club.id):
        abort(404)
    context = _club_detail_context(club)
    context["officer_view"] = current_user.is_officer_of(club.id)
    return render_template("clubs/detail.html", **context)


@clubs_bp.route("/<int:club_id>/edit", methods=["GET", "POST"])
@login_required
def edit(club_id: int):
    club = require_officer(club_id)
    form = ClubForm(obj=club)
    if form.validate_on_submit():
        preferences = ensure_preferences(current_user)
        club.name = form.name.data.strip()
        club.category = form.category.data
        club.campus = preferences.campus if preferences.campus_locked else form.campus.data
        club.description = form.description.data.strip()
        club.meeting_day = form.meeting_day.data
        club.meeting_start = form.meeting_start.data
        club.meeting_end = form.meeting_end.data
        club.location = (form.location.data or "").strip()
        club.contact_email = (form.contact_email.data or "").strip()
        club.advisor_name = (form.advisor_name.data or "").strip()
        club.advisor_email = (form.advisor_email.data or "").strip()
        club.advisor_department = (form.advisor_department.data or "").strip()
        club.accent = (form.accent.data or "#0b63f6").strip()
        db.session.commit()
        flash("Club details updated.", "success")
        return redirect(url_for("clubs.detail", club_id=club.id))
    return render_template("clubs/form.html", form=form, club=club)


@clubs_bp.post("/<int:club_id>/delete")
@login_required
def delete(club_id: int):
    club = require_officer(club_id)
    name = club.name
    db.session.delete(club)
    db.session.commit()
    flash(f"{name} was deleted.", "info")
    return redirect(url_for("main.discover"))


@clubs_bp.post("/<int:club_id>/join")
@login_required
def join(club_id: int):
    club = get_club_or_404(club_id)
    if _campus_forbidden(club):
        abort(404)
    if current_user.membership_for(club.id):
        message, tone = "You are already a member of this club.", "info"
    else:
        db.session.add(Membership(user_id=current_user.id, club_id=club.id, role=ROLE_MEMBER))
        db.session.commit()
        message, tone = f"You joined {club.name}.", "success"
    if is_htmx():
        return (
            render_template("clubs/_membership.html", club=club),
            200,
            {"HX-Trigger": json.dumps({"toast": {"type": tone, "message": message}})},
        )
    flash(message, tone)
    return redirect(url_for("clubs.detail", club_id=club.id))


@clubs_bp.post("/<int:club_id>/leave")
@login_required
def leave(club_id: int):
    club = get_club_or_404(club_id)
    if _campus_forbidden(club):
        abort(404)
    membership = current_user.membership_for(club.id)
    if not membership:
        message, tone = "You are not a member of this club.", "info"
    elif membership.role == ROLE_OFFICER:
        message, tone = "Officers cannot leave a club while they are serving as an officer.", "error"
    else:
        db.session.delete(membership)
        db.session.commit()
        message, tone = f"You left {club.name}.", "info"
    if is_htmx():
        return (
            render_template("clubs/_membership.html", club=club),
            200,
            {"HX-Trigger": json.dumps({"toast": {"type": tone, "message": message}})},
        )
    flash(message, tone)
    return redirect(url_for("clubs.detail", club_id=club.id))


@clubs_bp.post("/<int:club_id>/members")
@login_required
def add_member(club_id: int):
    club = require_officer(club_id)
    form = AddMemberForm()
    if form.validate_on_submit():
        user = db.session.scalar(select(User).where(User.username_key == form.username.data.strip().lower()))
        if not user:
            flash("No user found with that username.", "error")
        elif user.membership_for(club.id):
            flash(f"{user.display_name} is already a member.", "info")
        else:
            db.session.add(Membership(user_id=user.id, club_id=club.id, role=ROLE_MEMBER))
            db.session.commit()
            flash(f"{user.display_name} was added to the club.", "success")
    else:
        for errors in form.errors.values():
            for error in errors:
                flash(error, "error")
    return redirect(url_for("clubs.detail", club_id=club.id))


@clubs_bp.post("/<int:club_id>/members/<int:membership_id>/remove")
@login_required
def remove_member(club_id: int, membership_id: int):
    club = require_officer(club_id)
    membership = db.session.get(Membership, membership_id)
    if not membership or membership.club_id != club.id:
        abort(404)
    if membership.role == ROLE_OFFICER and club.officer_count <= 1:
        flash("A club must have at least one officer.", "error")
    else:
        db.session.delete(membership)
        db.session.commit()
        flash("Member removed.", "info")
    return redirect(url_for("clubs.detail", club_id=club.id))


@clubs_bp.post("/<int:club_id>/members/<int:membership_id>/role")
@login_required
def change_role(club_id: int, membership_id: int):
    club = require_officer(club_id)
    membership = db.session.get(Membership, membership_id)
    if not membership or membership.club_id != club.id:
        abort(404)
    if membership.role == ROLE_OFFICER and club.officer_count <= 1:
        flash("A club must have at least one officer.", "error")
    else:
        membership.role = ROLE_MEMBER if membership.role == ROLE_OFFICER else ROLE_OFFICER
        db.session.commit()
        flash("Member role updated.", "success")
    return redirect(url_for("clubs.detail", club_id=club.id))


@clubs_bp.post("/<int:club_id>/announcements")
@login_required
def create_announcement(club_id: int):
    club = require_officer(club_id)
    form = AnnouncementForm()
    if form.validate_on_submit():
        announcement = Announcement(
            club_id=club.id,
            title=form.title.data.strip(),
            body=form.body.data.strip(),
            author_id=current_user.id,
        )
        db.session.add(announcement)
        db.session.commit()
        notify_announcement(announcement)
        db.session.commit()
        flash("Announcement posted and SMS alerts queued.", "success")
        return redirect(url_for("clubs.detail", club_id=club.id))
    for errors in form.errors.values():
        for error in errors:
            flash(error, "error")
    return render_template("clubs/detail.html", **_club_detail_context(club), officer_view=True)
