from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class InvoiceLineInput(StrictModel):
    id_reserva_habitacion: int | None = Field(default=None, gt=0)
    id_solicitud_servicio: int | None = Field(default=None, gt=0)
    descripcion: str = Field(min_length=1, max_length=200)
    cantidad: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    precio_unitario: Decimal = Field(ge=0, max_digits=12, decimal_places=2)

    @model_validator(mode="after")
    def exactly_one_source(self):
        if (self.id_reserva_habitacion is None) == (self.id_solicitud_servicio is None):
            raise ValueError("Cada línea debe referenciar una estancia o una solicitud de servicio, nunca ambas.")
        return self


class InvoiceCreate(StrictModel):
    id_reserva: int = Field(gt=0)
    observaciones: str | None = None
    id_factura_rectificada: int | None = Field(default=None, gt=0)
    lineas: list[InvoiceLineInput] = Field(min_length=1, max_length=100)


class InvoiceUpdate(StrictModel):
    observaciones: str | None = None
    lineas: list[InvoiceLineInput] | None = Field(default=None, min_length=1, max_length=100)

    @model_validator(mode="after")
    def require_changes(self):
        if not self.model_fields_set:
            raise ValueError("Debe enviar al menos un campo para actualizar.")
        return self


class PaymentCreate(StrictModel):
    id_metodo_pago: int = Field(gt=0)
    id_moneda: int = Field(gt=0)
    monto: Decimal = Field(gt=0, max_digits=14, decimal_places=2)
    tasa_cambio: Decimal = Field(gt=0, max_digits=18, decimal_places=8)
    referencia: str | None = Field(default=None, max_length=60)
    id_empleado: int | None = Field(default=None, gt=0)


class InvoiceLineRead(BaseModel):
    id_detalle_factura: int
    id_factura: int
    id_reserva_habitacion: int | None
    id_solicitud_servicio: int | None
    descripcion: str
    cantidad: Decimal
    precio_unitario: Decimal
    subtotal: Decimal


class PaymentRead(BaseModel):
    id_pago: int
    id_factura: int
    id_metodo_pago: int
    metodo_pago: str
    id_moneda: int
    moneda_pago: str
    monto: Decimal
    tasa_cambio: Decimal
    monto_aplicado: Decimal | None
    fecha_pago: datetime
    referencia: str | None
    estado: Literal["APLICADO", "ANULADO"]
    id_empleado: int | None


class InvoiceRead(BaseModel):
    id_factura: int
    id_reserva: int
    id_hotel: int
    hotel: str
    numero_factura: str
    fecha_emision: datetime
    estado: Literal["BORRADOR", "EMITIDA", "ANULADA"]
    observaciones: str | None
    moneda: str
    total: Decimal
    pagado: Decimal
    saldo_pendiente: Decimal
    id_factura_rectificada: int | None = None
    lineas: list[InvoiceLineRead] = Field(default_factory=list)
    pagos: list[PaymentRead] = Field(default_factory=list)


class PaymentMethodRead(BaseModel):
    id_metodo_pago: int
    nombre: str
    descripcion: str | None
    activo: bool
