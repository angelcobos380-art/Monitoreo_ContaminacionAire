"""Router RF-02, RF-06 y RF-07: Terreno 3D, Interpolación IDW/Kriging y Zonas Críticas (Daniel)."""
from typing import Literal

import numpy as np
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.math_engine.critical_zones import analyze_scalar_field
from app.math_engine.dem_processor import generate_terrain_mesh
from app.math_engine.interpolation import interpolate_idw, interpolate_kriging
from app.math_engine.wind_vectors import wind_polar_to_cartesian
from app.models.entities import PollutantReading, PollutantThreshold, Station, WeatherReading
from app.schemas.analysis import (
    CriticalAnalysisSummary,
    InterpolationSurfaceResponse,
    MeasuredStationNode,
)

router = APIRouter(prefix="/api/analysis", tags=["RF-02, RF-06 y RF-07 Motor Matemático 3D"])


@router.get("/terrain-3d")
def get_terrain_3d(grid_size: int = Query(default=45, ge=15, le=100), db: Session = Depends(get_db)):
    """Entrega la superficie topográfica z = h(x, y) y estaciones superpuestas (RF-02)."""
    grid_lon, grid_lat, elevation_z = generate_terrain_mesh(grid_size=grid_size)
    stations = db.query(Station).filter(Station.is_active.is_(True)).all()
    return {
        "grid_lon": grid_lon.tolist(),
        "grid_lat": grid_lat.tolist(),
        "elevation_z": elevation_z.tolist(),
        "stations": [
            {
                "id": s.id,
                "code": s.code,
                "name": s.name,
                "longitude": s.longitude,
                "latitude": s.latitude,
                "elevation_msnm": s.elevation_msnm,
            }
            for s in stations
        ],
    }


@router.get("/interpolation", response_model=InterpolationSurfaceResponse)
def get_pollution_interpolation(
    pollutant: str = Query(default="PM25"),
    method: Literal["idw", "kriging"] = Query(default="kriging"),
    grid_size: int = Query(default=45, ge=15, le=100),
    idw_power: float = Query(default=2.0, ge=1.0, le=5.0),
    db: Session = Depends(get_db),
):
    """Calcula la superficie C(x, y) con IDW o Kriging, superponible sobre z = h(x, y) (RF-06 y RF-07)."""
    pollutant_code = pollutant.upper()
    threshold = db.query(PollutantThreshold).filter_by(pollutant_code=pollutant_code).first()
    unit = threshold.default_unit if threshold else "ug/m3"

    stations = db.query(Station).filter(Station.is_active.is_(True)).all()
    measured_nodes: list[MeasuredStationNode] = []
    for st in stations:
        latest = (
            db.query(PollutantReading)
            .filter_by(station_id=st.id, pollutant_code=pollutant_code)
            .order_by(PollutantReading.recorded_at.desc())
            .first()
        )
        if latest:
            measured_nodes.append(
                MeasuredStationNode(
                    station_id=st.id,
                    code=st.code,
                    name=st.name,
                    longitude=st.longitude,
                    latitude=st.latitude,
                    elevation_msnm=st.elevation_msnm,
                    measured_value=latest.value,
                    is_measured=True,
                )
            )

    if len(measured_nodes) < 2:
        raise HTTPException(
            status_code=400,
            detail=f"Se requieren al menos 2 estaciones con mediciones de {pollutant_code} para interpolar",
        )

    lons = np.array([n.longitude for n in measured_nodes], dtype=float)
    lats = np.array([n.latitude for n in measured_nodes], dtype=float)
    vals = np.array([n.measured_value for n in measured_nodes], dtype=float)

    grid_lon, grid_lat, elevation_z = generate_terrain_mesh(grid_size=grid_size)

    if method == "idw":
        estimated_c = interpolate_idw(lons, lats, vals, grid_lon, grid_lat, power=idw_power)
    else:
        estimated_c = interpolate_kriging(lons, lats, vals, grid_lon, grid_lat)

    stats = analyze_scalar_field(grid_lon, grid_lat, estimated_c)

    return InterpolationSurfaceResponse(
        pollutant=pollutant_code,
        unit=unit,
        method=method,
        grid_lon=grid_lon.tolist(),
        grid_lat=grid_lat.tolist(),
        elevation_z=elevation_z.tolist(),
        estimated_concentration=estimated_c.tolist(),
        measured_stations=measured_nodes,
        critical_analysis=CriticalAnalysisSummary(**stats),
    )


@router.get("/wind-field")
def get_wind_vector_field(db: Session = Depends(get_db)):
    """Entrega vectores (u, v) del viento más reciente por estación (RF-05.7)."""
    stations = db.query(Station).filter(Station.is_active.is_(True)).all()
    vectors = []
    for st in stations:
        latest_w = (
            db.query(WeatherReading)
            .filter_by(station_id=st.id)
            .order_by(WeatherReading.recorded_at.desc())
            .first()
        )
        if latest_w:
            u, v = wind_polar_to_cartesian(latest_w.wind_speed_ms, latest_w.wind_direction_deg)
            vectors.append(
                {
                    "station_code": st.code,
                    "station_name": st.name,
                    "longitude": st.longitude,
                    "latitude": st.latitude,
                    "temperature_c": latest_w.temperature_c,
                    "wind_speed_ms": latest_w.wind_speed_ms,
                    "wind_direction_deg": latest_w.wind_direction_deg,
                    "u": u,
                    "v": v,
                }
            )
    return vectors
