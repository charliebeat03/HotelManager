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

Edita .env y configura DATABASE_URL para tu PostgreSQL local. En desarrollo, el backend comprueba si esa base existe; si no existe, la crea y carga el esquema de referencia y los datos ficticios. El usuario PostgreSQL necesita permiso CREATEDB y acceso a la base administrativa postgres. Una base existente nunca se reinicializa ni se borra.

### Importación manual alternativa

Este procedimiento solo se utiliza si se desea preparar la base manualmente. No lo ejecutes después de que el backend haya inicializado automáticamente una base nueva.

### Importar el esquema entregado

Restaura los scripts originales preservados en el repositorio y ejecútalos contra una base de datos vacía (no ejecutes el esquema en una BD con datos):

~~~bash
python ../database/restore_reference.py
createdb hotelmanager
psql -U postgres -d hotelmanager -v ON_ERROR_STOP=1 -f ../database/source/restored/hotelmanager.sql
psql -U postgres -d hotelmanager -v ON_ERROR_STOP=1 -f ../database/source/restored/datos_prueba.sql
~~~

Los archivos restaurados son la copia de referencia original. No los edites para cambios de esquema: las migraciones aprobadas deben ir en database/migrations/. La ejecución automatizada de CI sobre PostgreSQL 16 valida esquema, seed, consultas y pruebas negativas. El smoke test de bootstrap se añadió en la Etapa 1.

## Inicio automático de base de datos local

El primer arranque usa `AUTO_CREATE_DATABASE=true` en desarrollo. La inicialización valida los seis SHA-256 del paquete, ejecuta el SQL original y carga `datos_prueba.sql` únicamente en la base recién creada. Si falla, elimina solo esa base recién creada y falla el arranque. En producción debe configurarse `AUTO_CREATE_DATABASE=false`. Detalles en `../docs/database/INICIALIZACION_LOCAL_Y_MIGRACIONES.md`.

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
| GET | /api/v1/hotels/{id}/room-rates | Consultar tarifas de habitación |
| POST | /api/v1/hotels/{id}/room-rates | Crear tarifa de habitación con control de vigencia |
| GET | /api/v1/reservations | Listar reservas, filtros hotel/estado |
| GET | /api/v1/reservations/{id} | Reserva con habitaciones, huéspedes y asignaciones |
| POST | /api/v1/reservations | Creación de reserva y detalles en una transacción |
| GET | /api/v1/clients | Listar/buscar clientes persona y empresa |
| GET | /api/v1/clients/{id} | Detalle de cliente |
| POST | /api/v1/clients | Crear cliente persona o empresa en una transacción |

## Pruebas

Desde la carpeta backend/, después de instalar requirements-dev.txt:

~~~bash
python -m pytest
~~~

La CI PostgreSQL registró 36 pruebas aprobadas en la última ejecución completada, incluida la prueba concurrente de reservas y la validación estructural de skills/perfiles. Ejecuta las pruebas localmente después de configurar DATABASE_URL y restaurar/importar el esquema. La suite incluye validación Pydantic, hoteles, reservas, clientes persona/empresa, unicidad y rollback.

## Estado y límites

Esta es una primera base de API, no el backend completo. Los endpoints actuales de lectura y el flujo básico de creación de reservas se validaron en CI contra PostgreSQL 16, incluida la exclusión de solapamientos y rollback. Todavía faltan edición/cancelación y ciclo completo de reservas, disponibilidad avanzada, servicios y tarifas de servicios, facturación y pagos, así como los módulos 3 y 6 asignados al compañero. La gestión de tarifas de habitación tiene GET/POST iniciales; no está completa.

No se debe exponer públicamente ni conectar a producción hasta añadir autenticación/autorización y pruebas.

**Validación:** se añadió `.github/workflows/backend-postgres.yml`, que ejecuta el esquema, seed, consultas, pruebas negativas y pytest sobre un servicio PostgreSQL 16. La ejecución de GitHub Actions del 2026-12-05 validó el esquema y los flujos incluidos en la suite; revisa la última ejecución tras cambios futuros.
