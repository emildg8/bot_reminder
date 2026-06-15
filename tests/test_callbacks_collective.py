from unittest.mock import AsyncMock

import pytest

from bot.handlers.callbacks import _notify_collective_created
from bot.services.chat_ctx import ChatKind
from bot.services.drafts import DraftEntry
from bot.services.nlp.schemas import ParsedReminder
from datetime import datetime
from zoneinfo import ZoneInfo


def _draft_entry(*, group_hint_message_id: int | None = 42) -> DraftEntry:
    parsed = ParsedReminder(
        text="посуду",
        kind="once",
        run_at=datetime(2030, 1, 15, 12, 0, tzinfo=ZoneInfo("Europe/Moscow")),
    )
    return DraftEntry(
        parsed_items=[parsed],
        user_id=1,
        created_at=datetime.now(ZoneInfo("UTC")),
        mention_username="mokew2222",
        mention_provided=True,
        collective_chat_id=-100555,
        collective_chat_kind=ChatKind.SUPERGROUP,
        group_hint_message_id=group_hint_message_id,
    )


@pytest.mark.asyncio
async def test_notify_collective_edits_ack_message(monkeypatch):
    bot = AsyncMock()
    monkeypatch.setattr(
        "bot.handlers.callbacks.bot_can_post_reminders",
        AsyncMock(return_value=True),
    )
    user = type("U", (), {"username": "alice", "id": 1})()
    entry = _draft_entry()

    await _notify_collective_created(
        bot,
        entry,
        user=user,
        created=[(37, "через 10 мин", "посуду")],
        collective=ChatKind.SUPERGROUP,
        target_chat_id=-100555,
    )

    bot.edit_message_text.assert_awaited_once()
    assert bot.edit_message_text.await_args.kwargs["chat_id"] == -100555
    assert bot.edit_message_text.await_args.kwargs["message_id"] == 42
    assert "#37" in bot.edit_message_text.await_args.args[0]
    bot.send_message.assert_not_awaited()


@pytest.mark.asyncio
async def test_notify_collective_fallback_send_without_hint_id(monkeypatch):
    bot = AsyncMock()
    monkeypatch.setattr(
        "bot.handlers.callbacks.bot_can_post_reminders",
        AsyncMock(return_value=True),
    )
    user = type("U", (), {"username": "alice", "id": 1})()
    entry = _draft_entry(group_hint_message_id=None)

    await _notify_collective_created(
        bot,
        entry,
        user=user,
        created=[(37, "через 10 мин", "посуду")],
        collective=ChatKind.SUPERGROUP,
        target_chat_id=-100555,
    )

    bot.edit_message_text.assert_not_awaited()
    bot.send_message.assert_awaited_once()
