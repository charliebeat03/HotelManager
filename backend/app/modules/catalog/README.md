# Módulo 1: hoteles, habitaciones, monedas y tarifas

**Estado:** integrado en /api/v1, con pruebas PostgreSQL. La fuente SQL de referencia no se modifica.

## Recursos

- POST /hotels, PATCH /hotels/{hotel_id}: alta/edición de hotel. No existe borrado físico. Se validan ciudad y categoría; el estado activo permite desactivar.
- GET /cities, GET /hotel-categories, GET /currencies: catálogos de referencia para formularios.
- GET/POST /room-types, GET/PATCH/DELETE /room-types/{type_id}.
- GET /hotels/{hotel_id}/rooms ya existente; POST /hotels/{hotel_id}/rooms y PATCH /hotels/{hotel_id}/rooms/{room_id} completan alta y edición.
- GET /hotels/{hotel_id}/currencies ya existente; POST /hotels/{hotel_id}/currencies, PATCH /hotels/{hotel_id}/currencies/{currency_id} y DELETE /hotels/{hotel_id}/currencies/{currency_id} gestionan monedas.
- GET/POST /hotels/{hotel_id}/room-rates y PATCH /hotels/{hotel_id}/room-rates/{rate_id}. El historial se conserva; no se ofrecen borrados de tarifas.
- GET /hotels/{hotel_id}/availability?fecha_entrada=YYYY-MM-DD&fecha_salida=YYYY-MM-DD&huespedes=1: disponibilidad por intervalo semiabierto [entrada,salida), estado disponible y capacidad.

## Reglas

- Cada hotel que habilite monedas conserva exactamente una principal. La primera moneda se convierte en principal automáticamente; cambiarla bloquea la fila del hotel, desmarca la anterior y marca la seleccionada en una transacción. El índice único parcial sigue siendo la última defensa.
- No se puede deshabilitar la moneda principal hasta asignar otra. Las FK de tarifas y reservas pueden bloquear la baja con HTTP 409.
- Una habitación debe pertenecer al hotel de la ruta y el tipo debe existir. Los números son únicos dentro del hotel.
- No se permite crear reservas en habitaciones cuyo estado no sea DISPONIBLE.
- Los importes son no negativos y se aceptan hasta dos decimales según el SQL.
- Las vigencias de tarifas son inclusivas y PostgreSQL protege el no solapamiento con ex_tah_sin_solape. Solo se pueden corregir tramos futuros; las tarifas vigentes/históricas son inmutables. Una corrección de tramo futuro también debe respetar la exclusión.
- Los filtros de listados se parametrizan; los límites se mantienen acotados a 1–200 donde aplica.

## Pruebas

backend/tests/test_catalog_schemas.py, test_catalog_api_integration.py y test_catalog_lookups.py cubren validación, alta/edición, relaciones, monedas principales, conflicto de tarifas y catálogos de referencia.

## Límites

El check-in cambia el estado operativo de las habitaciones a OCUPADA y el check-out las deja en LIMPIEZA para revisión de housekeeping. No se eliminan hoteles ni habitaciones con historial. La UI no se considera validada visualmente en navegador hasta la Fase 13. No hay autenticación ni aislamiento por hotel; no publicar la API administrativa.
