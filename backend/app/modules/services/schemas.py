from datetime import date, datetime
from decimal import Decimal
from typing import ClassVar, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class PatchModel(StrictModel):
    _non_nullable_fields: ClassVar[tuple[str, ...]] = ()

    @model_validator(mode="after")
    def validate_patch(self):
        if not self.model_fields_set:
            raise ValueError("Debe enviar al menos un campo para actualizar")
        for field in self._non_nullable_fields:
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} no puede ser null")
        return self


class CategoryCreate(StrictModel):
    nombre: str = Field(min_length=1, max_length=60)
    descripcion: str | None = None


class CategoryUpdate(PatchModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=60)
    descripcion: str | None = None
    _non_nullable_fields = ("nombre",)


class CategoryRead(BaseModel):
    id_categoria_servicio: int
    nombre: str
    descripcion: str | None = None


class ServiceCreate(StrictModel):
    id_categoria_servicio: int = Field(gt=0)
    nombre: str = Field(min_length=1, max_length=80)
    descripcion: str | None = None


class ServiceUpdate(PatchModel):
    id_categoria_servicio: int | None = Field(default=None, gt=0)
    nombre: str | None = Field(default=None, min_length=1, max_length=80)
    descripcion: str | None = None
    _non_nullable_fields = ("id_categoria_servicio", "nombre")


class ServiceRead(BaseModel):
    id_servicio: int
    id_categoria_servicio: int
    categoria: str
    nombre: str
    descripcion: str | None = None


class HotelServiceCreate(StrictModel):
    id_servicio: int = Field(gt=0)
    id_instalacion: int | None = Field(default=None, gt=0)
    activo: bool = True


class HotelServiceUpdate(PatchModel):
    id_instalacion: int | None = Field(default=None, gt=0)
    activo: bool | None = None
    _non_nullable_fields = ("activo",)


class HotelServiceRead(BaseModel):
    id_hotel: int
    id_servicio: int
    servicio: str
    id_instalacion: int | None = None
    instalacion: str | None = None
    activo: bool


BillingUnit = Literal["UNIDAD", "HORA", "PERSONA", "KG", "VIAJE", "DIA"]


class ServiceRateCreate(StrictModel):
    id_servicio: int = Field(gt=0)
    id_moneda: int = Field(gt=0)
    unidad_cobro: BillingUnit
    precio: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    fecha_inicio: date
    fecha_fin: date | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.fecha_fin is not None and self.fecha_fin < self.fecha_inicio:
            raise ValueError("fecha_fin no puede ser anterior a fecha_inicio")
        return self


class ServiceRateRead(BaseModel):
    id_tarifa_servicio: int
    id_hotel: int
    id_servicio: int
    servicio: str
    id_moneda: int
    codigo_iso: str
    moneda: str
    unidad_cobro: BillingUnit
    precio: Decimal
    fecha_inicio: date
    fecha_fin: date | None = None


class ServiceRequestCreate(StrictModel):
    id_reserva: int = Field(gt=0)
    id_servicio: int = Field(gt=0)
    id_habitacion: int | None = Field(default=None, gt=0)
    id_empleado: int | None = Field(default=None, gt=0)
    cantidad: Decimal = Field(default=Decimal("1.00"), gt=0, max_digits=10, decimal_places=2)
    observaciones: str | None = None


class ServiceRequestUpdate(PatchModel):
    id_habitacion: int | None = Field(default=None, gt=0)
    id_empleado: int | None = Field(default=None, gt=0)
    cantidad: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    estado: Literal["SOLICITADO", "EN_PROCESO", "COMPLETADO", "CANCELADO"] | None = None
    observaciones: str | None = None
    _non_nullable_fields = ("cantidad", "estado")


class ServiceRequestRead(BaseModel):
    id_solicitud_servicio: int
    id_reserva: int
    id_hotel: int
    codigo_reserva: str
    id_servicio: int
    servicio: str
    id_habitacion: int | None = None
    habitacion: str | None = None
    id_empleado: int | None = None
    empleado: str | None = None
    fecha_solicitud: datetime
    cantidad: Decimal
    unidad_cobro: BillingUnit
    precio_unitario_acordado: Decimal
    estado: Literal["SOLICITADO", "EN_PROCESO", "COMPLETADO", "CANCELADO"]
    observaciones: str | None = None
