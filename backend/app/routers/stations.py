"""Router RF-01 y RF-03: Coordenadas, Polígonos y Estaciones de Monitoreo (Responsable: Marco)."""
import io

import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_roles
from app.models.entities import Station, StudyPolygon, User
from app.schemas.domain import PolygonCreate, StationCreate, StationResponse

router = APIRouter(prefix="/api/stations", tags=["RF-01 y RF-03 Estaciones y Geografía"])


@router.get("", response_model=list[StationResponse])
def list_stations(only_active: bool = False, db: Session = Depends(get_db)):
    query = db.query(Station)
    if only_active:
        query = query.filter(Station.is_active.is_(True))
    return query.order_by(Station.code).all()


@router.post("", response_model=StationResponse, status_code=status.HTTP_201_CREATED)
def create_station(
    payload: StationCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("administrador", "tecnico")),
):
    if db.query(Station).filter(Station.code == payload.code.upper()).first():
        raise HTTPException(status_code=400, detail="El código de estación ya existe")
    station = Station(**payload.model_dump())
    station.code = station.code.upper()
    db.add(station)
    db.commit()
    db.refresh(station)
    return station


@router.patch("/{station_id}/toggle", response_model=StationResponse)
def toggle_station_status(
    station_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("administrador")),
):
    station = db.query(Station).filter(Station.id == station_id).first()
    if not station:
        raise HTTPException(status_code=404, detail="Estación no encontrada")
    station.is_active = not station.is_active
    db.commit()
    db.refresh(station)
    return station


@router.post("/import-csv")
async def import_stations_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("administrador", "tecnico")),
):
    content = await file.read()
    df = pd.read_csv(io.BytesIO(content)) if file.filename.endswith(".csv") else pd.read_excel(io.BytesIO(content))
    created = 0
    for _, row in df.iterrows():
        code = str(row["code"]).strip().upper()
        if db.query(Station).filter(Station.code == code).first():
            continue
        db.add(
            Station(
                code=code,
                name=str(row["name"]),
                description=str(row.get("description", "")),
                location_reference=str(row.get("location_reference", "")),
                latitude=float(row["latitude"]),
                longitude=float(row["longitude"]),
                elevation_msnm=float(row["elevation_msnm"]),
            )
        )
        created += 1
    db.commit()
    return {"imported_stations": created}


@router.get("/polygons")
def list_polygons(db: Session = Depends(get_db)):
    return db.query(StudyPolygon).order_by(StudyPolygon.id.desc()).all()


@router.post("/polygons", status_code=status.HTTP_201_CREATED)
def create_polygon(
    payload: PolygonCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("administrador", "analista", "tecnico")),
):
    polygon = StudyPolygon(
        name=payload.name,
        description=payload.description,
        geojson_coordinates=payload.geojson_coordinates,
        created_by=current_user.id,
    )
    db.add(polygon)
    db.commit()
    db.refresh(polygon)
    return polygon
