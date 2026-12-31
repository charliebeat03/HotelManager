# Módulo 4: servicios, tarifas y solicitudes

**Estado:** integrado bajo /api/v1, con capas schema/repository/service/router y pruebas PostgreSQL.

## Recursos

- Categorías: GET/POST /service-categories, GET/PATCH/DELETE /service-categories/{category_id}.
- Catálogo: GET/POST /services, GET/PATCH/DELETE /services/{service_id}.
- Oferta por hotel: GET/POST /hotels/{hotel_id}/services, GET/PATCH/DELETE /hotels/{hotel_id}/services/{service_id}.
- Tarifas: GET/POST /hotels/{hotel_id}/service-rates. Filtros id_servicio, id_moneda, fecha, limit, offset.
- Solicitudes: GET/POST /service-requests, GET/PATCH /service-requests/{request_id}. Filtros id_hotel, id_reserva, estado.

## Reglas

- Categoría y servicio tienen catálogo común; la oferta hotel_servicio activa el servicio para un hotel y puede asociar una instalación de ese mismo hotel.
- Una tarifa exige oferta existente, moneda habilitada para el hotel, precio no negativo y fechas válidas. ex_tas_sin_solape protege la vigencia inclusiva por hotel/servicio/moneda.
- Las tarifas se conservan como historial: no hay DELETE. La solicitud almacena unidad_cobro y precio_unitario_acordado como snapshot de la tarifa vigente al crearla; cambios posteriores en tarifa no reescriben la solicitud.
- La solicitud debe corresponder a una reserva abierta, un servicio activo ofrecido por el hotel y una tarifa vigente en la moneda de la reserva.
- Habitación opcional debe pertenecer a la reserva; empleado opcional debe pertenecer al hotel y estar activo.
- Transiciones: SOLICITADO → EN_PROCESO/CANCELADO; EN_PROCESO → COMPLETADO/CANCELADO; estados terminales no se reabren.
- Solo una solicitud SOLICITADO admite cambios de cantidad, habitación, empleado y observaciones. EN_PROCESO admite únicamente transición de estado.
- Un servicio/categoría/oferta no se elimina cuando FK o historial lo impiden; los conflictos devuelven 409.

## Pruebas

backend/tests/test_services_schemas.py y test_services_api_integration.py cubren schemas, catálogo, oferta, tarifa, solapamiento, snapshot de precio, filtros y transiciones.
