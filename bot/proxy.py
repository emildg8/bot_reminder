"""Изолированный прокси для Telegram Bot API (farm / Clash)."""

import logging
import os
import re
import subprocess
import sys
from pathlib import Path

import aiohttp
from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
from aiogram.types import User

from bot.config import settings

logger = logging.getLogger(__name__)

DEFAULT_CLASH_MIXED_PORT = 7897
LEGACY_CLASH_HTTP_PORT = 7890
_FARM_ENSURE_CLASH = (
    Path(__file__).resolve().parent.parent.parent / "farm" / "scripts" / "ensure-clash.ps1"
)

try:
    from python_socks._errors import ProxyConnectionError
except ImportError:  # pragma: no cover
    ProxyConnectionError = type("ProxyConnectionError", (OSError,), {})  # type: ignore[misc, assignment]

_PROXY_PROBE_ERRORS: tuple[type[BaseException], ...] = (
    OSError,
    ConnectionError,
    aiohttp.ClientError,
    ProxyConnectionError,
    TimeoutError,
)


def get_clash_mixed_port() -> int:
    """Порт mixed-proxy Clash Verge (как в farm/scripts/clash-api.ps1)."""
    verge_yaml = (
        Path(os.environ.get("APPDATA", ""))
        / "io.github.clash-verge-rev.clash-verge-rev"
        / "verge.yaml"
    )
    if verge_yaml.is_file():
        for line in verge_yaml.read_text(encoding="utf-8").splitlines():
            match = re.match(r"^verge_mixed_port:\s*(\d+)", line)
            if match:
                return int(match.group(1))
    return DEFAULT_CLASH_MIXED_PORT


def get_local_clash_proxy_urls() -> tuple[str, ...]:
    primary = f"http://127.0.0.1:{get_clash_mixed_port()}"
    legacy = f"http://127.0.0.1:{LEGACY_CLASH_HTTP_PORT}"
    if legacy == primary:
        return (primary,)
    return (primary, legacy)


# Для тестов и обратной совместимости
LOCAL_CLASH_PORTS = get_local_clash_proxy_urls()


def get_bot_proxy() -> str:
    return settings.bot_proxy or settings.telegram_proxy


def collect_proxy_candidates() -> list[str | None]:
    mode = settings.proxy_mode.lower()
    if mode == "direct":
        return [None]

    seen: set[str] = set()
    ordered: list[str | None] = []

    def add(proxy: str | None) -> None:
        if not proxy:
            return
        proxy = proxy.strip()
        if not proxy or proxy in seen:
            return
        seen.add(proxy)
        ordered.append(proxy)

    explicit = get_bot_proxy()
    if explicit:
        add(explicit)

    if mode == "isolated":
        for p in get_local_clash_proxy_urls():
            add(p)
        if not ordered:
            ordered.append(None)
        return ordered

    if not ordered:
        ordered.append(None)
    return ordered


def _format_proxy_label(proxy: str | None) -> str:
    return proxy if proxy else "прямое подключение"


def _ensure_clash_via_farm() -> None:
    """Перед стартом: Clash + живая нода (farm/scripts/ensure-clash.ps1)."""
    if sys.platform != "win32" or settings.proxy_mode.lower() != "isolated":
        return
    if not _FARM_ENSURE_CLASH.is_file():
        logger.debug("ensure-clash.ps1 not found: %s", _FARM_ENSURE_CLASH)
        return
    logger.info("Ensuring Clash via farm script …")
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(_FARM_ENSURE_CLASH)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
            check=False,
        )
        if result.returncode == 0:
            logger.info("Clash ensure: OK")
        else:
            logger.warning(
                "Clash ensure failed (exit %s): %s",
                result.returncode,
                (result.stderr or result.stdout or "").strip(),
            )
    except Exception as exc:
        logger.warning("Clash ensure error: %s", exc)


def _format_proxy_failure(tried: list[str], last_error: BaseException | None) -> str:
    tried_list = ", ".join(tried) or "нет"
    if last_error is not None:
        detail = f"{type(last_error).__name__}: {last_error}"
    else:
        detail = "неизвестная ошибка"
    mixed_port = get_clash_mixed_port()
    return (
        f"Не удалось подключиться к Telegram API (пробовали: {tried_list}).\n"
        f"Последняя ошибка: {detail}\n"
        "Проверьте Clash Verge: mixed-port "
        f"{mixed_port}, активная нода в группе, подписка не просрочена.\n"
        "Запустите: .\\farm\\scripts\\ensure-clash.ps1 "
        "или .\\farm\\farm.ps1 start bot_reminder\n"
        "Если Telegram доступен без прокси — PROXY_MODE=direct в .env"
    )


async def create_telegram_bot(token: str) -> tuple[Bot, User, str | None]:
    """Подключается к Telegram API, перебирая кандидатов прокси."""
    _ensure_clash_via_farm()
    tried: list[str] = []
    last_error: BaseException | None = None

    for attempt in range(2):
        result, tried, last_error = await _try_proxy_candidates(token)
        if result is not None:
            return result
        if attempt == 0:
            logger.warning("Все прокси недоступны — повторная попытка после ensure-clash …")
            _ensure_clash_via_farm()

    raise RuntimeError(_format_proxy_failure(tried, last_error)) from last_error


async def _try_proxy_candidates(
    token: str,
) -> tuple[tuple[Bot, User, str | None] | None, list[str], BaseException | None]:
    candidates = collect_proxy_candidates()
    tried: list[str] = []
    last_error: BaseException | None = None

    for proxy in candidates:
        label = _format_proxy_label(proxy)
        tried.append(label)
        if proxy:
            logger.info("Trying Telegram proxy: %s", proxy)
        else:
            logger.info("Trying Telegram direct connection")

        session = AiohttpSession(proxy=proxy) if proxy else AiohttpSession()
        bot = Bot(
            token=token,
            session=session,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML),
        )
        try:
            me = await bot.get_me()
            return (bot, me, proxy), tried, last_error
        except _PROXY_PROBE_ERRORS as exc:
            last_error = exc
            logger.warning("Telegram через %s не удалось: %s", label, exc)
            await bot.session.close()
        except Exception:
            await bot.session.close()
            raise

    return None, tried, last_error
