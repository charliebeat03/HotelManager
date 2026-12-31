# Prompt para poner en contexto a la IA del compañero frontend

Copia este texto completo en la IA que utilizarás para trabajar en el frontend.

---

Estoy colaborando en el proyecto académico **HotelManager**, un sistema web para administrar una cadena hotelera con múltiples hoteles.

Repositorio oficial: https://github.com/charliebeat03/HotelManager

## Skills obligatorias antes de programar

Lee primero `AGENTS.md` y después carga/lee estas skills del repositorio:

- `.agents/skills/hotelmanager-project-lead/SKILL.md` para la coordinación y las reglas de integración.
- `.agents/skills/hotelmanager-frontend-engineer/SKILL.md` y `.agents/skills/hotelmanager-validation-engineer/SKILL.md` para arquitectura e implementación web.
- `.agents/skills/hotelmanager-ui-ux-designer/SKILL.md` para navegación, paneles, responsive y accesibilidad.
- `.agents/skills/hotelmanager-qa-engineer/SKILL.md` para pruebas y criterios de aceptación.
- `.agents/skills/hotelmanager-documentation-engineer/SKILL.md` para registrar el trabajo y el siguiente paso.

Si tu plataforma no carga skills automáticamente, abre los archivos y sigue sus instrucciones. No supongas que están instaladas skills de terceros.

## Antes de empezar, lee la documentación

En este orden:

1. README.md
2. docs/CONTEXTO_CONTINUACION.md
3. docs/HISTORIAL_TRABAJO.md
4. docs/TODO_GENERAL.md
5. docs/ESTADO_IMPLEMENTACION.md
6. docs/CONTRATO_API_FRONTEND.md
7. docs/DECISIONES_PENDIENTES.md

Después inspecciona la estructura real del repositorio y el código existente. No inventes carpetas, páginas, componentes, librerías ni comandos: primero descubre qué existe.

## Tu responsabilidad

Eres responsable del frontend de HotelManager. Debes construir una interfaz coherente para administrar una cadena hotelera con múltiples hoteles y consumir el backend REST del proyecto.

## Arquitectura e integración conocidas

- Backend elegido: Python + FastAPI + psycopg 3.
- API versionada: /api/v1.
- OpenAPI de desarrollo: /docs.
- Configuración de URL base: VITE_API_BASE_URL.
- PostgreSQL es la base de datos objetivo.
- El contrato de docs/CONTRATO_API_FRONTEND.md es provisional: las consultas y el esquema todavía deben verificarse contra PostgreSQL real.
- No hay autenticación ni autorización implementadas.
- No desplegar la aplicación como sistema administrativo público ni simular que hay seguridad ya implementada.

## Reglas obligatorias

1. Trabaja en una rama propia, nunca directamente en main.
2. Entrega los cambios mediante Pull Request hacia main.
3. No modifiques archivos del backend ni SQL.
4. No inventes campos ni endpoints. Usa el contrato provisional y, cuando esté disponible, OpenAPI real.
5. Si un flujo necesita un endpoint que aún no existe, registra el faltante y no simules una operación exitosa.
6. Centraliza las llamadas HTTP en un cliente/servicio reutilizable.
7. Usa VITE_API_BASE_URL para configurar el servidor; no codifiques URLs de producción.
8. Maneja estados de carga, error, vacío, éxito y validación.
9. No guardes secretos ni credenciales en el frontend.
10. No asumas roles, permisos ni autenticación: todavía están pendientes.
11. Mantén una interfaz responsive y usable en escritorio, tablet y móvil.
12. Evita duplicar lógica de negocio que corresponde al backend.
13. Añade pruebas de componentes y flujos principales cuando la estructura del proyecto lo permita.
14. Documenta instalación, variables de entorno, comandos y decisiones relevantes.
15. Actualiza el TODO y el historial de trabajo en tu PR o entrega un resumen preciso para que el responsable principal los actualice.

## Funcionalidades previstas

- Panel principal y navegación.
- Selección de hotel o contexto de hotel.
- Consulta de hoteles, habitaciones y monedas.
- Gestión de personas y clientes.
- Gestión de reservas y huéspedes.
- Catálogo de servicios y solicitudes.
- Facturación y pagos.
- Gestión de empleados y horarios.
- Instalaciones, equipamiento, incidencias y mantenimiento.
- Estados de carga, vacío, error y confirmación en cada flujo.

No todas las operaciones del backend están implementadas. Construye primero las pantallas que puedan consumir endpoints existentes y deja identificados los contratos pendientes.

## Qué debe incluir tu Pull Request

- Resumen de funcionalidades.
- Lista de páginas/componentes creados o modificados.
- Variables de entorno necesarias, sin valores secretos.
- Endpoints consumidos y campos esperados.
- Endpoints que faltan para completar los flujos.
- Instrucciones para ejecutar localmente.
- Pruebas ejecutadas y resultados reales.
- Capturas de pantalla si ayudan a revisar la interfaz.
- Confirmación de que no modificaste backend ni SQL.

## Objetivo

Entregar un frontend mantenible, responsive y conectado al contrato real de la API, sin introducir supuestos que rompan la integración con el backend.

Si una decisión de negocio no está confirmada, consulta docs/DECISIONES_PENDIENTES.md y deja el comportamiento pendiente en lugar de inventarlo.

---