# Diseño API: personas y clientes (módulo 2)

**Estado:** implementado en `main` y validado en CI PostgreSQL 16 (36 pruebas aprobadas en la última ejecución exitosa de backend). No modifica decisiones PD-01 a PD-08.

## Fuente de datos verificada

Tablas y columnas del SQL original:
- `persona`: id_persona, nombres, apellidos, tipo_documento, numero_documento, fecha_nacimiento, id_pais_nacionalidad, email, telefono.
- `empresa`: id_empresa, razon_social, identificador_fiscal, email, telefono, direccion, id_ciudad.
- `cliente`: id_cliente, id_persona, id_empresa, fecha_registro.
- `cliente.ck_cli_un_tipo`: exactamente uno entre id_persona e id_empresa.
- Persona: UNIQUE(tipo_documento, numero_documento); email CHECK `LIKE '%_@_%'`.
- Empresa: UNIQUE(identificador_fiscal); email CHECK `LIKE '%_@_%'`.
- Cliente: UNIQUE por id_persona y por id_empresa, FK restrictivas.

## Contrato propuesto

### GET /api/v1/clients

Query params:
- `q` opcional: busca nombre, apellidos, documento, email, razón social o identificador fiscal.
- `tipo_cliente` opcional: `PERSONA` o `EMPRESA`.
- `limit` 1..200, default 50.
- `offset` >=0, default 0.

Respuesta: lista de registros con `id_cliente`, `tipo_cliente`, `fecha_registro` y el bloque de persona o empresa correspondiente.

### GET /api/v1/clients/{id_cliente}

Devuelve el mismo detalle para un cliente. 404 si no existe.

### POST /api/v1/clients

Body discriminado por `tipo_cliente`.

Persona:
```json
{
  "tipo_cliente": "PERSONA",
  "persona": {
    "nombres": "Ana",
    "apellidos": "Pérez",
    "tipo_documento": "PASAPORTE",
    "numero_documento": "X123456",
    "fecha_nacimiento": "1990-04-12",
    "id_pais_nacionalidad": 1,
    "email": "ana@example.org",
    "telefono": "+5350000000"
  }
}
```

Empresa:
```json
{
  "tipo_cliente": "EMPRESA",
  "empresa": {
    "razon_social": "Ejemplo Hotel Services S.A.",
    "identificador_fiscal": "FISCAL-001",
    "email": "contact@example.org",
    "telefono": "+5350000000",
    "direccion": "Calle 1",
    "id_ciudad": 1
  }
}
```

Respuesta 201 con id_cliente, tipo_cliente, id_persona/id_empresa y fecha_registro.

## Reglas

- El tipo de cliente debe corresponder a exactamente un bloque de datos; el otro bloque debe omitirse.
- `tipo_documento` acepta los valores exactos del CHECK SQL: DNI, PASAPORTE, NIE, CARNE_IDENTIDAD, OTRO.
- IDs opcionales deben ser positivos y se validan además por FK en PostgreSQL.
- La aplicación valida formato básico de email; PostgreSQL mantiene la restricción fuente.
- Las altas de persona/empresa y cliente se realizan en una sola transacción.
- Conflictos UNIQUE/FK se traducen a 409 sin exponer SQL.
- Los listados construyen filtros a partir de fragmentos SQL constantes y mantienen todos los valores como parámetros.
- No se añade borrado de personas/clientes porque las FK del diseño usan RESTRICT y el historial hotelero requiere preservar referencias.
- No se implementa autenticación en esta etapa; no publicar el API.

## Arquitectura de implementación

- `schemas/clients.py`: Pydantic input.
- `repositories/clients.py`: SQL parametrizado.
- `services/clients.py`: transacción y orquestación.
- `api/v1/endpoints/clients.py`: HTTP y códigos de estado.
- Integración desde router versionado.
- Tests unitarios de validación y pruebas PostgreSQL de creación, búsqueda, unicidad y rollback.


## Estado de implementación

- Schemas Pydantic y modelos de respuesta tipados: implementados.
- Repository SQL parametrizado: implementado.
- Service con transacción: implementado.
- GET lista/búsqueda, GET detalle y POST persona/empresa: implementados.
- Pruebas de duplicados y rollback por FK: implementadas.
- Actualización y borrado: no implementados; el borrado no se debe exponer sin revisar las FK RESTRICT.
