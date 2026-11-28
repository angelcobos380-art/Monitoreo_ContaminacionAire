"""Router RF-05: Registro e Historial de Variables Meteorológicas (Responsable: Marco)."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_roles
from app.models.entities import User, WeatherReading
from app.schemas.domain import WeatherReadingCreate

router = APIRouter(prefix="/api/weather", tags=["RF-05 Variables Meteorológicas"])


@router.get("")
def list_weather(station_id: int | None = None, limit: int = 200, db: Session = Depends(get_db)):
    query = db.query(WeatherReading)
    if station_id:
        query = query.filter(WeatherReading.station_id == station_id)
    return query.order_by(WeatherReading.recorded_at.desc()).limit(limit).all()


@router.post("", status_code=status.HTTP_201_CREATED)
def create_weather_reading(
    payload: WeatherReadingCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("administrador", "tecnico")),
):
    reading = WeatherReading(**payload.model_dump())
    db.add(reading)
    db.commit()
    db.refresh(reading)
    return reading
