from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any
from uuid import uuid4

import psycopg
from psycopg import errors

from .schemas import InvoiceCreate, InvoiceUpdate, PaymentCreate


class FinanceError(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


def _line_values(line: dict[str, Any]) -> tuple[Any, ...]:
    return (
        line.get("id_reserva_habitacion"),
        line.get("id_solicitud_servicio"),
        line["descripcion"],
        line["cantidad"],
        line["precio_unitario"],
    )


def _insert_lines(conn, invoice_id: int, lines: list[dict[str, Any]]) -> None:
    for line in lines:
        conn.execute(
            """
            INSERT INTO detalle_factura
                (id_factura, id_reserva_habitacion, id_solicitud_servicio,
                 descripcion, cantidad, precio_unitario)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (invoice_id, *_line_values(line)),
        )


def _invoice_header(conn, invoice_id: int) -> dict[str, Any] | None:
    row = conn.execute(
        """
        SELECT f.id_factura, f.id_reserva, v.id_hotel, h.nombre AS hotel,
               f.numero_factura, f.fecha_emision, f.estado, f.observaciones,
               f.id_factura_rectificada, v.moneda, v.total, v.pagado, v.saldo_pendiente
        FROM factura f
        JOIN v_factura_saldo v ON v.id_factura = f.id_factura
        JOIN hotel h ON h.id_hotel = v.id_hotel
        WHERE f.id_factura = %s
        """,
        (invoice_id,),
    ).fetchone()
    if row is None:
        return None
    result = dict(row)
    for field in ("total", "pagado", "saldo_pendiente"):
        if result.get(field) is not None:
            result[field] = Decimal(result[field]).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return result


def _invoice_detail(conn, invoice_id: int) -> dict[str, Any] | None:
    invoice = _invoice_header(conn, invoice_id)
    if invoice is None:
        return None
    lines = conn.execute(
        """
        SELECT id_detalle_factura, id_factura, id_reserva_habitacion,
               id_solicitud_servicio, descripcion, cantidad, precio_unitario,
               round(cantidad * precio_unitario, 2) AS subtotal
        FROM detalle_factura WHERE id_factura = %s
        ORDER BY id_detalle_factura
        """,
        (invoice_id,),
    ).fetchall()
    payments = conn.execute(
        """
        SELECT p.id_pago, p.id_factura, p.id_metodo_pago, mp.nombre AS metodo_pago,
               p.id_moneda, m.codigo_iso AS moneda_pago, p.monto, p.tasa_cambio,
               p.monto_aplicado, p.fecha_pago, p.referencia, p.estado, p.id_empleado
        FROM pago p
        JOIN metodo_pago mp ON mp.id_metodo_pago = p.id_metodo_pago
        JOIN moneda m ON m.id_moneda = p.id_moneda
        WHERE p.id_factura = %s
        ORDER BY p.fecha_pago DESC, p.id_pago DESC
        """,
        (invoice_id,),
    ).fetchall()
    invoice["lineas"] = [dict(row) for row in lines]
    invoice["pagos"] = [dict(row) for row in payments]
    return invoice


def list_invoices(
    conn,
    id_hotel: int | None,
    estado: str | None,
    q: str | None,
    limit: int,
    offset: int,
) -> list[dict[str, Any]]:
    filters: list[str] = []
    params: list[Any] = []
    if id_hotel is not None:
        filters.append("v.id_hotel = %s")
        params.append(id_hotel)
    if estado is not None:
        filters.append("v.estado = %s")
        params.append(estado)
    if q:
        filters.append("(v.numero_factura ILIKE %s OR h.nombre ILIKE %s OR r.codigo_reserva ILIKE %s)")
        pattern = f"%{q}%"
        params.extend([pattern, pattern, pattern])
    where = "WHERE " + " AND ".join(filters) if filters else ""
    rows = conn.execute(
        f"""
        SELECT v.id_factura, v.id_reserva, v.id_hotel, h.nombre AS hotel,
               v.numero_factura, f.fecha_emision, v.estado, f.observaciones,
               f.id_factura_rectificada, v.moneda, v.total, v.pagado, v.saldo_pendiente
        FROM v_factura_saldo v
        JOIN factura f ON f.id_factura = v.id_factura
        JOIN hotel h ON h.id_hotel = v.id_hotel
        JOIN reserva r ON r.id_reserva = v.id_reserva
        {where}
        ORDER BY f.fecha_emision DESC, f.id_factura DESC
        LIMIT %s OFFSET %s
        """,
        [*params, limit, offset],
    ).fetchall()
    return [dict(row) | {"lineas": [], "pagos": []} for row in rows]


def get_invoice(conn, invoice_id: int) -> dict[str, Any]:
    result = _invoice_detail(conn, invoice_id)
    if result is None:
        raise FinanceError(404, "La factura solicitada no existe.")
    return result


def create_invoice(conn, payload: InvoiceCreate) -> dict[str, Any]:
    reservation = conn.execute(
        "SELECT id_reserva FROM reserva WHERE id_reserva = %s FOR UPDATE",
        (payload.id_reserva,),
    ).fetchone()
    if reservation is None:
        raise FinanceError(404, "La reserva indicada no existe.")
    placeholder = "BORRADOR-" + uuid4().hex[:16].upper()
    row = conn.execute(
        """
        INSERT INTO factura (id_reserva, numero_factura, estado, observaciones, id_factura_rectificada)
        VALUES (%s, %s, 'BORRADOR', %s, %s)
        RETURNING id_factura
        """,
        (payload.id_reserva, placeholder, payload.observaciones, payload.id_factura_rectificada),
    ).fetchone()
    invoice_id = row["id_factura"]
    _insert_lines(conn, invoice_id, [line.model_dump() for line in payload.lineas])
    return get_invoice(conn, invoice_id)


def update_invoice(conn, invoice_id: int, payload: InvoiceUpdate) -> dict[str, Any]:
    invoice = conn.execute(
        "SELECT estado FROM factura WHERE id_factura = %s FOR UPDATE",
        (invoice_id,),
    ).fetchone()
    if invoice is None:
        raise FinanceError(404, "La factura solicitada no existe.")
    if invoice["estado"] != "BORRADOR":
        raise FinanceError(409, "Solo se pueden editar facturas en estado BORRADOR.")
    if "observaciones" in payload.model_fields_set:
        conn.execute(
            "UPDATE factura SET observaciones = %s WHERE id_factura = %s",
            (payload.observaciones, invoice_id),
        )
    if payload.lineas is not None:
        conn.execute("DELETE FROM detalle_factura WHERE id_factura = %s", (invoice_id,))
        _insert_lines(conn, invoice_id, [line.model_dump() for line in payload.lineas])
    return get_invoice(conn, invoice_id)


def issue_invoice(conn, invoice_id: int) -> dict[str, Any]:
    row = conn.execute(
        "UPDATE factura SET estado = 'EMITIDA' WHERE id_factura = %s AND estado = 'BORRADOR' RETURNING id_factura",
        (invoice_id,),
    ).fetchone()
    if row is None:
        exists = conn.execute("SELECT 1 FROM factura WHERE id_factura = %s", (invoice_id,)).fetchone()
        if exists is None:
            raise FinanceError(404, "La factura solicitada no existe.")
        raise FinanceError(409, "La factura no está en estado BORRADOR.")
    return get_invoice(conn, invoice_id)


def void_invoice(conn, invoice_id: int) -> dict[str, Any]:
    row = conn.execute(
        "UPDATE factura SET estado = 'ANULADA' WHERE id_factura = %s AND estado = 'EMITIDA' RETURNING id_factura",
        (invoice_id,),
    ).fetchone()
    if row is None:
        exists = conn.execute("SELECT 1 FROM factura WHERE id_factura = %s", (invoice_id,)).fetchone()
        if exists is None:
            raise FinanceError(404, "La factura solicitada no existe.")
        raise FinanceError(409, "Solo se puede anular una factura EMITIDA; los pagos aplicados deben anularse primero.")
    return get_invoice(conn, invoice_id)


def list_payment_methods(conn) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT id_metodo_pago, nombre, descripcion, activo FROM metodo_pago ORDER BY nombre"
    ).fetchall()
    return [dict(row) for row in rows]


def create_payment(conn, invoice_id: int, payload: PaymentCreate) -> dict[str, Any]:
    invoice = conn.execute(
        """
        SELECT f.id_factura, f.estado, v.id_hotel, r.id_moneda
        FROM factura f
        JOIN v_factura_saldo v ON v.id_factura = f.id_factura
        JOIN reserva r ON r.id_reserva = f.id_reserva
        WHERE f.id_factura = %s
        FOR UPDATE OF f
        """,
        (invoice_id,),
    ).fetchone()
    if invoice is None:
        raise FinanceError(404, "La factura solicitada no existe.")
    if invoice["estado"] != "EMITIDA":
        raise FinanceError(409, "Solo se aceptan pagos de facturas EMITIDAS.")
    method = conn.execute(
        "SELECT 1 FROM metodo_pago WHERE id_metodo_pago = %s AND activo = true",
        (payload.id_metodo_pago,),
    ).fetchone()
    if method is None:
        raise FinanceError(422, "El método de pago no existe o está inactivo.")
    row = conn.execute(
        """
        INSERT INTO pago
            (id_factura, id_metodo_pago, id_moneda, monto, tasa_cambio,
             referencia, id_empleado, estado)
        VALUES (%s, %s, %s, %s, %s, %s, %s, 'APLICADO')
        RETURNING id_pago
        """,
        (
            invoice_id, payload.id_metodo_pago, payload.id_moneda,
            payload.monto, payload.tasa_cambio, payload.referencia, payload.id_empleado,
        ),
    ).fetchone()
    result = conn.execute(
        """
        SELECT p.id_pago, p.id_factura, p.id_metodo_pago, mp.nombre AS metodo_pago,
               p.id_moneda, m.codigo_iso AS moneda_pago, p.monto, p.tasa_cambio,
               p.monto_aplicado, p.fecha_pago, p.referencia, p.estado, p.id_empleado
        FROM pago p JOIN metodo_pago mp ON mp.id_metodo_pago = p.id_metodo_pago
        JOIN moneda m ON m.id_moneda = p.id_moneda
        WHERE p.id_pago = %s
        """,
        (row["id_pago"],),
    ).fetchone()
    return dict(result)


def void_payment(conn, payment_id: int) -> dict[str, Any]:
    row = conn.execute(
        "UPDATE pago SET estado = 'ANULADO' WHERE id_pago = %s AND estado = 'APLICADO' RETURNING id_pago",
        (payment_id,),
    ).fetchone()
    if row is None:
        exists = conn.execute("SELECT 1 FROM pago WHERE id_pago = %s", (payment_id,)).fetchone()
        if exists is None:
            raise FinanceError(404, "El pago solicitado no existe.")
        raise FinanceError(409, "El pago ya está anulado.")
    result = conn.execute(
        """
        SELECT p.id_pago, p.id_factura, p.id_metodo_pago, mp.nombre AS metodo_pago,
               p.id_moneda, m.codigo_iso AS moneda_pago, p.monto, p.tasa_cambio,
               p.monto_aplicado, p.fecha_pago, p.referencia, p.estado, p.id_empleado
        FROM pago p JOIN metodo_pago mp ON mp.id_metodo_pago = p.id_metodo_pago
        JOIN moneda m ON m.id_moneda = p.id_moneda
        WHERE p.id_pago = %s
        """,
        (payment_id,),
    ).fetchone()
    return dict(result)


def translate_database_error(exc: Exception) -> FinanceError:
    if isinstance(exc, errors.ForeignKeyViolation):
        return FinanceError(422, "Una de las referencias indicadas no existe o no corresponde a esta reserva.")
    if isinstance(exc, errors.UniqueViolation):
        return FinanceError(409, "El número de factura ya existe; vuelva a intentar la operación.")
    if isinstance(exc, errors.CheckViolation) or isinstance(exc, errors.ExclusionViolation):
        return FinanceError(409, "La operación contradice una regla financiera o de integridad.")
    if isinstance(exc, errors.RaiseException):
        return FinanceError(409, "La operación no cumple las reglas de negocio del sistema.")
    return FinanceError(500, "No se pudo completar la operación financiera.")
