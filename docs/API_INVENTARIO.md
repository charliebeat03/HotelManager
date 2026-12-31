# Inventario de API v1

**Última actualización:** Etapa 3, Fase 8 en implementación.  
**Fuente de verdad:** OpenAPI generado por FastAPI y verificado por scripts/validate_api_inventory.py.  
**Operaciones HTTP:** 132.

El inventario se mantiene explícito para detectar cambios de contrato. CI falla si falta una operación documentada o aparece una ruta nueva sin registrar. Los módulos 3 y 6 se integraron desde la entrega de Nelson; los módulos 1, 2 y 4 se completaron en la Etapa 2.

| Método | Ruta | Módulo | Estado |
|---|---|---|---|
| GET | `/api/v1/cities` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/hotel-categories` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/currencies` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/hotels/{hotel_id}/availability` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/clients/from-person/{person_id}` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/people` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/people` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/people/{person_id}` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/people/{person_id}` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/reservations/{reservation_id}` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/reservations/{reservation_id}/rooms` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/reservations/{reservation_id}/rooms/{room_id}` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/reservations/{reservation_id}/guests` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/reservations/{reservation_id}/guests/{person_id}` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/reservations/{reservation_id}/guests/{person_id}` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PUT | `/api/v1/reservations/{reservation_id}/assignments` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/reservations/{reservation_id}/status` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/hotels` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/hotels/{hotel_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/room-types` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/room-types` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/room-types/{type_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/room-types/{type_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/room-types/{type_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/hotels/{hotel_id}/rooms` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/hotels/{hotel_id}/rooms/{room_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/hotels/{hotel_id}/currencies` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/hotels/{hotel_id}/currencies/{currency_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/hotels/{hotel_id}/currencies/{currency_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/hotels/{hotel_id}/room-rates/{rate_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/service-categories` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/service-categories` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/service-categories/{category_id}` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/service-categories/{category_id}` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/service-categories/{category_id}` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/services` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/services` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/services/{service_id}` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/services/{service_id}` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/services/{service_id}` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/hotels/{hotel_id}/services` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/hotels/{hotel_id}/services` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/hotels/{hotel_id}/services/{service_id}` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/hotels/{hotel_id}/services/{service_id}` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/hotels/{hotel_id}/services/{service_id}` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/hotels/{hotel_id}/service-rates` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/hotels/{hotel_id}/service-rates` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/service-requests` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/service-requests` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/service-requests/{request_id}` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/service-requests/{request_id}` | Módulo 4 · Servicios | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/health` | Sistema | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/hotels` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/hotels/{hotel_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/hotels/{hotel_id}/rooms` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/hotels/{hotel_id}/currencies` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/hotels/{hotel_id}/room-rates` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/hotels/{hotel_id}/room-rates` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/reservations` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/reservations/{reservation_id}` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/reservations` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/clients` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/clients/{client_id}` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/clients` | Módulo 2 · Personas y reservas | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/departments` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/departments` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/departments/{department_id}` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/departments/{department_id}` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/departments/{department_id}` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/positions` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/positions` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/positions/{position_id}` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/positions/{position_id}` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/positions/{position_id}` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/employees` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/employees` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/employees/{employee_id}` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/employees/{employee_id}` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/employees/{employee_id}` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/employee-schedules` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/employee-schedules` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/employee-schedules/{schedule_id}` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/employee-schedules/{schedule_id}` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/employee-schedules/{schedule_id}` | Módulo 3 · Empleados | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/facilities/types` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/facilities/types` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/facilities/types/{facility_type_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/facilities/types/{facility_type_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/facilities/types/{facility_type_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/facilities` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/facilities` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/facilities/{facility_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/facilities/{facility_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/facilities/{facility_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/equipment/types` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/equipment/types` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/equipment/types/{equipment_type_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/equipment/types/{equipment_type_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/equipment/types/{equipment_type_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/equipment` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/equipment` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/equipment/{equipment_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/equipment/{equipment_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/equipment/{equipment_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/incidents` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/incidents` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/incidents/{incident_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/incidents/{incident_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/incidents/{incident_id}` | Módulo 1 · Hoteles y habitaciones | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/maintenance-interventions` | Módulo 6 · Mantenimiento | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/maintenance-interventions` | Módulo 6 · Mantenimiento | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| GET | `/api/v1/maintenance-interventions/{intervention_id}` | Módulo 6 · Mantenimiento | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/maintenance-interventions/{intervention_id}` | Módulo 6 · Mantenimiento | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/maintenance-interventions/{intervention_id}` | Módulo 6 · Mantenimiento | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| POST | `/api/v1/maintenance-interventions/{intervention_id}/employees` | Módulo 6 · Mantenimiento | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| PATCH | `/api/v1/maintenance-interventions/{intervention_id}/employees/{employee_id}` | Módulo 6 · Mantenimiento | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |
| DELETE | `/api/v1/maintenance-interventions/{intervention_id}/employees/{employee_id}` | Módulo 6 · Mantenimiento | Implementado; cubierto por pruebas PostgreSQL y validador OpenAPI |

| GET | `/api/v1/payment-methods` | Módulo 5 · Facturación y pagos | Implementado; pendiente de pruebas de integración finales |
| GET | `/api/v1/invoices` | Módulo 5 · Facturación y pagos | Implementado; pendiente de pruebas de integración finales |
| GET | `/api/v1/invoices/{invoice_id}` | Módulo 5 · Facturación y pagos | Implementado; pendiente de pruebas de integración finales |
| POST | `/api/v1/invoices` | Módulo 5 · Facturación y pagos | Implementado; pendiente de pruebas de integración finales |
| PATCH | `/api/v1/invoices/{invoice_id}` | Módulo 5 · Facturación y pagos | Implementado; pendiente de pruebas de integración finales |
| POST | `/api/v1/invoices/{invoice_id}/issue` | Módulo 5 · Facturación y pagos | Implementado; pendiente de pruebas de integración finales |
| POST | `/api/v1/invoices/{invoice_id}/void` | Módulo 5 · Facturación y pagos | Implementado; pendiente de pruebas de integración finales |
| POST | `/api/v1/invoices/{invoice_id}/payments` | Módulo 5 · Facturación y pagos | Implementado; pendiente de pruebas de integración finales |
| POST | `/api/v1/payments/{payment_id}/void` | Módulo 5 · Facturación y pagos | Implementado; pendiente de pruebas de integración finales |

| GET | `/api/v1/dashboard/summary` | Dashboard | Implementado; resumen operativo real desde PostgreSQL |

| POST | `/api/v1/auth/login` | Sistema · Autenticación | Implementado; sesiones locales con scrypt y expiración |
| GET | `/api/v1/auth/me` | Sistema · Autenticación | Implementado; requiere sesión |
| POST | `/api/v1/auth/logout` | Sistema · Autenticación | Implementado; revoca sesión |
| POST | `/api/v1/auth/switch-hotel` | Sistema · Autenticación | Implementado; valida membresía |
| POST | `/api/v1/auth/password` | Sistema · Autenticación | Implementado; cambia contraseña y revoca otras sesiones |

## Reglas de versionado

- Todas las rutas administrativas se publican bajo /api/v1.
- Los filtros y límites se documentan por recurso; el tamaño de página se limita a 200.
- Los errores de validación usan 422; recursos inexistentes 404; conflictos de integridad y de estado 409.
- No se considera seguro exponer estos endpoints en producción pública hasta completar autenticación, permisos y aislamiento por hotel en la Fase 11.
