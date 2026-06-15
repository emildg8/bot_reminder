"""Group Privacy (BotFather) — влияет на доставку @-сообщений в группах."""

from __future__ import annotations


def format_group_privacy_admin_warning(*, can_read_all_group_messages: bool | None) -> str | None:
    """None — privacy выключен или поле недоступно; иначе текст для админа."""
    if can_read_all_group_messages is not False:
        return None
    return (
        "⚠️ <b>Конфиденциальность группы</b>\n\n"
        "Бот не получает @, набранный вручную — пользователи видят тишину.\n"
        "Работает: <code>/remind@бот …</code> или @ из списка.\n\n"
        "Настройки группы → <b>Конфиденциальность</b> → разрешить боту читать все сообщения.\n"
        "Или BotFather → Bot Settings → Group Privacy → <b>Turn off</b>."
    )


def format_group_privacy_status(*, can_read_all_group_messages: bool | None) -> str:
    if can_read_all_group_messages is True:
        return "Конфиденциальность <b>выкл</b> — ручной @ доходит"
    if can_read_all_group_messages is False:
        return "Конфиденциальность <b>вкл</b> — только /remind или @ из списка"
    return "Конфиденциальность: <b>?</b>"


def format_group_privacy_user_hint(*, can_read_all_group_messages: bool | None) -> str:
    """Блок для welcome в группе, если privacy включён."""
    if can_read_all_group_messages is not False:
        return ""
    return (
        "\n\n🔒 <b>Конфиденциальность группы включена</b>\n"
        "Ручной @ бот <b>не получает</b> — ответа не будет.\n"
        "✅ Работает: <code>/remind@бот …</code> или @ из списка.\n"
        "Админам: Настройки группы → Конфиденциальность."
    )


def format_group_at_manual_warning() -> str:
    return "⚠️ @, набранный вручную, бот может не увидеть — используй /remind@бот или @ из списка."
