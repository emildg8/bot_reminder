"""Тесты fire collective: assignee вышел из группы."""

from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from aiogram.enums import ChatType

from bot.db.models import Reminder, ReminderKind
from bot.services.scheduler import _send_reminder_impl


def _make_reminder(**overrides) -> Reminder:
    reminder = Reminder(
        user_id=1,
        chat_id=-100123,
        created_by_telegram_id=999,
        mention_telegram_id=42,
        mention_username="gone_user",
        mention_source="text",
        timezone="Europe/Moscow",
        text="тест",
        kind=ReminderKind.ONCE.value,
        next_run_at=datetime.now(UTC),
        is_active=True,
    )
    reminder.id = overrides.get("id", 1)
    for key, value in overrides.items():
        if key != "id":
            setattr(reminder, key, value)
    return reminder


@pytest.mark.asyncio
async def test_fire_clears_stale_mention_when_member_left():
    bot = AsyncMock()
    bot.get_chat = AsyncMock(
        side_effect=lambda cid: MagicMock(
            id=cid,
            username="creator" if cid == 999 else "gone_user",
            type=ChatType.SUPERGROUP,
            title="Team",
        )
    )
    bot.send_message = AsyncMock(return_value=MagicMock())

    reminder = _make_reminder()

    session = AsyncMock()
    session.commit = AsyncMock()

    with (
        patch("bot.services.scheduler.async_session") as mock_session_ctx,
        patch("bot.services.scheduler.get_reminder", new_callable=AsyncMock, return_value=reminder),
        patch("bot.services.scheduler.is_chat_paused", new_callable=AsyncMock, return_value=False),
        patch("bot.services.scheduler.resolve_mention_user_id", new_callable=AsyncMock, return_value=None),
        patch("bot.services.scheduler.scheduler") as mock_sched,
        patch(
            "bot.services.scheduler.format_reminder_message",
            return_value="⏰ body",
        ) as mock_fmt,
    ):
        mock_session_ctx.return_value.__aenter__.return_value = session
        mock_sched.get_job.return_value = None

        await _send_reminder_impl(bot, 1)

    assert reminder.mention_telegram_id is None
    session.commit.assert_awaited()
    mock_fmt.assert_called_once()
    assert mock_fmt.call_args.kwargs.get("mention_user_id") is None
    assert mock_fmt.call_args.kwargs.get("mention_username") == "gone_user"
