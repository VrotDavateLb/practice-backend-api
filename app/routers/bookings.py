from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Booking, Resource
from ..schemas import BookingCreate, BookingRead

router = APIRouter(prefix="/bookings", tags=["Bookings"])

@router.post("", response_model=BookingRead, status_code=201)
def create_booking(payload: BookingCreate, db: Session = Depends(get_db)):
    # Блокировка строки ресурса сериализует одновременные попытки бронирования
    # одного ресурса в PostgreSQL до завершения проверки и вставки.
    resource = db.scalar(
        select(Resource).where(Resource.id == payload.resource_id).with_for_update()
    )
    if not resource or not resource.is_active:
        raise HTTPException(404, "Активный ресурс не найден")

    # Полуоткрытые интервалы [start_at, end_at):
    # касание границ (10:00–11:00 и 11:00–12:00) разрешено.
    conflict = db.scalar(select(Booking.id).where(
        Booking.resource_id == payload.resource_id,
        Booking.status == "active",
        Booking.start_at < payload.end_at,
        Booking.end_at > payload.start_at,
    ))
    if conflict is not None:
        raise HTTPException(409, "Ресурс уже забронирован на это время")

    booking = Booking(**payload.model_dump(), status="active")
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking

@router.get("", response_model=list[BookingRead])
def list_bookings(resource_id: int | None = Query(default=None), db: Session = Depends(get_db)):
    stmt = select(Booking)
    if resource_id is not None:
        stmt = stmt.where(Booking.resource_id == resource_id)
    return db.scalars(stmt.order_by(Booking.start_at)).all()

@router.get("/{booking_id}", response_model=BookingRead)
def get_booking(booking_id: int, db: Session = Depends(get_db)):
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(404, "Бронирование не найдено")
    return booking

@router.delete("/{booking_id}", status_code=204)
def cancel_booking(booking_id: int, db: Session = Depends(get_db)):
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(404, "Бронирование не найдено")
    booking.status = "cancelled"
    db.commit()
