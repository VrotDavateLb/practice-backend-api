Система бронирования переговорных комнат и рабочих мест
REST API для управления ресурсами и бронированиями. Проект разработан на Python с использованием FastAPI, SQLAlchemy и PostgreSQL.

Возможности
• Создание, просмотр, редактирование и удаление ресурсов.
• Создание и просмотр бронирований.
• Отмена бронирований.
• Проверка доступности ресурсов.
• Поиск свободных ресурсов на заданный период.
• Проверка пересечения бронирований.
• Автоматическая документация API через Swagger.

Технологии
• Python
• FastAPI
• PostgreSQL
• SQLAlchemy
• Pydantic
• Pytest
• Docker

Структура проекта
app/
  main.py
  database.py
  models.py
  schemas.py
  routers/
database/
  schema.sql
  migrations/
docs/
tests/
requirements.txt
Dockerfile
docker-compose.yml
.env.example
README.md
Запуск проекта
Вариант 1. Через Docker

1. Установите Docker Desktop.
2. В корне проекта выполните:
docker compose up —build
После запуска API будет доступно по адресу:

http://localhost:8000

Вариант 2. Локальный запуск Windows

Создайте виртуальное окружение:

python -m venv venv
Активируйте его:

venv\Scripts\activate
Установите зависимости:

pip install -r requirements.txt
Создайте файл .env на основе .env.example и настройте подключение к базе данных PostgreSQL.

Запустите приложение:

uvicorn app.main:app —reload
Документация API
После запуска приложения откройте:

• Swagger UI: http://localhost:8000/docs
• ReDoc: http://localhost:8000/redoc
• Проверка состояния: http://localhost:8000/health

Примеры API-запросов
1. Создание ресурса

POST /resources
{
  «name»: «Переговорная №1»,
  «capacity»: 6,
  «location»: «2 этаж»,
  «is_active»: true
}
2. Получение списка ресурсов

GET /resources
curl http://localhost:8000/resources
3. Создание бронирования

POST /bookings
{
  «resource_id»: 1,
  «start_at»: «2027-01-10T10:00:00»,
  «end_at»: «2027-01-10T11:00:00»
}
4. Получение списка бронирований

GET /bookings
curl http://localhost:8000/bookings
5. Проверка свободных ресурсов

GET /resources/available
curl «http://localhost:8000/resources/available?start_at=2027-01-10T10:00:00&end_at=2027-01-10T11:00:00»
6. Отмена бронирования

DELETE /bookings/{id}
curl -X DELETE http://localhost:8000/bookings/1
Основные правила бронирования
• Нельзя создавать бронирования на прошедшее время.
• Время окончания должно быть позже времени начала.
• Максимальная продолжительность бронирования - 8 часов.
• Нельзя бронировать неактивные ресурсы.
• Пересекающиеся бронирования запрещены.
• После отмены бронирования временной интервал становится свободным.

Тестирование
Для запуска тестов выполните:

pytest -q
Дополнительная документация
Дополнительные материалы находятся в папке docs/.

Автор
Учебный проект. Система бронирования переговорных комнат и рабочих мест.
