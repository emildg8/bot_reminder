# ⏰ Telegram-бот «Напоминалка»

[![CI](https://github.com/emildg8/bot_reminder/actions/workflows/ci.yml/badge.svg)](https://github.com/emildg8/bot_reminder/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/emildg8/bot_reminder?label=release)](https://github.com/emildg8/bot_reminder/releases)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Coverage ≥65%](https://img.shields.io/badge/coverage-≥65%25-green.svg)](.github/workflows/ci.yml)

**Версия:** [v3.47.0](CHANGELOG.md) · **Product v1.0** · **622 теста** · [статус проекта](docs/PROJECT-COMPLETE.md)

Готовый Telegram-бот на русском: напиши «через час созвон», надиктуй голосом или отправь кружочек — бот разберёт время и напомнит. Работает в **личке**, **группах** и **каналах**.

---

## 📸 Как это выглядит

| Главное меню | Подтверждение |
|:---:|:---:|
| ![Главное меню](docs/screenshots/01-start-menu.png?v=3) | ![Подтверждение](docs/screenshots/02-confirm.png?v=3) |

| Список | Статус в группе |
|:---:|:---:|
| ![Список](docs/screenshots/03-list.png?v=3) | ![Статус в группе](docs/screenshots/04-group-status.png?v=3) |

| Отложить в личке |
|:---:|
| ![Отложить в личке](docs/screenshots/05-snooze-dm.png?v=3) |

---

## 🚀 За 3 шага — запуск

### 1. Склонируй и установи

```bash
git clone https://github.com/emildg8/bot_reminder.git
cd bot_reminder

python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux / macOS:
source .venv/bin/activate

pip install -r requirements-dev.txt
```

### 2. Настрой `.env`

```bash
cp .env.example .env   # Windows: copy .env.example .env
```

Минимум в `.env`:

| Переменная | Что указать |
|------------|-------------|
| `BOT_TOKEN` | Токен от [@BotFather](https://t.me/BotFather) |
| `ADMIN_TELEGRAM_IDS` | Твой Telegram id ([@userinfobot](https://t.me/userinfobot)) |

Опционально: `GROQ_API_KEY` — голос и умный парсинг без ffmpeg.

### 3. Запусти

```bash
python -m bot.main
```

В Telegram: `/start` → «через 30 минут выпить воды» → подтверди ✅.

### 🐳 Docker (альтернатива)

```bash
cp .env.example .env
# заполни BOT_TOKEN и ADMIN_TELEGRAM_IDS
docker compose up -d --build
docker compose logs -f bot
```

---

## ✨ Возможности

- 📝 **Текст** — «через 3–4 часа», «завтра в 14:00», «каждый день в 9:00», «по будням»
- 🎤 **Голос и кружочек** — STT через Groq (или локальный Whisper + ffmpeg)
- ⏰ **Отложить** — кнопки − / + и пресеты в `/settings`
- 📔 **Дневник** — `/journal`, история, статистика за месяц
- 👥 **Группы и каналы** — `/remind@бот`, confirm в личку, срабатывание в чате
- 👤 **На участника** — `@user` или ответ на сообщение + фраза

**Стек:** Python 3.11+ · [aiogram 3](https://docs.aiogram.dev/) · SQLAlchemy · APScheduler · NLP + LLM fallback

---

## 📋 Команды

### В меню Telegram (~8)

**Личка:** `/start` · `/list` · `/menu` · `/settings` · `/timezone` · `/help` · `/cancel` · `/about`

**Группа:** `/remind` · `/list` · `/edit` · `/delete` · `/status` · `/pause` · `/timezone` · `/help`

Полный список — в `/help` и кнопке **⋯ Ещё**.

### Ещё полезное

| Команда | Описание |
|---------|----------|
| `/journal` `/history` `/stats` | Дневник, история, статистика |
| `/search` `/edit` `/delete` | Поиск, изменение, удаление |
| `/export` `/import` | Резервная копия JSON |
| `/pause` `/resume` `/clear` | Пауза чата, возобновление, очистка (группы) |

### Админ бота

Нужен `ADMIN_TELEGRAM_IDS` в `.env`: `/health` · `/ping` · `/update` · `/sysinfo` · `/admin` · `/adminmode`

---

## 👥 Группы и каналы

```
Личка   → текст / голос → confirm → напоминание
Группа  → /remind@бот … → confirm в личку → fire в группу
Канал   → /remind@бот … → публикация в канал
```

**Три правила:**

1. **Group Privacy** в BotFather → **Turn off**, если нужен `@бот` в тексте (иначе только `/remind@бот`).
2. **На участника:** `@user` из списка или **ответ** на сообщение — [гайд](docs/guides/group-assignee.md).
3. Кнопки **✅ Выполнено** / **⏰ Отложить** после срабатывания — в **личке** с ботом.

Подробнее: [docs/guides/groups-and-channels.md](docs/guides/groups-and-channels.md)

---

## 🔧 Сделать под себя (fork)

1. **Fork** репозитория на GitHub.
2. Создай бота в [@BotFather](https://t.me/BotFather) → получи `BOT_TOKEN`.
3. В `.env`:
   - `BOT_TOKEN=...`
   - `ADMIN_TELEGRAM_IDS=твой_id` (через [@userinfobot](https://t.me/userinfobot))
4. Опционально: описание бота в BotFather, `STARS_TIPS_ENABLED=true` для `/thanks`.
5. Запусти `python -m bot.main` или Docker.

### Админ не работает?

Если `/health` отвечает «только администраторам»:

1. Проверь id в [@userinfobot](https://t.me/userinfobot).
2. Пропиши в `.env`: `ADMIN_TELEGRAM_IDS=твой_id`.
3. Перезапусти бота.

Если включён **режим пользователя** (для теста UX), бот напишет об этом — переключись: `/adminmode admin`.

---

## ⚙️ Конфигурация

| Переменная | Обязательно | Описание |
|------------|-------------|----------|
| `BOT_TOKEN` | ✅ | Токен Telegram |
| `ADMIN_TELEGRAM_IDS` | ✅ для админки | id через запятую |
| `GROQ_API_KEY` | рекомендуется | LLM + STT (голос без ffmpeg) |
| `DEFAULT_TIMEZONE` | — | По умолчанию `Europe/Moscow` |
| `PROXY_MODE` | — | `isolated` (Clash) или `direct` |

Полный список — [.env.example](.env.example).

**Данные:** SQLite (`data/reminders.db`), миграции Alembic при старте, бэкапы `data/backups/`.

---

## 🛠 Разработка

```bash
make install-dev
make lint          # ruff
make test          # pytest, coverage ≥65%
make verify        # verify_ops + doc metrics
make run
```

```
bot/
  handlers/     # aiogram routers
  services/     # NLP, scheduler, collective UX
  db/           # models, repository
  keyboards/    # inline + reply
tests/          # 622 теста
scripts/        # deploy, backup, screenshots
docs/           # guides, releases
```

[CONTRIBUTING.md](CONTRIBUTING.md)

---

## 🚢 Деплой

**Рекомендуется:** локально, Docker или свой VPS — см. [быстрый старт](#-за-3-шага--запуск).

**CI:** push в `main` → GitHub Actions (ruff + pytest).

**Legacy (Wispbyte):** если хостите на Wispbyte — [.github/DEPLOY.md](.github/DEPLOY.md).

Бот умеет тянуть обновления с GitHub (`AUTO_UPDATE_ENABLED`, по умолчанию каждые 30 мин).

---

## 📚 Документация

| Документ | Описание |
|----------|----------|
| [CHANGELOG.md](CHANGELOG.md) | История версий |
| [docs/releases/v3.47.0.md](docs/releases/v3.47.0.md) | **Текущий релиз** |
| [docs/PROJECT-COMPLETE.md](docs/PROJECT-COMPLETE.md) | Статус Product v1.0 |
| [docs/README.md](docs/README.md) | Оглавление docs |
| [docs/guides/groups-and-channels.md](docs/guides/groups-and-channels.md) | Группы и каналы |
| [docs/guides/admin-mode.md](docs/guides/admin-mode.md) | Режим админа / пользователя |
| [docs/guides/quality-metrics.md](docs/guides/quality-metrics.md) | Тесты и CI |

---

## 📄 Лицензия

MIT — см. [LICENSE](LICENSE).

**Репозиторий:** [github.com/emildg8/bot_reminder](https://github.com/emildg8/bot_reminder)
