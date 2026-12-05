# Contexto de continuidad para nuevas conversaciones e IAs

**Proyecto:** HotelManager  
**Repositorio oficial:** https://github.com/charliebeat03/HotelManager  
**Rama de integración:** main  
**Idioma de documentación y coordinación:** español.

Este documento es el punto de entrada para cualquier nueva conversación o IA que continúe el proyecto. Debe leerse antes de modificar código. No asumir que una tarea está terminada solo porque aparezca descrita aquí: comprobar GitHub y actualizar este documento después de cada iteración.

## 1. Lectura obligatoria al comenzar

Leer en este orden:

1. README.md: resumen del proyecto y reparto de responsabilidades.
2. docs/CONTEXTO_CONTINUACION.md: este documento.
3. docs/HISTORIAL_TRABAJO.md: qué se ha hecho y cuándo.
4. docs/TODO_GENERAL.md: tareas pendientes globales.
5. docs/ESTADO_IMPLEMENTACION.md: estado real del backend.
6. docs/PLAN_TRABAJO_BACKEND.md: límites de módulos y reglas de integración.
7. docs/DECISIONES_PENDIENTES.md: reglas de negocio no confirmadas.
8. docs/CONTRATO_API_FRONTEND.md: contrato provisional de integración.
9. backend/README.md: ejecución y limitaciones del backend.
10. Código actual de los archivos que se vayan a modificar.

Si se trabaja en los módulos del compañero backend, leer también docs/CONTEXT_PROMPT_BACKEND_COMPANERO.md y los README de cada módulo. Si se trabaja en frontend, leer docs/CONTEXT_PROMPT_FRONTEND_COMPANERO.md. Todo PR debe completar .github/pull_request_template.md.

## 2. Estado verificado en GitHub al 2026-12-05

- Repositorio: charliebeat03/HotelManager.
- La búsqueda de ramas devolvió main; se consultó la página siguiente y no devolvió más ramas.
- La búsqueda de Pull Requests en todos los estados no devolvió resultados.
- El último commit anterior a la iteración documental era dc1b0d6 (2026-12-01 17:51:18 UTC).
- Después se añadieron varios commits documentales propios el 2026-12-05; entre ellos están la guía de continuidad (d30dcdd), la bitácora y el registro de commits.
- No se encontraron entregas de compañeros visibles en ramas o PR en esta revisión.
- Esto no demuestra que hayan trabajado localmente o en otro lugar.
- No modificar ni integrar código de compañeros hasta localizar su rama/PR y revisar el contenido.

## 3. Arquitectura y decisiones técnicas actuales

- Base de datos objetivo: PostgreSQL.
- Backend elegido: Python 3.11+ con FastAPI y psycopg 3.
- API REST versionada bajo /api/v1.
- OpenAPI interactivo en /docs.
- Pool de conexiones compartido en backend/app/db.py.
- Configuración mediante variables de entorno en backend/app/core/config.py.
- Frontend debe usar VITE_API_BASE_URL.
- El SQL de referencia está en el ZIP original HotelManager_Diseno_Base_Datos.zip. No asumir que existe una copia completa y validada dentro del repositorio.
- No cambiar reglas de negocio PD-01 a PD-08 sin acuerdo documentado.

## 4. Reparto de responsabilidades

### Responsable principal

- Infraestructura común del backend.
- Módulo 1: hoteles, monedas, habitaciones y tarifas.
- Módulo 2: personas, clientes y reservas.
- Módulo 4: servicios y tarifas.
- Módulo 5: facturación y pagos.
- Integración, pruebas globales, seguridad y documentación.

### Compañero backend

- Módulo 3: departamentos, cargos, empleados y horarios.
- Módulo 6: instalaciones, equipamiento, incidencias y mantenimiento.
- Debe trabajar en rama propia y entregar PR hacia main.
- No debe modificar infraestructura compartida ni SQL central sin coordinación.

### Compañero frontend

- Interfaz y consumo de la API bajo /api/v1.
- Debe basarse en OpenAPI y el contrato publicado, sin inventar campos.
- Debe entregar cambios mediante PR.

## 5. Estado funcional real, no sobrestimar

En main hay estructura inicial FastAPI, configuración, pool PostgreSQL, health check, lecturas iniciales y un POST preliminar transaccional de reservas.

Sin embargo, a la fecha de esta revisión:

- No se ha verificado ejecución del SQL en PostgreSQL real.
- No se han confirmado las consultas SQL del backend contra el esquema ejecutado.
- No se ha confirmado instalación de dependencias ni arranque local.
- Se añadieron pruebas unitarias de validación del esquema Pydantic de reservas y dependencias de desarrollo, pero aún no se ejecutaron.
- No se ha probado concurrencia ni disponibilidad real de habitaciones.
- No existe autenticación ni autorización.
- No se debe desplegar públicamente ni considerar listo para producción.

El endpoint POST de reservas y los contratos son provisionales hasta cotejar tablas, columnas y restricciones del SQL real.

## 6. Reglas para cada iteración

1. Antes de programar, comprobar ramas, PR y commits recientes para detectar trabajo nuevo de compañeros.
2. Leer TODO e historial y seleccionar el siguiente bloque coherente.
3. Inspeccionar el código actual y la documentación fuente antes de modificar.
4. No inventar columnas ni reglas del esquema.
5. Preferir cambios pequeños y comprobables.
6. Añadir o actualizar pruebas con cada funcionalidad.
7. No marcar una tarea como completada sin evidencia.
8. Actualizar docs/TODO_GENERAL.md, docs/ESTADO_IMPLEMENTACION.md, docs/HISTORIAL_TRABAJO.md y este documento cuando corresponda.
9. Mantener el contrato frontend sincronizado con endpoints reales.
10. Registrar commit, rama y PR creados.
11. No fusionar PR de compañeros sin revisión.
12. Al terminar, escribir exactamente qué debe hacerse a continuación.

## 7. Próxima secuencia recomendada

**Bloque A: recuperar y validar la fuente de datos**
1. Pedir/recuperar el ZIP original si no está adjunto en la conversación.
2. Inspeccionar SQL, datos, consultas, pruebas negativas y diccionario.
3. Ejecutar el SQL en una instancia PostgreSQL vacía.
4. Registrar errores y corregir solo con evidencia.

**Bloque B: validar el backend existente**
1. Cotejar hotels.py y reservations.py con las tablas y columnas reales.
2. Revisar integridad transaccional y reglas de disponibilidad.
3. Configurar entorno Python y ejecutar la API.
4. Ejecutar backend/tests/test_reservation_schemas.py y ampliar pruebas unitarias e integración.

**Bloque C: completar el producto**
1. Personas y clientes.
2. Reservas y ciclo de vida.
3. Servicios y tarifas.
4. Facturación y pagos.
5. Seguridad y roles.
6. Integración de módulos 3 y 6 y del frontend.

## 8. Instrucción para la IA que retome el trabajo

No te limites a proponer. Continúa ejecutando el siguiente trabajo que esté desbloqueado, usando las herramientas disponibles para inspeccionar y actualizar el repositorio. Antes de cada iteración, vuelve a revisar si los compañeros subieron ramas o PR. No sobrescribas trabajo ajeno. Mantén documentación y TODO sincronizados. Informa claramente qué cambiaste, qué pruebas ejecutaste, qué no pudiste verificar y cuál es el siguiente paso.
