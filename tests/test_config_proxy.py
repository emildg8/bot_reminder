import logging

from bot.config import Settings


def test_invalid_proxy_mode_falls_back_to_direct(caplog):
    with caplog.at_level(logging.WARNING):
        s = Settings(bot_token="x", proxy_mode="typo")
    assert s.proxy_mode == "direct"
    assert "PROXY_MODE" in caplog.text


def test_proxy_sync_bot_and_telegram():
    s = Settings(bot_token="x", bot_proxy="http://127.0.0.1:7897")
    assert s.telegram_proxy == "http://127.0.0.1:7897"
