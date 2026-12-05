# Diseño: agentes especializados y validación del backend

**Fecha:** 2026-12-05  
**Estado:** diseño de trabajo aceptado para continuar por solicitud del responsable del proyecto.

## Objetivo

Organizar el desarrollo de HotelManager mediante una IA coordinadora y skills especializadas portables, y establecer una base backend coherente con el diseño de PostgreSQL entregado. El propósito es reducir contradicciones entre agentes, evitar código basado en columnas inventadas y permitir que una conversación nueva retome el trabajo leyendo el repositorio.

## Hallazgos de la fuente de base de datos

El ZIP `HotelManager_Diseno_Base_Datos.zip` contiene SQL, datos ficticios, consultas de demostración, pruebas negativas, diccionario Excel, diagramas y documentación de normalización.

La fuente declara:
- PostgreSQL 12 o superior y extensión `btree_gist`.
- 36 tablas, 206 atributos y 56 claves foráneas.
- 8 funciones y 8 triggers, 4 vistas.
- 37 sentencias explícitas `CREATE INDEX` encontradas en el SQL. README y checklist indican 39 índices; se deja como discrepancia documental por reconciliar, no se corrige sin revisar el generador y el catálogo real.
- El propio README y Checklist indican que el SQL NO se ha ejecutado en PostgreSQL real. Los datos/reglas se verificaron en SQLite y Python equivalentes, lo cual no valida las particularidades de PostgreSQL.

## Arquitectura de skills

### Alternativas consideradas

1. **Solo prompts largos por compañero:** sencillo, pero las instrucciones se duplican, se desactualizan y no se descubren por especialidad.
2. **Skills de terceros como única fuente:** reutiliza prácticas existentes, pero cada IA/compañero puede no tener instalados los mismos plugins y se pierde el contexto específico de HotelManager.
3. **Skills locales del proyecto + skills externas opcionales:** cada especialidad tiene una instrucción portable versionada en GitHub; las skills externas instaladas pueden complementar TDD, planificación, debugging, revisión y UX. Esta opción es la elegida por ser reproducible entre compañeros y no depender de una cuenta concreta.

### Agentes/roles

- **Project Lead:** IA principal a cargo del repositorio durante cada sesión. Responsable de secuencia, asignación, arquitectura, PRs, integración y documentación.
- **Database Engineer:** SQL, 3FN, restricciones, migraciones, triggers, vistas y pruebas PostgreSQL.
- **Backend Engineer:** FastAPI, Pydantic, servicios, repositorios, transacciones y OpenAPI.
- **Frontend Engineer:** componentes, navegación, formularios, cliente API y responsive.
- **UI/UX Designer:** arquitectura de información, dashboards, patrones, accesibilidad y adaptación móvil.
- **QA Engineer:** pruebas unitarias, integración, concurrencia, regresión y criterios de aceptación.
- **Security Engineer:** autenticación, autorización, roles, aislamiento por hotel, secretos y despliegue.
- **Documentation Engineer:** contratos, TODO, historial, decisiones y handoffs.

La plataforma puede ejecutar agentes en paralelo solo cuando las tareas no compartan archivos ni interfaces en modificación. Si no dispone de subagentes, la IA principal ejecuta esos roles secuencialmente y no afirma que fueron agentes independientes.

### Jerarquía de instrucciones

1. Requisitos/decisiones explícitas del usuario.
2. Fuente de diseño SQL y documentación adjunta.
3. Esquema PostgreSQL realmente ejecutado y tests.
4. OpenAPI/código actual.
5. Documentación del proyecto.
6. Inferencias, que deben etiquetarse.

### Integración con runtimes

- `.agents/skills/*/SKILL.md`: skills locales con formato Agent Skills.
- `AGENTS.md`: instrucciones comunes para agentes que lo soporten.
- `CLAUDE.md`: puente para runtimes que leen instrucciones de Claude.
- `.github/copilot-instructions.md`: instrucciones para GitHub Copilot.
- Prompts de compañero: enlazan a estas fuentes y exigen lectura antes de programar.

Un archivo no puede obligar técnicamente a una IA externa a leerlo si su plataforma ignora las instrucciones. El cumplimiento se refuerza con prompts, ramas aisladas, checklist de PR y revisión del líder.

Las skills de terceros Superpowers y UI/UX Designer disponibles en el entorno de ChatGPT se usarán cuando correspondan. No se copia su contenido ni se presupone que los compañeros las tengan instaladas; las skills locales son la fuente portable. No se afirma licencia de terceros sin verificarla.

## Arquitectura backend

Se conserva la elección actual: FastAPI + psycopg 3 + PostgreSQL, API bajo `/api/v1`. No se cambia de framework ni de base de datos.

- Mantener endpoints síncronos `def` con el pool síncrono psycopg actual, o migrar de forma completa a pool asíncrono si un diseño futuro lo justifica; no mezclar ambos modelos.
- Separar responsabilidades de HTTP, schemas, servicios y repositorios progresivamente, sin una reescritura masiva.
- PostgreSQL mantiene las reglas declarativas y triggers definidos en el SQL.
- Mantener transacciones para escrituras multi-tabla.
- Los endpoints de lectura deben distinguir recurso inexistente de una colección vacía.
- La API debe tener respuestas y modelos documentados; el contrato frontend se sincroniza con OpenAPI.
- No publicar endpoints administrativos hasta que autenticación, autorización y aislamiento por hotel estén implementados.

## Alcance de esta primera etapa

1. Incorporar la fuente SQL original y scripts asociados al repositorio sin alterar su contenido.
2. Documentar discrepancias y validación real pendiente.
3. Auditar las consultas backend existentes contra nombres de tablas y columnas del SQL.
4. Corregir fallos demostrables en el backend actual con TDD.
5. Preparar CI con PostgreSQL real para ejecutar schema, seed, consultas, pruebas negativas y suite Python.
6. Dejar la API en un estado reproducible para continuar módulos 1 y 2.
7. Después avanzar módulos 4 y 5; los compañeros mantienen módulos 3 y 6 y frontend.

## No objetivos

- No cambiar PD-01 a PD-08.
- No alterar reglas de negocio no aprobadas.
- No reescribir el backend completo.
- No desplegar públicamente ni añadir pagos online.
- No fingir que una prueba PostgreSQL pasó si no se ejecutó.

## Riesgos y decisiones técnicas

- La disponibilidad de PostgreSQL local no está confirmada en el entorno actual. CI con servicio PostgreSQL es la vía de validación automatizada.
- El SQL fuente declara PostgreSQL 12+, pero la CI podrá probar una versión moderna compatible y registrar esa versión.
- El conteo de índices del README/checklist difiere del conteo de sentencias explícitas del SQL. Revisar la salida del generador y `pg_indexes`.
- La lógica de pago serializa pagos concurrentes mediante bloqueo de factura, pero cambios concurrentes de líneas de factura y la política de facturas emitidas siguen sujetos a PD-05 y pruebas.
- No existe autenticación ni autorización en el backend actual.

## Criterio de aceptación

- Skills y reglas están versionadas y enlazadas desde el punto de entrada del repositorio.
- El SQL original se conserva verificablemente.
- Las consultas existentes coinciden con la fuente del esquema.
- Tests Python ejecutados y CI PostgreSQL definida.
- Todo lo no ejecutado queda expresamente marcado como pendiente.
