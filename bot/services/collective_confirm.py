"""Confirm-карточки в collective: полная карточка в личку, в чат — краткая подсказка."""

from __future__ import annotations

import logging

from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup

from bot.services.chat_ctx import ChatKind
from bot.keyboards.inline import collective_open_bot_keyboard
from bot.texts.messages import (
    format_collective_check_dm,
    format_collective_dm_confirm_header,
    format_collective_dm_failed_fallback,
)

logger = logging.getLogger(__name__)
_group_hint_failures = 0


def group_hint_failure_count() -> int:
    """Сколько раз DM ушёл, а hint в группу — нет (с момента старта процесса)."""
    return _group_hint_failures


async def send_collective_confirm(
    bot: Bot,
    *,
    user_id: int,
    collective_chat_id: int,
    collective_kind: ChatKind,
    chat_title: str | None,
    body: str,
    reply_markup: InlineKeyboardMarkup,
    group_preview: str | None = None,
    reply_to_message_id: int | None = None,
) -> tuple[bool, bool, int | None]:
    """Отправляет confirm в личку; в collective — короткую подсказку.

    Returns:
        (dm_sent, group_hint_sent, group_hint_message_id) — False для DM → fallback confirm в чат.
    """
    header = format_collective_dm_confirm_header(collective_kind, chat_title)
    dm_body = header + body
    try:
        await bot.send_message(user_id, dm_body, reply_markup=reply_markup)
    except Exception as exc:
        logger.warning(
            "Cannot DM confirm to user %s for chat %s: %s",
            user_id,
            collective_chat_id,
            exc,
        )
        return False, False, None

    hint = format_collective_check_dm(
        collective_kind,
        chat_title,
        preview=group_preview,
    )
    hint_error: Exception | None = None
    try:
        msg = await bot.send_message(
            collective_chat_id,
            hint,
            reply_to_message_id=reply_to_message_id,
        )
        return True, True, msg.message_id
    except Exception as exc:
        hint_error = exc
        logger.warning("Cannot send collective check-dm hint to %s: %s", collective_chat_id, exc)

    plain = hint.replace("<b>", "").replace("</b>", "")
    try:
        msg = await bot.send_message(
            collective_chat_id,
            plain,
            reply_to_message_id=reply_to_message_id,
        )
        return True, True, msg.message_id
    except Exception as exc2:
        global _group_hint_failures
        _group_hint_failures += 1
        logger.warning(
            "Collective hint failed (DM ok) chat=%s user=%s count=%s: %s; %s",
            collective_chat_id,
            user_id,
            _group_hint_failures,
            hint_error,
            exc2,
        )
        return True, False, None


async def send_collective_duplicate_confirm(
    bot: Bot,
    *,
    user_id: int,
    collective_chat_id: int,
    collective_kind: ChatKind,
    chat_title: str | None,
    body: str,
    reply_markup: InlineKeyboardMarkup,
    reply_to_message_id: int | None = None,
) -> tuple[bool, bool, int | None]:
    return await send_collective_confirm(
        bot,
        user_id=user_id,
        collective_chat_id=collective_chat_id,
        collective_kind=collective_kind,
        chat_title=chat_title,
        body=body,
        reply_markup=reply_markup,
        reply_to_message_id=reply_to_message_id,
    )


def collective_dm_failed_suffix(bot_username: str | None) -> str:
    return "\n\n" + format_collective_dm_failed_fallback(bot_username)


async def send_collective_dm_onboarding(
    bot: Bot,
    *,
    collective_chat_id: int,
    bot_username: str | None,
    reply_to_message_id: int | None = None,
) -> None:
    """Короткое сообщение в группе, если личка с ботом не открыта."""
    uname = bot_username or "бот"
    text = (
        f"📩 Чтобы подтверждать напоминания, открой бота в личке и нажми /start.\n"
        f"<a href=\"https://t.me/{uname}?start=group\">Открыть @{uname}</a>"
    )
    try:
        await bot.send_message(
            collective_chat_id,
            text,
            reply_markup=collective_open_bot_keyboard(bot_username),
            reply_to_message_id=reply_to_message_id,
        )
    except Exception as exc:
        logger.warning("Cannot send DM onboarding to %s: %s", collective_chat_id, exc)
