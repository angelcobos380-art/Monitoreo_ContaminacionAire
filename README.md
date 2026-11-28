# Sistema de Monitoreo de Contaminación del Aire

Plataforma web geoespacial 2D y 3D para el análisis de contaminantes atmosféricos aplicada a **Cálculo de Varias Variables**.

## Integrantes y División de Carpetas

| Integrante | Rol Principal | Carpetas Asignadas | Despliegue en AWS |
| :--- | :--- | :--- | :--- |
| **Marco** | Base de Datos, Seguridad (RBAC) y Backend Operativo | `database/`, `backend/app/core/`, `backend/app/models/`, `backend/app/routers/{auth,stations,measurements,weather,reports}.py` | **Amazon RDS PostgreSQL** (SSL + SG restringido a EC2/My IP) |
| **Daniel** | Motor Matemático (Cálculo Multivariable), DEM e Interpolación | `backend/app/math_engine/`, `backend/app/schemas/analysis.py`, `backend/app/routers/analysis.py`, `backend/Dockerfile` | **Amazon EC2 + Elastic IP + Nginx HTTPS (Certbot)** |
| **Emiliano** | Frontend Geoespacial 2D (Leaflet), Visor 3D (Plotly) y PDF | `frontend/` | **Amazon S3 (OAC privado) + CloudFront HTTPS** |

---

## Estructura del Repositorio

```text
Monitoreo_Contaminacion/
├── PLAN_EQUIPO.md                 # Cronograma, tareas delimitadas y guion de videos
├── docker-compose.yml             # Levanta PostgreSQL + Backend + Frontend en local
├── docs/
│   ├── CONTRATOS_API.md           # Contratos JSON entre Frontend, Backend y Motor Matemático
│   └── GUIA_DESPLIEGUE_AWS.md     # Paso a paso para grabar los 3 videos de despliegue en AWS
├── database/                      # [Marco] Esquema SQL, datos semilla y CSVs de prueba
├── backend/                       # [Marco + Daniel] API FastAPI + Motor de Cálculo Multivariable
└── frontend/                      # [Emiliano] Aplicación React + TypeScript + Leaflet + Plotly 3D
```

---

## Flujo de Ramas en Git (Sin Conflictos)

Clonar el repositorio oficial:
```bash
git clone https://github.com/angelcobos380-art/Monitoreo_ContaminacionAire.git
cd Monitoreo_ContaminacionAire
```

Para trabajar en paralelo sin pisarse archivos:

```bash
# Base de datos, autenticación y API operativa:
git checkout -b feat/api-database-auth

# Motor matemático, DEM e interpolación espacial:
git checkout -b feat/math-engine-3d

# Interfaz web, mapas 2D y visor 3D:
git checkout -b feat/frontend-ui-maps
```

---

## Ejecución Rápida en Local

### Opción A: Con Docker Compose (Todo integrado)
```bash
docker compose up --build
```
* **Frontend:** http://localhost:5173
* **Backend Swagger (`/docs`):** http://localhost:8000/docs
* **PostgreSQL:** `localhost:5432`

### Opción B: Manual para Desarrollo

**1. Backend (Marco y Daniel):**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

**2. Frontend (Emiliano):**
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

---

## Documentación Clave
* Revisa [`PLAN_EQUIPO.md`](./PLAN_EQUIPO.md) para ver las fases, tiempos hacia el domingo y estructura de los videos.
* Revisa [`docs/CONTRATOS_API.md`](./docs/CONTRATOS_API.md) antes de cambiar nombres de campos JSON.
* Revisa [`docs/GUIA_DESPLIEGUE_AWS.md`](./docs/GUIA_DESPLIEGUE_AWS.md) para los pasos exactos a grabar en AWS con cámara encendida.
