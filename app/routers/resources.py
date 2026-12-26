from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Resource, Booking
from ..schemas import ResourceCreate, ResourceRead, ResourceUpdate

router = APIRouter(prefix="/resources", tags=["Resources"])

@router.post("", response_model=ResourceRead, status_code=201)
def create_resource(payload: ResourceCreate, db: Session = Depends(get_db)):
    item = Resource(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@router.get("/available", response_model=list[ResourceRead])
def available_resources(start_at: datetime, end_at: datetime, db: Session = Depends(get_db)):
    if end_at <= start_at:
        raise HTTPException(422, "end_at должен быть позже start_at")
    busy_ids = select(Booking.resource_id).where(
        Booking.status == "active",
        Booking.start_at < end_at,
        Booking.end_at > start_at,
    )
    return db.scalars(
        select(Resource).where(Resource.is_active.is_(True), ~Resource.id.in_(busy_ids))
    ).all()

@router.get("", response_model=list[ResourceRead])
def list_resources(active_only: bool = Query(False), db: Session = Depends(get_db)):
    stmt = select(Resource)
    if active_only:
        stmt = stmt.where(Resource.is_active.is_(True))
    return db.scalars(stmt.order_by(Resource.id)).all()

@router.get("/{resource_id}", response_model=ResourceRead)
def get_resource(resource_id: int, db: Session = Depends(get_db)):
    item = db.get(Resource, resource_id)
    if not item:
        raise HTTPException(404, "Ресурс не найден")
    return item

@router.put("/{resource_id}", response_model=ResourceRead)
def update_resource(resource_id: int, payload: ResourceUpdate, db: Session = Depends(get_db)):
    item = db.get(Resource, resource_id)
    if not item:
        raise HTTPException(404, "Ресурс не найден")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item

@router.delete("/{resource_id}", status_code=204)
def deactivate_resource(resource_id: int, db: Session = Depends(get_db)):
    item = db.get(Resource, resource_id)
    if not item:
        raise HTTPException(404, "Ресурс не найден")
    item.is_active = False
    db.commit()

@router.get("/{resource_id}/availability")
def resource_availability(
    resource_id: int, start_at: datetime, end_at: datetime, db: Session = Depends(get_db)
):
    resource = db.get(Resource, resource_id)
    if not resource or not resource.is_active:
        raise HTTPException(404, "Активный ресурс не найден")
    if end_at <= start_at:
        raise HTTPException(422, "end_at должен быть позже start_at")
    conflict = db.scalar(select(Booking.id).where(
        Booking.resource_id == resource_id,
        Booking.status == "active",
        Booking.start_at < end_at,
        Booking.end_at > start_at,
    ))
    return {"resource_id": resource_id, "available": conflict is None}
