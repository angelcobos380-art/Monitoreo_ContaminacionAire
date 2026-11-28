"""Punto de entrada principal FastAPI: integra los routers de Marco y Daniel."""
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models.entities import (
    PollutantReading,
    PollutantThreshold,
    Station,
    User,
    WeatherReading,
)
from app.routers import analysis, auth, measurements, reports, stations, weather


def seed_initial_data_if_empty() -> None:
    """Inicializa usuarios de prueba, umbrales y estaciones SINAICA si la BD está vacía."""
    db = SessionLocal()
    try:
        if db.query(User).count() == 0:
            demo_pw = hash_password("Admin123!")
            db.add_all(
                [
                    User(full_name="Marco Administrador", email="admin@monitoreo.mx", password_hash=demo_pw, role="administrador"),
                    User(full_name="Técnico Ambiental", email="tecnico@monitoreo.mx", password_hash=demo_pw, role="tecnico"),
                    User(full_name="Daniel Analista", email="analista@monitoreo.mx", password_hash=demo_pw, role="analista"),
                    User(full_name="Emiliano Consulta", email="consulta@monitoreo.mx", password_hash=demo_pw, role="consulta"),
                ]
            )
            db.commit()

        if db.query(PollutantThreshold).count() == 0:
            db.add_all(
                [
                    PollutantThreshold(pollutant_code="PM25", display_name="PM2.5", default_unit="ug/m3", min_valid=0, max_valid=500, good_limit=15, moderate_limit=33, unhealthy_limit=55, critical_limit=110),
                    PollutantThreshold(pollutant_code="PM10", display_name="PM10", default_unit="ug/m3", min_valid=0, max_valid=600, good_limit=45, moderate_limit=75, unhealthy_limit=155, critical_limit=255),
                    PollutantThreshold(pollutant_code="NO2", display_name="NO2", default_unit="ppm", min_valid=0, max_valid=2.0, good_limit=0.053, moderate_limit=0.100, unhealthy_limit=0.210, critical_limit=0.360),
                    PollutantThreshold(pollutant_code="SO2", display_name="SO2", default_unit="ppm", min_valid=0, max_valid=1.5, good_limit=0.020, moderate_limit=0.075, unhealthy_limit=0.185, critical_limit=0.304),
                    PollutantThreshold(pollutant_code="CO", display_name="CO", default_unit="ppm", min_valid=0, max_valid=50.0, good_limit=4.4, moderate_limit=9.4, unhealthy_limit=12.4, critical_limit=15.4),
                    PollutantThreshold(pollutant_code="O3", display_name="O3", default_unit="ppm", min_valid=0, max_valid=0.6, good_limit=0.051, moderate_limit=0.070, unhealthy_limit=0.092, critical_limit=0.114),
                ]
            )
            db.commit()

        if db.query(Station).count() == 0:
            demo_stations = [
                ("MER", "Merced", 19.4246, -99.1196, 2245, 58.4, 22.5, 3.2, 210),
                ("TLA", "Tlalnepantla", 19.5291, -99.2046, 2311, 67.2, 21.8, 4.1, 195),
                ("XAL", "Xalostoc", 19.5260, -99.0824, 2248, 84.5, 23.1, 4.8, 225),
                ("PED", "Pedregal", 19.3251, -99.2041, 2326, 24.1, 20.4, 2.5, 180),
                ("CCA", "Ciencias Atmósfera", 19.3262, -99.1761, 2280, 29.8, 21.0, 2.9, 190),
                ("NEZ", "Nezahualcóyotl", 19.3937, -99.0282, 2235, 62.0, 23.4, 3.7, 215),
                ("SFE", "Santa Fe", 19.3574, -99.2629, 2599, 19.5, 17.9, 5.4, 240),
                ("AJM", "Ajusco Medio", 19.2721, -99.2077, 2619, 16.2, 16.5, 5.1, 200),
            ]
            now = datetime.now(timezone.utc)
            for code, name, lat, lon, elev, pm25, temp, wspd, wdir in demo_stations:
                st = Station(code=code, name=name, latitude=lat, longitude=lon, elevation_msnm=elev)
                db.add(st)
                db.flush()
                db.add(PollutantReading(station_id=st.id, pollutant_code="PM25", value=pm25, unit="ug/m3", recorded_at=now))
                db.add(WeatherReading(station_id=st.id, temperature_c=temp, wind_speed_ms=wspd, wind_direction_deg=wdir, recorded_at=now))
            db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_initial_data_if_empty()
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Plataforma Geoespacial 2D/3D — Proyecto Cálculo de Varias Variables",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(stations.router)
app.include_router(measurements.router)
app.include_router(weather.router)
app.include_router(reports.router)
app.include_router(analysis.router)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": settings.PROJECT_NAME}
