# HotelManager

Sistema web académico para la administración de una cadena hotelera con múltiples hoteles.

## Estado actual

- Base de datos de referencia: ZIP HotelManager_Diseno_Base_Datos.zip (36 tablas, 206 atributos, restricciones y diagramas, según la documentación del diseño). El SQL original aún debe ejecutarse y validarse en PostgreSQL real.
- Backend inicial: FastAPI + psycopg 3, con endpoints iniciales para salud, consulta de hoteles, habitaciones, monedas y reservas, además de creación preliminar transaccional de reservas.
- API versionada en /api/v1; documentación interactiva en /docs.
- El backend y sus consultas aún no se han validado contra la base PostgreSQL real. No hay autenticación/autorización ni pruebas de integración confirmadas. No desplegar públicamente.
- Se revisó la actividad del repositorio el 2026-12-05: solo se encontró la rama main y no aparecieron Pull Requests. No se encontraron aportes de compañeros posteriores al 2026-12-01; los commits posteriores corresponden a la documentación creada por el responsable principal.

## Puesta en marcha

Consulta backend/README.md para instalar dependencias y conectar PostgreSQL. El SQL completo de referencia está en el ZIP entregado, no en un archivo parcial dentro del repositorio.

## División del equipo

- Responsable principal: infraestructura API, módulos 1 y 2, integración y módulos 4 y 5.
- Compañero backend: módulos 3 (Empleados y organización) y 6 (Instalaciones, equipamiento y mantenimiento).
- Compañero frontend: interfaz y consumo del contrato publicado en docs/CONTRATO_API_FRONTEND.md.

## Documentación principal

- docs/CONTEXTO_CONTINUACION.md: punto de entrada obligatorio para nuevas conversaciones e IAs.
- docs/TODO_GENERAL.md: lista maestra de tareas de todo el proyecto.
- docs/HISTORIAL_TRABAJO.md: historial cronológico de avances, validaciones y pendientes.
- docs/PLAN_TRABAJO_BACKEND.md: responsabilidades y reglas de integración.
- docs/CONTEXT_PROMPT_BACKEND_COMPANERO.md: prompt listo para la IA del compañero backend.
- docs/CONTEXT_PROMPT_FRONTEND_COMPANERO.md: prompt listo para la IA del compañero frontend.
- docs/DECISIONES_PENDIENTES.md: decisiones PD-01 a PD-08 aún no confirmadas.
- docs/ESTADO_IMPLEMENTACION.md: avance real y próximos pasos.
- docs/CONTRATO_API_FRONTEND.md: contrato inicial, provisional hasta validación con PostgreSQL.
- .github/pull_request_template.md: checklist obligatorio de revisión e integración.
