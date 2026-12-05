from __future__ import annotations

import re
from datetime import time

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField, FileRequired
from sqlalchemy import select
from wtforms import (
    BooleanField,
    DateTimeLocalField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
    TimeField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    NumberRange,
    Optional,
    Regexp,
    ValidationError,
)

from .auth.security_questions import SECURITY_QUESTIONS
from .cuny import CUNY_CAMPUSES, UNDERGRADUATE_CAMPUS_CODES
from .extensions import db
from .models import User
from .utils import DAY_NAMES, normalize_phone


USERNAME_RE = re.compile(r"^[A-Za-z0-9_-]{3,20}$")


class RegisterForm(FlaskForm):
    display_name = StringField("Display name", validators=[Optional(), Length(max=80)])
    username = StringField(
        "Username",
        validators=[
            DataRequired(),
            Length(min=3, max=20),
            Regexp(USERNAME_RE, message="Use 3–20 letters, numbers, underscores, or hyphens."),
        ],
    )
    campus = SelectField(
        "CUNY college",
        choices=[(code, CUNY_CAMPUSES[code]["short"]) for code in UNDERGRADUATE_CAMPUS_CODES],
        validators=[DataRequired()],
        default="BMCC",
    )
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8, max=128)])
    confirm_password = PasswordField(
        "Confirm password", validators=[DataRequired(), EqualTo("password", message="Passwords must match.")]
    )
    question_1 = SelectField(
        "Recovery question 1",
        choices=list(SECURITY_QUESTIONS.items()),
        validators=[DataRequired()],
    )
    answer_1 = PasswordField(
        "Answer 1", validators=[DataRequired(), Length(min=2, max=120)]
    )
    question_2 = SelectField(
        "Recovery question 2",
        choices=list(SECURITY_QUESTIONS.items()),
        validators=[DataRequired()],
    )
    answer_2 = PasswordField(
        "Answer 2", validators=[DataRequired(), Length(min=2, max=120)]
    )
    question_3 = SelectField(
        "Recovery question 3",
        choices=list(SECURITY_QUESTIONS.items()),
        validators=[DataRequired()],
    )
    answer_3 = PasswordField(
        "Answer 3", validators=[DataRequired(), Length(min=2, max=120)]
    )
    submit = SubmitField("Create account")

    def validate_username(self, field):
        key = (field.data or "").strip().lower()
        existing = db.session.scalar(select(User).where(User.username_key == key))
        if existing:
            raise ValidationError("That username is already taken.")

    def validate(self, extra_validators=None):
        if not super().validate(extra_validators):
            return False
        questions = {self.question_1.data, self.question_2.data, self.question_3.data}
        if len(questions) != 3:
            self.question_3.errors.append("Choose three different recovery questions.")
            return False
        return True


class PasswordRecoveryForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(max=32)])
    submit = SubmitField("Continue")


class SecurityAnswerForm(FlaskForm):
    answer = PasswordField("Answer", validators=[DataRequired(), Length(max=120)])
    submit = SubmitField("Continue")


class ResetPasswordForm(FlaskForm):
    password = PasswordField("New password", validators=[DataRequired(), Length(min=8, max=128)])
    confirm_password = PasswordField(
        "Confirm password", validators=[DataRequired(), EqualTo("password", message="Passwords must match.")]
    )
    submit = SubmitField("Reset password")


class ProfileSecurityForm(FlaskForm):
    question_1 = SelectField(
        "Recovery question 1",
        choices=list(SECURITY_QUESTIONS.items()),
        validators=[DataRequired()],
    )
    answer_1 = PasswordField(
        "Answer 1", validators=[DataRequired(), Length(min=2, max=120)]
    )
    question_2 = SelectField(
        "Recovery question 2",
        choices=list(SECURITY_QUESTIONS.items()),
        validators=[DataRequired()],
    )
    answer_2 = PasswordField(
        "Answer 2", validators=[DataRequired(), Length(min=2, max=120)]
    )
    question_3 = SelectField(
        "Recovery question 3",
        choices=list(SECURITY_QUESTIONS.items()),
        validators=[DataRequired()],
    )
    answer_3 = PasswordField(
        "Answer 3", validators=[DataRequired(), Length(min=2, max=120)]
    )
    submit = SubmitField("Save recovery questions")

    def validate(self, extra_validators=None):
        if not super().validate(extra_validators):
            return False
        questions = {self.question_1.data, self.question_2.data, self.question_3.data}
        if len(questions) != 3:
            self.question_3.errors.append("Choose three different recovery questions.")
            return False
        return True


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(max=32)])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Keep me signed in")
    submit = SubmitField("Sign in")


class ProfilePreferencesForm(FlaskForm):
    interests = StringField("Interest tags", validators=[Optional(), Length(max=500)])
    free_text = TextAreaField("Describe what you enjoy", validators=[Optional(), Length(max=1000)])
    commitment = SelectField(
        "Weekly commitment",
        choices=[("1", "Light (1–2 hrs)"), ("2", "Flexible"), ("3", "Moderate (3–5 hrs)"), ("4", "Active"), ("5", "Intensive")],
        coerce=int,
        default=3,
    )
    meeting_style = SelectField(
        "Meeting style",
        choices=[("In person", "In person"), ("Virtual", "Virtual"), ("Either", "Either")],
        default="Either",
    )
    campus = SelectField(
        "CUNY college",
        choices=[(code, CUNY_CAMPUSES[code]["short"]) for code in CUNY_CAMPUSES],
        default="BMCC",
    )
    submit = SubmitField("Save preferences")


class AvailabilityForm(FlaskForm):
    day_of_week = SelectField(
        "Day",
        choices=[(str(i), name) for i, name in enumerate(DAY_NAMES)],
        coerce=int,
    )
    start_time = TimeField("From", validators=[DataRequired()], default=time(17, 0))
    end_time = TimeField("To", validators=[DataRequired()], default=time(20, 0))
    submit = SubmitField("Add availability")

    def validate_end_time(self, field):
        if self.start_time.data and field.data and field.data <= self.start_time.data:
            raise ValidationError("The end time must be after the start time.")


class NotificationSettingsForm(FlaskForm):
    sms_opt_in = BooleanField("SMS notifications (primary)")
    phone = StringField("Mobile phone", validators=[Optional(), Length(max=32)])
    calendar_email_opt_in = BooleanField("Email event calendar invitations")
    email = StringField("Calendar email", validators=[Optional(), Length(max=160), Email()])
    event_alerts = BooleanField("Event alerts", default=True)
    announcement_alerts = BooleanField("Announcement alerts", default=True)
    submit = SubmitField("Save notification settings")

    def validate_phone(self, field):
        if self.sms_opt_in.data:
            if not (field.data or "").strip():
                raise ValidationError("Add a mobile number to receive SMS alerts.")
            normalized = normalize_phone(field.data)
            if not normalized:
                raise ValidationError("Enter a valid mobile phone number.")
            self._normalized_phone = normalized

    def validate_email(self, field):
        if self.calendar_email_opt_in.data and not (field.data or "").strip():
            raise ValidationError("Add an email address for calendar invitations.")


class ClubForm(FlaskForm):
    name = StringField("Club name", validators=[DataRequired(), Length(min=3, max=120)])
    category = SelectField(
        "Category",
        choices=[
            ("Technology", "Technology"),
            ("AI/ML", "AI/ML"),
            ("Business", "Business"),
            ("Arts", "Arts"),
            ("Culture", "Culture"),
            ("Health", "Health"),
            ("Service", "Service"),
            ("Sports", "Sports"),
            ("Gaming", "Gaming"),
            ("Other", "Other"),
        ],
    )
    campus = SelectField(
        "Campus",
        choices=[(code, CUNY_CAMPUSES[code]["short"]) for code in UNDERGRADUATE_CAMPUS_CODES],
        default="BMCC",
    )
    description = TextAreaField("Description", validators=[DataRequired(), Length(min=20, max=2000)])
    meeting_day = SelectField(
        "Meeting day",
        choices=[(str(i), name) for i, name in enumerate(DAY_NAMES)],
        coerce=int,
        default=2,
    )
    meeting_start = TimeField("Starts", validators=[DataRequired()], default=time(18, 0))
    meeting_end = TimeField("Ends", validators=[DataRequired()], default=time(20, 0))
    location = StringField("Location", validators=[Optional(), Length(max=160)])
    contact_email = StringField("Contact email", validators=[Optional(), Length(max=160), Email()])
    advisor_name = StringField("Advisor name", validators=[DataRequired(), Length(max=120)])
    advisor_email = StringField("Advisor email", validators=[DataRequired(), Length(max=160), Email()])
    advisor_department = StringField("Department or title", validators=[Optional(), Length(max=120)])
    accent = StringField("Accent color", validators=[Optional(), Length(max=16)], default="#0b63f6")
    submit = SubmitField("Save club")

    def validate_meeting_end(self, field):
        if self.meeting_start.data and field.data and field.data <= self.meeting_start.data:
            raise ValidationError("Meeting end must be after meeting start.")


class EventForm(FlaskForm):
    title = StringField("Event title", validators=[DataRequired(), Length(min=3, max=160)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=2000)])
    start_at = DateTimeLocalField("Starts", format="%Y-%m-%dT%H:%M", validators=[DataRequired()])
    end_at = DateTimeLocalField("Ends", format="%Y-%m-%dT%H:%M", validators=[DataRequired()])
    location = StringField("Location", validators=[Optional(), Length(max=160)])
    category = StringField("Category", validators=[Optional(), Length(max=60)])
    submit = SubmitField("Publish event")

    def validate_end_at(self, field):
        if self.start_at.data and field.data and field.data <= self.start_at.data:
            raise ValidationError("End time must be after start time.")


class OfficerEventForm(EventForm):
    club_id = SelectField("Club", coerce=int, validators=[DataRequired()])


class AnnouncementForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(min=3, max=160)])
    body = TextAreaField("Announcement", validators=[DataRequired(), Length(min=5, max=3000)])
    submit = SubmitField("Post announcement")


class AddMemberForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=20)])
    submit = SubmitField("Add member")


class FlyerUploadForm(FlaskForm):
    club_id = SelectField("Club", coerce=int, validators=[DataRequired()])
    file = FileField(
        "Flyer image or PDF",
        validators=[FileRequired(), FileAllowed(["png", "jpg", "jpeg", "webp", "pdf"], "Images and PDFs only.")],
    )
    submit = SubmitField("Extract event details")


class ReviewExtractionForm(FlaskForm):
    club_id = SelectField("Club", coerce=int, validators=[DataRequired()])
    title = StringField("Event title", validators=[DataRequired(), Length(min=3, max=160)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=2000)])
    event_date = StringField("Date", validators=[DataRequired()])
    start_time = StringField("Start time", validators=[DataRequired()])
    end_time = StringField("End time", validators=[DataRequired()])
    location = StringField("Location", validators=[Optional(), Length(max=160)])
    category = StringField("Category", validators=[Optional(), Length(max=60)])
    submit = SubmitField("Publish event")


class EmptyForm(FlaskForm):
    submit = SubmitField("Submit")
