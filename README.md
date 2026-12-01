# HotelManager

Sistema web académico para la administración de una cadena hotelera con múltiples hoteles.

## Estado

- Diseño de base de datos PostgreSQL: 36 tablas, 56 claves foráneas, restricciones e índices definidos en `backend/database/schema.sql`.
- Backend inicial en FastAPI bajo `backend/`.
- Contrato HTTP versionado en `/api/v1` y documentación OpenAPI en `/docs`.
- La ejecución real del SQL contra PostgreSQL sigue pendiente de validación por el equipo.

## Backend

Consulta `backend/README.md` para instalación, variables de entorno y ejecución.

## Organización del equipo

Consulta `docs/PLAN_TRABAJO_BACKEND.md` para la división de módulos y los contratos que deben respetarse.

## Decisiones pendientes

No se deben asumir las decisiones PD-01 a PD-08 del informe de diseño como confirmadas. Ver `docs/DECISIONES_PENDIENTES.md`.
