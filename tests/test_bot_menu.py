from bot.services.bot_menu import COLLECTIVE_COMMANDS, PRIVATE_COMMANDS


def test_private_commands_compact():
    assert len(PRIVATE_COMMANDS) == 8
    names = {c.command for c in PRIVATE_COMMANDS}
    assert "start" in names
    assert "export" not in names
    assert "ping" not in names


def test_collective_commands_compact():
    assert len(COLLECTIVE_COMMANDS) == 8
    names = {c.command for c in COLLECTIVE_COMMANDS}
    assert "remind" in names
    assert "status" in names
    assert "resume" not in names
