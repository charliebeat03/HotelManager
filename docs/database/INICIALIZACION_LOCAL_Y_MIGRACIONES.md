# Inicialización local de PostgreSQL y política de migraciones

## Objetivo

Una instalación local debe poder arrancar en una PC sin Supabase ni infraestructura cloud. En desarrollo, el backend comprobará la existencia de la base de datos configurada y, si no existe, la creará y aplicará el esquema de referencia y los datos de demostración. Una base que ya existía nunca se sobrescribe ni se reinicializa automáticamente.

## Primer arranque

1. Instalar PostgreSQL 16 (recomendado para coincidir con CI) y habilitar el servicio.
2. Crear un usuario local con permisos `CREATEDB` y acceso a la base de mantenimiento `postgres`.
3. Copiar `backend/.env.example` a `backend/.env` y ajustar `DATABASE_URL` a la instancia local.
4. Instalar dependencias desde `backend/requirements.txt`.
5. Ejecutar `uvicorn app.main:app --reload` desde `backend/`.
6. Si la BD no existe, el backend la crea, restaura el paquete fuente validando los SHA-256, aplica `hotelmanager.sql` y carga `datos_prueba.sql`. Si ya existe, no toca sus datos.
7. Comprobar `http://127.0.0.1:8000/api/v1/health` y `/docs`.

## Seguridad del bootstrap

- Solo se habilita automáticamente en `development`, `local` y `test`.
- Producción requiere `AUTO_CREATE_DATABASE=false`; el backend no debe intentar crear bases de datos.
- La creación usa un identificador SQL escapado y un advisory lock para evitar carreras entre procesos.
- La inicialización del esquema y seed solo se realiza inmediatamente después de crear la base vacía.
- Si falla la inicialización, el proceso informa el error y elimina únicamente la base que acaba de crear en esa misma operación; jamás elimina una BD preexistente.
- No se ejecutan consultas de demostración ni pruebas negativas destructivas en el arranque.
- Los cambios futuros se aplican mediante migraciones ordenadas. El SQL original empaquetado permanece inmutable.

## Convención de migraciones

- Archivo: `NNNN_descripcion.sql`, orden lexicográfico y prefijo de cuatro dígitos.
- Cada migración debe indicar objetivo, precondiciones, objetos afectados y estrategia de rollback.
- Las migraciones son incrementales y se prueban sobre una base creada desde cero con la fuente original.
- No duplicar índices/constraints ya presentes; comprobar `pg_catalog` y `pg_indexes`.
- Migraciones transaccionales siempre que PostgreSQL lo permita. Operaciones que no puedan ejecutarse dentro de transacción deben documentar ventana y recuperación.
- No se edita el SQL original ni se reescriben migraciones ya aplicadas. Se añade una migración correctiva.
- Un futuro runner registrará identificador, checksum y fecha de aplicación en `schema_migrations`, bloqueará ejecuciones concurrentes y fallará ante checksum distinto.
- Hasta que el runner se implemente, CI ejecuta el SQL original completo en una BD desechable y el arranque local solo inicializa una BD nueva.

## Seed y datos

- `datos_prueba.sql` es exclusivamente de demostración/prueba.
- Nunca se ejecuta automáticamente sobre una base preexistente.
- No utilizar datos personales reales en seeds, logs ni capturas.
- La carga de seed forma parte del primer bootstrap local porque la aplicación necesita catálogos y registros para una demostración útil.

## Backup y restauración

- Backup lógico recomendado: `pg_dump -Fc -d hotelmanager -f hotelmanager.backup`.
- Restaurar en una BD vacía: `createdb hotelmanager_restore` y `pg_restore --no-owner -d hotelmanager_restore hotelmanager.backup`.
- Tras restaurar, validar con `pg_restore -l`, consultar conteos de tablas y ejecutar health check.
- No restaurar sobre la base original activa sin respaldo y aprobación explícita.


## Comandos de instalación por sistema operativo

### Windows PowerShell

Desde la raíz del repositorio:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Si PowerShell bloquea la activación, puede ejecutarse el intérprete directamente: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` y `.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload`.

### Linux / macOS

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
cp .env.example .env
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload
```

En ambos sistemas, PostgreSQL debe estar instalado y ejecutándose. Ajustar `DATABASE_URL` y la contraseña local antes de arrancar.

**Importante:** si ya existe una base vacía creada manualmente con ese mismo nombre, el backend la respetará y no la inicializará. Para un primer arranque automático, configura un nombre de base que aún no exista. No elimines una base existente si contiene información.
