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

## Endpoints y módulos

El inventario completo de OpenAPI se mantiene en [docs/API_INVENTARIO.md](../docs/API_INVENTARIO.md). La rama de Etapa 2 incluye 117 operaciones verificadas por CI.

- Módulo 1: hoteles, ciudades/categorías/monedas, tipos y habitaciones, monedas por hotel, tarifas y disponibilidad.
- Módulo 2: clientes, personas/huéspedes, reservas multi-habitación, asignaciones y ciclo de vida.
- Módulo 3: departamentos, cargos, empleados y horarios.
- Módulo 4: categorías/servicios, oferta por hotel, tarifas y solicitudes.
- Módulo 6: instalaciones, equipamiento, incidencias e intervenciones de mantenimiento (backend integrado anticipadamente por PR #7).

Cada módulo tiene su README con rutas, reglas, payloads y pruebas. La API está bajo /api/v1; OpenAPI se genera desde FastAPI y el script scripts/validate_api_inventory.py comprueba que el inventario coincide con los routers.

## Pruebas

Desde la carpeta backend/, después de instalar requirements-dev.txt:

~~~bash
python -m pytest
~~~

La CI final de Etapa 2 registró 152 pruebas aprobadas sobre PostgreSQL 16, además de 117 operaciones OpenAPI verificadas. Frontend checks aprobó typecheck, 5 pruebas Vitest y build. Ejecuta las pruebas localmente después de configurar DATABASE_URL y restaurar/importar el esquema.

## Estado y límites

El backend de los módulos operativos 1–4 está implementado y validado en la rama de Etapa 2; el módulo 3 y el backend del módulo 6 se integraron mediante PR #7. Permanecen pendientes facturación/pagos (Fase 8), UI completa de mantenimiento (Fase 9/10) y autenticación/autorización/aislamiento por hotel (Fase 11).

No se debe exponer públicamente ni conectar a producción hasta añadir autenticación/autorización y pruebas.

**Validación:** se añadió `.github/workflows/backend-postgres.yml`, que ejecuta el esquema, seed, consultas, pruebas negativas y pytest sobre un servicio PostgreSQL 16. La ejecución de GitHub Actions del 2026-12-05 validó el esquema y los flujos incluidos en la suite; revisa la última ejecución tras cambios futuros.
