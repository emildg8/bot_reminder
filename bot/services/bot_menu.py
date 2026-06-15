from aiogram import Bot
from aiogram.types import (
    BotCommand,
    BotCommandScopeAllGroupChats,
    BotCommandScopeChat,
    BotCommandScopeDefault,
)

from bot.config import settings


# Видимые в меню Telegram (~8); остальное — reply «Ещё» и /help
PRIVATE_COMMANDS = [
    BotCommand(command="start", description="Главное меню"),
    BotCommand(command="list", description="Активные напоминания"),
    BotCommand(command="menu", description="Показать кнопки"),
    BotCommand(command="settings", description="Настройки отложения"),
    BotCommand(command="timezone", description="Часовой пояс"),
    BotCommand(command="help", description="Справка"),
    BotCommand(command="cancel", description="Отменить режим"),
    BotCommand(command="about", description="О боте"),
]

COLLECTIVE_COMMANDS = [
    BotCommand(command="remind", description="Создать напоминание"),
    BotCommand(command="list", description="Активные напоминания"),
    BotCommand(command="edit", description="Изменить напоминание"),
    BotCommand(command="delete", description="Удалить своё"),
    BotCommand(command="status", description="Статус и шпаргалка"),
    BotCommand(command="pause", description="Пауза"),
    BotCommand(command="timezone", description="Часовой пояс чата"),
    BotCommand(command="help", description="Справка"),
]

CHANNEL_COMMANDS = [
    BotCommand(command="remind", description="Напоминание в канале"),
    BotCommand(command="list", description="Активные"),
    BotCommand(command="pause", description="Пауза"),
    BotCommand(command="resume", description="Возобновить"),
    BotCommand(command="timezone", description="Часовой пояс"),
    BotCommand(command="status", description="Статус"),
    BotCommand(command="help", description="Справка"),
]


async def setup_bot_commands(bot: Bot) -> None:
    commands = list(PRIVATE_COMMANDS)
    from bot.services.stars_tips import tips_enabled

    if tips_enabled():
        commands.append(
            BotCommand(command="thanks", description="Сказать спасибо автору (Stars)")
        )
    await bot.set_my_commands(commands, scope=BotCommandScopeDefault())
    await bot.set_my_commands(COLLECTIVE_COMMANDS, scope=BotCommandScopeAllGroupChats())
    from bot.services.admin_mode import setup_all_admin_command_menus

    await setup_all_admin_command_menus(bot)


async def setup_channel_commands(bot: Bot, chat_id: int) -> None:
    await bot.set_my_commands(CHANNEL_COMMANDS, scope=BotCommandScopeChat(chat_id=chat_id))


async def setup_bot_profile(bot: Bot) -> None:
    await bot.set_my_description(settings.bot_description)
    await bot.set_my_short_description(settings.bot_short_description)
