"""Мини-мастер создания: текст → кнопки «когда»."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

WIZARD_TTL = timedelta(minutes=15)

_awaiting_text: dict[int, datetime] = {}


def start_create_wizard(user_id: int) -> None:
    _prune()
    _awaiting_text[user_id] = datetime.now(timezone.utc)


def clear_create_wizard(user_id: int) -> None:
    _awaiting_text.pop(user_id, None)


def consume_wizard_text_step(user_id: int) -> bool:
    """True, если пользователь в шаге «Что напомнить?» и шаг снят."""
    _prune()
    if user_id not in _awaiting_text:
        return False
    _awaiting_text.pop(user_id, None)
    return True


def _prune() -> None:
    now = datetime.now(timezone.utc)
    for uid, started in list(_awaiting_text.items()):
        if now - started > WIZARD_TTL:
            _awaiting_text.pop(uid, None)
