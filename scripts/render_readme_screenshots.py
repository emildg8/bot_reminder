#!/usr/bin/env python3
"""Render Telegram-style mock screenshots for README (docs/screenshots/)."""

from __future__ import annotations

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


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    if bold:
        candidates = [
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            *candidates,
        ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _wrap(text: str, font: ImageFont.ImageFont, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        test = f"{cur} {w}".strip()
        if font.getlength(test) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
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
    lines = []
    for para in text.split("\n"):
        lines.extend(_wrap(para, font, max_w) if para else [""])
    pad_x, pad_y = 12, 10
    line_h = 20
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
        draw.text((bx + pad_x, ty), line, fill=TEXT, font=font)
        ty += line_h
    return y + bh + 10


def _inline_row(draw: ImageDraw.ImageDraw, y: int, labels: list[str]) -> int:
    font = _font(14)
    x = 16
    for label in labels:
        tw = font.getlength(label) + 24
        draw.rounded_rectangle((x, y, x + tw, y + 36), radius=10, fill=INLINE_BTN)
        draw.text((x + 12, y + 9), label, fill=ACCENT, font=font)
        x += tw + 8
    return y + 46


def _keyboard(draw: ImageDraw.ImageDraw, rows: list[list[str]], y_start: int) -> None:
    draw.rectangle((0, y_start, W, H), fill=KEYBOARD_BG)
    y = y_start + 8
    font = _font(14)
    for row in rows:
        btn_w = (W - 32 - 8 * (len(row) - 1)) // len(row)
        x = 16
        for label in row:
            draw.rounded_rectangle((x, y, x + btn_w, y + 40), radius=8, fill=KEY_BTN)
            tw = font.getlength(label)
            draw.text((x + (btn_w - tw) / 2, y + 11), label, fill=TEXT, font=font)
            x += btn_w + 8
        y += 48
    draw.rectangle((16, H - 52, W - 16, H - 12), outline=MUTED, width=1)
    draw.text((24, H - 44), "Например: через 3-4 часа созвон…", fill=MUTED, font=_font(13))


def _save(name: str, draw_fn) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw.text((16, 12), "Напоминалка", fill=MUTED, font=_font(13))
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
        "🕐 Часовой пояс (личный): Europe/Moscow",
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
    _inline_row(draw, y, ["✏️ 1", "🗑 1", "✏️ 2", "🗑 2"])


def shot_group_status(draw: ImageDraw.ImageDraw) -> None:
    y = 40
    y = _bubble(draw, 16, y, "/status", user=True)
    _bubble(
        draw,
        16,
        y,
        "📡 Статус · v3.47.0\n\n"
        "📋 Активных: 3\n"
        "⚡️ Состояние: ▶️ активны\n"
        "🕐 Часовой пояс (чата): Europe/Moscow\n"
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
    y = _inline_row(draw, y, ["✅ Готово", "⏰ Отложить"])
    _bubble(
        draw,
        16,
        y,
        "💡 Отложить — в личке с ботом: кнопки − / + "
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
