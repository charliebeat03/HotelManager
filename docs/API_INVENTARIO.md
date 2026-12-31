# Inventario real de la API HotelManager

**Base:** rama `main` al inicio de la Etapa 1 y routers actuales.  
**Prefijo:** `/api/v1`.  
**OpenAPI:** `GET /openapi.json`; interfaz de desarrollo `/docs`.  
**Estado:** inventario estático contrastado con los routers versionados. La ejecución OpenAPI en CI se añade como control de consistencia; las pruebas locales de navegador quedan para la Fase 13.

## Operaciones registradas

| Método | Ruta | Área | Estado real |
|---|---|---|---|
| GET | `/api/v1/health` | Sistema | Implementado; comprueba conexión PostgreSQL |
| GET | `/api/v1/hotels` | Hoteles | Implementado; filtro activo, límite y offset |
| GET | `/api/v1/hotels/{hotel_id}` | Hoteles | Implementado; detalle |
| GET | `/api/v1/hotels/{hotel_id}/rooms` | Habitaciones | Implementado; estado permitido, límite 1–200 y offset |
| GET | `/api/v1/hotels/{hotel_id}/currencies` | Monedas | Implementado; límite 1–200 y offset |
| GET | `/api/v1/hotels/{hotel_id}/room-rates` | Tarifas habitación | Implementado; tipo, moneda, fecha y paginación |
| POST | `/api/v1/hotels/{hotel_id}/room-rates` | Tarifas habitación | Implementado; validación y conflicto de vigencia |
| GET | `/api/v1/reservations` | Reservas | Implementado; filtros hotel/estado y paginación |
| GET | `/api/v1/reservations/{reservation_id}` | Reservas | Implementado; detalle con habitaciones, huéspedes y asignaciones |
| POST | `/api/v1/reservations` | Reservas | Implementado; alta transaccional inicial |
| GET | `/api/v1/clients` | Clientes | Implementado; búsqueda, tipo y paginación |
| GET | `/api/v1/clients/{client_id}` | Clientes | Implementado; detalle persona/empresa |
| POST | `/api/v1/clients` | Clientes | Implementado; alta persona o empresa transaccional |

**Total actual: 13 operaciones HTTP.** No se contabilizan `GET /` ni `GET /openapi.json` como operaciones de negocio; ambos son endpoints técnicos de FastAPI.

## Áreas sin endpoints de negocio completos

- Módulo 1: alta/edición de hoteles y habitaciones, gestión de monedas y ciclo completo de tarifas.
- Módulo 2: actualización de personas/clientes, huéspedes, disponibilidad completa, modificación, confirmación, cancelación, check-in/check-out y consulta avanzada de reservas.
- Módulo 3: departamentos, cargos, empleados y horarios.
- Módulo 4: categorías, catálogo, oferta por hotel, tarifas y solicitudes de servicios.
- Módulo 5: métodos de pago, facturas, detalles, emisión/anulación, pagos y saldo.
- Módulo 6: instalaciones, tipos/equipamiento, incidencias, intervenciones y asignación de empleados.
- Seguridad: autenticación, autorización, permisos y aislamiento de hotel todavía no implementados.

## Listados, límites y ordenación

- Todos los listados iniciales usan `limit` (predeterminado 50, máximo 200) y `offset` no negativo.
- Hoteles, habitaciones, monedas, tarifas, reservas y clientes tienen ordenación determinista con un identificador como desempate cuando corresponde.
- El filtro `state` de habitaciones solo admite los cinco estados definidos por PostgreSQL.

## Contrato y errores

- 404: hotel/cliente/reserva no encontrado.
- 409: conflicto de integridad, unicidad, solapamiento o concurrencia.
- 422: payload, formato, rango o relación inválida. Incluye `detail` y `error.fields` con ubicación/mensaje/tipo, sin devolver el valor enviado.
- 500: error inesperado, con mensaje genérico al cliente y código `INTERNAL_ERROR`; no expone SQL, stack trace ni datos personales.
- Las listas tienen límites máximos en los endpoints que ya implementan paginación. La homogeneización de todos los listados es parte de la Fase 3.
- Las operaciones administrativas no deben exponerse públicamente hasta terminar autenticación, autorización y aislamiento por hotel.

## Verificación reproducible

Desde `backend/` con dependencias instaladas:

```bash
python -c "from app.main import app; print(app.openapi()['paths'])"
```

La CI ejecuta las pruebas PostgreSQL y el smoke test de primer arranque. Este inventario se debe actualizar junto al contrato cuando se agregue o modifique cualquier endpoint.
