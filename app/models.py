from __future__ import annotations

from datetime import UTC, datetime, time
from typing import Optional

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db, login_manager
from .utils import day_label, format_date, format_time


ROLE_MEMBER = "MEMBER"
ROLE_OFFICER = "OFFICER"

CLUB_PENDING = "PENDING"
CLUB_APPROVED = "APPROVED"
CLUB_DENIED = "DENIED"


def utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class User(UserMixin, TimestampMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(32), nullable=False)
    username_key = db.Column(db.String(32), unique=True, nullable=False, index=True)
    display_name = db.Column(db.String(80), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False, index=True)

    preferences = db.relationship(
        "UserPreference", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    notification_preference = db.relationship(
        "NotificationPreference",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    memberships = db.relationship(
        "Membership", back_populates="user", cascade="all, delete-orphan", lazy="selectin"
    )
    security_answers = db.relationship(
        "SecurityAnswer",
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="SecurityAnswer.position",
        lazy="selectin",
    )
    rsvps = db.relationship(
        "EventRsvp", back_populates="user", cascade="all, delete-orphan", lazy="selectin"
    )

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def initials(self) -> str:
        parts = [p for p in self.display_name.split() if p]
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        return (self.display_name[:2] or self.username[:2]).upper()

    def membership_for(self, club_id: int) -> Optional["Membership"]:
        return next((m for m in self.memberships if m.club_id == club_id), None)

    def is_member_of(self, club_id: int) -> bool:
        return self.membership_for(club_id) is not None

    def is_officer_of(self, club_id: int) -> bool:
        membership = self.membership_for(club_id)
        return bool(membership and membership.role == ROLE_OFFICER)

    @property
    def officer_club_ids(self) -> list[int]:
        return [m.club_id for m in self.memberships if m.role == ROLE_OFFICER]

    @property
    def member_club_ids(self) -> list[int]:
        return [m.club_id for m in self.memberships]

    def __repr__(self) -> str:
        return f"<User {self.username}>"


@login_manager.user_loader
def load_user(user_id: str) -> Optional[User]:
    return db.session.get(User, int(user_id))


class UserPreference(db.Model):
    __tablename__ = "user_preferences"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    interests = db.Column(db.String(500), default="", nullable=False)
    free_text = db.Column(db.Text, default="", nullable=False)
    commitment = db.Column(db.Integer, default=3, nullable=False)
    meeting_style = db.Column(db.String(40), default="Either", nullable=False)
    timezone = db.Column(db.String(64), default="America/New_York", nullable=False)
    campus = db.Column(db.String(80), default="BMCC", nullable=False, index=True)
    campus_locked = db.Column(db.Boolean, default=False, nullable=False)

    user = db.relationship("User", back_populates="preferences")
    availability_windows = db.relationship(
        "AvailabilityWindow",
        back_populates="preference",
        cascade="all, delete-orphan",
        order_by="AvailabilityWindow.day_of_week",
    )

    @property
    def interest_list(self) -> list[str]:
        return [item.strip() for item in self.interests.split(",") if item.strip()]

    @property
    def campus_label(self) -> str:
        from .cuny import campus_label

        return campus_label(self.campus, "BMCC")

    @property
    def campus_full_name(self) -> str:
        from .cuny import campus_full_name

        return campus_full_name(self.campus, "Borough of Manhattan Community College")


class SecurityAnswer(db.Model):
    __tablename__ = "security_answers"
    __table_args__ = (db.UniqueConstraint("user_id", "position", name="uq_security_user_position"),)

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    position = db.Column(db.Integer, nullable=False)
    question_key = db.Column(db.String(64), nullable=False)
    answer_hash = db.Column(db.String(255), nullable=False)

    user = db.relationship("User", back_populates="security_answers")


class AvailabilityWindow(db.Model):
    __tablename__ = "availability_windows"

    id = db.Column(db.Integer, primary_key=True)
    preference_id = db.Column(
        db.Integer, db.ForeignKey("user_preferences.id"), nullable=False, index=True
    )
    day_of_week = db.Column(db.Integer, nullable=False)  # Monday = 0
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)

    preference = db.relationship("UserPreference", back_populates="availability_windows")

    @property
    def day_name(self) -> str:
        return ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][
            self.day_of_week
        ]


class Club(TimestampMixin, db.Model):
    __tablename__ = "clubs"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(60), nullable=False, index=True)
    campus = db.Column(db.String(80), default="BMCC", nullable=False, index=True)
    description = db.Column(db.Text, nullable=False)
    meeting_day = db.Column(db.Integer, default=2, nullable=False)
    meeting_start = db.Column(db.Time, default=time(18, 0), nullable=False)
    meeting_end = db.Column(db.Time, default=time(20, 0), nullable=False)
    location = db.Column(db.String(160), default="", nullable=False)
    contact_email = db.Column(db.String(160), default="", nullable=False)
    advisor_name = db.Column(db.String(120), default="", nullable=False)
    advisor_email = db.Column(db.String(160), default="", nullable=False)
    advisor_department = db.Column(db.String(120), default="", nullable=False)
    emoji = db.Column(db.String(16), default="", nullable=False)
    accent = db.Column(db.String(16), default="#0b63f6", nullable=False)
    image = db.Column(db.String(160), default="", nullable=False)
    created_by_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    approval_status = db.Column(db.String(16), default=CLUB_APPROVED, nullable=False, index=True)
    reviewed_at = db.Column(db.DateTime, nullable=True)
    reviewed_by_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)

    creator = db.relationship("User", foreign_keys=[created_by_id])
    reviewer = db.relationship("User", foreign_keys=[reviewed_by_id])

    memberships = db.relationship(
        "Membership", back_populates="club", cascade="all, delete-orphan", lazy="selectin"
    )
    events = db.relationship(
        "Event", back_populates="club", cascade="all, delete-orphan", lazy="selectin"
    )
    announcements = db.relationship(
        "Announcement",
        back_populates="club",
        cascade="all, delete-orphan",
        order_by="Announcement.created_at.desc()",
        lazy="selectin",
    )

    @property
    def is_approved(self) -> bool:
        return self.approval_status == CLUB_APPROVED

    @property
    def is_pending(self) -> bool:
        return self.approval_status == CLUB_PENDING

    @property
    def is_denied(self) -> bool:
        return self.approval_status == CLUB_DENIED

    @property
    def member_count(self) -> int:
        return len(self.memberships)

    @property
    def officer_count(self) -> int:
        return sum(1 for m in self.memberships if m.role == ROLE_OFFICER)

    @property
    def officers(self) -> list["Membership"]:
        return [m for m in self.memberships if m.role == ROLE_OFFICER]

    @property
    def campus_label(self) -> str:
        from .cuny import campus_label

        return campus_label(self.campus, self.campus or "BMCC")

    @property
    def campus_full_name(self) -> str:
        from .cuny import campus_full_name

        return campus_full_name(self.campus, self.campus or "CUNY")

    @property
    def meeting_label(self) -> str:
        return f"{day_label(self.meeting_day, short=True)} {format_time(self.meeting_start)}–{format_time(self.meeting_end)}"

    def next_event(self, now: Optional[datetime] = None) -> Optional["Event"]:
        now = now or datetime.now()
        future = sorted(
            [event for event in self.events if event.end_at >= now],
            key=lambda event: event.start_at,
        )
        return future[0] if future else None

    def __repr__(self) -> str:
        return f"<Club {self.name}>"


class Membership(db.Model):
    __tablename__ = "memberships"
    __table_args__ = (db.UniqueConstraint("user_id", "club_id", name="uq_membership_user_club"),)

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    club_id = db.Column(db.Integer, db.ForeignKey("clubs.id"), nullable=False, index=True)
    role = db.Column(db.String(16), default=ROLE_MEMBER, nullable=False)
    joined_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    user = db.relationship("User", back_populates="memberships")
    club = db.relationship("Club", back_populates="memberships")

    @property
    def is_officer(self) -> bool:
        return self.role == ROLE_OFFICER


class Event(TimestampMixin, db.Model):
    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)
    club_id = db.Column(db.Integer, db.ForeignKey("clubs.id"), nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, default="", nullable=False)
    start_at = db.Column(db.DateTime, nullable=False, index=True)
    end_at = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(160), default="", nullable=False)
    category = db.Column(db.String(60), default="", nullable=False)
    created_by_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)

    club = db.relationship("Club", back_populates="events")
    rsvps = db.relationship(
        "EventRsvp", back_populates="event", cascade="all, delete-orphan", lazy="selectin"
    )

    @property
    def rsvp_count(self) -> int:
        return len(self.rsvps)

    def is_going(self, user: User) -> bool:
        return any(rsvp.user_id == user.id for rsvp in self.rsvps)

    @property
    def is_upcoming(self) -> bool:
        return self.end_at >= datetime.now()

    @property
    def date_label(self) -> str:
        return format_date(self.start_at)

    @property
    def time_label(self) -> str:
        return f"{format_time(self.start_at.time())} – {format_time(self.end_at.time())}"


class EventRsvp(db.Model):
    __tablename__ = "event_rsvps"
    __table_args__ = (db.UniqueConstraint("event_id", "user_id", name="uq_rsvp_event_user"),)

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    event = db.relationship("Event", back_populates="rsvps")
    user = db.relationship("User", back_populates="rsvps")


class Announcement(TimestampMixin, db.Model):
    __tablename__ = "announcements"

    id = db.Column(db.Integer, primary_key=True)
    club_id = db.Column(db.Integer, db.ForeignKey("clubs.id"), nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    body = db.Column(db.Text, nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)

    club = db.relationship("Club", back_populates="announcements")
    author = db.relationship("User")


class NotificationPreference(db.Model):
    __tablename__ = "notification_preferences"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    sms_opt_in = db.Column(db.Boolean, default=True, nullable=False)
    phone = db.Column(db.String(32), default="", nullable=False)
    calendar_email_opt_in = db.Column(db.Boolean, default=False, nullable=False)
    email = db.Column(db.String(160), default="", nullable=False)
    event_alerts = db.Column(db.Boolean, default=True, nullable=False)
    announcement_alerts = db.Column(db.Boolean, default=True, nullable=False)

    user = db.relationship("User", back_populates="notification_preference")


class Notification(TimestampMixin, db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    club_id = db.Column(db.Integer, db.ForeignKey("clubs.id"), nullable=True, index=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=True, index=True)
    kind = db.Column(db.String(24), nullable=False)  # event / announcement
    channel = db.Column(db.String(24), nullable=False)  # SMS / CALENDAR_EMAIL / IN_APP
    title = db.Column(db.String(180), nullable=False)
    body = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(24), default="SIMULATED", nullable=False)
    attempts = db.Column(db.Integer, default=0, nullable=False)
    provider_message_id = db.Column(db.String(120), default="", nullable=False)
    read_at = db.Column(db.DateTime, nullable=True)
    calendar_google_url = db.Column(db.Text, default="", nullable=False)
    calendar_ics_url = db.Column(db.String(255), default="", nullable=False)

    user = db.relationship("User")
    club = db.relationship("Club")
    event = db.relationship("Event")

    @property
    def is_read(self) -> bool:
        return self.read_at is not None


class FlyerExtraction(TimestampMixin, db.Model):
    __tablename__ = "flyer_extractions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    club_id = db.Column(db.Integer, db.ForeignKey("clubs.id"), nullable=True, index=True)
    filename = db.Column(db.String(255), default="", nullable=False)
    stored_path = db.Column(db.String(500), default="", nullable=False)
    raw_text = db.Column(db.Text, default="", nullable=False)
    fields_json = db.Column(db.JSON, default=dict, nullable=False)
    confidence_json = db.Column(db.JSON, default=dict, nullable=False)
    status = db.Column(db.String(24), default="EXTRACTED", nullable=False)

    user = db.relationship("User")
    club = db.relationship("Club")
