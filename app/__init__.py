from __future__ import annotations

from datetime import datetime
from pathlib import Path

import click
from flask import Flask, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import func, select

from .config import Config
from .campus_images import campus_hero_photo
from .campus_themes import campus_theme, theme_style
from .cuny import campus_full_name, campus_label, campus_options, resolved_campus
from .extensions import csrf, db, login_manager, migrate
from .models import CLUB_APPROVED, CLUB_PENDING, Club, Notification
from .schema import clear_club_emojis, ensure_admin_and_approval_columns, ensure_campus_column
from .utils import day_label, format_date, format_datetime, format_time, is_htmx, pluralize, relative_time


def create_app(config_object: type[Config] | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_object or Config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please sign in to continue."
    login_manager.login_message_category = "info"

    from .admin_routes import admin_bp
    from .auth.routes import auth_bp
    from .clubs.routes import clubs_bp
    from .events.routes import events_bp
    from .main_routes import main_bp
    from .notifications.routes import notifications_bp
    from .officer_routes import officer_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(clubs_bp)
    app.register_blueprint(events_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(officer_bp)
    app.register_blueprint(admin_bp)

    @app.template_filter("time")
    def _time_filter(value):
        return format_time(value)

    @app.template_filter("date")
    def _date_filter(value):
        return format_date(value)

    @app.template_filter("datetime")
    def _datetime_filter(value):
        return format_datetime(value)

    @app.template_filter("relative")
    def _relative_filter(value):
        return relative_time(value)

    @app.template_filter("day")
    def _day_filter(value):
        return day_label(value)

    @app.template_filter("pluralize")
    def _pluralize_filter(value, singular, plural=None):
        return pluralize(int(value or 0), singular, plural)

    from .events.calendar import google_calendar_url

    app.jinja_env.filters["google_calendar"] = google_calendar_url

    @app.context_processor
    def inject_app_context():
        default_theme = campus_theme("BMCC")
        context = {
            "unread_notification_count": 0,
            "my_clubs_count": 0,
            "officer_club_count": 0,
            "pending_club_count": 0,
            "approved_club_count": 0,
            "nav_clubs": [],
            "current_year": datetime.now().year,
            "selected_campus": "BMCC",
            "selected_campus_label": "BMCC",
            "selected_campus_full_name": "Borough of Manhattan Community College",
            "selected_campus_photo": campus_hero_photo("BMCC"),
            "campus_locked": False,
            "campus_theme": default_theme,
            "campus_theme_style": theme_style(default_theme),
            "campus_options": campus_options(),
        }
        if current_user.is_authenticated:
            unread = db.session.scalar(
                select(func.count(Notification.id)).where(
                    Notification.user_id == current_user.id,
                    Notification.read_at.is_(None),
                )
            )
            clubs = db.session.scalars(
                select(Club).where(Club.id.in_(current_user.member_club_ids or [-1])).order_by(Club.name)
            ).all()
            selected_campus = resolved_campus(
                current_user.preferences.campus if current_user.preferences else None
            )
            selected_theme = campus_theme(selected_campus)
            pending_clubs = 0
            approved_clubs = 0
            if current_user.is_admin:
                pending_clubs = db.session.scalar(
                    select(func.count(Club.id)).where(Club.approval_status == CLUB_PENDING)
                ) or 0
                approved_clubs = db.session.scalar(
                    select(func.count(Club.id)).where(Club.approval_status == CLUB_APPROVED)
                ) or 0
            context.update(
                {
                    "unread_notification_count": unread or 0,
                    "my_clubs_count": len(current_user.member_club_ids),
                    "officer_club_count": len(current_user.officer_club_ids),
                    "pending_club_count": pending_clubs,
                    "approved_club_count": approved_clubs,
                    "nav_clubs": clubs,
                    "current_year": datetime.now().year,
                    "selected_campus": selected_campus,
                    "selected_campus_label": campus_label(selected_campus),
                    "selected_campus_full_name": campus_full_name(selected_campus),
                    "selected_campus_photo": campus_hero_photo(selected_campus),
                    "campus_locked": bool(
                        current_user.preferences and current_user.preferences.campus_locked
                    ),
                    "campus_theme": selected_theme,
                    "campus_theme_style": theme_style(selected_theme),
                }
            )
        return context

    @app.before_request
    def restrict_admin_access():
        if not current_user.is_authenticated or not current_user.is_admin:
            return None
        endpoint = request.endpoint or ""
        if endpoint.startswith("admin.") or endpoint in {"auth.logout", "static"}:
            return None
        return redirect(url_for("admin.club_requests"))

    @login_manager.unauthorized_handler
    def unauthorized():
        if is_htmx():
            return "", 401, {"HX-Redirect": url_for("auth.login", next=request.path)}
        flash("Please sign in to continue.", "info")
        return redirect(url_for("auth.login", next=request.path))

    @app.errorhandler(403)
    def forbidden(error):
        if is_htmx():
            return "", 403, {
                "HX-Trigger": '{"toast": {"type": "error", "message": "Only club officers can do that."}}'
            }
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def file_too_large(error):
        flash("That file is too large. Uploads are limited to 10 MB.", "error")
        return redirect(url_for("officer.flyers"))

    @app.errorhandler(400)
    def bad_request(error):
        if is_htmx():
            return "", 400, {
                "HX-Trigger": '{"toast": {"type": "error", "message": "The form expired. Please try again."}}'
            }
        return render_template("errors/400.html"), 400

    @app.cli.command("init-db")
    def init_db_command():
        db.create_all()
        click.echo("Database tables created.")

    @app.cli.command("seed-demo")
    @click.option("--force", is_flag=True, help="Reset existing data.")
    def seed_demo_command(force: bool):
        from .seed import seed_demo

        db.create_all()
        created = seed_demo(force=force)
        click.echo("Demo data seeded." if created else "Database already contains data. Use --force to reset.")

    @app.cli.command("reset-db")
    def reset_db_command():
        from .seed import seed_demo

        db.drop_all()
        db.create_all()
        seed_demo(force=True)
        click.echo("Database reset and demo data seeded.")

    with app.app_context():
        db.create_all()
        ensure_campus_column()
        ensure_admin_and_approval_columns()
        clear_club_emojis()
        if app.config.get("AUTO_SEED"):
            from .seed import seed_demo

            seed_demo()
        from .seed import ensure_demo_admin, sync_club_images

        ensure_demo_admin()
        sync_club_images()

    return app
