Система бронирования переговорных комнат и рабочих мест

REST API для управления ресурсами и бронированиями.

1. Технологии

* Python
* FastAPI
* PostgreSQL
* SQLAlchemy
* Pydantic
* Pytest
* Docker

2. Возможности

* Создание и управление ресурсами.
* Создание и просмотр бронирований.
* Отмена бронирований.
* Проверка доступности ресурсов.
* Поиск свободных ресурсов.
* Защита от пересекающихся бронирований.

3. Структура проекта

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
docker-compose.yml
Dockerfile
.env.example
README.md

4. Запуск через Docker

Установите Docker Desktop и выполните в корне проекта:

docker compose up --build

После запуска приложение будет доступно по адресу:

http://localhost:8000

5. Локальный запуск Windows

Создайте виртуальное окружение:

python -m venv venv

Активируйте его:

venv\Scripts\activate

Установите зависимости:

pip install -r requirements.txt

Создайте файл .env на основе .env.example и настройте подключение к PostgreSQL.

Запустите сервер:

uvicorn app.main:app --reload

6. Документация API

После запуска доступны:

* Swagger UI: http://localhost:8000/docs
* ReDoc: http://localhost:8000/redoc
* Health check: http://localhost:8000/health

7. Примеры API-запросов

Создание ресурса

POST /resources

{
  "name": "Переговорная №1",
  "capacity": 6,
  "location": "2 этаж",
  "is_active": true
}

Получение ресурсов

GET /resources

curl http://localhost:8000/resources

Создание бронирования

POST /bookings

{
  "resource_id": 1,
  "start_at": "2027-01-10T10:00:00",
  "end_at": "2027-01-10T11:00:00"
}

Получение бронирований

GET /bookings

curl http://localhost:8000/bookings

Поиск свободных ресурсов

GET /resources/available

curl "http://localhost:8000/resources/available?start_at=2027-01-10T10:00:00&end_at=2027-01-10T11:00:00"

Отмена бронирования

DELETE /bookings/{id}

curl -X DELETE http://localhost:8000/bookings/1

8. Правила бронирования

* Нельзя создавать бронирования на прошедшее время.
* Время окончания должно быть позже времени начала.
* Максимальная продолжительность бронирования - 8 часов.
* Нельзя бронировать неактивные ресурсы.
* Пересекающиеся бронирования запрещены.
* После отмены бронирования интервал становится свободным.

9. Тестирование

Запуск тестов:

pytest -q

10. Дополнительная документация

Дополнительные материалы находятся в папке docs/.

Автор

Учебный проект. Система бронирования переговорных комнат и рабочих мест.