from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from aiogram.enums import ChatType

from bot.db.repository import get_or_create_user
from bot.handlers.create import cmd_remind, handle_edited_text, handle_text
from bot.services.nlp.schemas import ParsedReminder
from bot.handlers.group_menu import gmenu_legacy
from tests.callback_helpers import make_bot, make_callback, patch_create_flow, patch_scheduler


def _group_message(user_id: int, text: str) -> MagicMock:
    message = MagicMock()
    message.from_user.id = user_id
    message.from_user.username = "tester"
    message.chat.id = -100123456
    message.chat.type = ChatType.SUPERGROUP
    message.chat.title = "Test Group"
    message.text = text
    message.answer = AsyncMock()
    return message


@pytest.mark.asyncio
async def test_gmenu_list_sends_active_list(patched_db, monkeypatch):
    patch_scheduler(monkeypatch)
    user_id = 9500
    await get_or_create_user(patched_db, user_id, "Europe/Moscow")
    callback = make_callback("gmenu:list", user_id, chat_id=-100123456)
    callback.message.chat.type = ChatType.SUPERGROUP

    await gmenu_legacy(callback)

    callback.message.answer.assert_awaited()


@pytest.mark.asyncio
async def test_gmenu_legacy_dismisses_other(patched_db):
    callback = make_callback("gmenu:home", 9501, chat_id=-100123456)
    callback.message.chat.type = ChatType.SUPERGROUP
    callback.message.edit_reply_markup = AsyncMock()

    await gmenu_legacy(callback)

    callback.answer.assert_awaited()


@pytest.mark.asyncio
async def test_cmd_remind_group_stores_draft(patched_db, monkeypatch):
    patch_scheduler(monkeypatch)
    patch_create_flow(monkeypatch)
    collective_mock = AsyncMock(return_value=(True, True, 999))
    monkeypatch.setattr("bot.services.create_confirm.send_collective_confirm", collective_mock)
    user_id = 9502
    message = _group_message(user_id, "/remind@bot через 30 минут созвон")
    command = MagicMock()
    command.args = "через 30 минут созвон"

    await cmd_remind(message, command, make_bot())

    collective_mock.assert_awaited()


@pytest.mark.asyncio
async def test_handle_text_group_at_bot_plus_user(patched_db, monkeypatch):
    patch_scheduler(monkeypatch)
    patch_create_flow(monkeypatch)
    stored: dict = {}

    monkeypatch.setattr(
        "bot.services.create_confirm.store_draft",
        lambda *a, **kw: stored.update(kw) or "draft-at-bot",
    )
    monkeypatch.setattr("bot.handlers.create.parse_all_reminders", AsyncMock(return_value=[MagicMock()]))
    monkeypatch.setattr(
        "bot.services.create_confirm.format_batch_parsed_summary_html",
        lambda *a, **k: "summary",
    )
    monkeypatch.setattr("bot.services.create_confirm.send_collective_confirm", AsyncMock(return_value=(True, True, 999)))
    monkeypatch.setattr("bot.handlers.create.resolve_mention_user_id", AsyncMock(return_value=4242))
    monkeypatch.setattr("bot.handlers.create.offer_ambiguous_time_choice", AsyncMock(return_value=False))
    monkeypatch.setattr("bot.services.create_confirm.bot_can_post_reminders", AsyncMock(return_value=True))

    user_id = 9505
    message = _group_message(user_id, "@bot + @alice через 1 минуту тест")
    message.entities = []

    await handle_text(message, make_bot(username="bot", bot_id=1))

    assert stored.get("mention_username") == "alice"
    assert stored.get("mention_provided") is True


@pytest.mark.asyncio
async def test_handle_text_group_bot_display_name_entity(patched_db, monkeypatch):
    patch_scheduler(monkeypatch)
    patch_create_flow(monkeypatch)
    stored: dict = {}

    monkeypatch.setattr(
        "bot.services.create_confirm.store_draft",
        lambda *a, **kw: stored.update(kw) or "draft-display-name",
    )
    monkeypatch.setattr(
        "bot.handlers.create.parse_all_reminders",
        AsyncMock(
            return_value=[
                ParsedReminder(text="тест", kind="once", delay_seconds=60, run_at=None)
            ]
        ),
    )
    monkeypatch.setattr(
        "bot.services.create_confirm.format_batch_parsed_summary_html",
        lambda *a, **k: "summary",
    )
    collective_mock = AsyncMock(return_value=(True, True, 999))
    monkeypatch.setattr("bot.services.create_confirm.send_collective_confirm", collective_mock)
    monkeypatch.setattr("bot.handlers.create.resolve_mention_user_id", AsyncMock(return_value=42))
    monkeypatch.setattr("bot.handlers.create.offer_ambiguous_time_choice", AsyncMock(return_value=False))
    monkeypatch.setattr("bot.services.create_confirm.bot_can_post_reminders", AsyncMock(return_value=True))

    user_id = 9508
    text = "@bot Emil Через 1 минуту тест"
    message = _group_message(user_id, text)
    message.message_id = 555
    message.entities = [
        SimpleNamespace(type="mention", offset=0, length=4),
        SimpleNamespace(
            type="text_mention",
            offset=5,
            length=4,
            user=SimpleNamespace(id=42, username="emildg8", is_bot=False),
        ),
    ]
    message.caption_entities = []
    message.reply = AsyncMock()

    await handle_text(message, make_bot(username="bot", bot_id=1))

    assert stored.get("mention_telegram_id") == 42
    assert stored.get("mention_username") == "emildg8"
    collective_mock.assert_awaited()
    assert collective_mock.await_args.kwargs.get("reply_to_message_id") == 555


@pytest.mark.asyncio
async def test_handle_edited_text_group_at_bot(patched_db, monkeypatch):
    patch_scheduler(monkeypatch)
    patch_create_flow(monkeypatch)
    collective_mock = AsyncMock(return_value=(True, True, 999))
    monkeypatch.setattr("bot.services.create_confirm.send_collective_confirm", collective_mock)
    monkeypatch.setattr("bot.handlers.create.parse_all_reminders", AsyncMock(return_value=[MagicMock()]))
    monkeypatch.setattr(
        "bot.services.create_confirm.format_batch_parsed_summary_html",
        lambda *a, **k: "summary",
    )
    monkeypatch.setattr("bot.handlers.create.resolve_mention_user_id", AsyncMock(return_value=None))
    monkeypatch.setattr("bot.handlers.create.offer_ambiguous_time_choice", AsyncMock(return_value=False))
    monkeypatch.setattr("bot.services.create_confirm.bot_can_post_reminders", AsyncMock(return_value=True))

    user_id = 9506
    message = _group_message(user_id, "@bot @alice в 18.20 тест")
    message.entities = []

    await handle_edited_text(message, make_bot(username="bot", bot_id=1))

    collective_mock.assert_awaited()


@pytest.mark.asyncio
async def test_cmd_remind_group_resolves_user_mention(patched_db, monkeypatch):
    patch_scheduler(monkeypatch)
    patch_create_flow(monkeypatch)
    stored: dict = {}

    def capture_draft(*args, **kwargs):
        stored.update(kwargs)
        return "draft-mention"

    monkeypatch.setattr("bot.services.create_confirm.store_draft", capture_draft)
    monkeypatch.setattr("bot.handlers.create.parse_all_reminders", AsyncMock(return_value=[MagicMock()]))
    monkeypatch.setattr(
        "bot.services.create_confirm.format_batch_parsed_summary_html",
        lambda *a, **k: "summary",
    )
    monkeypatch.setattr("bot.services.create_confirm.send_collective_confirm", AsyncMock(return_value=(True, True, 999)))
    resolve = AsyncMock(return_value=4242)
    monkeypatch.setattr("bot.handlers.create.resolve_mention_user_id", resolve)
    monkeypatch.setattr("bot.handlers.create.offer_ambiguous_time_choice", AsyncMock(return_value=False))
    monkeypatch.setattr("bot.services.create_confirm.bot_can_post_reminders", AsyncMock(return_value=True))

    user_id = 9503
    message = _group_message(user_id, "/remind@bot @alice через 30 минут созвон")
    message.entities = [
        SimpleNamespace(
            type="text_mention",
            offset=12,
            length=6,
            user=SimpleNamespace(id=4242, username="alice", is_bot=False),
        ),
    ]
    command = MagicMock()
    command.args = "@alice через 30 минут созвон"

    await cmd_remind(message, command, make_bot(username="bot", bot_id=1))

    resolve.assert_awaited()
    assert stored.get("mention_telegram_id") == 4242
    assert stored.get("mention_provided") is True


@pytest.mark.asyncio
async def test_handle_text_multi_user_no_time_offers_assignee_choice(
    patched_db, monkeypatch
):
    patch_scheduler(monkeypatch)
    patch_create_flow(monkeypatch)
    deliver = AsyncMock()
    monkeypatch.setattr("bot.services.create_confirm.deliver_create_confirm", deliver)
    monkeypatch.setattr(
        "bot.services.create_confirm.send_collective_confirm", AsyncMock(return_value=True)
    )
    monkeypatch.setattr(
        "bot.handlers.create.parse_all_reminders",
        AsyncMock(
            return_value=[
                ParsedReminder(text="созвон", kind="once", delay_seconds=3600, run_at=None)
            ]
        ),
    )
    monkeypatch.setattr("bot.handlers.create.offer_ambiguous_time_choice", AsyncMock(return_value=False))
    monkeypatch.setattr("bot.services.create_confirm.bot_can_post_reminders", AsyncMock(return_value=True))

    user_id = 9507
    message = _group_message(user_id, "@bot @alice @bobby созвон")
    message.entities = []

    await handle_text(message, make_bot(username="bot", bot_id=1))

    deliver.assert_not_awaited()
    message.answer.assert_awaited()
    body = message.answer.await_args[0][0]
    assert "Кому" in body
    assert "созвон" in body


@pytest.mark.asyncio
async def test_cmd_remind_reply_assigns_target(patched_db, monkeypatch):
    patch_scheduler(monkeypatch)
    stored: dict = {}

    monkeypatch.setattr(
        "bot.services.create_confirm.store_draft",
        lambda *a, **kw: stored.update(kw) or "draft-reply",
    )
    monkeypatch.setattr("bot.handlers.create.parse_all_reminders", AsyncMock(return_value=[MagicMock()]))
    monkeypatch.setattr(
        "bot.services.create_confirm.format_batch_parsed_summary_html",
        lambda *a, **k: "summary",
    )
    monkeypatch.setattr("bot.services.create_confirm.send_collective_confirm", AsyncMock(return_value=(True, True, 999)))
    monkeypatch.setattr("bot.handlers.create.resolve_mention_user_id", AsyncMock(return_value=7777))
    monkeypatch.setattr("bot.handlers.create.offer_ambiguous_time_choice", AsyncMock(return_value=False))
    monkeypatch.setattr("bot.services.create_confirm.bot_can_post_reminders", AsyncMock(return_value=True))

    user_id = 9504
    message = _group_message(user_id, "/remind@bot завтра созвон")
    message.entities = []
    message.reply_to_message = MagicMock()
    message.reply_to_message.from_user = SimpleNamespace(
        id=7777, username="target", is_bot=False
    )
    command = MagicMock()
    command.args = "завтра созвон"

    await cmd_remind(message, command, make_bot(username="bot", bot_id=1))

    assert stored.get("mention_telegram_id") == 7777
    assert stored.get("mention_provided") is True
