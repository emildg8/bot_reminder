from types import SimpleNamespace
from unittest.mock import MagicMock

from bot.keyboards.inline import list_page_keyboard, search_page_keyboard
from bot.services.reminder_display import format_confirm_summary_compact, format_reminder_list_line
from bot.services.nlp.schemas import ParsedReminder


def test_simple_list_line_no_hash_id():
    r = SimpleNamespace(
        id=5,
        kind="once",
        text="посуду",
        timezone="Europe/Moscow",
        next_run_at=None,
        interval_seconds=3600,
        daily_time=None,
        weekdays_mask=None,
        mention_telegram_id=None,
        mention_username=None,
    )
    line = format_reminder_list_line(r, simple=True)
    assert "#5" not in line
    assert "посуду" in line


def test_simple_list_keyboard():
    r = MagicMock(id=3, text="звонок", created_by_telegram_id=1)
    kb = list_page_keyboard([r], 1, 0, 1, simple=True)
    assert kb is not None
    assert "✏️" in kb.inline_keyboard[0][0].text
    assert "#" not in kb.inline_keyboard[0][0].text


def test_search_keyboard_uses_search_nav():
    r = MagicMock(id=3, text="звонок", created_by_telegram_id=1)
    kb = search_page_keyboard([r], 1, 0, 1, simple=True)
    assert kb.inline_keyboard[0][0].callback_data == "edit:3"


def test_confirm_summary_compact():
    parsed = ParsedReminder(text="таблетки", kind="once", delay_seconds=1800, run_at=None)
    summary = format_confirm_summary_compact([parsed], "Europe/Moscow")
    assert "таблетки" in summary
