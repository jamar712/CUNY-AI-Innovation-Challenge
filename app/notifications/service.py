from __future__ import annotations

from flask import current_app, url_for
from sqlalchemy import delete, func, select

from ..extensions import db
from ..models import (
    Notification,
    NotificationPreference,
    ROLE_OFFICER,
    utcnow,
)
from .senders import sms_sender_for


def ensure_notification_preferences(user) -> NotificationPreference:
    if user.notification_preference:
        return user.notification_preference
    preference = NotificationPreference(
        user_id=user.id,
        sms_opt_in=False,
        phone="",
        calendar_email_opt_in=False,
        email="",
    )
    db.session.add(preference)
    db.session.flush()
    user.notification_preference = preference
    return preference


def _create(
    user,
    club,
    kind: str,
    channel: str,
    title: str,
    body: str,
    event=None,
    google_url: str = "",
    ics_url: str = "",
) -> Notification:
    notification = Notification(
        user_id=user.id,
        club_id=club.id if club else None,
        event_id=event.id if event else None,
        kind=kind,
        channel=channel,
        title=title,
        body=body,
        status="SIMULATED",
        calendar_google_url=google_url,
        calendar_ics_url=ics_url,
    )
    db.session.add(notification)
    db.session.flush()
    return notification


def notify_event(event) -> int:
    from ..events.calendar import calendar_links

    club = event.club
    google_url, ics_url = calendar_links(event)
    sender = sms_sender_for(current_app.config)
    count = 0
    for membership in club.memberships:
        user = membership.user
        preference = ensure_notification_preferences(user)
        if not preference.event_alerts:
            continue
        title = f"New event: {event.title}"
        body = f"{club.name} · {event.date_label} · {event.time_label} · {event.location}"
        in_app = _create(user, club, "event", "IN_APP", title, body, event=event, google_url=google_url, ics_url=ics_url)
        count += 1
        if preference.sms_opt_in and preference.phone:
            sms = _create(user, club, "event", "SMS", title, body + " Reply STOP to opt out.", event=event)
            try:
                status, provider_id = sender.send(sms)
                sms.status = status
                sms.provider_message_id = provider_id
                sms.attempts = 1
            except Exception:
                sms.status = "FAILED"
                sms.attempts = 1
        if preference.calendar_email_opt_in and preference.email:
            email_body = (
                f"Add this event to Google Calendar: {google_url}\n"
                f"Download the .ics file: {ics_url}"
            )
            _create(
                user,
                club,
                "event",
                "CALENDAR_EMAIL",
                f"Calendar invitation: {event.title}",
                email_body,
                event=event,
                google_url=google_url,
                ics_url=ics_url,
            )
    return count


def notify_announcement(announcement) -> int:
    club = announcement.club
    sender = sms_sender_for(current_app.config)
    count = 0
    for membership in club.memberships:
        user = membership.user
        preference = ensure_notification_preferences(user)
        if not preference.announcement_alerts:
            continue
        title = f"New announcement: {announcement.title}"
        body = announcement.body[:320]
        _create(user, club, "announcement", "IN_APP", title, body)
        count += 1
        if preference.sms_opt_in and preference.phone:
            sms = _create(user, club, "announcement", "SMS", title, body)
            try:
                status, provider_id = sender.send(sms)
                sms.status = status
                sms.provider_message_id = provider_id
                sms.attempts = 1
            except Exception:
                sms.status = "FAILED"
                sms.attempts = 1
    return count


def notify_club_decision(club, approved: bool) -> None:
    creator = club.creator
    if not creator:
        return
    if approved:
        title = f"Club approved: {club.name}"
        body = f"{club.name} was approved and is now visible in Discover."
    else:
        title = f"Club not approved: {club.name}"
        body = f"{club.name} was reviewed and was not approved."
    _create(creator, club, "club", "IN_APP", title, body)


def unread_count(user) -> int:
    return db.session.scalar(
        select(func.count(Notification.id)).where(
            Notification.user_id == user.id, Notification.read_at.is_(None)
        )
    ) or 0


def mark_read(notification, user) -> None:
    if notification.user_id != user.id:
        return
    notification.read_at = utcnow()
    db.session.commit()


def mark_all_read(user) -> None:
    db.session.execute(
        Notification.__table__.update()
        .where(Notification.user_id == user.id, Notification.read_at.is_(None))
        .values(read_at=utcnow())
    )
    db.session.commit()


def clear_all_notifications(user) -> None:
    db.session.execute(delete(Notification).where(Notification.user_id == user.id))
    db.session.commit()
