"""Predefined account-recovery questions and answer hashing helpers."""

from __future__ import annotations

import re
from collections import OrderedDict

from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db
from ..models import SecurityAnswer


SECURITY_QUESTIONS: "OrderedDict[str, str]" = OrderedDict(
    [
        ("first_pet", "What was the name of your first pet?"),
        ("favorite_book", "What is your favorite book?"),
        ("favorite_movie", "What is your favorite movie?"),
        ("favorite_food", "What is your favorite food?"),
        ("favorite_color", "What is your favorite color?"),
        ("favorite_season", "What is your favorite season?"),
        ("dream_job", "What is your dream job?"),
        ("favorite_hobby", "What is your favorite hobby?"),
        ("favorite_city", "What city would you most like to visit?"),
        ("favorite_music", "What is your favorite type of music?"),
    ]
)


def normalize_answer(value: str | None) -> str:
    answer = re.sub(r"\s+", " ", (value or "").strip())
    return answer.casefold()


def hashed_answer(value: str | None) -> str:
    return generate_password_hash(normalize_answer(value))


def verify_answer(answer: SecurityAnswer, value: str | None) -> bool:
    return check_password_hash(answer.answer_hash, normalize_answer(value))


def set_security_answers(user, question_keys: list[str], answers: list[str]) -> None:
    for existing in list(user.security_answers):
        db.session.delete(existing)
    db.session.flush()
    for position, (question_key, answer) in enumerate(zip(question_keys, answers), start=1):
        db.session.add(
            SecurityAnswer(
                user_id=user.id,
                position=position,
                question_key=question_key,
                answer_hash=hashed_answer(answer),
            )
        )
    db.session.flush()
