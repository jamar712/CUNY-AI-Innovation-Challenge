from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from pathlib import Path

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    url_for,
)
from flask_login import current_user, login_required
from sqlalchemy import func, select
from werkzeug.utils import secure_filename

from .ai.ocr import ExtractionError, extract_flyer, validate_upload
from .auth.decorators import require_officer
from .extensions import db
from .forms import FlyerUploadForm, OfficerEventForm, ReviewExtractionForm
from .models import Club, Event, FlyerExtraction, Notification
from .notifications.service import notify_event


officer_bp = Blueprint("officer", __name__, url_prefix="/officer")


def officer_clubs():
    clubs = db.session.scalars(select(Club).order_by(Club.name)).all()
    return [club for club in clubs if current_user.is_officer_of(club.id)]


def _recent_extractions():
    return db.session.scalars(
        select(FlyerExtraction)
        .where(FlyerExtraction.user_id == current_user.id)
        .order_by(FlyerExtraction.created_at.desc())
        .limit(6)
    ).all()


@officer_bp.get("/tools")
@login_required
def tools():
    clubs = officer_clubs()
    if not clubs:
        abort(403)
    club_ids = [club.id for club in clubs]
    upcoming = sum(
        1
        for club in clubs
        for event in club.events
        if event.end_at >= datetime.now()
    )
    outbox_count = db.session.scalar(
        select(func.count(Notification.id)).where(
            Notification.club_id.in_(club_ids),
            Notification.channel.in_(["SMS", "CALENDAR_EMAIL"]),
        )
    )
    return render_template(
        "officer/tools.html",
        clubs=clubs,
        upcoming_count=upcoming,
        outbox_count=outbox_count or 0,
    )


@officer_bp.route("/events/new", methods=["GET", "POST"])
@login_required
def create_event():
    clubs = officer_clubs()
    if not clubs:
        abort(403)
    form = OfficerEventForm()
    form.club_id.choices = [(club.id, f"{club.name} · {club.campus_label}") for club in clubs]
    if request.method == "GET":
        form.club_id.data = clubs[0].id
        form.category.data = clubs[0].category
        start_at = datetime.now().replace(minute=0, second=0, microsecond=0) + timedelta(days=1, hours=18)
        form.start_at.data = start_at
        form.end_at.data = start_at + timedelta(hours=2)
    if form.validate_on_submit():
        club = db.session.get(Club, form.club_id.data)
        if not club or not current_user.is_officer_of(club.id):
            abort(403)
        event = Event(
            club_id=club.id,
            title=form.title.data.strip(),
            description=(form.description.data or "").strip(),
            start_at=form.start_at.data,
            end_at=form.end_at.data,
            location=(form.location.data or "").strip(),
            category=(form.category.data or club.category).strip(),
            created_by_id=current_user.id,
        )
        db.session.add(event)
        db.session.commit()
        notify_event(event)
        db.session.commit()
        flash(f"{event.title} is live. SMS and calendar notifications were queued.", "success")
        return redirect(url_for("events.detail", event_id=event.id))
    if request.method == "POST":
        for errors in form.errors.values():
            for error in errors:
                flash(error, "error")
        return render_template("officer/event_form.html", form=form, clubs=clubs), 422
    return render_template("officer/event_form.html", form=form, clubs=clubs)


@officer_bp.route("/flyers", methods=["GET", "POST"])
@login_required
def flyers():
    clubs = officer_clubs()
    if not clubs:
        abort(403)
    form = FlyerUploadForm()
    form.club_id.choices = [(club.id, club.name) for club in clubs]
    if form.validate_on_submit():
        club = db.session.get(Club, form.club_id.data)
        if not club or not current_user.is_officer_of(club.id):
            abort(403)
        upload = form.file.data
        data = upload.read()
        try:
            kind = validate_upload(upload.filename or "", data)
            fields = extract_flyer(
                data,
                upload.filename or "flyer",
                tesseract_cmd=current_app.config.get("TESSERACT_CMD"),
            )
        except ExtractionError as exc:
            flash(str(exc), "error")
            return render_template(
                "officer/flyers.html", form=form, clubs=clubs, extractions=_recent_extractions()
            ), 422
        suffix = "pdf" if kind == "pdf" else kind.replace("jpeg", "jpg")
        stored_name = f"{uuid.uuid4().hex}.{suffix}"
        upload_dir = Path(current_app.config["UPLOAD_FOLDER"])
        upload_dir.mkdir(parents=True, exist_ok=True)
        (upload_dir / stored_name).write_bytes(data)
        extraction = FlyerExtraction(
            user_id=current_user.id,
            club_id=club.id,
            filename=secure_filename(upload.filename or "flyer"),
            stored_path=str(upload_dir / stored_name),
            raw_text=fields["raw_text"],
            fields_json=fields["fields"],
            confidence_json=fields["confidence"],
            status="EXTRACTED",
        )
        db.session.add(extraction)
        db.session.commit()
        flash("Flyer processed. Review the extracted fields before publishing.", "success")
        return redirect(url_for("officer.review", extraction_id=extraction.id))
    return render_template(
        "officer/flyers.html", form=form, clubs=clubs, extractions=_recent_extractions()
    )


@officer_bp.route("/flyers/<int:extraction_id>", methods=["GET", "POST"])
@login_required
def review(extraction_id: int):
    extraction = db.session.get(FlyerExtraction, extraction_id)
    if not extraction or extraction.user_id != current_user.id:
        abort(404)
    club = require_officer(extraction.club_id)
    clubs = officer_clubs()
    fields = extraction.fields_json or {}
    form = ReviewExtractionForm()
    form.club_id.choices = [(item.id, item.name) for item in clubs]
    if request.method == "GET":
        form.club_id.data = extraction.club_id
        form.title.data = fields.get("title", "")
        form.description.data = fields.get("description", "")
        form.event_date.data = fields.get("event_date", "")
        form.start_time.data = fields.get("start_time", "18:00")
        form.end_time.data = fields.get("end_time", "20:00")
        form.location.data = fields.get("location", "")
        form.category.data = fields.get("category", club.category)
    if form.validate_on_submit():
        target_club = db.session.get(Club, form.club_id.data)
        if not target_club or not current_user.is_officer_of(target_club.id):
            abort(403)
        try:
            date_value = datetime.strptime(form.event_date.data, "%Y-%m-%d").date()
            start_value = datetime.strptime(form.start_time.data, "%H:%M").time()
            end_value = datetime.strptime(form.end_time.data, "%H:%M").time()
            if end_value <= start_value:
                raise ValueError("End time must be after start time.")
        except ValueError as exc:
            flash(str(exc) or "Enter a valid date and time range.", "error")
            return render_template(
                "officer/review.html", form=form, extraction=extraction, fields=fields, club=club
            ), 422
        event = Event(
            club_id=target_club.id,
            title=form.title.data.strip(),
            description=(form.description.data or "").strip(),
            start_at=datetime.combine(date_value, start_value),
            end_at=datetime.combine(date_value, end_value),
            location=(form.location.data or "").strip(),
            category=(form.category.data or target_club.category).strip(),
            created_by_id=current_user.id,
        )
        db.session.add(event)
        db.session.commit()
        notify_event(event)
        extraction.status = "PUBLISHED"
        db.session.commit()
        flash(
            f"{event.title} was published from your flyer. SMS and calendar records were queued.",
            "success",
        )
        return redirect(url_for("clubs.detail", club_id=target_club.id))
    if request.method == "POST":
        for errors in form.errors.values():
            for error in errors:
                flash(error, "error")
    return render_template(
        "officer/review.html",
        form=form,
        extraction=extraction,
        fields=fields,
        club=club,
    )


@officer_bp.get("/flyers/<int:extraction_id>/preview")
@login_required
def preview_flyer(extraction_id: int):
    extraction = db.session.get(FlyerExtraction, extraction_id)
    if not extraction or extraction.user_id != current_user.id:
        abort(404)
    path = Path(extraction.stored_path)
    if not path.exists():
        abort(404)
    mimetype = "application/pdf" if path.suffix.lower() == ".pdf" else None
    return send_file(path, mimetype=mimetype, as_attachment=False, download_name=extraction.filename)


@officer_bp.post("/flyers/<int:extraction_id>/discard")
@login_required
def discard_flyer(extraction_id: int):
    extraction = db.session.get(FlyerExtraction, extraction_id)
    if not extraction or extraction.user_id != current_user.id:
        abort(404)
    extraction.status = "DISCARDED"
    db.session.commit()
    flash("Flyer extraction discarded.", "info")
    return redirect(url_for("officer.flyers"))


@officer_bp.get("/outbox")
@login_required
def outbox():
    clubs = officer_clubs()
    if not clubs:
        abort(403)
    club_ids = [club.id for club in clubs]
    channel = request.args.get("channel", "all")
    statement = (
        select(Notification)
        .where(
            Notification.club_id.in_(club_ids),
            Notification.channel.in_(["SMS", "CALENDAR_EMAIL"]),
        )
        .order_by(Notification.created_at.desc())
    )
    if channel in {"SMS", "CALENDAR_EMAIL"}:
        statement = statement.where(Notification.channel == channel)
    notifications = db.session.scalars(statement).all()
    return render_template(
        "officer/outbox.html",
        notifications=notifications,
        clubs=clubs,
        selected_channel=channel,
    )
