import json
import os

import psycopg
import pytest


def test_dump_financial_schema_for_stage3_design():
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        tables = conn.execute(
            """
            SELECT table_name, column_name, data_type, udt_name, is_nullable,
                   column_default, character_maximum_length, numeric_precision,
                   numeric_scale
            FROM information_schema.columns
            WHERE table_schema = 'public'
              AND table_name IN ('metodo_pago', 'factura', 'detalle_factura', 'pago')
            ORDER BY table_name, ordinal_position
            """
        ).fetchall()
        constraints = conn.execute(
            """
            SELECT conrelid::regclass::text AS table_name, conname,
                   contype, pg_get_constraintdef(oid) AS definition
            FROM pg_constraint
            WHERE conrelid IN (
              'metodo_pago'::regclass, 'factura'::regclass,
              'detalle_factura'::regclass, 'pago'::regclass
            )
            ORDER BY conrelid::regclass::text, conname
            """
        ).fetchall()
        triggers = conn.execute(
            """
            SELECT event_object_table, trigger_name, action_timing,
                   event_manipulation, action_statement
            FROM information_schema.triggers
            WHERE event_object_schema = 'public'
              AND event_object_table IN ('metodo_pago', 'factura', 'detalle_factura', 'pago')
            ORDER BY event_object_table, trigger_name
            """
        ).fetchall()
    pytest.fail(json.dumps({
        "columns": [dict(zip(["table","column","data_type","udt","nullable","default","max_length","precision","scale"], row)) for row in tables],
        "constraints": [dict(zip(["table","name","type","definition"], row)) for row in constraints],
        "triggers": [dict(zip(["table","name","timing","event","statement"], row)) for row in triggers],
    }, ensure_ascii=False, default=str))
