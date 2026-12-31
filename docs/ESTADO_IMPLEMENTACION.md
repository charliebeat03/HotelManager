# Estado de implementación

Última revisión: 2026-12-31. Etapa 2 está completada e integrada en main mediante PR #8 (squash commit bc0590e2210def1f9695a866f01c36026cac64db).

## Etapas

- Etapa 1 (Fases 0–3): completada e integrada en main mediante PR #6.
- Etapa 2 (Fases 4–7): completada e integrada en main mediante PR #8. PR #7 de Nelson también está integrado.
- Etapa 3 (Fases 8–11): pendiente; facturación/pagos, cierre integral de mantenimiento, rediseño UX y seguridad multi-hotel.
- Etapa 4 (Fases 12–16): pendiente; pruebas de sistema, validación local en PC, manuales, exposición y aceptación académica.

## Implementado en main al cierre de Etapa 2

### Módulo 1: hoteles, habitaciones y tarifas
- CRUD de hoteles y tipos de habitación; alta/edición de habitaciones.
- Catálogos de ciudad, categoría hotelera y monedas.
- Gestión de monedas por hotel y moneda principal con bloqueo transaccional.
- GET/POST/PATCH de tarifas de habitación; historial vigente no editable y protección de solapamiento.
- Disponibilidad por hotel, rango semiabierto de fechas y capacidad.

### Módulo 2: personas, clientes, huéspedes y reservas
- Directorio de personas, edición y reutilización como cliente.
- Reservas con múltiples habitaciones y fechas independientes por habitación.
- Gestión de huéspedes, titular, habitaciones y asignaciones.
- Disponibilidad, capacidad máxima, estados, confirmación, cancelación, check-in, check-out y NO_SHOW.
- Bloqueos transaccionales y protección de concurrencia mediante PostgreSQL.

### Módulo 3: empleados y organización
- Entrega de Nelson integrada mediante PR #7.
- Departamentos, cargos, empleados y horarios; routers centrales y pruebas PostgreSQL.
- Pantalla inicial API para organización, empleados y horarios.

### Módulo 4: servicios y tarifas
- Catálogo de categorías/servicios, oferta por hotel, tarifas por vigencia y solicitudes.
- La solicitud captura snapshot de unidad y precio acordado; las transiciones impiden reabrir estados terminales.
- Pantalla API para catálogo, oferta, tarifas y solicitudes.

### Módulo 6: mantenimiento
- Backend de Nelson integrado anticipadamente mediante PR #7, con instalaciones, equipamiento, incidencias e intervenciones.
- La pantalla operativa completa de mantenimiento queda para Fase 9/10 de Etapa 3.

## Evidencia CI post-merge en main

- Backend PostgreSQL 16: **153 pruebas aprobadas**.
- Validador OpenAPI: **117 operaciones HTTP** coinciden con el inventario.
- Frontend: typecheck, **5 pruebas Vitest** y build aprobados.
- CI no sustituye las pruebas visuales/manuales locales de la Fase 13.

## Límites actuales

- No hay autenticación, autorización ni aislamiento por hotel; no exponer la API administrativa públicamente.
- Dashboard todavía contiene datos de demostración; debe consumir métricas reales o declararse no disponible en modo API (Fase 10).
- Facturación y pagos no están implementados (Fase 8).
- La UI de mantenimiento queda pendiente (Fase 9/10).
- No se han ejecutado pruebas visuales contra PostgreSQL local; quedan para la Fase 13.
- No se ha creado proyecto Supabase ni se requieren servicios cloud para el trabajo académico.

## Próximo trabajo

1. Iniciar Etapa 3, Fase 8: facturación y pagos.
2. Completar UI de mantenimiento (Fase 9) y rediseño/UX integral (Fase 10).
3. Implementar autenticación, roles y aislamiento multi-hotel (Fase 11).
4. Preparar pruebas de sistema y sesión local en PC (Fases 12–13).


**CI post-merge:** backend run 52979915908; frontend run 52979915746. Ambos concluyeron en success sobre `bc0590e2210def1f9695a866f01c36026cac64db`.
