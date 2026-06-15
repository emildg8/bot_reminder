from datetime import datetime, timedelta, timezone

from bot.services.create_wizard import (
    clear_create_wizard,
    consume_wizard_text_step,
    start_create_wizard,
)


def test_wizard_consume_once():
    start_create_wizard(42)
    assert consume_wizard_text_step(42) is True
    assert consume_wizard_text_step(42) is False


def test_wizard_clear():
    start_create_wizard(7)
    clear_create_wizard(7)
    assert consume_wizard_text_step(7) is False


def test_wizard_ttl(monkeypatch):
    import bot.services.create_wizard as mod

    start_create_wizard(99)
    old = datetime.now(timezone.utc) - mod.WIZARD_TTL - timedelta(seconds=1)
    mod._awaiting_text[99] = old
    assert consume_wizard_text_step(99) is False
