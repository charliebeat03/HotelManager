# Contrato inicial de integración frontend

**Estado: provisional.** Este contrato describe las rutas implementadas en el código actual, pero todavía debe cotejarse con el SQL original ejecutado en PostgreSQL y con pruebas reales. No asumir que las restricciones de disponibilidad están verificadas.

## Configuración

Definir en el frontend:

VITE_API_BASE_URL=http://localhost:8000/api/v1

Todas las respuestas son JSON. La documentación OpenAPI de desarrollo estará en /docs.

## Endpoints disponibles en el código

### Sistema

- GET /health → { "status": "ok", "database": "connected" } cuando PostgreSQL responde. Si no, status=degraded y database=unavailable.

### Hoteles

- `GET /hotels/{id}/rooms`: devuelve 404 si el hotel no existe; devuelve `[]` si el hotel existe y no tiene habitaciones.
- `GET /hotels/{id}/currencies`: devuelve 404 si el hotel no existe; devuelve `[]` si existe y no tiene monedas habilitadas.



- GET /hotels?active=true|false&limit=50&offset=0
- GET /hotels/{hotelId}
- GET /hotels/{hotelId}/rooms?state=DISPONIBLE
- GET /hotels/{hotelId}/currencies

La lista/detalle de hotel devuelve id_hotel, nombre, direccion, telefono, email, activo, ciudad, pais, categoria y estrellas (el detalle incluye además codigo_postal y fecha_apertura). Las habitaciones devuelven identificador, número, piso, estado, tipo y capacidad máxima. Las monedas incluyen código ISO, nombre, símbolo, decimales y si es principal.

### Reservas

- GET /reservations?hotel_id={id}&status=PENDIENTE&limit=50&offset=0
- GET /reservations/{reservationId}
- POST /reservations crea una reserva y sus habitaciones, huéspedes y asignaciones en una sola transacción (implementación preliminar no validada contra PostgreSQL real).

Payload preliminar de creación:

~~~json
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
~~~

rooms y guests requieren al menos un elemento. Las fechas de salida deben ser posteriores a las de entrada. El código comprueba que la habitación pertenezca al hotel y que la moneda esté habilitada. El resto de claves foráneas, unicidad, disponibilidad y solapamientos depende de restricciones de base de datos que todavía deben verificarse ejecutando el SQL original.

HTTP 201 devuelve el encabezado de la reserva; HTTP 409 se usa para conflictos de integridad; HTTP 422 para datos o relaciones inválidas. El detalle incluye rooms[], guests[] y assignments[].

## Convenciones

- 404: recurso no encontrado.
- 409: conflicto de integridad/negocio detectado.
- 422: parámetros inválidos según FastAPI o validaciones explícitas.
- El frontend debe contemplar errores de red, carga y listas vacías.
- No hay autenticación todavía. Mantener las pantallas de administración fuera de un despliegue público hasta que se implemente.
- Los nombres de campos siguen el esquema SQL esperado (snake_case), sujeto a cotejo con la fuente real.
