from __future__ import annotations

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import select

from ..extensions import db
from ..forms import NotificationSettingsForm
from ..models import Notification
from ..utils import is_htmx
from .service import (
    clear_all_notifications,
    ensure_notification_preferences,
    mark_all_read,
    mark_read,
)


notifications_bp = Blueprint("notifications", __name__, url_prefix="/notifications")


@notifications_bp.get("/")
@login_required
def index():
    kind = request.args.get("kind", "all")
    statement = select(Notification).where(Notification.user_id == current_user.id).order_by(
        Notification.created_at.desc()
    )
    if kind in {"event", "announcement"}:
        statement = statement.where(Notification.kind == kind)
    notifications = db.session.scalars(statement).all()
    return render_template(
        "notifications/list.html",
        notifications=notifications,
        selected_kind=kind,
    )


@notifications_bp.get("/panel")
@login_required
def panel():
    notifications = db.session.scalars(
        select(Notification)
        .where(Notification.user_id == current_user.id, Notification.read_at.is_(None))
        .order_by(Notification.created_at.desc())
        .limit(6)
    ).all()
    return render_template("notifications/_panel.html", notifications=notifications)


@notifications_bp.post("/<int:notification_id>/read")
@login_required
def read(notification_id: int):
    notification = db.session.get(Notification, notification_id)
    if notification and notification.user_id == current_user.id:
        mark_read(notification, current_user)
    if is_htmx():
        notifications = db.session.scalars(
            select(Notification)
            .where(Notification.user_id == current_user.id, Notification.read_at.is_(None))
            .order_by(Notification.created_at.desc())
            .limit(6)
        ).all()
        return render_template("notifications/_panel.html", notifications=notifications)
    return redirect(url_for("notifications.index"))


@notifications_bp.post("/read-all")
@login_required
def read_all():
    mark_all_read(current_user)
    if is_htmx():
        return render_template("notifications/_panel.html", notifications=[])
    flash("All notifications marked as read.", "success")
    return redirect(url_for("notifications.index"))


@notifications_bp.post("/clear-all")
@login_required
def clear_all():
    clear_all_notifications(current_user)
    if is_htmx():
        return render_template("notifications/_panel.html", notifications=[])
    flash("All notifications cleared.", "success")
    return redirect(url_for("notifications.index"))


@notifications_bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    preference = ensure_notification_preferences(current_user)
    form = NotificationSettingsForm(obj=preference)
    if form.validate_on_submit():
        preference.sms_opt_in = form.sms_opt_in.data
        preference.phone = getattr(form, "_normalized_phone", "") or (form.phone.data or "").strip()
        preference.calendar_email_opt_in = form.calendar_email_opt_in.data
        preference.email = (form.email.data or "").strip()
        preference.event_alerts = form.event_alerts.data
        preference.announcement_alerts = form.announcement_alerts.data
        db.session.commit()
        if is_htmx():
            return (
                render_template("notifications/_settings_form.html", form=form, preference=preference),
                200,
                {"HX-Trigger": '{"toast": {"type": "success", "message": "Notification settings saved."}}'},
            )
        flash("Notification settings saved.", "success")
        return redirect(url_for("notifications.settings"))
    if request.method == "POST":
        for errors in form.errors.values():
            for error in errors:
                flash(error, "error")
        if is_htmx():
            return render_template("notifications/_settings_form.html", form=form, preference=preference), 422
    return render_template("notifications/settings.html", form=form, preference=preference)
