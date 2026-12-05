from __future__ import annotations

import secrets
import time

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy import select

from ..extensions import db
from ..forms import (
    LoginForm,
    PasswordRecoveryForm,
    RegisterForm,
    ResetPasswordForm,
    SecurityAnswerForm,
)
from ..models import NotificationPreference, User, UserPreference
from ..utils import safe_next_url
from .security_questions import SECURITY_QUESTIONS, set_security_answers, verify_answer


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        username_key = (form.username.data or "").strip().lower()
        user = db.session.scalar(select(User).where(User.username_key == username_key))
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            flash(f"Welcome back, {user.display_name.split()[0]}!", "success")
            if user.is_admin:
                return redirect(url_for("admin.club_requests"))
            return redirect(safe_next_url(request.args.get("next")))
        flash("Invalid username or password.", "error")
    return render_template("auth/login.html", form=form)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    form = RegisterForm()
    if form.validate_on_submit():
        username = form.username.data.strip()
        display_name = (form.display_name.data or "").strip() or username
        user = User(
            username=username,
            username_key=username.lower(),
            display_name=display_name,
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.flush()
        db.session.add(
            UserPreference(
                user_id=user.id,
                interests="",
                free_text="",
                commitment=3,
                meeting_style="Either",
                timezone="America/New_York",
                campus=form.campus.data,
                campus_locked=True,
            )
        )
        db.session.add(
            NotificationPreference(
                user_id=user.id,
                sms_opt_in=False,
                phone="",
                calendar_email_opt_in=False,
                email="",
                event_alerts=True,
                announcement_alerts=True,
            )
        )
        set_security_answers(
            user,
            [form.question_1.data, form.question_2.data, form.question_3.data],
            [form.answer_1.data, form.answer_2.data, form.answer_3.data],
        )
        db.session.commit()
        login_user(user)
        flash("Your account is ready. Add your interests to personalize recommendations.", "success")
        return redirect(url_for("main.preferences"))
    return render_template("auth/register.html", form=form)


RECOVERY_SESSION_KEY = "password_recovery"
RECOVERY_TTL_SECONDS = 600
RECOVERY_MAX_ATTEMPTS = 5


def _clear_recovery() -> None:
    session.pop(RECOVERY_SESSION_KEY, None)


def _recovery_state() -> dict | None:
    state = session.get(RECOVERY_SESSION_KEY)
    if not state or time.time() - state.get("started_at", 0) > RECOVERY_TTL_SECONDS:
        _clear_recovery()
        return None
    return state


def _save_recovery(state: dict) -> None:
    session[RECOVERY_SESSION_KEY] = state


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    form = PasswordRecoveryForm()
    if form.validate_on_submit():
        username_key = (form.username.data or "").strip().lower()
        user = db.session.scalar(select(User).where(User.username_key == username_key))
        if user and len(user.security_answers) == 3:
            question_index = secrets.randbelow(len(user.security_answers))
            _save_recovery(
                {
                    "user_id": user.id,
                    "question_index": question_index,
                    "refreshes_left": 1,
                    "attempts": 0,
                    "verified": False,
                    "started_at": time.time(),
                }
            )
            return redirect(url_for("auth.recover_question"))
        flash("We could not start recovery for that account.", "info")
    return render_template("auth/forgot_password.html", form=form)


@auth_bp.route("/recover/question", methods=["GET", "POST"])
def recover_question():
    state = _recovery_state()
    if not state:
        flash("Start password recovery again.", "info")
        return redirect(url_for("auth.forgot_password"))
    user = db.session.get(User, state["user_id"])
    answers = list(user.security_answers) if user else []
    if len(answers) != 3:
        _clear_recovery()
        flash("Start password recovery again.", "info")
        return redirect(url_for("auth.forgot_password"))
    answer = answers[state["question_index"]]
    form = SecurityAnswerForm()
    if form.validate_on_submit():
        if verify_answer(answer, form.answer.data):
            state["verified"] = True
            _save_recovery(state)
            return redirect(url_for("auth.reset_password"))
        state["attempts"] += 1
        _save_recovery(state)
        if state["attempts"] >= RECOVERY_MAX_ATTEMPTS:
            _clear_recovery()
            flash("Too many incorrect attempts. Start password recovery again.", "error")
            return redirect(url_for("auth.forgot_password"))
        flash("That answer was not correct.", "error")
    return render_template(
        "auth/recover_question.html",
        form=form,
        question=SECURITY_QUESTIONS.get(answer.question_key, "Security question"),
        refreshes_left=state["refreshes_left"],
    )


@auth_bp.post("/recover/refresh")
def refresh_recovery_question():
    state = _recovery_state()
    if not state or state["refreshes_left"] <= 0:
        flash("That question can no longer be refreshed.", "info")
        return redirect(url_for("auth.recover_question"))
    user = db.session.get(User, state["user_id"])
    answers = list(user.security_answers) if user else []
    if len(answers) != 3:
        _clear_recovery()
        return redirect(url_for("auth.forgot_password"))
    current = state["question_index"]
    alternatives = [index for index in range(len(answers)) if index != current]
    state["question_index"] = secrets.choice(alternatives)
    state["refreshes_left"] = 0
    _save_recovery(state)
    return redirect(url_for("auth.recover_question"))


@auth_bp.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    state = _recovery_state()
    if not state or not state.get("verified"):
        flash("Verify a recovery question before resetting your password.", "info")
        return redirect(url_for("auth.forgot_password"))
    user = db.session.get(User, state["user_id"])
    if not user:
        _clear_recovery()
        return redirect(url_for("auth.forgot_password"))
    form = ResetPasswordForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        db.session.commit()
        _clear_recovery()
        flash("Your password was reset. Sign in with your new password.", "success")
        return redirect(url_for("auth.login"))
    return render_template("auth/reset_password.html", form=form)


@auth_bp.post("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been signed out.", "info")
    return redirect(url_for("auth.login"))
