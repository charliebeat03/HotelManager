# Contrato inicial de integración frontend

**Estado: inicial, contrastado con los routers y OpenAPI.** El inventario de las 13 operaciones HTTP actuales está en `docs/API_INVENTARIO.md`. Los contratos de cada módulo siguen siendo parciales hasta completar las operaciones restantes y pruebas de aceptación.

## Configuración

Definir en el frontend:

VITE_API_BASE_URL=http://localhost:8000/api/v1

Todas las respuestas son JSON. La documentación OpenAPI de desarrollo estará en /docs.

## Endpoints disponibles en el código

### Sistema

- GET /health → { "status": "ok", "database": "connected" } cuando PostgreSQL responde. Si no, status=degraded y database=unavailable.

### Hoteles

- `GET /hotels/{id}/rooms?state=DISPONIBLE&limit=50&offset=0`: estados permitidos DISPONIBLE, OCUPADA, LIMPIEZA, MANTENIMIENTO y FUERA_DE_SERVICIO; límite 1–200 y offset no negativo. Devuelve 404 si el hotel no existe y `[]` si no hay habitaciones.
- `GET /hotels/{id}/currencies?limit=50&offset=0`: límite 1–200 y offset no negativo. Devuelve 404 si el hotel no existe y `[]` si no hay monedas habilitadas.



- GET /hotels?active=true|false&limit=50&offset=0
- GET /hotels/{hotelId}
- GET /hotels/{hotelId}/rooms?state=DISPONIBLE
- GET /hotels/{hotelId}/currencies

La lista/detalle de hotel devuelve id_hotel, nombre, direccion, telefono, email, activo, ciudad, pais, categoria y estrellas (el detalle incluye además codigo_postal y fecha_apertura). Las habitaciones devuelven identificador, número, piso, estado, tipo y capacidad máxima. Las monedas incluyen código ISO, nombre, símbolo, decimales y si es principal.

### Reservas

- GET /reservations?hotel_id={id}&status=PENDIENTE&limit=50&offset=0
- GET /reservations/{reservationId}
- POST /reservations crea una reserva y sus habitaciones, huéspedes y asignaciones en una sola transacción. El flujo se valida en CI contra PostgreSQL 16, pero no cubre todavía el ciclo de vida completo.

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

rooms y guests requieren al menos un elemento. Las fechas de salida deben ser posteriores a las de entrada. El código comprueba que la habitación pertenezca al hotel y que la moneda esté habilitada. Las claves foráneas, unicidad y exclusión GiST se ejecutan en PostgreSQL 16 CI. Las reglas de capacidad y asignación completa de huéspedes se incorporarán al completar el ciclo de reservas conforme a PD-06.

HTTP 201 devuelve el encabezado de la reserva; HTTP 409 se usa para conflictos de integridad; HTTP 422 para datos o relaciones inválidas. El detalle incluye rooms[], guests[] y assignments[].

## Convenciones

- 404: recurso no encontrado.
- 409: conflicto de integridad/negocio detectado.
- 422: parámetros inválidos según FastAPI o validaciones explícitas.
- El frontend debe contemplar errores de red, carga y listas vacías.
- No hay autenticación todavía. Mantener las pantallas de administración fuera de un despliegue público hasta que se implemente.
- Los nombres de campos siguen el esquema SQL esperado (snake_case), sujeto a cotejo con la fuente real.


## Formato de errores

Todas las respuestas de error conservan la clave superior `detail` para compatibilidad con el cliente actual e incluyen un objeto `error`:

- HTTP de negocio (404/409 y otros): `error.code = HTTP_ERROR`, con mensaje seguro.
- Validación de parámetros/payload (422): `error.code = VALIDATION_ERROR` y `error.fields[]` con `field`, `message` y `type`. Nunca se devuelve el valor enviado por el usuario.
- Error inesperado (500): `error.code = INTERNAL_ERROR`; mensaje genérico. SQL, stack trace, credenciales y datos personales no se envían al cliente ni se escriben en logs.

## Clientes y personas (módulo 2, implementación inicial)

Estos endpoints se implementaron usando las tablas verificadas `cliente`, `persona` y `empresa`. El contrato usa modelos de respuesta Pydantic tipados y la suite PostgreSQL incluye creación, búsqueda, detalle, duplicados y rollback.

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/v1/clients` | Listar clientes; filtros `q`, `tipo_cliente`, `limit`, `offset` |
| GET | `/api/v1/clients/{client_id}` | Detalle del cliente y su persona/empresa |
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

## Tarifas de habitaciones (módulo 1, primera implementación)

### Listado
- `GET /api/v1/hotels/{hotel_id}/room-rates`
- Filtros opcionales: `id_tipo_habitacion`, `id_moneda`, `fecha`, `limit` (1–200, predeterminado 50) y `offset` (predeterminado 0).
- Con `fecha`, devuelve tarifas vigentes ese día: `fecha_inicio <= fecha` y `fecha_fin IS NULL OR fecha_fin >= fecha`. La vigencia es inclusiva.
- Hotel inexistente: 404. Hotel existente sin tarifas: lista vacía.
- Cada elemento incluye identificadores de tarifa/hotel/tipo/moneda, nombre del tipo, código y nombre de moneda, precio y fechas de vigencia.

### Creación
- `POST /api/v1/hotels/{hotel_id}/room-rates`
- Payload de ejemplo:

~~~json
{
  "id_tipo_habitacion": 2,
  "id_moneda": 1,
  "precio_noche": "125.50",
  "fecha_inicio": "2028-01-01",
  "fecha_fin": "2028-01-31"
}
~~~

- Respuesta HTTP 201 con la tarifa creada.
- Hotel inexistente: 404.
- Tipo de habitación inexistente o moneda no habilitada para ese hotel: 422.
- Precio/IDs inválidos o rango invertido: 422.
- Conflicto de integridad o vigencias solapadas: 409.
- La creación es transaccional; PostgreSQL aplica la restricción `ex_tah_sin_solape`.
- Esta implementación está integrada en `main` mediante PR #4 y su CI PostgreSQL terminó en success (run 50831817760).


## Contratos operativos incorporados en Etapa 2

### Módulo 1: hoteles, habitaciones y tarifas

- Hoteles: POST /api/v1/hotels y PATCH /api/v1/hotels/{hotel_id}. Los catálogos GET /api/v1/cities, /hotel-categories y /currencies alimentan formularios.
- Tipos de habitación: CRUD bajo /api/v1/room-types.
- Habitaciones: POST /api/v1/hotels/{hotel_id}/rooms y PATCH /api/v1/hotels/{hotel_id}/rooms/{room_id}; GET ya existente.
- Monedas: POST/PATCH/DELETE bajo /api/v1/hotels/{hotel_id}/currencies. El hotel conserva exactamente una moneda principal desde que habilita su primera moneda.
- Tarifas: POST/PATCH bajo /api/v1/hotels/{hotel_id}/room-rates; GET ya existente. Las vigencias no pueden solaparse; solo se corrigen tramos futuros, mientras los vigentes/históricos permanecen inmutables.
- Disponibilidad: GET /api/v1/hotels/{hotel_id}/availability requiere fecha_entrada y fecha_salida, acepta huespedes y respeta el rango semiabierto [entrada,salida).

### Módulo 2: clientes, personas, huéspedes y reservas

- Personas: GET/POST/PATCH bajo /api/v1/people. POST /api/v1/clients/from-person/{person_id} reutiliza una persona existente como cliente.
- Reservas: PATCH /api/v1/reservations/{reservation_id} edita cliente, moneda u observaciones mientras está PENDIENTE.
- Habitaciones de reserva: POST y DELETE bajo /api/v1/reservations/{reservation_id}/rooms. Cada habitación conserva sus fechas y precio acordado independientes.
- Huéspedes: POST/PATCH/DELETE bajo /api/v1/reservations/{reservation_id}/guests.
- Asignaciones: PUT /api/v1/reservations/{reservation_id}/assignments reemplaza las asignaciones de forma transaccional; un huésped no puede asignarse a dos habitaciones y la capacidad máxima se comprueba.
- Estados: PATCH /api/v1/reservations/{reservation_id}/status. Transiciones permitidas: PENDIENTE→CONFIRMADA/CANCELADA; CONFIRMADA→EN_CURSO/CANCELADA/NO_SHOW; EN_CURSO→FINALIZADA.
- Para confirmar se exige al menos una habitación activa, un huésped y exactamente un titular. Check-in requiere que todos los huéspedes estén asignados una sola vez, que la capacidad sea respetada y que todas las habitaciones estén DISPONIBLE y no tengan una fecha de entrada futura; las habitaciones pasan a OCUPADA. Check-out no puede registrarse después de la fecha de salida acordada y deja las habitaciones en LIMPIEZA.

### Módulo 3: empleados y organización

- Departamentos, cargos, empleados y horarios están integrados en el router central.
- Rutas y payloads completos en backend/app/modules/employees/README.md.
- Las operaciones forman parte del inventario OpenAPI y de las pruebas PostgreSQL.

### Módulo 4: servicios y tarifas

- Catálogo global: GET/POST/PATCH/DELETE para service-categories y services.
- Oferta por hotel: GET/POST/PATCH/DELETE en /api/v1/hotels/{hotel_id}/services.
- Tarifas: GET/POST en /api/v1/hotels/{hotel_id}/service-rates, con vigencia inclusiva y protección de solapamiento.
- Solicitudes: GET/POST/PATCH en /api/v1/service-requests. La creación toma precio y unidad de la tarifa vigente y guarda una instantánea; los estados completados/cancelados no se reabren.

### Errores y paginación

- 404: hotel, persona, cliente, reserva, tipo, servicio o recurso inexistente.
- 422: payload inválido, referencia inexistente o formato incorrecto.
- 409: duplicados, conflictos de exclusión, relaciones históricas, capacidad, disponibilidad o transición de estado.
- Listados paginados aceptan limit y offset; límite máximo 200 cuando corresponde.

### Estado del frontend

El cliente TypeScript incorpora los contratos de los módulos 1–4. Las pantallas API permiten gestionar hoteles, habitaciones, tarifas, personas/huéspedes, reservas, servicios y empleados. Dashboard y facturación continúan identificados como demostración/placeholder hasta sus fases correspondientes. Las pruebas visuales en navegador y dispositivos quedan para la Fase 13.
