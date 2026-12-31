-- Etapa 3 / Fase 8: numeración, inmutabilidad y cálculo monetario de pagos.
-- La fuente de diseño se conserva intacta; esta migración endurece el modelo en ejecución.

CREATE SEQUENCE IF NOT EXISTS factura_numero_seq AS bigint START WITH 1 INCREMENT BY 1;

ALTER TABLE factura
    ADD COLUMN IF NOT EXISTS id_factura_rectificada bigint NULL;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'fk_fac_rectificada'
    ) THEN
        ALTER TABLE factura
            ADD CONSTRAINT fk_fac_rectificada
            FOREIGN KEY (id_factura_rectificada)
            REFERENCES factura(id_factura)
            ON DELETE RESTRICT;
    END IF;
END $$;

CREATE OR REPLACE FUNCTION fn_factura_proteger()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
    v_pagado numeric(14,2);
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF NEW.estado <> 'BORRADOR' THEN
            RAISE EXCEPTION 'Las facturas deben crearse como BORRADOR'
                USING ERRCODE = 'check_violation';
        END IF;
        IF NEW.id_factura_rectificada IS NOT NULL THEN
            IF NOT EXISTS (
                SELECT 1 FROM factura
                WHERE id_factura = NEW.id_factura_rectificada
                  AND estado = 'ANULADA'
                  AND id_reserva = NEW.id_reserva
            ) THEN
                RAISE EXCEPTION 'La factura rectificada debe estar ANULADA y pertenecer a la misma reserva'
                    USING ERRCODE = 'check_violation';
            END IF;
        END IF;
        RETURN NEW;
    END IF;

    IF TG_OP = 'DELETE' THEN
        IF OLD.estado <> 'BORRADOR' THEN
            RAISE EXCEPTION 'Solo se pueden eliminar facturas BORRADOR'
                USING ERRCODE = 'check_violation';
        END IF;
        IF EXISTS (SELECT 1 FROM pago WHERE id_factura = OLD.id_factura) THEN
            RAISE EXCEPTION 'No se puede eliminar una factura con movimientos de pago'
                USING ERRCODE = 'check_violation';
        END IF;
        RETURN OLD;
    END IF;

    IF OLD.estado = 'BORRADOR' THEN
        IF NEW.estado NOT IN ('BORRADOR', 'EMITIDA') THEN
            RAISE EXCEPTION 'Transición de factura no permitida'
                USING ERRCODE = 'check_violation';
        END IF;
        IF NEW.estado = 'EMITIDA' THEN
            IF NOT EXISTS (SELECT 1 FROM detalle_factura WHERE id_factura = OLD.id_factura) THEN
                RAISE EXCEPTION 'No se puede emitir una factura sin líneas'
                    USING ERRCODE = 'check_violation';
            END IF;
            NEW.fecha_emision := COALESCE(NEW.fecha_emision, now());
            NEW.numero_factura := 'HM-' || to_char(NEW.fecha_emision AT TIME ZONE 'UTC', 'YYYY') ||
                                  '-' || lpad(nextval('factura_numero_seq')::text, 6, '0');
        END IF;
        RETURN NEW;
    END IF;

    IF OLD.estado = 'EMITIDA' AND NEW.estado = 'ANULADA' THEN
        IF (to_jsonb(NEW) - 'estado') IS DISTINCT FROM (to_jsonb(OLD) - 'estado') THEN
            RAISE EXCEPTION 'Una factura emitida es inmutable; solo se permite anularla'
                USING ERRCODE = 'check_violation';
        END IF;
        SELECT COALESCE(SUM(monto_aplicado), 0) INTO v_pagado
        FROM pago WHERE id_factura = OLD.id_factura AND estado = 'APLICADO';
        IF v_pagado > 0 THEN
            RAISE EXCEPTION 'Anule los pagos aplicados antes de anular la factura'
                USING ERRCODE = 'check_violation';
        END IF;
        RETURN NEW;
    END IF;

    RAISE EXCEPTION 'Las facturas EMITIDAS o ANULADAS no se pueden modificar'
        USING ERRCODE = 'check_violation';
END;
$$;

DROP TRIGGER IF EXISTS trg_factura_proteger ON factura;
CREATE TRIGGER trg_factura_proteger
BEFORE INSERT OR UPDATE OR DELETE ON factura
FOR EACH ROW EXECUTE FUNCTION fn_factura_proteger();

CREATE OR REPLACE FUNCTION fn_detalle_validar()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
    v_reserva_factura bigint;
    v_reserva_origen bigint;
    v_estado_factura varchar(10);
BEGIN
    IF TG_OP = 'DELETE' THEN
        SELECT estado INTO v_estado_factura
        FROM factura WHERE id_factura = OLD.id_factura FOR UPDATE;
        IF v_estado_factura IS DISTINCT FROM 'BORRADOR' THEN
            RAISE EXCEPTION 'Las líneas de facturas emitidas o anuladas son inmutables'
                USING ERRCODE = 'check_violation';
        END IF;
        RETURN OLD;
    END IF;

    SELECT id_reserva, estado INTO v_reserva_factura, v_estado_factura
    FROM factura WHERE id_factura = NEW.id_factura FOR UPDATE;
    IF v_estado_factura IS DISTINCT FROM 'BORRADOR' THEN
        RAISE EXCEPTION 'Solo se pueden modificar líneas de facturas BORRADOR'
            USING ERRCODE = 'check_violation';
    END IF;

    IF NEW.id_reserva_habitacion IS NOT NULL THEN
        SELECT id_reserva INTO v_reserva_origen
        FROM reserva_habitacion WHERE id_reserva_habitacion = NEW.id_reserva_habitacion;
    ELSE
        SELECT id_reserva INTO v_reserva_origen
        FROM solicitud_servicio WHERE id_solicitud_servicio = NEW.id_solicitud_servicio;
    END IF;

    IF v_reserva_origen IS DISTINCT FROM v_reserva_factura THEN
        RAISE EXCEPTION 'El origen de la línea pertenece a otra reserva distinta de la de la factura %', NEW.id_factura
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_detalle_validar ON detalle_factura;
CREATE TRIGGER trg_detalle_validar
BEFORE INSERT OR UPDATE OR DELETE ON detalle_factura
FOR EACH ROW EXECUTE FUNCTION fn_detalle_validar();

CREATE OR REPLACE FUNCTION fn_pago_validar()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
    v_estado_factura varchar(10);
    v_reserva bigint;
    v_hotel integer;
    v_moneda_reserva integer;
    v_hotel_empleado integer;
    v_total numeric(14,2);
    v_pagado numeric(14,2);
    v_aplicado numeric(14,2);
BEGIN
    IF TG_OP = 'UPDATE' THEN
        IF OLD.estado = 'ANULADO' THEN
            RAISE EXCEPTION 'Un pago anulado es inmutable'
                USING ERRCODE = 'check_violation';
        END IF;
        IF OLD.estado = 'APLICADO' AND NEW.estado = 'ANULADO' THEN
            IF (to_jsonb(NEW) - 'estado') IS DISTINCT FROM (to_jsonb(OLD) - 'estado') THEN
                RAISE EXCEPTION 'Para anular un pago no se pueden modificar sus datos históricos'
                    USING ERRCODE = 'check_violation';
            END IF;
            RETURN NEW;
        END IF;
        IF OLD.estado <> NEW.estado OR
           NEW.id_factura IS DISTINCT FROM OLD.id_factura OR
           NEW.id_metodo_pago IS DISTINCT FROM OLD.id_metodo_pago OR
           NEW.id_moneda IS DISTINCT FROM OLD.id_moneda OR
           NEW.monto IS DISTINCT FROM OLD.monto OR
           NEW.tasa_cambio IS DISTINCT FROM OLD.tasa_cambio OR
           NEW.fecha_pago IS DISTINCT FROM OLD.fecha_pago OR
           NEW.referencia IS DISTINCT FROM OLD.referencia OR
           NEW.id_empleado IS DISTINCT FROM OLD.id_empleado THEN
            RAISE EXCEPTION 'Los datos de un pago registrado son inmutables; solo se permite anularlo'
                USING ERRCODE = 'check_violation';
        END IF;
        RETURN NEW;
    END IF;

    IF NEW.estado <> 'APLICADO' THEN
        RAISE EXCEPTION 'Los pagos nuevos deben registrarse como APLICADO'
            USING ERRCODE = 'check_violation';
    END IF;

    SELECT f.estado, f.id_reserva INTO v_estado_factura, v_reserva
    FROM factura f WHERE f.id_factura = NEW.id_factura FOR UPDATE;
    IF v_estado_factura IS DISTINCT FROM 'EMITIDA' THEN
        RAISE EXCEPTION 'Solo se pueden registrar pagos sobre facturas EMITIDAS (factura %)', NEW.id_factura
            USING ERRCODE = 'check_violation';
    END IF;

    SELECT r.id_hotel, r.id_moneda INTO v_hotel, v_moneda_reserva
    FROM reserva r WHERE r.id_reserva = v_reserva;

    IF NOT EXISTS (
        SELECT 1 FROM hotel_moneda hm
        WHERE hm.id_hotel = v_hotel AND hm.id_moneda = NEW.id_moneda
    ) THEN
        RAISE EXCEPTION 'La moneda % no está habilitada en el hotel %', NEW.id_moneda, v_hotel
            USING ERRCODE = 'check_violation';
    END IF;

    IF NEW.id_moneda = v_moneda_reserva AND NEW.tasa_cambio <> 1 THEN
        RAISE EXCEPTION 'Si el pago es en la moneda de la factura, la tasa de cambio debe ser 1'
            USING ERRCODE = 'check_violation';
    END IF;

    IF NEW.id_empleado IS NOT NULL THEN
        SELECT id_hotel INTO v_hotel_empleado
        FROM empleado WHERE id_empleado = NEW.id_empleado;
        IF v_hotel_empleado IS DISTINCT FROM v_hotel THEN
            RAISE EXCEPTION 'El empleado % no pertenece al hotel % de la factura', NEW.id_empleado, v_hotel
                USING ERRCODE = 'check_violation';
        END IF;
    END IF;

    v_aplicado := round(NEW.monto * NEW.tasa_cambio, 2);
    NEW.monto_aplicado := v_aplicado;

    SELECT COALESCE(SUM(round(d.cantidad * d.precio_unitario, 2)), 0)
    INTO v_total FROM detalle_factura d WHERE d.id_factura = NEW.id_factura;
    SELECT COALESCE(SUM(p.monto_aplicado), 0)
    INTO v_pagado FROM pago p
    WHERE p.id_factura = NEW.id_factura AND p.estado = 'APLICADO'
      AND p.id_pago IS DISTINCT FROM NEW.id_pago;

    IF v_pagado + v_aplicado > v_total THEN
        RAISE EXCEPTION 'El pago (%) excede el saldo pendiente (%) de la factura %',
            v_aplicado, v_total - v_pagado, NEW.id_factura
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_pago_validar ON pago;
-- Repair historical rows from the original trigger, which calculated but did not persist
-- the converted amount. This runs before the immutable-payment trigger is reinstalled.
UPDATE pago
SET monto_aplicado = round(monto * tasa_cambio, 2)
WHERE estado = 'APLICADO' AND monto_aplicado IS NULL;

CREATE TRIGGER trg_pago_validar
BEFORE INSERT OR UPDATE ON pago
FOR EACH ROW EXECUTE FUNCTION fn_pago_validar();

COMMENT ON COLUMN factura.id_factura_rectificada IS
    'Factura anulada que se corrige mediante este nuevo documento; nunca se modifica el documento original.';
