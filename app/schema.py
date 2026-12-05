"""Small, idempotent schema upgrades for local demo SQLite databases."""

from __future__ import annotations

from sqlalchemy import inspect, text

from .extensions import db


def ensure_campus_column() -> None:
    """Add UserPreference.campus to an existing database without losing data."""
    inspector = inspect(db.engine)
    if "user_preferences" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("user_preferences")}
    with db.engine.begin() as connection:
        if "campus" not in columns:
            connection.execute(
                text("ALTER TABLE user_preferences ADD COLUMN campus VARCHAR(80) NOT NULL DEFAULT 'BMCC'")
            )
            connection.execute(
                text("UPDATE user_preferences SET campus = 'BMCC' WHERE campus IS NULL OR campus = ''")
            )
        if "campus_locked" not in columns:
            connection.execute(
                text(
                    "ALTER TABLE user_preferences ADD COLUMN campus_locked BOOLEAN "
                    "NOT NULL DEFAULT 0"
                )
            )


def clear_club_emojis() -> None:
    """Clear legacy club emoji values without dropping the SQLite column."""
    inspector = inspect(db.engine)
    if "clubs" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("clubs")}
    if "emoji" not in columns:
        return
    with db.engine.begin() as connection:
        connection.execute(text("UPDATE clubs SET emoji = '' WHERE emoji IS NOT NULL AND emoji != ''"))


def ensure_admin_and_approval_columns() -> None:
    """Add administrator and club approval fields to an existing demo database."""
    inspector = inspect(db.engine)
    tables = set(inspector.get_table_names())

    if "users" in tables:
        user_columns = {column["name"] for column in inspector.get_columns("users")}
        if "is_admin" not in user_columns:
            with db.engine.begin() as connection:
                connection.execute(
                    text("ALTER TABLE users ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT 0")
                )

    if "clubs" in tables:
        club_columns = {column["name"] for column in inspector.get_columns("clubs")}
        with db.engine.begin() as connection:
            if "approval_status" not in club_columns:
                connection.execute(
                    text(
                        "ALTER TABLE clubs ADD COLUMN approval_status VARCHAR(16) "
                        "NOT NULL DEFAULT 'APPROVED'"
                    )
                )
                connection.execute(
                    text("UPDATE clubs SET approval_status = 'APPROVED' WHERE approval_status IS NULL")
                )
            if "reviewed_at" not in club_columns:
                connection.execute(text("ALTER TABLE clubs ADD COLUMN reviewed_at DATETIME"))
            if "reviewed_by_id" not in club_columns:
                connection.execute(text("ALTER TABLE clubs ADD COLUMN reviewed_by_id INTEGER"))
            if "advisor_name" not in club_columns:
                connection.execute(
                    text("ALTER TABLE clubs ADD COLUMN advisor_name VARCHAR(120) NOT NULL DEFAULT ''")
                )
            if "advisor_email" not in club_columns:
                connection.execute(
                    text("ALTER TABLE clubs ADD COLUMN advisor_email VARCHAR(160) NOT NULL DEFAULT ''")
                )
            if "advisor_department" not in club_columns:
                connection.execute(
                    text(
                        "ALTER TABLE clubs ADD COLUMN advisor_department VARCHAR(120) "
                        "NOT NULL DEFAULT ''"
                    )
                )
