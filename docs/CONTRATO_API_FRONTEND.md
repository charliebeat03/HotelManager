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


## Clientes y personas (módulo 2, implementación inicial)

Estos endpoints se implementaron usando las tablas verificadas `cliente`, `persona` y `empresa`. El contrato usa modelos de respuesta Pydantic tipados y la suite PostgreSQL incluye creación, búsqueda, detalle, duplicados y rollback.

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/v1/clients` | Listar clientes; filtros `q`, `tipo_cliente`, `limit`, `offset` |
| GET | `/api/v1/clients/{id_cliente}` | Detalle del cliente y su persona/empresa |
| POST | `/api/v1/clients` | Crear cliente persona o empresa en una transacción |

`POST /clients` persona:

~~~json
{
  "tipo_cliente": "PERSONA",
  "persona": {
    "nombres": "Ana",
    "apellidos": "Pérez",
    "tipo_documento": "PASAPORTE",
    "numero_documento": "X123456",
    "fecha_nacimiento": "1990-04-12",
    "id_pais_nacionalidad": 1,
    "email": "ana@example.org",
    "telefono": "+5350000000"
  }
}
~~~

`POST /clients` empresa:

~~~json
{
  "tipo_cliente": "EMPRESA",
  "empresa": {
    "razon_social": "Ejemplo Hotel Services S.A.",
    "identificador_fiscal": "FISCAL-001",
    "email": "contact@example.org",
    "telefono": "+5350000000",
    "direccion": "Calle 1",
    "id_ciudad": 1
  }
}
~~~

- Los dos tipos son excluyentes; no enviar ambos bloques.
- `tipo_documento`: DNI, PASAPORTE, NIE, CARNE_IDENTIDAD, OTRO.
- `id_pais_nacionalidad` e `id_ciudad` son opcionales y deben ser IDs positivos existentes.
- Respuesta POST: `id_cliente`, `tipo_cliente`, `fecha_registro`, `id_persona`, `id_empresa`.
- 201: creado. 409: documento/identificador duplicado o referencia FK inválida. 422: payload inválido. 404: cliente inexistente en detalle.
- El borrado de clientes/personas no se expone; el diseño protege referencias históricas mediante FK RESTRICT.


Respuesta GET de un cliente persona (la clave `empresa` es null):

~~~json
{
  "id_cliente": 15,
  "tipo_cliente": "PERSONA",
  "fecha_registro": "2026-12-05",
  "persona": {
    "id_persona": 42,
    "nombres": "Ana",
    "apellidos": "Pérez",
    "tipo_documento": "PASAPORTE",
    "numero_documento": "X123456",
    "fecha_nacimiento": null,
    "id_pais_nacionalidad": null,
    "email": "ana@example.org",
    "telefono": null
  },
  "empresa": null
}
~~~

La respuesta de empresa usa `persona: null` y un objeto `empresa` con `id_empresa`, `razon_social`, `identificador_fiscal`, `email`, `telefono`, `direccion` e `id_ciudad`.

La respuesta de POST es más compacta: `id_cliente`, `tipo_cliente`, `fecha_registro`, `id_persona` e `id_empresa`.

## Tarifas de habitaciones (módulo 1, implementación inicial)

### Listado

- `GET /api/v1/hotels/{hotel_id}/room-rates`
- Filtros opcionales: `id_tipo_habitacion`, `id_moneda`, `fecha`, `limit` (1–200, predeterminado 50) y `offset` (predeterminado 0).
- Si se indica `fecha`, devuelve tarifas vigentes ese día, considerando `fecha_inicio <= fecha` y `fecha_fin IS NULL OR fecha_fin >= fecha`. La vigencia de tarifa del SQL es inclusiva.
- Si el hotel no existe, devuelve 404. Un hotel existente sin tarifas devuelve una lista vacía.
- Cada elemento incluye `id_tarifa_habitacion`, `id_hotel`, `id_tipo_habitacion`, `tipo_habitacion`, `id_moneda`, `codigo_iso`, `moneda`, `precio_noche`, `fecha_inicio` y `fecha_fin`.

### Creación

- `POST /api/v1/hotels/{hotel_id}/room-rates`
- Payload:

~~~json
{
  "id_tipo_habitacion": 2,
  "id_moneda": 1,
  "precio_noche": "125.50",
  "fecha_inicio": "2028-01-01",
  "fecha_fin": "2028-01-31"
}
~~~

- Respuesta HTTP 201 con los datos de la tarifa creada.
- Hotel inexistente: 404.
- Tipo de habitación inexistente o moneda no habilitada para ese hotel: 422.
- Precio negativo, identificadores inválidos o vigencia invertida: 422.
- Solapamiento con otra tarifa de la misma combinación hotel/tipo/moneda: 409, aplicado por `ex_tah_sin_solape` en PostgreSQL.
- La operación de escritura usa una transacción y no modifica el SQL de referencia.

La implementación y las pruebas PostgreSQL están en revisión en la rama `feat/room-rates-api`; no considerar este contrato integrado en `main` hasta aceptar su PR y comprobar CI.
