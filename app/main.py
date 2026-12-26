from fastapi import FastAPI
from .database import Base, engine
from .routers import bookings, resources

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Booking Service API",
    description="Сервис бронирования переговорных комнат и рабочих мест",
    version="1.0.0",
)

app.include_router(resources.router)
app.include_router(bookings.router)

@app.get("/", tags=["Health"])
def root():
    return {"service": "Booking Service API", "status": "running"}

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
