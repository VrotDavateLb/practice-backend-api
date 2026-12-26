# Сервис бронирования переговорных комнат и рабочих мест

Единый проект содержит backend на FastAPI и схему PostgreSQL. Связь между приложением и базой данных настроена через SQLAlchemy.

## Состав проекта

- `app/` — REST API, модели, схемы и подключение к БД.
- `database/schema.sql` — SQL-схема PostgreSQL.
- `database/migrations/001_initial_schema.sql` — начальная SQL-миграция.
- `tests/` — автоматические тесты API и правил бронирования.
- `docs/api-endpoints.md` — описание API.
- `requirements.md` — требования к системе.

## Запуск через Docker (PostgreSQL + API)

Установите Docker Desktop, затем в корне проекта выполните:

```bash
docker compose up --build
```

После запуска:
- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- OpenAPI JSON: http://localhost:8000/openapi.json
- Проверка состояния: http://localhost:8000/health

При первом запуске Docker создаёт базу `booking_db` и применяет `database/schema.sql`. Данные сохраняются в Docker volume `booking_postgres_data`.

## Запуск локально без Docker

Требуется Python 3.11 или новее. По умолчанию используется SQLite, чтобы можно было быстро запустить API и тесты.

```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py -m uvicorn app.main:app --reload
```

Для PostgreSQL задайте переменную `DATABASE_URL` до запуска приложения. Пример находится в `.env.example`. Сам файл `.env` приложение автоматически не загружает, поэтому переменную нужно задать в окружении или использовать Docker Compose.

## Тестирование

```powershell
py -m pytest -v
```

Тесты используют изолированную SQLite in-memory базу. Это проверяет API и бизнес-правила, но не заменяет отдельный интеграционный тест на реальном PostgreSQL.

## Основные правила

- Время окончания позже времени начала.
- Нельзя создавать бронирование на прошедшее время.
- Максимальная длительность бронирования 8 часов.
- Неактивный ресурс нельзя бронировать.
- Активные бронирования одного ресурса не могут пересекаться.
- Интервалы полуоткрытые `[start_at, end_at)`, поэтому смежные бронирования разрешены.
- Отмена бронирования освобождает временной интервал.

## API

Полный список методов доступен в Swagger UI (`/docs`) и в `docs/api-endpoints.md`.
