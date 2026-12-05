# Backend HotelManager

Backend REST inicial construido con **FastAPI + psycopg 3 + PostgreSQL**. FastAPI es la elección técnica de implementación para exponer OpenAPI; PostgreSQL es el motor confirmado por el equipo.

## Requisitos

- Python 3.11 o superior.
- PostgreSQL 12 o superior.
- Extensión btree_gist (incluida en postgresql-contrib).

## Preparación

Desde la raíz del repositorio:

~~~bash
cd backend
python -m venv .venv
# Windows CMD: .venv\Scripts\activate.bat
# PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
# Para ejecutar las pruebas unitarias:
pip install -r requirements-dev.txt
copy .env.example .env
~~~

Edita .env y configura DATABASE_URL para tu PostgreSQL local.

### Importar el esquema entregado

El ZIP de diseño contiene el archivo original HotelManager_Diseno_Base_Datos/hotelmanager.sql. Extrae el ZIP y ejecuta ese archivo contra una base de datos vacía (no ejecutes el esquema en una BD con datos):

~~~bash
createdb hotelmanager
psql -U postgres -d hotelmanager -v ON_ERROR_STOP=1 -f RUTA/HotelManager_Diseno_Base_Datos/hotelmanager.sql
~~~

El esquema no se duplicó ni se reconstruyó parcialmente en este repositorio: el SQL del ZIP sigue siendo la fuente de verdad hasta que el equipo valide PostgreSQL real y lo incorpore íntegramente.

## Iniciar API

Desde la carpeta backend/:

~~~bash
uvicorn app.main:app --reload
~~~

- API: http://127.0.0.1:8000
- OpenAPI UI: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/api/v1/health

## Endpoints iniciales

| Método | Ruta | Descripción |
|---|---|---|
| GET | /api/v1/health | Estado de API y conexión PostgreSQL |
| GET | /api/v1/hotels | Listar hoteles |
| GET | /api/v1/hotels/{id} | Detalle de hotel |
| GET | /api/v1/hotels/{id}/rooms | Habitaciones de hotel |
| GET | /api/v1/hotels/{id}/currencies | Monedas habilitadas |
| GET | /api/v1/reservations | Listar reservas, filtros hotel/estado |
| GET | /api/v1/reservations/{id} | Reserva con habitaciones, huéspedes y asignaciones |
| POST | /api/v1/reservations | Creación preliminar de reserva y detalles en una transacción |

## Pruebas

Desde la carpeta backend/, después de instalar requirements-dev.txt:

~~~bash
pytest
~~~

Se añadieron pruebas unitarias de validación del payload de reservas. Aún deben ejecutarse en un entorno Python configurado; su existencia no significa que hayan pasado.

## Estado y límites

Esta es una primera base de API, no el backend completo. El POST de reservas ya existe como implementación preliminar, pero no está validado contra PostgreSQL real. Todavía faltan edición/cancelación de reservas, CRUD de personas/clientes, tarifas, servicios, facturación y pagos, así como los módulos 3 y 6 asignados al compañero.

No se debe exponer públicamente ni conectar a producción hasta añadir autenticación/autorización y pruebas.

**Validación pendiente:** el README del ZIP indica expresamente que hotelmanager.sql, los datos de prueba y las pruebas negativas aún no se ejecutaron contra PostgreSQL real. Esa verificación es un paso obligatorio antes de considerar estable la persistencia.
