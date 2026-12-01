# HotelManager

Sistema web académico para la administración de una cadena hotelera con múltiples hoteles.

## Estado actual

- Base de datos de referencia: ZIP `HotelManager_Diseno_Base_Datos.zip` (36 tablas, 206 atributos, restricciones y diagramas). Su script `hotelmanager.sql` aún debe ejecutarse en PostgreSQL real.
- Backend inicial: FastAPI + psycopg 3, con endpoints para consultar hoteles, habitaciones, monedas y reservas, y crear reservas con sus detalles en una transacción.
- API versionada en `/api/v1`; documentación interactiva en `/docs`.
- La autenticación, escrituras de reservas, servicios, facturación y pruebas de integración siguen pendientes.

## Puesta en marcha

Consulta `backend/README.md` para instalar dependencias y conectar PostgreSQL. El SQL completo de referencia está en el ZIP entregado, no en un archivo parcial dentro del repositorio.

## División del equipo

- Responsable principal: infraestructura API, módulos 1 y 2, integración y módulos 4 y 5.
- Compañero backend: módulos 3 (Empleados y organización) y 6 (Instalaciones, equipamiento y mantenimiento).
- Compañero frontend: interfaz y consumo del contrato publicado en `docs/CONTRATO_API_FRONTEND.md`.

Documentos importantes:

- `docs/PLAN_TRABAJO_BACKEND.md`: responsabilidades y reglas de integración.
- `docs/CONTEXT_PROMPT_BACKEND_COMPANERO.md`: prompt listo para la IA del compañero.
- `docs/DECISIONES_PENDIENTES.md`: decisiones PD-01 a PD-08 aún no confirmadas.
- `docs/ESTADO_IMPLEMENTACION.md`: avance y próximos pasos.
