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

El detalle incluye `rooms[]` y `guests[]`. Por ahora solo están implementadas operaciones de lectura; no construir formularios de creación suponiendo que el POST ya existe.

## Convenciones

- 404: recurso no encontrado.
- 422: parámetros inválidos según FastAPI.
- El frontend debe contemplar errores de red, carga y listas vacías.
- No hay autenticación todavía. Mantener las pantallas de administración fuera de un despliegue público hasta que se implemente.
- Los nombres de campos siguen el esquema SQL actual (snake_case).
