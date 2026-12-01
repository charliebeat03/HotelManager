# Contrato inicial de integración frontend

## Configuración

Definir en el frontend:

`VITE_API_BASE_URL=http://localhost:8000/api/v1`

Todas las respuestas son JSON. La documentación OpenAPI de desarrollo estará en `/docs`.

## Endpoints disponibles

### Sistema

- `GET /health` → `{ "status": "ok", "database": "connected" }` cuando PostgreSQL responde. Si no, `status=degraded` y `database=unavailable`.

### Hoteles

- `GET /hotels?active=true|false&limit=50&offset=0`
- `GET /hotels/{hotelId}`
- `GET /hotels/{hotelId}/rooms?state=DISPONIBLE`
- `GET /hotels/{hotelId}/currencies`

La lista/detalle de hotel devuelve `id_hotel`, `nombre`, `direccion`, `telefono`, `email`, `activo`, `ciudad`, `pais`, `categoria` y `estrellas` (el detalle incluye además `codigo_postal` y `fecha_apertura`). Las habitaciones devuelven identificador, número, piso, estado, tipo y capacidad máxima. Las monedas incluyen código ISO, nombre, símbolo, decimales y si es principal.

### Reservas

- `GET /reservations?hotel_id={id}&status=PENDIENTE&limit=50&offset=0`
- `GET /reservations/{reservationId}`
- `POST /reservations` crea una reserva y sus habitaciones, huéspedes y asignaciones en una sola transacción.

Payload de creación:

```json
{
  "id_hotel": 1,
  "id_cliente": 1,
  "id_moneda": 1,
  "codigo_reserva": "HM-2026-0001",
  "observaciones": "Llegada por la tarde",
  "rooms": [
    {
      "id_habitacion": 101,
      "fecha_entrada": "2026-12-10",
      "fecha_salida": "2026-12-13",
      "precio_noche_acordado": "85.00"
    }
  ],
  "guests": [{ "id_persona": 12, "es_titular": true }],
  "assignments": [{ "id_habitacion": 101, "id_persona": 12 }]
}
```

`rooms` y `guests` requieren al menos un elemento. Las fechas de salida deben ser posteriores a las de entrada. La habitación debe pertenecer al hotel y la moneda debe estar habilitada. La base de datos comprueba claves foráneas, unicidad y solapamientos. HTTP 201 devuelve el encabezado de la reserva; HTTP 409 indica conflicto de integridad/disponibilidad; HTTP 422 indica datos o relaciones inválidas. El detalle incluye `rooms[]`, `guests[]` y `assignments[]`.

## Convenciones

- 404: recurso no encontrado.
- 422: parámetros inválidos según FastAPI.
- El frontend debe contemplar errores de red, carga y listas vacías.
- No hay autenticación todavía. Mantener las pantallas de administración fuera de un despliegue público hasta que se implemente.
- Los nombres de campos siguen el esquema SQL actual (snake_case).
