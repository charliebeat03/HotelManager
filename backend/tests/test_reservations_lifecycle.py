from datetime import timedelta
from uuid import uuid4

import pytest

from app.db import pool


def _source():
    with pool.connection() as conn:
        return conn.execute(
            """SELECT hm.id_hotel,hm.id_moneda,hab.id_habitacion,
                      (SELECT id_cliente FROM cliente ORDER BY id_cliente LIMIT 1) AS id_cliente,
                      (SELECT id_persona FROM persona ORDER BY id_persona LIMIT 1) AS id_persona,
                      (SELECT CURRENT_DATE) AS today
               FROM hotel_moneda hm JOIN habitacion hab ON hab.id_hotel=hm.id_hotel
               WHERE hab.estado='DISPONIBLE'
               ORDER BY hm.id_hotel,hab.id_habitacion LIMIT 1"""
        ).fetchone()


def _dates():
    with pool.connection() as conn:
        today=conn.execute("SELECT CURRENT_DATE AS today").fetchone()["today"]
    offset=10000+(int(uuid4().hex[:4],16)%5000)
    start=today+timedelta(days=offset)
    return start.isoformat(),(start+timedelta(days=3)).isoformat()


def _create_reservation(api_client, source, start=None, end=None, guests=None, assignments=None):
    if start is None or end is None:
        start,end=_dates()
    guest_list=guests or [{"id_persona":source["id_persona"],"es_titular":True}]
    if assignments is None:
        assignments=[{"id_habitacion":source["id_habitacion"],"id_persona":guest_list[0]["id_persona"]}]
    response=api_client.post("/api/v1/reservations",json={
        "id_hotel":source["id_hotel"],"id_cliente":source["id_cliente"],
        "id_moneda":source["id_moneda"],"codigo_reserva":f"FLOW{uuid4().hex[:14]}",
        "rooms":[{"id_habitacion":source["id_habitacion"],"fecha_entrada":start,"fecha_salida":end,"precio_noche_acordado":"12.00"}],
        "guests":guest_list,"assignments":assignments,
    })
    return response


def _create_person(api_client):
    response=api_client.post("/api/v1/people",json={
        "nombres":"Huésped","apellidos":uuid4().hex[:10],
        "tipo_documento":"OTRO","numero_documento":f"RSV-{uuid4().hex[:12]}",
    })
    assert response.status_code==201,response.text
    return response.json()["id_persona"]


def test_availability_excludes_active_reservations_and_checks_dates(api_client):
    source=_source()
    assert source is not None
    start,end=_dates()
    created=_create_reservation(api_client,source,start,end)
    assert created.status_code==201,created.text
    availability=api_client.get(
        f"/api/v1/hotels/{source['id_hotel']}/availability",
        params={"fecha_entrada":start,"fecha_salida":end,"huespedes":1},
    )
    assert availability.status_code==200,availability.text
    assert all(row["id_habitacion"]!=source["id_habitacion"] for row in availability.json())
    invalid=api_client.get(
        f"/api/v1/hotels/{source['id_hotel']}/availability",
        params={"fecha_entrada":end,"fecha_salida":start},
    )
    assert invalid.status_code==422


def test_reservation_can_be_updated_and_guests_reassigned_then_cancelled(api_client):
    source=_source()
    assert source is not None
    created=_create_reservation(api_client,source)
    assert created.status_code==201,created.text
    reservation_id=created.json()["id_reserva"]

    hotel_disabled=api_client.patch(f"/api/v1/hotels/{source['id_hotel']}",json={"activo":False})
    assert hotel_disabled.status_code==409
    update=api_client.patch(f"/api/v1/reservations/{reservation_id}",json={"observaciones":"Actualizada"})
    assert update.status_code==200,update.text
    assert update.json()["observaciones"]=="Actualizada"

    new_person=_create_person(api_client)
    guest=api_client.post(f"/api/v1/reservations/{reservation_id}/guests",json={"id_persona":new_person,"es_titular":True})
    assert guest.status_code==201,guest.text
    promoted=api_client.patch(f"/api/v1/reservations/{reservation_id}/guests/{source['id_persona']}",json={"es_titular":True})
    assert promoted.status_code==200,promoted.text

    assignment=api_client.put(f"/api/v1/reservations/{reservation_id}/assignments",json={
        "assignments":[{"id_habitacion":source["id_habitacion"],"id_persona":source["id_persona"]}]
    })
    assert assignment.status_code==200,assignment.text
    removed=api_client.delete(f"/api/v1/reservations/{reservation_id}/guests/{new_person}")
    assert removed.status_code==204

    confirmed=api_client.patch(f"/api/v1/reservations/{reservation_id}/status",json={"estado":"CONFIRMADA"})
    assert confirmed.status_code==200,confirmed.text
    forbidden=api_client.patch(f"/api/v1/reservations/{reservation_id}",json={"observaciones":"No editable"})
    assert forbidden.status_code==409
    cancelled=api_client.patch(f"/api/v1/reservations/{reservation_id}/status",json={"estado":"CANCELADA"})
    assert cancelled.status_code==200,cancelled.text
    invalid_transition=api_client.patch(f"/api/v1/reservations/{reservation_id}/status",json={"estado":"EN_CURSO"})
    assert invalid_transition.status_code==409

    with pool.connection() as conn:
        room=conn.execute(
            "SELECT estado_asignacion FROM reserva_habitacion WHERE id_reserva=%s",
            (reservation_id,),
        ).fetchone()
    assert room["estado_asignacion"]=="CANCELADA"


def test_checkin_requires_complete_assignment_and_capacity(api_client):
    source=_source()
    assert source is not None
    with pool.connection() as conn:
        today=conn.execute("SELECT CURRENT_DATE AS today").fetchone()["today"]
        available=conn.execute(
            """SELECT hab.id_habitacion,hm.id_hotel,hm.id_moneda,tih.capacidad_maxima,
                      (SELECT id_cliente FROM cliente ORDER BY id_cliente LIMIT 1) AS id_cliente,
                      (SELECT id_persona FROM persona ORDER BY id_persona LIMIT 1) AS id_persona
               FROM hotel_moneda hm JOIN habitacion hab ON hab.id_hotel=hm.id_hotel
               JOIN tipo_habitacion tih USING (id_tipo_habitacion)
               WHERE hab.estado='DISPONIBLE'
                 AND NOT EXISTS (SELECT 1 FROM reserva_habitacion rh
                   WHERE rh.id_habitacion=hab.id_habitacion AND rh.estado_asignacion='ACTIVA'
                     AND daterange(rh.fecha_entrada,rh.fecha_salida,'[)') && daterange(%s,%s,'[)'))
               ORDER BY tih.capacidad_maxima,hab.id_habitacion LIMIT 1""",
            (today,today+timedelta(days=1)),
        ).fetchone()
    if available is None:
        pytest.skip("No hay habitación libre para probar check-in en la fecha actual")

    payload_source=dict(available)
    created=_create_reservation(
        api_client,payload_source,today.isoformat(),(today+timedelta(days=1)).isoformat(),
        guests=[{"id_persona":available["id_persona"],"es_titular":True}],
        assignments=[],
    )
    assert created.status_code==201,created.text
    reservation_id=created.json()["id_reserva"]
    confirmed=api_client.patch(f"/api/v1/reservations/{reservation_id}/status",json={"estado":"CONFIRMADA"})
    assert confirmed.status_code==200,confirmed.text
    incomplete=api_client.patch(f"/api/v1/reservations/{reservation_id}/status",json={"estado":"EN_CURSO"})
    assert incomplete.status_code==409
    assigned=api_client.put(f"/api/v1/reservations/{reservation_id}/assignments",json={
        "assignments":[{"id_habitacion":available["id_habitacion"],"id_persona":available["id_persona"]}]
    })
    assert assigned.status_code==200,assigned.text
    checkin=api_client.patch(f"/api/v1/reservations/{reservation_id}/status",json={"estado":"EN_CURSO"})
    assert checkin.status_code==200,checkin.text
    checkout=api_client.patch(f"/api/v1/reservations/{reservation_id}/status",json={"estado":"FINALIZADA"})
    assert checkout.status_code==200,checkout.text
    with pool.connection() as conn:
        room_state=conn.execute("SELECT estado FROM habitacion WHERE id_habitacion=%s",(available["id_habitacion"],)).fetchone()["estado"]
    assert room_state=="LIMPIEZA"
    # La prueba devuelve la habitación a su estado inicial para no contaminar otros casos.
    with pool.connection() as conn:
        conn.execute("UPDATE habitacion SET estado='DISPONIBLE' WHERE id_habitacion=%s",(available["id_habitacion"],))

def test_reservation_supports_independent_room_dates(api_client):
    source=_source()
    assert source is not None
    with pool.connection() as conn:
        second=conn.execute(
            """SELECT id_habitacion FROM habitacion
               WHERE id_hotel=%s AND id_habitacion<>%s AND estado='DISPONIBLE'
               ORDER BY id_habitacion LIMIT 1""",
            (source["id_hotel"],source["id_habitacion"]),
        ).fetchone()
    if second is None:
        pytest.skip("El hotel no tiene una segunda habitación disponible")
    first_start,first_end=_dates()
    second_start,second_end=_dates()
    response=api_client.post("/api/v1/reservations",json={
        "id_hotel":source["id_hotel"],"id_cliente":source["id_cliente"],"id_moneda":source["id_moneda"],
        "codigo_reserva":f"MULTI{uuid4().hex[:12]}",
        "rooms":[
            {"id_habitacion":source["id_habitacion"],"fecha_entrada":first_start,"fecha_salida":first_end,"precio_noche_acordado":"10.00"},
            {"id_habitacion":second["id_habitacion"],"fecha_entrada":second_start,"fecha_salida":second_end,"precio_noche_acordado":"20.00"},
        ],
        "guests":[{"id_persona":source["id_persona"],"es_titular":True}],
        "assignments":[{"id_habitacion":source["id_habitacion"],"id_persona":source["id_persona"]}],
    })
    assert response.status_code==201,response.text
    detail=api_client.get(f"/api/v1/reservations/{response.json()['id_reserva']}")
    assert detail.status_code==200
    assert len(detail.json()["rooms"])==2
    assert detail.json()["rooms"][0]["fecha_entrada"]!=detail.json()["rooms"][1]["fecha_entrada"]


def test_reservation_creation_rejects_guest_capacity_overflow(api_client):
    source=_source()
    assert source is not None
    with pool.connection() as conn:
        capacity=conn.execute(
            """SELECT tih.capacidad_maxima FROM habitacion hab
               JOIN tipo_habitacion tih USING (id_tipo_habitacion)
               WHERE hab.id_habitacion=%s""",
            (source["id_habitacion"],),
        ).fetchone()["capacidad_maxima"]
    if capacity>20:
        pytest.skip("Capacidad del tipo de habitación demasiado alta para una prueba pequeña")
    people=[_create_person(api_client) for _ in range(capacity+1)]
    start,end=_dates()
    response=api_client.post("/api/v1/reservations",json={
        "id_hotel":source["id_hotel"],"id_cliente":source["id_cliente"],"id_moneda":source["id_moneda"],
        "codigo_reserva":f"CAP{uuid4().hex[:14]}",
        "rooms":[{"id_habitacion":source["id_habitacion"],"fecha_entrada":start,"fecha_salida":end,"precio_noche_acordado":"10.00"}],
        "guests":[{"id_persona":person,"es_titular":index==0} for index,person in enumerate(people)],
        "assignments":[{"id_habitacion":source["id_habitacion"],"id_persona":person} for person in people],
    })
    assert response.status_code==422,response.text


def test_reservation_confirmation_requires_exactly_one_titular(api_client):
    source=_source()
    assert source is not None
    person=_create_person(api_client)
    created=_create_reservation(
        api_client,source,
        guests=[{"id_persona":person,"es_titular":False}],
        assignments=[],
    )
    assert created.status_code==201,created.text
    reservation_id=created.json()["id_reserva"]
    blocked=api_client.patch(f"/api/v1/reservations/{reservation_id}/status",json={"estado":"CONFIRMADA"})
    assert blocked.status_code==409
    titular=api_client.patch(f"/api/v1/reservations/{reservation_id}/guests/{person}",json={"es_titular":True})
    assert titular.status_code==200,titular.text
    confirmed=api_client.patch(f"/api/v1/reservations/{reservation_id}/status",json={"estado":"CONFIRMADA"})
    assert confirmed.status_code==200,confirmed.text
