"""Pruebas de integración del módulo 3 contra PostgreSQL real.

Los routers del módulo se montan en la app únicamente en pruebas, replicando la
integración acordada en `backend/app/api/v1/router.py`:
`api_router.include_router(employees_router)`.
"""

from uuid import uuid4

from app.db import pool
from app.main import app
from app.modules.employees.router import router as employees_router

if not any(getattr(route, "path", "").startswith("/api/v1/departments") for route in app.routes):
    app.include_router(employees_router, prefix="/api/v1")


def _new_person(prefix: str = "EMP") -> int:
    document = f"{prefix}-{uuid4().hex[:12]}"
    with pool.connection() as conn:
        row = conn.execute(
            "INSERT INTO persona (nombres, apellidos, tipo_documento, numero_documento) "
            "VALUES ('Prueba', 'Integración', 'OTRO', %s) RETURNING id_persona",
            (document,),
        ).fetchone()
    return row["id_persona"]


def _create_employee(
    api_client,
    *,
    id_persona: int,
    codigo: str,
    id_hotel: int = 1,
    id_cargo: int = 1,
    fecha_contratacion: str = "2025-01-15",
    fecha_baja: str | None = None,
):
    payload = {
        "id_persona": id_persona,
        "id_hotel": id_hotel,
        "id_cargo": id_cargo,
        "codigo_empleado": codigo,
        "fecha_contratacion": fecha_contratacion,
    }
    if fecha_baja is not None:
        payload["fecha_baja"] = fecha_baja
    return api_client.post("/api/v1/employees", json=payload)


def test_departments_crud_search_pagination_and_conflict(api_client):
    suffix = uuid4().hex[:8]
    name = f"Calidad {suffix}"

    created = api_client.post(
        "/api/v1/departments",
        json={"nombre": name, "descripcion": "Control de calidad"},
    )
    assert created.status_code == 201, created.text
    data = created.json()
    assert data["nombre"] == name
    assert data["id_departamento"] > 0

    duplicate = api_client.post("/api/v1/departments", json={"nombre": name})
    assert duplicate.status_code == 409

    detail = api_client.get(f"/api/v1/departments/{data['id_departamento']}")
    assert detail.status_code == 200
    assert detail.json()["descripcion"] == "Control de calidad"

    search = api_client.get("/api/v1/departments", params={"q": suffix})
    assert search.status_code == 200
    assert [item["id_departamento"] for item in search.json()] == [data["id_departamento"]]

    seeded = api_client.get("/api/v1/departments", params={"q": "Recepc"})
    assert seeded.status_code == 200
    assert any(item["id_departamento"] == 1 for item in seeded.json())

    updated = api_client.patch(
        f"/api/v1/departments/{data['id_departamento']}",
        json={"nombre": f"{name} Plus", "descripcion": None},
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["nombre"] == f"{name} Plus"
    assert updated.json()["descripcion"] is None

    page1 = api_client.get("/api/v1/departments", params={"limit": 2, "offset": 0}).json()
    page2 = api_client.get("/api/v1/departments", params={"limit": 2, "offset": 2}).json()
    assert len(page1) == 2 and len(page2) == 2
    assert {item["id_departamento"] for item in page1}.isdisjoint(
        {item["id_departamento"] for item in page2}
    )

    deleted = api_client.delete(f"/api/v1/departments/{data['id_departamento']}")
    assert deleted.status_code == 204
    assert api_client.get(f"/api/v1/departments/{data['id_departamento']}").status_code == 404
    assert api_client.delete(f"/api/v1/departments/{data['id_departamento']}").status_code == 404


def test_department_validation_errors(api_client):
    assert api_client.post("/api/v1/departments", json={"nombre": "   "}).status_code == 422
    assert api_client.post("/api/v1/departments", json={"nombre": "x" * 81}).status_code == 422
    assert api_client.post("/api/v1/departments", json={"nombre": "Valido", "extra": 1}).status_code == 422
    assert api_client.get("/api/v1/departments/2147483647").status_code == 404
    assert api_client.get("/api/v1/departments/0").status_code == 422


def test_positions_crud_department_relation_and_conflicts(api_client):
    suffix = uuid4().hex[:8]
    dept = api_client.post("/api/v1/departments", json={"nombre": f"Dept {suffix}"}).json()
    other_dept = api_client.post("/api/v1/departments", json={"nombre": f"Dept B {suffix}"}).json()

    created = api_client.post(
        "/api/v1/positions",
        json={
            "id_departamento": dept["id_departamento"],
            "nombre": f"Cargo {suffix}",
            "descripcion": "Temporal",
        },
    )
    assert created.status_code == 201, created.text
    data = created.json()
    assert data["departamento_nombre"] == f"Dept {suffix}"

    duplicate = api_client.post(
        "/api/v1/positions",
        json={"id_departamento": dept["id_departamento"], "nombre": f"Cargo {suffix}"},
    )
    assert duplicate.status_code == 409

    other = api_client.post(
        "/api/v1/positions",
        json={"id_departamento": other_dept["id_departamento"], "nombre": f"Cargo {suffix}"},
    )
    assert other.status_code == 201, other.text
    assert api_client.delete(f"/api/v1/departments/{other_dept['id_departamento']}").status_code == 409

    missing_department = api_client.post(
        "/api/v1/positions",
        json={"id_departamento": 2147483647, "nombre": f"Cargo X {suffix}"},
    )
    assert missing_department.status_code == 422

    filtered = api_client.get(
        "/api/v1/positions",
        params={"id_departamento": dept["id_departamento"], "q": suffix},
    )
    assert filtered.status_code == 200
    assert [item["id_cargo"] for item in filtered.json()] == [data["id_cargo"]]
    assert api_client.get("/api/v1/positions", params={"id_departamento": 2147483647}).status_code == 404
    assert api_client.get("/api/v1/positions/2147483647").status_code == 404

    patched = api_client.patch(
        f"/api/v1/positions/{data['id_cargo']}",
        json={
            "descripcion": "Actualizada",
            "id_departamento": other_dept["id_departamento"],
            "nombre": f"Cargo {suffix} Movido",
        },
    )
    assert patched.status_code == 200, patched.text
    assert patched.json()["departamento_nombre"] == f"Dept B {suffix}"

    conflict = api_client.patch(
        f"/api/v1/positions/{data['id_cargo']}",
        json={"id_departamento": other_dept["id_departamento"], "nombre": f"Cargo {suffix}"},
    )
    assert conflict.status_code == 409

    assert api_client.patch(f"/api/v1/positions/{data['id_cargo']}", json={}).status_code == 422
    assert api_client.patch(f"/api/v1/positions/{data['id_cargo']}", json={"nombre": None}).status_code == 422

    temp = api_client.post(
        "/api/v1/positions",
        json={"id_departamento": dept["id_departamento"], "nombre": f"Temp {suffix}"},
    ).json()
    assert api_client.delete(f"/api/v1/positions/{temp['id_cargo']}").status_code == 204
    assert api_client.get(f"/api/v1/positions/{temp['id_cargo']}").status_code == 404

    assert api_client.delete(f"/api/v1/positions/{data['id_cargo']}").status_code == 204
    assert api_client.delete(f"/api/v1/positions/{data['id_cargo']}").status_code == 404
    assert api_client.delete(f"/api/v1/departments/{dept['id_departamento']}").status_code == 204

    assert api_client.delete(f"/api/v1/positions/{other.json()['id_cargo']}").status_code == 204
    assert api_client.delete(f"/api/v1/departments/{other_dept['id_departamento']}").status_code == 204
    assert api_client.get(f"/api/v1/departments/{other_dept['id_departamento']}").status_code == 404


def test_employees_crud_filters_and_validation(api_client):
    suffix = uuid4().hex[:8]
    person_id = _new_person("EMP")
    other_person_id = _new_person("EMP2")
    codigo = f"T-{suffix}"
    other_code = f"U-{suffix}"

    invalid_payloads = [
        {
            "id_persona": 2147483647,
            "id_hotel": 1,
            "id_cargo": 1,
            "codigo_empleado": f"X-{suffix}",
            "fecha_contratacion": "2025-01-01",
        },
        {
            "id_persona": person_id,
            "id_hotel": 2147483647,
            "id_cargo": 1,
            "codigo_empleado": f"Y-{suffix}",
            "fecha_contratacion": "2025-01-01",
        },
        {
            "id_persona": person_id,
            "id_hotel": 1,
            "id_cargo": 2147483647,
            "codigo_empleado": f"Z-{suffix}",
            "fecha_contratacion": "2025-01-01",
        },
        {
            "id_persona": person_id,
            "id_hotel": 1,
            "id_cargo": 1,
            "codigo_empleado": f"W-{suffix}",
            "fecha_contratacion": "2025-01-10",
            "fecha_baja": "2025-01-09",
        },
        {"id_persona": person_id, "id_hotel": 1, "id_cargo": 1},
    ]
    for payload in invalid_payloads:
        response = api_client.post("/api/v1/employees", json=payload)
        assert response.status_code == 422, (payload, response.text)

    created = _create_employee(api_client, id_persona=person_id, codigo=codigo)
    assert created.status_code == 201, created.text
    data = created.json()
    employee_id = data["id_empleado"]
    assert data["nombres"] == "Prueba"
    assert data["hotel_nombre"]
    assert data["cargo_nombre"]
    assert data["departamento_nombre"]
    assert data["fecha_baja"] is None

    duplicate_person = _create_employee(api_client, id_persona=person_id, codigo=other_code)
    assert duplicate_person.status_code == 409
    duplicate_code = _create_employee(api_client, id_persona=other_person_id, codigo=codigo)
    assert duplicate_code.status_code == 409

    assert api_client.get(f"/api/v1/employees/{employee_id}").status_code == 200
    assert api_client.get("/api/v1/employees/2147483647").status_code == 404

    by_hotel = api_client.get(
        "/api/v1/employees", params={"id_hotel": 1, "id_cargo": 1, "limit": 200}
    ).json()
    assert any(item["id_empleado"] == employee_id for item in by_hotel)
    assert all(item["id_hotel"] == 1 and item["id_cargo"] == 1 for item in by_hotel)

    by_code = api_client.get("/api/v1/employees", params={"q": codigo}).json()
    assert [item["id_empleado"] for item in by_code] == [employee_id]

    by_department = api_client.get(
        "/api/v1/employees", params={"id_departamento": 1, "limit": 200}
    ).json()
    assert any(item["id_empleado"] == employee_id for item in by_department)

    activos = api_client.get("/api/v1/employees", params={"q": codigo, "activo": "true"}).json()
    assert [item["id_empleado"] for item in activos] == [employee_id]
    inactivos = api_client.get("/api/v1/employees", params={"q": codigo, "activo": "false"}).json()
    assert inactivos == []

    assert api_client.get("/api/v1/employees", params={"id_hotel": 2147483647}).status_code == 404
    assert api_client.get("/api/v1/employees", params={"id_departamento": 2147483647}).status_code == 404
    assert api_client.get("/api/v1/employees", params={"id_cargo": 2147483647}).status_code == 404
    assert api_client.get("/api/v1/employees", params={"limit": 0}).status_code == 422

    assert api_client.patch(f"/api/v1/employees/{employee_id}", json={}).status_code == 422
    assert api_client.patch(f"/api/v1/employees/{employee_id}", json={"id_hotel": None}).status_code == 422
    assert api_client.patch(f"/api/v1/employees/{employee_id}", json={"id_cargo": 2147483647}).status_code == 422
    assert (
        api_client.patch(
            f"/api/v1/employees/{employee_id}", json={"fecha_baja": "2024-01-01"}
        ).status_code
        == 422
    )
    assert api_client.patch("/api/v1/employees/2147483647", json={"fecha_baja": None}).status_code == 404

    patched = api_client.patch(
        f"/api/v1/employees/{employee_id}", json={"fecha_baja": "2025-12-31", "id_cargo": 2}
    )
    assert patched.status_code == 200, patched.text
    assert patched.json()["fecha_baja"] == "2025-12-31"
    assert patched.json()["id_cargo"] == 2

    inactivos = api_client.get("/api/v1/employees", params={"q": codigo, "activo": "false"}).json()
    assert [item["id_empleado"] for item in inactivos] == [employee_id]

    cleared = api_client.patch(f"/api/v1/employees/{employee_id}", json={"fecha_baja": None})
    assert cleared.status_code == 200
    assert cleared.json()["fecha_baja"] is None

    assert api_client.delete(f"/api/v1/employees/{employee_id}").status_code == 204
    assert api_client.get(f"/api/v1/employees/{employee_id}").status_code == 404
    assert api_client.delete(f"/api/v1/employees/{employee_id}").status_code == 404


def test_employee_delete_rejected_when_referenced_by_maintenance(api_client):
    assert api_client.delete("/api/v1/employees/3").status_code == 409
    assert api_client.get("/api/v1/employees/3").status_code == 200


def test_employee_schedules_crud_filters_constraints_and_cascade(api_client):
    suffix = uuid4().hex[:8]
    person_id = _new_person("SCH")
    employee = _create_employee(
        api_client, id_persona=person_id, codigo=f"S-{suffix}", id_hotel=2, id_cargo=4
    ).json()
    employee_id = employee["id_empleado"]

    base = {
        "id_empleado": employee_id,
        "dia_semana": 6,
        "hora_inicio": "10:00",
        "hora_fin": "18:00",
        "vigente_desde": "2099-01-01",
    }

    created = api_client.post("/api/v1/employee-schedules", json=base)
    assert created.status_code == 201, created.text
    data = created.json()
    schedule_id = data["id_horario_empleado"]
    assert data["hora_inicio"] == "10:00:00"
    assert data["dia_semana"] == 6

    duplicate = api_client.post("/api/v1/employee-schedules", json=base)
    assert duplicate.status_code == 409

    invalid_payloads = [
        {**base, "dia_semana": 0},
        {**base, "dia_semana": 8},
        {**base, "dia_semana": 7, "hora_fin": "10:00"},
        {**base, "dia_semana": 7, "vigente_desde": "2099-02-01", "vigente_hasta": "2099-01-01"},
        {**base, "dia_semana": 7, "id_empleado": 2147483647},
    ]
    for payload in invalid_payloads:
        response = api_client.post("/api/v1/employee-schedules", json=payload)
        assert response.status_code == 422, (payload, response.text)

    overnight = api_client.post(
        "/api/v1/employee-schedules",
        json={**base, "dia_semana": 7, "hora_inicio": "22:00", "hora_fin": "06:00"},
    )
    assert overnight.status_code == 201, overnight.text

    listed = api_client.get(
        "/api/v1/employee-schedules",
        params={"id_empleado": employee_id, "dia_semana": 6, "vigente_en": "2099-06-01"},
    )
    assert listed.status_code == 200
    assert [item["id_horario_empleado"] for item in listed.json()] == [schedule_id]

    expired_filter = api_client.get(
        "/api/v1/employee-schedules",
        params={"id_empleado": employee_id, "vigente_en": "2098-12-31"},
    )
    assert expired_filter.status_code == 200
    assert expired_filter.json() == []

    assert (
        api_client.get("/api/v1/employee-schedules", params={"id_empleado": 2147483647}).status_code
        == 404
    )
    assert api_client.get(f"/api/v1/employee-schedules/{schedule_id}").status_code == 200
    assert api_client.get("/api/v1/employee-schedules/2147483647").status_code == 404

    assert api_client.patch(f"/api/v1/employee-schedules/{schedule_id}", json={}).status_code == 422
    assert (
        api_client.patch(
            f"/api/v1/employee-schedules/{schedule_id}", json={"hora_fin": None}
        ).status_code
        == 422
    )
    assert (
        api_client.patch(
            f"/api/v1/employee-schedules/{schedule_id}", json={"hora_inicio": "18:00"}
        ).status_code
        == 422
    )
    assert (
        api_client.patch(
            f"/api/v1/employee-schedules/{schedule_id}", json={"vigente_hasta": "2098-12-31"}
        ).status_code
        == 422
    )

    patched = api_client.patch(
        f"/api/v1/employee-schedules/{schedule_id}",
        json={"hora_fin": "19:00", "vigente_hasta": "2099-12-31"},
    )
    assert patched.status_code == 200, patched.text
    assert patched.json()["hora_fin"] == "19:00:00"
    assert patched.json()["vigente_hasta"] == "2099-12-31"

    cleared = api_client.patch(f"/api/v1/employee-schedules/{schedule_id}", json={"vigente_hasta": None})
    assert cleared.status_code == 200
    assert cleared.json()["vigente_hasta"] is None

    assert api_client.delete(f"/api/v1/employee-schedules/{schedule_id}").status_code == 204
    assert api_client.get(f"/api/v1/employee-schedules/{schedule_id}").status_code == 404

    # Al eliminar el empleado, PostgreSQL elimina en cascada sus horarios.
    assert api_client.delete(f"/api/v1/employees/{employee_id}").status_code == 204
    assert api_client.get(f"/api/v1/employee-schedules/{overnight.json()['id_horario_empleado']}").status_code == 404
