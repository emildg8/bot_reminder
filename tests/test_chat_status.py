from bot.services.chat_ctx import ChatKind
from bot.texts.messages import format_group_status_cheat_sheet, format_status


def test_group_status_includes_cheat_sheet():
    text = format_status(
        count=2,
        paused=False,
        tz="Europe/Moscow",
        tz_scope="группы",
        chat_kind=ChatKind.SUPERGROUP,
        group_cheat_sheet=format_group_status_cheat_sheet("mybot"),
    )
    assert "Шпаргалка" in text
    assert "/remind@mybot" in text
    assert "📡" in text
