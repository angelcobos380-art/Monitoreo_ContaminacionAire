"""Suite de pruebas automatizadas del bloque de Marco (RF-01, RF-03, RF-04, RF-05, RF-08, RF-09, RF-10)."""
import os
import tempfile

# Usar base de datos SQLite temporal aislada antes de importar la app
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp_db.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_db.name}"

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402


def _auth_header(client: TestClient, email: str, password: str = "Admin123!") -> dict[str, str]:
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_marco_end_to_end():
    with TestClient(app) as client:
        # 1. Salud del servicio
        assert client.get("/health").status_code == 200

        # 2. RF-10: Login, perfil, permisos, creación de usuario, rol, cambio de password y logout
        admin_headers = _auth_header(client, "admin@monitoreo.mx")
        consulta_headers = _auth_header(client, "consulta@monitoreo.mx")
        tecnico_headers = _auth_header(client, "tecnico@monitoreo.mx")

        me_resp = client.get("/api/auth/me", headers=admin_headers)
        assert me_resp.status_code == 200
        assert "gestionar_usuarios" in me_resp.json()["permissions"]

        # Consulta NO puede listar usuarios (403)
        assert client.get("/api/auth/users", headers=consulta_headers).status_code == 403

        # Admin crea nuevo usuario y cambia su rol
        new_u = client.post(
            "/api/auth/users",
            headers=admin_headers,
            json={"full_name": "Nuevo Integrante", "email": "nuevo@monitoreo.mx", "password": "Password123!", "role": "consulta"},
        )
        assert new_u.status_code == 201, new_u.text
        uid = new_u.json()["id"]

        role_u = client.patch(f"/api/auth/users/{uid}/role", headers=admin_headers, json={"role": "analista"})
        assert role_u.status_code == 200
        assert role_u.json()["role"] == "analista"

        # Logout invalida el token de consulta inmediatamente (RF-10.1)
        assert client.post("/api/auth/logout", headers=consulta_headers).status_code == 200
        assert client.get("/api/auth/me", headers=consulta_headers).status_code == 401

        # 3. RF-01 y RF-03: Estaciones, GeoJSON/CSV y Polígonos
        st_list = client.get("/api/stations")
        assert st_list.status_code == 200
        assert len(st_list.json()) >= 8
        first_station_id = st_list.json()[0]["id"]

        # Historial completo de estación (RF-03.5)
        hist = client.get(f"/api/stations/{first_station_id}/history")
        assert hist.status_code == 200
        assert len(hist.json()["pollutant_summary"]) >= 1

        # Polígono de estudio y estaciones contenidas (RF-01.5)
        poly_resp = client.post(
            "/api/stations/polygons",
            headers=tecnico_headers,
            json={
                "name": "Zona Centro Prueba",
                "description": "Recorte central",
                "geojson_coordinates": [[-99.25, 19.30], [-99.05, 19.30], [-99.05, 19.50], [-99.25, 19.50]],
            },
        )
        assert poly_resp.status_code == 201, poly_resp.text
        poly_id = poly_resp.json()["id"]
        inside = client.get(f"/api/stations/polygons/{poly_id}/stations")
        assert inside.status_code == 200
        assert len(inside.json()) >= 1

        # Importación CSV de estaciones
        csv_stations = b"code,name,description,location_reference,latitude,longitude,elevation_msnm\nIZT,Iztacalco,Centro,CDMX,19.384,-99.117,2238\n"
        imp_st = client.post(
            "/api/stations/import-csv",
            headers=tecnico_headers,
            files={"file": ("estaciones.csv", csv_stations, "text/csv")},
        )
        assert imp_st.status_code == 200
        assert imp_st.json()["imported_stations"] == 1

        # 4. RF-04: Mediciones, validación de rangos y edición
        # Valor fuera de rango válido [0, 500] debe rechazarse (RF-04.10)
        bad_m = client.post(
            "/api/measurements",
            headers=tecnico_headers,
            json={"station_id": first_station_id, "pollutant_code": "PM25", "value": 999.0, "unit": "ug/m3", "recorded_at": "2026-11-28T14:00:00Z"},
        )
        assert bad_m.status_code == 400

        good_m = client.post(
            "/api/measurements",
            headers=tecnico_headers,
            json={"station_id": first_station_id, "pollutant_code": "PM25", "value": 49.5, "unit": "ug/m3", "recorded_at": "2026-11-28T14:00:00Z"},
        )
        assert good_m.status_code == 201
        mid = good_m.json()["id"]

        edit_m = client.put(f"/api/measurements/{mid}", headers=tecnico_headers, json={"value": 52.0})
        assert edit_m.status_code == 200
        assert edit_m.json()["value"] == 52.0

        # 5. RF-05: Clima con conversión km/h -> m/s, punto cardinal y correlación
        w_resp = client.post(
            "/api/weather",
            headers=tecnico_headers,
            json={
                "station_id": first_station_id,
                "temperature_c": 24.0,
                "wind_speed": 18.0,
                "wind_speed_unit": "km/h",
                "cardinal_direction": "SO",
                "recorded_at": "2026-11-28T14:00:00Z",
            },
        )
        assert w_resp.status_code == 201, w_resp.text
        assert w_resp.json()["wind_speed_ms"] == 5.0
        assert w_resp.json()["wind_direction_deg"] == 225.0

        corr = client.get("/api/weather/correlation?pollutant_code=PM25")
        assert corr.status_code == 200
        assert corr.json()["sample_count"] > 0

        # 6. RF-08 y RF-09: Agregación temporal, comparativa entre fechas y exportación CSV
        for gran in ("day", "week", "month", "year"):
            t_resp = client.get(f"/api/reports/temporal?pollutant_code=PM25&granularity={gran}")
            assert t_resp.status_code == 200
            assert len(t_resp.json()["series"]) >= 1

        by_pol = client.get("/api/reports/by-pollutant")
        assert by_pol.status_code == 200
        assert len(by_pol.json()) >= 4

        csv_exp = client.get("/api/reports/export-csv?report_type=by-station&pollutant_code=PM25")
        assert csv_exp.status_code == 200
        assert "rank,station_id,code" in csv_exp.text

        # 7. Verificar compatibilidad total con los endpoints matemáticos de Daniel
        interp = client.get("/api/analysis/interpolation?pollutant=PM25&method=idw&grid_size=20")
        assert interp.status_code == 200
        assert interp.json()["critical_analysis"]["max_value"] > 0
