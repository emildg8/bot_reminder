#!/usr/bin/env python3
"""Render Telegram-style mock screenshots for README (docs/screenshots/)."""

from __future__ import annotations

import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "screenshots"

BG = "#0E1621"
BOT_BUBBLE = "#182533"
USER_BUBBLE = "#2B5278"
TEXT = "#FFFFFF"
MUTED = "#8B9BA5"
KEYBOARD_BG = "#17212B"
KEY_BTN = "#2B5278"
INLINE_BTN = "#2B5278"
ACCENT = "#6AB2F2"
W, H = 390, 720

_FONT_TEXT = [
    "C:/Windows/Fonts/segoeui.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]
_FONT_TEXT_BOLD = [
    "C:/Windows/Fonts/segoeuib.ttf",
    *_FONT_TEXT,
]
_FONT_EMOJI = [
    "C:/Windows/Fonts/seguiemj.ttf",
    "/System/Library/Fonts/Apple Color Emoji.ttc",
    "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
]

_EMOJI_CLUSTER = re.compile(
    r"[\U0001F1E0-\U0001FAFF\U00002600-\U000027BF\U00002300-\U000023FF"
    r"\U00002190-\U000021FF\U0000FE0F\U0000200D]+|[\u2600-\u27BF\u2705\u274C\u270F\u26A1\u2795\u23F0\u23ED\u23EE\u23EF\u23F8\u23F9\u23FA\u23FB\u23FC\u23FD\u23FE\u23FF\u2B50\u2728\u2753\u2757]+"
)


def _pick_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    return _pick_font(_FONT_TEXT_BOLD if bold else _FONT_TEXT, size)


def _font_emoji(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    return _pick_font(_FONT_EMOJI, max(size + 2, 14))


def _split_runs(text: str) -> list[tuple[str, bool]]:
    runs: list[tuple[str, bool]] = []
    pos = 0
    for match in _EMOJI_CLUSTER.finditer(text):
        if match.start() > pos:
            runs.append((text[pos : match.start()], False))
        runs.append((match.group(), True))
        pos = match.end()
    if pos < len(text):
        runs.append((text[pos:], False))
    return runs or [("", False)]


def _measure(text: str, font: ImageFont.ImageFont, font_e: ImageFont.ImageFont) -> float:
    width = 0.0
    for chunk, is_emoji in _split_runs(text):
        if not chunk:
            continue
        width += font_e.getlength(chunk) if is_emoji else font.getlength(chunk)
    return width


def _draw_mixed(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    text: str,
    font: ImageFont.ImageFont,
    font_e: ImageFont.ImageFont,
    *,
    fill: str = TEXT,
) -> None:
    cx = x
    for chunk, is_emoji in _split_runs(text):
        if not chunk:
            continue
        f = font_e if is_emoji else font
        draw.text((cx, y - 1 if is_emoji else y), chunk, fill=fill, font=f, embedded_color=is_emoji)
        cx += f.getlength(chunk)


def _wrap(text: str, font: ImageFont.ImageFont, font_e: ImageFont.ImageFont, max_w: int) -> list[str]:
    lines: list[str] = []
    for para in text.split("\n"):
        if not para:
            lines.append("")
            continue
        words = para.split()
        cur = ""
        for word in words:
            test = f"{cur} {word}".strip()
            if _measure(test, font, font_e) <= max_w:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines or [""]


def _bubble(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    *,
    user: bool = False,
    max_w: int = 260,
) -> int:
    font = _font(15)
    font_e = _font_emoji(15)
    lines: list[str] = []
    for para in text.split("\n"):
        lines.extend(_wrap(para, font, font_e, max_w) if para else [""])
    pad_x, pad_y = 12, 10
    line_h = 22
    bh = pad_y * 2 + line_h * len(lines)
    bw = min(max_w + pad_x * 2, W - 40)
    if user:
        bx = W - bw - 16
        color = USER_BUBBLE
    else:
        bx = 16
        color = BOT_BUBBLE
    draw.rounded_rectangle((bx, y, bx + bw, y + bh), radius=14, fill=color)
    ty = y + pad_y
    for line in lines:
        _draw_mixed(draw, bx + pad_x, ty, line, font, font_e)
        ty += line_h
    return y + bh + 10


def _inline_row(draw: ImageDraw.ImageDraw, y: int, labels: list[str]) -> int:
    font = _font(14)
    font_e = _font_emoji(14)
    x = 16
    for label in labels:
        tw = _measure(label, font, font_e) + 24
        draw.rounded_rectangle((x, y, x + tw, y + 36), radius=10, fill=INLINE_BTN)
        _draw_mixed(draw, x + 12, y + 9, label, font, font_e, fill=ACCENT)
        x += tw + 8
    return y + 46


def _keyboard(draw: ImageDraw.ImageDraw, rows: list[list[str]], y_start: int) -> None:
    draw.rectangle((0, y_start, W, H), fill=KEYBOARD_BG)
    y = y_start + 8
    font = _font(14)
    font_e = _font_emoji(14)
    for row in rows:
        btn_w = (W - 32 - 8 * (len(row) - 1)) // len(row)
        x = 16
        for label in row:
            draw.rounded_rectangle((x, y, x + btn_w, y + 40), radius=8, fill=KEY_BTN)
            tw = _measure(label, font, font_e)
            _draw_mixed(draw, x + (btn_w - tw) / 2, y + 11, label, font, font_e)
            x += btn_w + 8
        y += 48
    draw.rectangle((16, H - 52, W - 16, H - 12), outline=MUTED, width=1)
    _draw_mixed(draw, 24, H - 44, "Например: через 3-4 часа созвон…", _font(13), _font_emoji(13), fill=MUTED)


def _save(name: str, draw_fn) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    _draw_mixed(draw, 16, 12, "Напоминалка", _font(13), _font_emoji(13), fill=MUTED)
    draw_fn(draw)
    path = OUT / name
    img.save(path, optimize=True)
    print(f"Wrote {path}")


def shot_start(draw: ImageDraw.ImageDraw) -> None:
    y = 40
    y = _bubble(
        draw,
        16,
        y,
        "👋 Напоминалка\n\n"
        "Напиши фразу, отправь голос или кружочек — "
        "я разберу время и создам напоминание.\n\n"
        "📋 Список · 📔 Дневник · 📊 Статистика — кнопки внизу.\n"
        "🕐 Часовой пояс (личный): Москва",
        max_w=300,
    )
    _keyboard(
        draw,
        [
            ["➕ Создать", "📋 Список"],
            ["📔 Дневник", "📊 Статистика"],
            ["⋯ Ещё"],
        ],
        520,
    )


def shot_confirm(draw: ImageDraw.ImageDraw) -> None:
    y = 40
    y = _bubble(draw, 16, y, "через 30 минут выпить воды", user=True)
    y = _bubble(
        draw,
        16,
        y,
        "📌 Проверь напоминание\n\n"
        "🕐 Сегодня, 17:46\n"
        "📝 выпить воды\n\n"
        "Подтверди:",
        max_w=300,
    )
    _inline_row(draw, y, ["✅ Создать", "❌ Отмена"])


def shot_list(draw: ImageDraw.ImageDraw) -> None:
    y = 40
    y = _bubble(draw, 16, y, "/list", user=True)
    y = _bubble(
        draw,
        16,
        y,
        "📋 Активные напоминания (2)\n\n"
        "1. 🕐 Завтра, 09:00\n   утренняя зарядка\n\n"
        "2. 🕐 Сб, 14:00\n   созвон с командой",
        max_w=300,
    )
    _inline_row(draw, y, ["✏️ 1", "🗑", "✏️ 2", "🗑"])


def shot_group_status(draw: ImageDraw.ImageDraw) -> None:
    y = 40
    y = _bubble(draw, 16, y, "/status", user=True)
    _bubble(
        draw,
        16,
        y,
        "📡 Статус · 3.47.0\n\n"
        "📋 Активных: 3\n"
        "⚡ Состояние: активны\n"
        "🕐 Часовой пояс (чата): Москва\n"
        "✅ Бот может публиковать напоминания\n\n"
        "Шпаргалка\n"
        "• /remind@бот через 30 мин …\n"
        "• @бот + @user + фраза\n"
        "• Подтверждение — в личке\n"
        "• /edit · /delete N yes",
        max_w=310,
    )


def shot_snooze(draw: ImageDraw.ImageDraw) -> None:
    y = 40
    y = _bubble(
        draw,
        16,
        y,
        "⏰ Напоминание\n\n"
        "📝 выпить воды\n"
        "🕐 Сегодня, 17:16",
        max_w=280,
    )
    y = _inline_row(draw, y, ["✅ Выполнено", "⏰ Отложить"])
    _bubble(
        draw,
        16,
        y,
        "💡 Отложить — в личке: кнопки − / + "
        "или пресеты в ⚙️ Настройках отложения",
        max_w=300,
    )


def main() -> None:
    _save("01-start-menu.png", shot_start)
    _save("02-confirm.png", shot_confirm)
    _save("03-list.png", shot_list)
    _save("04-group-status.png", shot_group_status)
    _save("05-snooze-dm.png", shot_snooze)


if __name__ == "__main__":
    main()
