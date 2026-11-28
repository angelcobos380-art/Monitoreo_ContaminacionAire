"""Router RF-08 y RF-09: Comparación Temporal y Resúmenes para Reportes (Responsable: Marco)."""
from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import PollutantReading, Station

router = APIRouter(prefix="/api/reports", tags=["RF-08 y RF-09 Comparación Temporal y Reportes"])


@router.get("/by-station")
def summary_by_station(pollutant_code: str = "PM25", db: Session = Depends(get_db)):
    rows = (
        db.query(
            Station.code,
            Station.name,
            func.count(PollutantReading.id).label("samples"),
            func.min(PollutantReading.value).label("min_value"),
            func.max(PollutantReading.value).label("max_value"),
            func.avg(PollutantReading.value).label("avg_value"),
        )
        .join(PollutantReading, PollutantReading.station_id == Station.id)
        .filter(PollutantReading.pollutant_code == pollutant_code.upper())
        .group_by(Station.id)
        .order_by(func.avg(PollutantReading.value).desc())
        .all()
    )
    return [dict(row._mapping) for row in rows]


@router.get("/compare-dates")
def compare_dates(
    pollutant_code: str,
    date_a_start: datetime,
    date_a_end: datetime,
    date_b_start: datetime,
    date_b_end: datetime,
    db: Session = Depends(get_db),
):
    """Compara promedios y picos entre dos periodos de tiempo (RF-08.2)."""
    def query_period(start: datetime, end: datetime):
        rows = (
            db.query(
                Station.code,
                Station.name,
                func.avg(PollutantReading.value).label("avg_val"),
                func.max(PollutantReading.value).label("max_val"),
            )
            .join(PollutantReading, PollutantReading.station_id == Station.id)
            .filter(
                PollutantReading.pollutant_code == pollutant_code.upper(),
                PollutantReading.recorded_at >= start,
                PollutantReading.recorded_at <= end,
            )
            .group_by(Station.id)
            .all()
        )
        return [dict(r._mapping) for r in rows]

    return {
        "pollutant_code": pollutant_code.upper(),
        "period_a": query_period(date_a_start, date_a_end),
        "period_b": query_period(date_b_start, date_b_end),
    }
