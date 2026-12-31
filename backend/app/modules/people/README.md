# Módulo de personas y huéspedes

**Estado:** integrado bajo /api/v1/people, con pruebas PostgreSQL.

## Operaciones

- GET /people?q=&limit=50&offset=0: búsqueda por nombre, apellidos, documento o email.
- GET /people/{person_id}: detalle.
- POST /people: alta de una persona independiente de su vínculo como cliente.
- PATCH /people/{person_id}: edición parcial. Los campos obligatorios no aceptan null; email, teléfono, nacimiento y nacionalidad pueden limpiarse cuando el SQL lo permite.
- POST /clients/from-person/{person_id}: vincula una persona ya existente como cliente sin duplicar la fila de persona.

## Reglas

- El documento (tipo + número) debe ser único según PostgreSQL; duplicado se traduce a 409.
- La nacionalidad debe referenciar un país existente.
- Una persona puede participar como huésped y también ser cliente, usando el mismo id_persona.
- No se implementa borrado de persona: reservas, clientes, pagos y otras referencias conservan historia.
- El alta/edición de cliente persona/empresa existente sigue usando el contrato del módulo app.schemas.clients.

## Pruebas

backend/tests/test_people_schemas.py y test_people_api_integration.py cubren validación, búsqueda, actualización, duplicados y vínculo de persona existente como cliente.
