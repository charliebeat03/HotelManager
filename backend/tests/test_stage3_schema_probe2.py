import json
import os

import psycopg
import pytest


def test_dump_financial_related_schema_for_stage3_design():
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        columns = conn.execute(
            """
            SELECT table_name, column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'public'
              AND table_name IN ('reserva', 'reserva_habitacion', 'solicitud_servicio',
                                 'servicio', 'hotel', 'moneda', 'hotel_moneda')
            ORDER BY table_name, ordinal_position
            """
        ).fetchall()
        functions = conn.execute(
            """
            SELECT p.proname, pg_get_functiondef(p.oid)
            FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
            WHERE n.nspname='public'
              AND p.proname IN ('fn_pago_validar','fn_detalle_validar')
            ORDER BY p.proname
            """
        ).fetchall()
        views = conn.execute(
            """
            SELECT table_name, view_definition
            FROM information_schema.views
            WHERE table_schema='public' AND table_name LIKE 'v_factura%'
            ORDER BY table_name
            """
        ).fetchall()
        samples = conn.execute(
            """
            SELECT f.id_factura, f.id_reserva, f.numero_factura, f.estado,
                   count(df.id_detalle_factura) AS lineas
            FROM factura f LEFT JOIN detalle_factura df USING (id_factura)
            GROUP BY f.id_factura ORDER BY f.id_factura LIMIT 5
            """
        ).fetchall()
    pytest.fail(json.dumps({
        "columns": columns, "functions": functions, "views": views, "samples": samples
    }, ensure_ascii=False, default=str))
