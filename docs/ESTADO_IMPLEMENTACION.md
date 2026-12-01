# Estado de implementación

## Integrado en `main`

- Estructura inicial FastAPI y configuración por variables de entorno.
- Pool PostgreSQL compartido con filas como diccionarios.
- Endpoint de salud.
- Lecturas de hoteles, habitaciones, monedas y reservas.
- Documentación de ejecución, contrato inicial para frontend, decisiones pendientes y reparto de trabajo.

## En desarrollo / siguiente iteración

- Ejecutar el SQL del ZIP en PostgreSQL real y corregir cualquier incompatibilidad observada.
- Pruebas automatizadas de API y conexión.
- Escritura transaccional de reservas y gestión de personas/clientes.
- Tarifas y servicios (módulo 4).
- Facturación y pagos (módulo 5).
- Autenticación, autorización y roles (no definidos aún).
- Módulos 3 y 6: asignados al compañero backend.

## Advertencia

La API actual no es apta para producción: todavía no cuenta con autenticación ni autorización y solo expone un subconjunto de lecturas.
