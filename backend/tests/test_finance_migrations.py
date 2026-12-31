import re
from decimal import Decimal
from uuid import uuid4

import psycopg
import pytest

from app.db import pool


class _RollbackFinancialTest(Exception):
    pass


def test_financial_migration_is_registered_and_payment_trigger_persists_conversion(api_client):
    with pool.connection() as conn:
        migration = conn.execute(
            "SELECT checksum FROM schema_migrations WHERE version = '0001_financial_integrity.sql'"
        ).fetchone()
        assert migration is not None
        trigger_body = conn.execute(
            """
            SELECT pg_get_functiondef('fn_pago_validar()'::regprocedure) AS function_definition
            """
        ).fetchone()["function_definition"]
        assert "v_aplicado := round(NEW.monto * NEW.tasa_cambio, 2)" in trigger_body
        generated = conn.execute(
            """
            SELECT is_generated, generation_expression
            FROM information_schema.columns
            WHERE table_schema = 'public' AND table_name = 'pago'
              AND column_name = 'monto_aplicado'
            """
        ).fetchone()
        assert generated["is_generated"] == "ALWAYS"
        assert "round" in generated["generation_expression"].lower()

        candidate = conn.execute(
            """
            SELECT v.id_factura, r.id_moneda
            FROM v_factura_saldo v
            JOIN reserva r ON r.id_reserva = v.id_reserva
            JOIN hotel_moneda hm
              ON hm.id_hotel = v.id_hotel AND hm.id_moneda = r.id_moneda
            WHERE v.estado = 'EMITIDA' AND v.saldo_pendiente >= 0.01
            ORDER BY v.id_factura LIMIT 1
            """
        ).fetchone()
        method = conn.execute(
            "SELECT id_metodo_pago FROM metodo_pago WHERE activo = true ORDER BY id_metodo_pago LIMIT 1"
        ).fetchone()
        assert candidate is not None
        assert method is not None

        try:
            with conn.transaction():
                payment = conn.execute(
                    """
                    INSERT INTO pago
                        (id_factura, id_metodo_pago, id_moneda, monto, tasa_cambio, estado)
                    VALUES (%s, %s, %s, 0.01, 1, 'APLICADO')
                    RETURNING id_pago, monto_aplicado
                    """,
                    (candidate["id_factura"], method["id_metodo_pago"], candidate["id_moneda"]),
                ).fetchone()
                assert payment["monto_aplicado"] == Decimal("0.01")

                with pytest.raises(psycopg.errors.CheckViolation):
                    with conn.transaction():
                        conn.execute(
                            "UPDATE pago SET monto = 0.02 WHERE id_pago = %s",
                            (payment["id_pago"],),
                        )
                with pytest.raises(psycopg.errors.CheckViolation):
                    with conn.transaction():
                        conn.execute("DELETE FROM pago WHERE id_pago = %s", (payment["id_pago"],))
                conn.execute(
                    "UPDATE pago SET estado = 'ANULADO' WHERE id_pago = %s",
                    (payment["id_pago"],),
                )
                raise _RollbackFinancialTest()
        except _RollbackFinancialTest:
            pass


def test_emitted_invoice_and_lines_are_immutable_and_draft_can_be_issued(api_client):
    with pool.connection() as conn:
        reservation = conn.execute(
            """
            SELECT r.id_reserva, rh.id_reserva_habitacion
            FROM reserva r
            JOIN reserva_habitacion rh ON rh.id_reserva = r.id_reserva
            ORDER BY r.id_reserva, rh.id_reserva_habitacion LIMIT 1
            """
        ).fetchone()
        assert reservation is not None

        try:
            with conn.transaction():
                invoice = conn.execute(
                    """
                    INSERT INTO factura (id_reserva, numero_factura, estado, observaciones)
                    VALUES (%s, %s, 'BORRADOR', 'prueba transaccional')
                    RETURNING id_factura
                    """,
                    (reservation["id_reserva"], "TMP-" + uuid4().hex[:20]),
                ).fetchone()
                invoice_id = invoice["id_factura"]
                conn.execute(
                    """
                    INSERT INTO detalle_factura
                        (id_factura, id_reserva_habitacion, descripcion, cantidad, precio_unitario)
                    VALUES (%s, %s, 'Prueba', 1, 1)
                    """,
                    (invoice_id, reservation["id_reserva_habitacion"]),
                )
                conn.execute(
                    "UPDATE factura SET estado = 'EMITIDA' WHERE id_factura = %s",
                    (invoice_id,),
                )
                number = conn.execute(
                    "SELECT numero_factura FROM factura WHERE id_factura = %s",
                    (invoice_id,),
                ).fetchone()["numero_factura"]
                assert re.fullmatch(r"HM-\d{4}-\d{6}", number)

                with pytest.raises(psycopg.errors.CheckViolation):
                    with conn.transaction():
                        conn.execute(
                            "UPDATE factura SET observaciones = 'alterada' WHERE id_factura = %s",
                            (invoice_id,),
                        )
                with pytest.raises(psycopg.errors.CheckViolation):
                    with conn.transaction():
                        conn.execute(
                            "DELETE FROM detalle_factura WHERE id_factura = %s",
                            (invoice_id,),
                        )
                raise _RollbackFinancialTest()
        except _RollbackFinancialTest:
            pass
