# Estado de implementación

Última revisión: 2026-12-31. Este resumen refleja el estado de la rama de cierre de Etapa 2; PR #8 debe integrarse en main antes de declarar la etapa cerrada.

## Etapas

- Etapa 1 (Fases 0–3): completada e integrada en main mediante PR #6.
- Etapa 2 (Fases 4–7): implementación completa en PR #8; pendiente integración final. PR #7 de Nelson ya está integrado.
- Etapa 3 (Fases 8–11): pendiente; facturación/pagos, cierre integral de mantenimiento, rediseño UX y seguridad multi-hotel.
- Etapa 4 (Fases 12–16): pendiente; pruebas de sistema, validación local en PC, manuales, exposición y aceptación académica.

## Implementado en la rama de Etapa 2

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

## Evidencia CI final de Etapa 2 (rama PR #8)

- Backend PostgreSQL 16: **152 pruebas aprobadas**.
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

1. Fusionar PR #8 en main y verificar CI post-merge.
2. Iniciar Etapa 3, Fase 8: facturación y pagos.
3. Completar UI de mantenimiento (Fase 9) y rediseño/UX integral (Fase 10).
4. Implementar autenticación, roles y aislamiento multi-hotel (Fase 11).
5. Preparar pruebas de sistema y sesión local en PC (Fases 12–13).
