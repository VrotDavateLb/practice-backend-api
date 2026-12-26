# REST API эндпоинты

| Метод | Endpoint | Назначение |
|---|---|---|
| GET | `/resources` | Получить список ресурсов |
| POST | `/resources` | Создать ресурс |
| GET | `/resources/{resource_id}` | Получить ресурс по ID |
| PUT | `/resources/{resource_id}` | Изменить ресурс |
| DELETE | `/resources/{resource_id}` | Деактивировать ресурс |
| GET | `/resources/available` | Найти свободные ресурсы на период |
| GET | `/resources/{resource_id}/availability` | Проверить занятость ресурса |
| POST | `/bookings` | Создать бронирование |
| GET | `/bookings` | Получить список бронирований |
| GET | `/bookings/{booking_id}` | Получить бронирование по ID |
| DELETE | `/bookings/{booking_id}` | Отменить бронирование |

## Пример POST /bookings

```json
{
  "resource_id": 1,
  "start_at": "2027-01-10T10:00:00Z",
  "end_at": "2027-01-10T11:00:00Z"
}
```

При пересечении с активной бронью API возвращает HTTP 409.
