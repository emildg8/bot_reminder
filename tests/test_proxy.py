from unittest.mock import patch

from bot.proxy import (
    DEFAULT_CLASH_MIXED_PORT,
    collect_proxy_candidates,
    get_local_clash_proxy_urls,
    _format_proxy_failure,
)


def test_collect_proxy_candidates_direct():
    with patch("bot.proxy.settings") as mock_settings:
        mock_settings.proxy_mode = "direct"
        mock_settings.bot_proxy = ""
        mock_settings.telegram_proxy = ""
        assert collect_proxy_candidates() == [None]


def test_collect_proxy_candidates_isolated_default():
    clash_urls = ("http://127.0.0.1:7897", "http://127.0.0.1:7890")
    with (
        patch("bot.proxy.settings") as mock_settings,
        patch("bot.proxy.get_local_clash_proxy_urls", return_value=clash_urls),
    ):
        mock_settings.proxy_mode = "isolated"
        mock_settings.bot_proxy = ""
        mock_settings.telegram_proxy = ""
        assert collect_proxy_candidates() == list(clash_urls)


def test_collect_proxy_candidates_isolated_explicit_first():
    explicit = "http://127.0.0.1:1080"
    clash_urls = ("http://127.0.0.1:7897", "http://127.0.0.1:7890")
    with (
        patch("bot.proxy.settings") as mock_settings,
        patch("bot.proxy.get_local_clash_proxy_urls", return_value=clash_urls),
    ):
        mock_settings.proxy_mode = "isolated"
        mock_settings.bot_proxy = explicit
        mock_settings.telegram_proxy = explicit
        result = collect_proxy_candidates()
        assert result[0] == explicit
        assert clash_urls[0] in result
        assert clash_urls[1] in result


def test_collect_proxy_candidates_deduplicates():
    clash = "http://127.0.0.1:7897"
    clash_urls = (clash, "http://127.0.0.1:7890")
    with (
        patch("bot.proxy.settings") as mock_settings,
        patch("bot.proxy.get_local_clash_proxy_urls", return_value=clash_urls),
    ):
        mock_settings.proxy_mode = "isolated"
        mock_settings.bot_proxy = clash
        mock_settings.telegram_proxy = clash
        result = collect_proxy_candidates()
        assert result.count(clash) == 1
        assert result == [clash, clash_urls[1]]


def test_get_local_clash_proxy_urls_skips_legacy_when_same_port():
    with patch("bot.proxy.get_clash_mixed_port", return_value=7890):
        assert get_local_clash_proxy_urls() == ("http://127.0.0.1:7890",)


def test_get_clash_mixed_port_default():
    from bot.proxy import get_clash_mixed_port

    with patch("pathlib.Path.is_file", return_value=False):
        assert get_clash_mixed_port() == DEFAULT_CLASH_MIXED_PORT


def test_format_proxy_failure_russian_hint():
    msg = _format_proxy_failure(
        ["http://127.0.0.1:7897", "http://127.0.0.1:7890"],
        ConnectionRefusedError("refused"),
    )
    assert "Не удалось подключиться к Telegram API" in msg
    assert "ensure-clash.ps1" in msg
    assert "PROXY_MODE=direct" in msg
