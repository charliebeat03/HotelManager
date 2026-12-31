# Autenticación y aislamiento multi-hotel

## Modelo

- Identidad local, sin proveedor cloud obligatorio.
- Contraseña derivada con scrypt (N=16384, r=8, p=1, sal aleatoria de 16 bytes).
- Tokens bearer aleatorios de 256 bits; solo se almacena SHA-256 del token.
- Sesiones con expiración de 8 horas, revocación al cerrar sesión y registro del último uso.
- Cinco intentos fallidos por combinación de correo/IP antes de un bloqueo de 15 minutos. La IP se almacena como hash.
- Cambio obligatorio de contraseña en las cuentas creadas por el proceso local de administración.
- Cambio de hotel validado contra la tabla de membresías.

## Roles

| Rol | Alcance |
|---|---|
| ADMIN_CADENA | Todos los hoteles asignados a la cuenta; acceso administrativo completo |
| ADMIN_HOTEL | Administración completa del hotel seleccionado |
| RECEPCION | Reservas, clientes, huéspedes y solicitudes de servicio; lectura de catálogos |
| FINANZAS | Facturas, pagos y lectura de reservas/monedas necesarias para facturar |
| MANTENIMIENTO | Instalaciones, equipamiento, incidencias e intervenciones; lectura operativa |

La autorización se verifica en el backend. Ocultar una opción del menú no concede ni sustituye permisos.

## Aislamiento de datos

La migración 0002_auth_tenant_isolation.sql crea membresías y tablas de vínculo hotel-persona/cliente. Activa y fuerza RLS en las tablas operativas. El pool establece SET LOCAL ROLE hotelmanager_app y el contexto app.hotel_ids en cada conexión tomada para una solicitud autenticada. Las vistas se configuran con security_invoker para no saltarse RLS.

Los datos globales de referencia (países, ciudades, monedas, tipos y catálogos comunes) siguen siendo compartidos. Personas y clientes quedan vinculados a cada hotel para evitar que una cuenta consulte el directorio de otra cadena.

## Alta inicial del administrador

Desde la raíz del repositorio, con la base ya restaurada y migraciones aplicadas:

    python scripts/create_hotel_user.py

El script solicita nombre, correo, rol, hotel y contraseña temporal por consola. No existen credenciales predeterminadas ni una ruta pública de creación del primer administrador. La cuenta debe cambiar su contraseña en el primer inicio de sesión.

## Configuración y operación

- DATABASE_URL: conexión PostgreSQL local.
- APP_ENV=development|local|test|production.
- CORS_ORIGINS: lista explícita de orígenes permitidos; no se admite *.
- No se deben exponer las credenciales de PostgreSQL al frontend.
- Aplicar migraciones a bases existentes con python database/apply_migrations.py ejecutado por un usuario con permisos de administración.
- El frontend guarda el bearer token en sessionStorage, lo adjunta en Authorization y lo elimina al cerrar sesión. La sesión no se comparte entre pestañas nuevas.

## Pruebas de seguridad

backend/tests/test_auth_tenant_security.py verifica acceso anónimo, permisos de rol, visibilidad RLS por hotel, cambio de hotel, expiración, logout y cambio de contraseña.
