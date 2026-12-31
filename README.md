# HotelManager

Sistema web académico para la administración de una cadena hotelera con múltiples hoteles.

## Estado actual

- Base de datos de referencia: fuente SQL original preservada en `database/source/` (36 tablas, 206 atributos, 56 FK, 8 funciones/triggers y 4 vistas, según el diseño). El SQL se ejecutó en PostgreSQL 16 en GitHub Actions junto con datos, consultas y pruebas negativas.
- Backend: FastAPI + psycopg 3, con endpoints validados para salud, hoteles, habitaciones, monedas, reservas y alta/listado/búsqueda/detalle inicial de clientes persona y empresa; incluye transacciones y pruebas de concurrencia de reservas.
- API versionada en /api/v1; documentación interactiva en /docs.
- CI validó esquema, datos, consultas y pruebas negativas; 36 pruebas Python pasaron en la ejecución registrada. La API incluye alta/listado/búsqueda/detalle inicial de clientes persona y empresa. No hay autenticación/autorización. No desplegar públicamente.
- Se revisó la actividad del repositorio el 2026-12-05: solo se encontró la rama main y no aparecieron Pull Requests. No se encontraron aportes de compañeros posteriores al 2026-12-01; los commits posteriores corresponden a la documentación creada por el responsable principal.

## Puesta en marcha

Consulta backend/README.md para instalar dependencias y conectar PostgreSQL. La fuente original se restaura con `python database/restore_reference.py` y se documenta en database/README.md.

## División del equipo

- Responsable principal: infraestructura API, módulos 1 y 2, integración y módulos 4 y 5.
- Compañero backend: módulos 3 (Empleados y organización) y 6 (Instalaciones, equipamiento y mantenimiento).
- Compañero frontend: interfaz y consumo del contrato publicado en docs/CONTRATO_API_FRONTEND.md.

## Documentación principal

- AGENTS.md: instrucciones obligatorias para agentes de IA.
- .agents/skills/: skills locales especializadas para líder, base de datos, backend, frontend, UI/UX, QA, seguridad y documentación.
- docs/agent-profiles/: perfiles de ocho agentes especializados y reglas de delegación.
- docs/architecture/BACKEND_BASELINE_DESIGN.md: diseño de agentes y backend.
- docs/architecture/CLIENTS_API_DESIGN.md: diseño del módulo de clientes.
- database/design-reference/VALIDACION_DICCIONARIO.md: comparación del diccionario y modelos DBML/Mermaid contra SQL.
- docs/superpowers/plans/2026-12-05-backend-baseline.md: plan de validación y mejoras.
- docs/CONTEXTO_CONTINUACION.md: punto de entrada obligatorio para nuevas conversaciones e IAs.
- docs/PLAN_MAESTRO_FINALIZACION.md: hoja de ruta detallada hasta las pruebas locales, exposición y entrega académica.
- docs/PLAN_MAESTRO_FINALIZACION.md: hoja de ruta detallada desde la recuperación del frontend hasta las pruebas locales, exposición y entrega académica.
- AGENTS.md: instrucciones obligatorias y enrutamiento a skills.
- docs/TODO_GENERAL.md: lista maestra de tareas de todo el proyecto.
- docs/HISTORIAL_TRABAJO.md: historial cronológico de avances, validaciones y pendientes.
- docs/PLAN_TRABAJO_BACKEND.md: responsabilidades y reglas de integración.
- docs/CONTEXT_PROMPT_BACKEND_COMPANERO.md: prompt listo para la IA del compañero backend.
- docs/CONTEXT_PROMPT_FRONTEND_COMPANERO.md: prompt listo para la IA del compañero frontend.
- docs/DECISIONES_PENDIENTES.md: decisiones PD-01 a PD-08 aún no confirmadas.
- docs/ESTADO_IMPLEMENTACION.md: avance real y próximos pasos.
- docs/CONTRATO_API_FRONTEND.md: contrato inicial, provisional hasta validación con PostgreSQL.
- .github/pull_request_template.md: checklist obligatorio de revisión e integración.
