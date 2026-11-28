"""Router RF-04: Registro e Importación de Concentraciones de Contaminantes (Responsable: Marco)."""
import io

import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_roles
from app.models.entities import PollutantReading, PollutantThreshold, Station, User
from app.schemas.domain import PollutantReadingCreate

router = APIRouter(prefix="/api/measurements", tags=["RF-04 Concentraciones de Contaminantes"])


@router.get("")
def list_measurements(
    pollutant_code: str | None = None,
    station_id: int | None = None,
    limit: int = 200,
    db: Session = Depends(get_db),
):
    query = db.query(PollutantReading)
    if pollutant_code:
        query = query.filter(PollutantReading.pollutant_code == pollutant_code.upper())
    if station_id:
        query = query.filter(PollutantReading.station_id == station_id)
    return query.order_by(PollutantReading.recorded_at.desc()).limit(limit).all()


@router.post("", status_code=status.HTTP_201_CREATED)
def create_measurement(
    payload: PollutantReadingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("administrador", "tecnico")),
):
    threshold = db.query(PollutantThreshold).filter_by(pollutant_code=payload.pollutant_code).first()
    if threshold and not (threshold.min_valid <= payload.value <= threshold.max_valid):
        raise HTTPException(
            status_code=400,
            detail=f"Valor fuera del rango configurable [{threshold.min_valid}, {threshold.max_valid}]",
        )
    reading = PollutantReading(**payload.model_dump(), recorded_by=current_user.id)
    db.add(reading)
    db.commit()
    db.refresh(reading)
    return reading


@router.post("/import-csv")
async def import_measurements_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("administrador", "tecnico")),
):
    content = await file.read()
    df = pd.read_csv(io.BytesIO(content)) if file.filename.endswith(".csv") else pd.read_excel(io.BytesIO(content))
    stations_by_code = {s.code: s.id for s in db.query(Station).all()}
    created = 0
    for _, row in df.iterrows():
        code = str(row["station_code"]).strip().upper()
        if code not in stations_by_code:
            continue
        db.add(
            PollutantReading(
                station_id=stations_by_code[code],
                pollutant_code=str(row["pollutant_code"]).strip().upper(),
                value=float(row["value"]),
                unit=str(row["unit"]).strip(),
                recorded_at=pd.to_datetime(row["recorded_at"]).to_pydatetime(),
                recorded_by=current_user.id,
            )
        )
        created += 1
    db.commit()
    return {"imported_measurements": created}
