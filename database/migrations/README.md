# Versionado de cambios del esquema

El SQL original empaquetado en `database/source/` es la línea base inmutable. No se modifica ni se vuelve a generar desde migraciones.

## Convención

- Nombre: `NNNN_descripcion.sql`, orden lexicográfico.
- Una migración por cambio lógico.
- Documentar propósito, precondiciones, objetos afectados, compatibilidad, rollback y pruebas.
- Añadir índices/constraints solo después de inspeccionar `pg_catalog` y `pg_indexes`.
- Preferir DDL transaccional. Documentar las excepciones.
- No reescribir una migración aplicada; corregir con otra migración.
- El ejecutor `database/apply_migrations.py` registra checksum, fecha y versión en `schema_migrations`, usa advisory lock y falla ante checksum diferente.
- Probar cada migración sobre una base vacía restaurada desde la referencia y sobre una copia de una versión previa.

## Línea base actual

- Identificador conceptual: `0000_reference_schema`.
- Fuente: `database/source/design-sql.tar.gz.b64`.
- Restauración y SHA-256: `python database/restore_reference.py`.
- Ejecución CI: PostgreSQL 16, esquema, seed, consultas y pruebas negativas.
- `0001_financial_integrity.sql`: protege el ciclo de factura, genera numeración HM-AAAA-NNNNNN al emitir, impide editar/eliminar facturas emitidas y sus líneas, permite anular pagos sin alterar su historial y refuerza las validaciones del trigger original. `pago.monto_aplicado` es una columna generada por PostgreSQL, no debe asignarse desde el trigger ni desde la API.

En un primer arranque, el bootstrap restaura el SQL y aplica las migraciones. Para una base local ya existente, aplicar manualmente con `DATABASE_URL=... python database/apply_migrations.py` desde la raíz del repositorio. No se modifica una migración cuyo checksum ya quedó registrado.
