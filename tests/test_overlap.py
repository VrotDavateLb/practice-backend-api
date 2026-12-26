from datetime import datetime, timedelta, timezone
from app.schemas import BookingCreate
import pytest
from pydantic import ValidationError

def future_time():
    return datetime.now(timezone.utc) + timedelta(days=2)

def test_end_must_be_after_start():
    start = future_time()
    with pytest.raises(ValidationError):
        BookingCreate(resource_id=1, start_at=start, end_at=start)

def test_booking_cannot_exceed_eight_hours():
    start = future_time()
    with pytest.raises(ValidationError):
        BookingCreate(resource_id=1, start_at=start, end_at=start + timedelta(hours=9))

def test_valid_booking_payload():
    start = future_time()
    booking = BookingCreate(resource_id=1, start_at=start, end_at=start + timedelta(hours=1))
    assert booking.end_at > booking.start_at
