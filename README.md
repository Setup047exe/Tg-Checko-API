# Telegram-бот для проверки контрагентов (Checko API)

Асинхронный Telegram-бот на Python для получения и кэширования информации о компаниях через API [Checko.ru](https://checko.ru).

## Стек технологий
* **Python 3.12+** и менеджер пакетов **uv**
* **aiogram** — работа с Telegram Bot API
* **SQLite + SQLAlchemy + Alembic** — хранение и кэширование данных о компаниях
* **Checko API** — источник данных о контрагентах

## Возможности
* Поиск информации о компаниях и предпринимателях по ИНН / ОГРН
* Локальное кэширование ответов в базе данных (`CacheDB.py`) для экономии запросов к API
* Белый список `white_list`
* Поддержка работы через прокси

## Установка и запуск

1. **Клонируйте репозиторий:**
   ```bash
   git clone https://github.com
   cd https://github.com/Setup047exe/Tg-Checko-API
   ```

2. **Установите зависимости через `uv`:**
   ```bash
   uv sync
   ```

3. **Настройте конфигурацию:**
   Скопируйте файл `settings.example.toml`, переименуйте его в `settings.toml` и впишите свои ключи:
   * `token` — токен бота от `@BotFather`
   * `api_key` — ключ доступа от `checko.ru`
   * `white_list` — Telegram ID администраторов и разрешённых пользователей
   * `url` — путь к базе данных (например, `sqlite+aiosqlite:///companies.db`)

4. **Примените миграции базы данных и запустите бота:**
   ```bash
   uv run alembic upgrade head
   uv run python -m main
   ```
