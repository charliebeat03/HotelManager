# Backend HotelManager

Backend REST inicial construido con **FastAPI + psycopg 3 + PostgreSQL**. Se eligió esta combinación como decisión de implementación para ofrecer una API OpenAPI consumible por el frontend; el motor de datos confirmado por el equipo sigue siendo PostgreSQL.

## Requisitos

- Python 3.11 o superior.
- PostgreSQL 12 o superior.
- Extensión `btree_gist` (incluida en `postgresql-contrib`).

## Preparación

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env  # Windows CMD; en PowerShell: Copy-Item .env.example .env
```

Ajusta `DATABASE_URL` en `.env`. Crea una base de datos vacía y ejecuta el esquema:

```bash
psql -U postgres -d hotelmanager -v ON_ERROR_STOP=1 -f database/schema.sql
```

Inicia la API desde `backend/`:

```bash
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- OpenAPI UI: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/api/v1/health

## Endpoints iniciales

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/v1/health` | Estado de API y conexión PostgreSQL |
| GET | `/api/v1/hotels` | Listar hoteles |
| GET | `/api/v1/hotels/{id}` | Detalle de hotel |
| GET | `/api/v1/hotels/{id}/rooms` | Habitaciones de hotel |
| GET | `/api/v1/hotels/{id}/currencies` | Monedas habilitadas |
| GET | `/api/v1/reservations` | Listar reservas, filtros hotel/estado |
| GET | `/api/v1/reservations/{id}` | Reserva con habitaciones y huéspedes |

## Estado y límites conocidos

Esta es la primera entrega ejecutable de la capa API, no el backend completo. Aún no se implementan escritura de reservas, autenticación/autorización, clientes, tarifas, servicios, facturación ni mantenimiento. No se debe conectar un frontend productivo ni exponer la API públicamente hasta incorporar autenticación y completar pruebas de integración. Los errores SQL detallados no se exponen deliberadamente al cliente.
