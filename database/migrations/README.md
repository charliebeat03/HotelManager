# Versionado de cambios del esquema

El SQL original empaquetado en `database/source/` es la línea base inmutable. No se modifica ni se vuelve a generar desde migraciones.

## Convención

- Nombre: `NNNN_descripcion.sql`, orden lexicográfico.
- Una migración por cambio lógico.
- Documentar propósito, precondiciones, objetos afectados, compatibilidad, rollback y pruebas.
- Añadir índices/constraints solo después de inspeccionar `pg_catalog` y `pg_indexes`.
- Preferir DDL transaccional. Documentar las excepciones.
- No reescribir una migración aplicada; corregir con otra migración.
- Las migraciones futuras deben registrar checksum, fecha y versión en `schema_migrations`, usar advisory lock y fallar ante checksum diferente.
- Probar cada migración sobre una base vacía restaurada desde la referencia y sobre una copia de una versión previa.

## Línea base actual

- Identificador conceptual: `0000_reference_schema`.
- Fuente: `database/source/design-sql.tar.gz.b64`.
- Restauración y SHA-256: `python database/restore_reference.py`.
- Ejecución CI: PostgreSQL 16, esquema, seed, consultas y pruebas negativas.
- No existen todavía migraciones incrementales aprobadas. Los cambios derivados de PD-05, PD-06 y numeración de facturas se crearán en la fase de los módulos correspondientes.

No se aplica ninguna migración automáticamente sobre bases existentes en esta etapa.
