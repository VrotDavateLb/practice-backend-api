from datetime import datetime, timezone, timedelta
from pydantic import BaseModel, ConfigDict, Field, model_validator, field_validator

class ResourceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    capacity: int = Field(ge=1)
    location: str = Field(min_length=1, max_length=200)
    is_active: bool = True

class ResourceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    capacity: int | None = Field(default=None, ge=1)
    location: str | None = Field(default=None, min_length=1, max_length=200)
    is_active: bool | None = None

    @model_validator(mode="after")
    def reject_null_for_supplied_fields(self):
        for field_name in ("name", "capacity", "location", "is_active"):
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(f"Поле {field_name} не может быть null")
        return self

class ResourceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    capacity: int
    location: str
    is_active: bool

class BookingCreate(BaseModel):
    resource_id: int = Field(gt=0)
    start_at: datetime
    end_at: datetime

    @model_validator(mode="after")
    def validate_period(self):
        start = self.start_at
        end = self.end_at
        if start.tzinfo is None:
            start = start.replace(tzinfo=timezone.utc)
        else:
            start = start.astimezone(timezone.utc)
        if end.tzinfo is None:
            end = end.replace(tzinfo=timezone.utc)
        else:
            end = end.astimezone(timezone.utc)
        self.start_at = start
        self.end_at = end
        if end <= start:
            raise ValueError("end_at должен быть позже start_at")
        if start <= datetime.now(timezone.utc):
            raise ValueError("Нельзя создавать бронирование в прошлом")
        if end - start > timedelta(hours=8):
            raise ValueError("Максимальная продолжительность бронирования — 8 часов")
        return self

class BookingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    resource_id: int
    start_at: datetime
    end_at: datetime
    status: str
    created_at: datetime
