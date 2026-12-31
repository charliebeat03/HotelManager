# HotelManager

Sistema web académico para la administración de una cadena hotelera con múltiples hoteles.

## Estado actual

- **Etapa 1 (Fases 0–3):** completada e integrada en main mediante PR #6.
- **Etapa 2 (Fases 4–7):** módulos 1–4 implementados en PR #8, pendiente de integración final. PR #7 de Nelson ya está integrado en main.
- **Base de datos:** SQL de referencia preservado; CI PostgreSQL 16 ejecuta esquema, seed, consultas y pruebas negativas.
- **Backend de Etapa 2:** 153 pruebas PostgreSQL aprobadas; inventario OpenAPI de 117 operaciones validado.
- **Frontend de Etapa 2:** pantallas API de hoteles, habitaciones, tarifas, reservas, personas/huéspedes, servicios y empleados. Typecheck, 5 pruebas Vitest y build aprobados.
- **Pendiente:** facturación/pagos, UI de mantenimiento, rediseño UX integral, autenticación/roles/aislamiento y pruebas visuales locales. No desplegar públicamente hasta completar seguridad.
## Puesta en marcha

Consulta backend/README.md. En desarrollo el backend crea e inicializa automáticamente la base PostgreSQL solo si no existe; nunca reinicializa una base existente. No requiere Supabase ni servicios cloud. La restauración manual de referencia se documenta en database/README.md.

## División del equipo

- Responsable principal: infraestructura API, módulos 1 y 2, integración y módulos 4 y 5.
- Nelson (compañero backend): entregó módulos 3 (Empleados y organización) y 6 (Instalaciones, equipamiento y mantenimiento), integrados mediante PR #7.
- Compañero frontend: interfaz y consumo del contrato publicado en docs/CONTRATO_API_FRONTEND.md.

## Estado de ejecución

Etapas 1 y 2 están integradas en main. CI post-merge de Etapa 2 aprobó backend (153 pruebas, 117 operaciones OpenAPI) y frontend (typecheck, 5 Vitest, build). La siguiente etapa es Etapa 3 (Fases 8–11). Las pruebas visuales locales se realizarán en la PC del responsable durante la Fase 13.

## Documentación principal

- AGENTS.md: instrucciones obligatorias para agentes de IA.
- .agents/skills/: 11 skills locales para coordinación, reglas de negocio, base de datos, runtime PostgreSQL, validación, backend, frontend, UI/UX, QA, seguridad y documentación.
- docs/agent-profiles/: perfiles de ocho agentes especializados y reglas de delegación.
- docs/architecture/BACKEND_BASELINE_DESIGN.md: diseño de agentes y backend.
- docs/architecture/CLIENTS_API_DESIGN.md: diseño del módulo de clientes.
- database/design-reference/VALIDACION_DICCIONARIO.md: comparación del diccionario y modelos DBML/Mermaid contra SQL.
- docs/superpowers/plans/2026-12-05-backend-baseline.md: plan de validación y mejoras.
- docs/CONTEXTO_CONTINUACION.md: punto de entrada obligatorio para nuevas conversaciones e IAs.
- docs/API_INVENTARIO.md: inventario de operaciones HTTP contrastado con OpenAPI.
- docs/decisions/DECISIONES_NEGOCIO_APROBADAS.md: reglas PD-01 a PD-08 y decisiones complementarias.
- docs/database/INICIALIZACION_LOCAL_Y_MIGRACIONES.md: bootstrap local y política de migraciones.
- docs/PLAN_MAESTRO_FINALIZACION.md: hoja de ruta detallada hasta las pruebas locales, exposición y entrega académica.
- AGENTS.md: instrucciones obligatorias y enrutamiento a skills.
- docs/TODO_GENERAL.md: lista maestra de tareas de todo el proyecto.
- docs/HISTORIAL_TRABAJO.md: historial cronológico de avances, validaciones y pendientes.
- docs/PLAN_TRABAJO_BACKEND.md: responsabilidades y reglas de integración.
- docs/CONTEXT_PROMPT_BACKEND_COMPANERO.md: prompt listo para la IA del compañero backend.
- docs/CONTEXT_PROMPT_FRONTEND_COMPANERO.md: prompt listo para la IA del compañero frontend.
- docs/DECISIONES_PENDIENTES.md: índice de decisiones PD-01 a PD-08 ya resueltas.
- docs/ESTADO_IMPLEMENTACION.md: avance real y próximos pasos.
- docs/CONTRATO_API_FRONTEND.md: contrato inicial y estado de integración frontend/API.
- .github/pull_request_template.md: checklist obligatorio de revisión e integración.
