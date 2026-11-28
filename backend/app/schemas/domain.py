"""Esquemas Pydantic de dominio operativo (Responsable: Marco)."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

RoleType = Literal["administrador", "tecnico", "analista", "consulta"]


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str = Field(min_length=6)
    role: RoleType = "consulta"


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: RoleType
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class StationCreate(BaseModel):
    code: str = Field(min_length=2, max_length=20)
    name: str
    description: str | None = None
    location_reference: str | None = None
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    elevation_msnm: float = Field(ge=-500.0, le=6500.0)
    is_active: bool = True


class StationResponse(StationCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class PolygonCreate(BaseModel):
    name: str
    description: str | None = None
    geojson_coordinates: list[list[float]]


class PollutantReadingCreate(BaseModel):
    station_id: int
    pollutant_code: Literal["PM25", "PM10", "NO2", "SO2", "CO", "O3"]
    value: float = Field(ge=0.0)
    unit: str
    recorded_at: datetime


class WeatherReadingCreate(BaseModel):
    station_id: int
    temperature_c: float
    wind_speed_ms: float = Field(ge=0.0)
    wind_direction_deg: float = Field(ge=0.0, le=360.0)
    cardinal_direction: str | None = None
    recorded_at: datetime
