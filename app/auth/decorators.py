from __future__ import annotations

from functools import wraps

from flask import abort
from flask_login import current_user, login_required

from ..extensions import db
from ..models import Club


def get_club_or_404(club_id: int) -> Club:
    club = db.session.get(Club, club_id)
    if not club:
        abort(404)
    return club


def require_officer(club_id: int) -> Club:
    club = get_club_or_404(club_id)
    if not current_user.is_officer_of(club.id):
        abort(403)
    return club


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if not current_user.is_admin:
            abort(403)
        return view(*args, **kwargs)

    return wrapped


def officer_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        club_id = kwargs.get("club_id")
        if club_id is None:
            abort(404)
        require_officer(int(club_id))
        return view(*args, **kwargs)

    return wrapped
