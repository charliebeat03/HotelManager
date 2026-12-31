import re

from app.db import pool


def test_invoice_and_payment_api_lifecycle(api_client):
    with pool.connection() as conn:
        source = conn.execute(
            """
            SELECT r.id_reserva, rh.id_reserva_habitacion
            FROM reserva r
            JOIN reserva_habitacion rh ON rh.id_reserva = r.id_reserva
            ORDER BY r.id_reserva LIMIT 1
            """
        ).fetchone()
        assert source is not None

    created = api_client.post(
        "/api/v1/invoices",
        json={
            "id_reserva": source["id_reserva"],
            "observaciones": "Prueba de ciclo financiero",
            "lineas": [{
                "id_reserva_habitacion": source["id_reserva_habitacion"],
                "descripcion": "Alojamiento de prueba",
                "cantidad": 1,
                "precio_unitario": 10,
            }],
        },
    )
    assert created.status_code == 201, created.text
    draft = created.json()
    assert draft["estado"] == "BORRADOR"
    assert draft["total"] == "10.00"

    issued_response = api_client.post(f"/api/v1/invoices/{draft['id_factura']}/issue")
    assert issued_response.status_code == 200, issued_response.text
    issued = issued_response.json()
    assert issued["estado"] == "EMITIDA"
    assert re.fullmatch(r"HM-\d{4}-\d{6}", issued["numero_factura"])

    with pool.connection() as conn:
        reservation_currency = conn.execute(
            "SELECT id_moneda FROM reserva WHERE id_reserva = %s",
            (source["id_reserva"],),
        ).fetchone()["id_moneda"]
        payment_method = conn.execute(
            "SELECT id_metodo_pago FROM metodo_pago WHERE activo = true ORDER BY id_metodo_pago LIMIT 1"
        ).fetchone()
    assert payment_method is not None

    payment_response = api_client.post(
        f"/api/v1/invoices/{draft['id_factura']}/payments",
        json={
            "id_metodo_pago": payment_method["id_metodo_pago"],
            "id_moneda": reservation_currency,
            "monto": 3,
            "tasa_cambio": 1,
            "referencia": "TEST-PARTIAL",
        },
    )
    assert payment_response.status_code == 201, payment_response.text
    payment = payment_response.json()
    assert payment["monto_aplicado"] == "3.00"

    overpayment = api_client.post(
        f"/api/v1/invoices/{draft['id_factura']}/payments",
        json={
            "id_metodo_pago": payment_method["id_metodo_pago"],
            "id_moneda": reservation_currency,
            "monto": 8,
            "tasa_cambio": 1,
        },
    )
    assert overpayment.status_code == 409, overpayment.text

    void_payment = api_client.post(f"/api/v1/payments/{payment['id_pago']}/void")
    assert void_payment.status_code == 200, void_payment.text
    assert void_payment.json()["estado"] == "ANULADO"

    refreshed = api_client.get(f"/api/v1/invoices/{draft['id_factura']}")
    assert refreshed.status_code == 200
    assert refreshed.json()["pagado"] == "0.00"
    assert refreshed.json()["saldo_pendiente"] == "10.00"

    void_invoice = api_client.post(f"/api/v1/invoices/{draft['id_factura']}/void")
    assert void_invoice.status_code == 200, void_invoice.text
    assert void_invoice.json()["estado"] == "ANULADA"
