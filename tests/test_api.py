from datetime import timedelta


def create_resource(client, active=True):
    response = client.post("/resources", json={
        "name": "Переговорная 1", "capacity": 6,
        "location": "Этаж 2", "is_active": active,
    })
    assert response.status_code == 201, response.text
    return response.json()["id"]


def booking_payload(resource_id, start, end):
    return {"resource_id": resource_id, "start_at": start.isoformat(), "end_at": end.isoformat()}


def test_health_and_docs(client):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/openapi.json").status_code == 200


def test_resource_crud_and_deactivation(client):
    resource_id = create_resource(client)
    assert client.get(f"/resources/{resource_id}").status_code == 200
    updated = client.put(f"/resources/{resource_id}", json={"capacity": 10})
    assert updated.status_code == 200
    assert updated.json()["capacity"] == 10
    assert client.delete(f"/resources/{resource_id}").status_code == 204
    assert client.get("/resources?active_only=true").json() == []


def test_create_booking_and_list(client, future_period):
    resource_id = create_resource(client)
    start, end = future_period
    response = client.post("/bookings", json=booking_payload(resource_id, start, end))
    assert response.status_code == 201, response.text
    booking_id = response.json()["id"]
    assert response.json()["status"] == "active"
    assert client.get("/bookings").status_code == 200
    assert client.get(f"/bookings/{booking_id}").status_code == 200


def test_overlapping_booking_rejected(client, future_period):
    resource_id = create_resource(client)
    start, end = future_period
    first = client.post("/bookings", json=booking_payload(resource_id, start, end))
    assert first.status_code == 201
    overlap = client.post("/bookings", json=booking_payload(resource_id, start + timedelta(minutes=30), end + timedelta(minutes=30)))
    assert overlap.status_code == 409


def test_adjacent_intervals_are_allowed(client, future_period):
    resource_id = create_resource(client)
    start, end = future_period
    assert client.post("/bookings", json=booking_payload(resource_id, start, end)).status_code == 201
    adjacent = client.post("/bookings", json=booking_payload(resource_id, end, end + timedelta(hours=1)))
    assert adjacent.status_code == 201


def test_cancelled_booking_releases_period(client, future_period):
    resource_id = create_resource(client)
    start, end = future_period
    created = client.post("/bookings", json=booking_payload(resource_id, start, end))
    booking_id = created.json()["id"]
    assert client.delete(f"/bookings/{booking_id}").status_code == 204
    recreated = client.post("/bookings", json=booking_payload(resource_id, start, end))
    assert recreated.status_code == 201


def test_inactive_or_missing_resource_cannot_be_booked(client, future_period):
    start, end = future_period
    inactive_id = create_resource(client, active=False)
    assert client.post("/bookings", json=booking_payload(inactive_id, start, end)).status_code == 404
    assert client.post("/bookings", json=booking_payload(999, start, end)).status_code == 404


def test_availability_endpoints(client, future_period):
    resource_id = create_resource(client)
    start, end = future_period
    query = f"start_at={start.isoformat().replace('+00:00', 'Z')}&end_at={end.isoformat().replace('+00:00', 'Z')}"
    assert client.get(f"/resources/{resource_id}/availability?{query}").json()["available"] is True
    assert resource_id in [r["id"] for r in client.get(f"/resources/available?{query}").json()]
    assert client.post("/bookings", json=booking_payload(resource_id, start, end)).status_code == 201
    assert client.get(f"/resources/{resource_id}/availability?{query}").json()["available"] is False
    assert resource_id not in [r["id"] for r in client.get(f"/resources/available?{query}").json()]


def test_invalid_period_rejected(client, future_period):
    resource_id = create_resource(client)
    start, end = future_period
    reversed_period = client.post("/bookings", json=booking_payload(resource_id, end, start))
    assert reversed_period.status_code == 422
    too_long = client.post("/bookings", json=booking_payload(resource_id, start, start + timedelta(hours=9)))
    assert too_long.status_code == 422


def test_past_booking_rejected(client):
    from datetime import datetime, timezone, timedelta
    resource_id = create_resource(client)
    start = datetime.now(timezone.utc) - timedelta(days=1)
    end = start + timedelta(hours=1)
    response = client.post("/bookings", json=booking_payload(resource_id, start, end))
    assert response.status_code == 422


def test_unknown_ids_return_404(client):
    assert client.get("/resources/999").status_code == 404
    assert client.get("/bookings/999").status_code == 404
    assert client.delete("/bookings/999").status_code == 404
    assert client.delete("/resources/999").status_code == 404


def test_cancelled_booking_does_not_block_new_booking(client, future_period):
    resource_id = create_resource(client)
    start, end = future_period
    first = client.post("/bookings", json=booking_payload(resource_id, start, end))
    assert first.status_code == 201
    assert client.delete(f"/bookings/{first.json()['id']}").status_code == 204
    second = client.post("/bookings", json=booking_payload(resource_id, start, end))
    assert second.status_code == 201


def test_availability_rejects_invalid_period(client, future_period):
    resource_id = create_resource(client)
    start, end = future_period
    response = client.get(
        f"/resources/{resource_id}/availability?start_at={end.isoformat().replace('+00:00', 'Z')}&end_at={start.isoformat().replace('+00:00', 'Z')}"
    )
    assert response.status_code == 422


def test_resource_validation(client):
    bad_capacity = client.post("/resources", json={
        "name": "Комната", "capacity": 0, "location": "Этаж 1"
    })
    assert bad_capacity.status_code == 422
    empty_name = client.post("/resources", json={
        "name": "", "capacity": 2, "location": "Этаж 1"
    })
    assert empty_name.status_code == 422


def test_timezone_offsets_are_normalized(client, future_period):
    resource_id = create_resource(client)
    start, end = future_period
    payload = booking_payload(resource_id, start, end)
    payload["start_at"] = start.astimezone(__import__("datetime").timezone(__import__("datetime").timedelta(hours=3))).isoformat()
    payload["end_at"] = end.astimezone(__import__("datetime").timezone(__import__("datetime").timedelta(hours=3))).isoformat()
    response = client.post("/bookings", json=payload)
    assert response.status_code == 201, response.text


def test_resource_update_rejects_null_for_required_fields(client):
    resource_id = create_resource(client)
    response = client.put(f"/resources/{resource_id}", json={"name": None})
    assert response.status_code == 422
    unchanged = client.get(f"/resources/{resource_id}").json()
    assert unchanged["name"] == "Переговорная 1"
