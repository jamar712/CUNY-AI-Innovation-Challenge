from __future__ import annotations

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import or_, select

from .auth.decorators import admin_required
from .cuny import CUNY_CAMPUSES, UNDERGRADUATE_CAMPUS_CODES
from .extensions import db
from .models import CLUB_APPROVED, CLUB_DENIED, CLUB_PENDING, Club, utcnow
from .notifications.service import notify_club_decision


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.get("/")
@admin_required
def index():
    return redirect(url_for("admin.club_requests"))


@admin_bp.get("/club-requests")
@admin_required
def club_requests():
    clubs = db.session.scalars(
        select(Club)
        .where(Club.approval_status == CLUB_PENDING)
        .order_by(Club.created_at)
    ).all()
    return render_template("admin/club_requests.html", clubs=clubs)


@admin_bp.get("/approved-clubs")
@admin_required
def approved_clubs():
    query = (request.args.get("q") or "").strip()
    campus = (request.args.get("campus") or "").strip()
    statement = select(Club).where(Club.approval_status == CLUB_APPROVED)
    if query:
        pattern = f"%{query}%"
        statement = statement.where(
            or_(
                Club.name.ilike(pattern),
                Club.location.ilike(pattern),
                Club.advisor_name.ilike(pattern),
                Club.advisor_email.ilike(pattern),
            )
        )
    if campus:
        statement = statement.where(Club.campus == campus)
    clubs = db.session.scalars(statement.order_by(Club.name)).all()
    campus_options = [
        (code, CUNY_CAMPUSES[code]["short"]) for code in UNDERGRADUATE_CAMPUS_CODES
    ]
    return render_template(
        "admin/approved_clubs.html",
        clubs=clubs,
        query=query,
        selected_campus=campus,
        campus_options=campus_options,
    )


@admin_bp.post("/club-requests/<int:club_id>/approve")
@admin_required
def approve_club(club_id: int):
    club = db.session.get(Club, club_id)
    if not club or club.approval_status != CLUB_PENDING:
        abort(404)
    club.approval_status = CLUB_APPROVED
    club.reviewed_at = utcnow()
    club.reviewed_by_id = current_user.id
    notify_club_decision(club, approved=True)
    db.session.commit()
    flash(f"{club.name} approved.", "success")
    return redirect(url_for("admin.club_requests"))


@admin_bp.post("/club-requests/<int:club_id>/deny")
@admin_required
def deny_club(club_id: int):
    club = db.session.get(Club, club_id)
    if not club or club.approval_status != CLUB_PENDING:
        abort(404)
    club.approval_status = CLUB_DENIED
    club.reviewed_at = utcnow()
    club.reviewed_by_id = current_user.id
    notify_club_decision(club, approved=False)
    db.session.commit()
    flash(f"{club.name} denied.", "info")
    return redirect(url_for("admin.club_requests"))
