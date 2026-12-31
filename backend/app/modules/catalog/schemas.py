from datetime import date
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


RoomState = Literal["DISPONIBLE", "OCUPADA", "LIMPIEZA", "MANTENIMIENTO", "FUERA_DE_SERVICIO"]


class HotelCreate(StrictModel):
    nombre: str = Field(min_length=1, max_length=150)
    id_ciudad: int = Field(gt=0)
    id_categoria_hotel: int = Field(gt=0)
    direccion: str = Field(min_length=1, max_length=200)
    codigo_postal: str | None = Field(default=None, max_length=15)
    telefono: str | None = Field(default=None, max_length=30)
    email: str | None = Field(default=None, max_length=150)
    fecha_apertura: date | None = None
    activo: bool = True

    @model_validator(mode="after")
    def validate_email(self):
        if self.email is not None and ("@" not in self.email or "." not in self.email.split("@")[-1]):
            raise ValueError("email debe tener un formato válido")
        return self


class HotelUpdate(PatchModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=150)
    id_ciudad: int | None = Field(default=None, gt=0)
    id_categoria_hotel: int | None = Field(default=None, gt=0)
    direccion: str | None = Field(default=None, min_length=1, max_length=200)
    codigo_postal: str | None = Field(default=None, max_length=15)
    telefono: str | None = Field(default=None, max_length=30)
    email: str | None = Field(default=None, max_length=150)
    fecha_apertura: date | None = None
    activo: bool | None = None

    _non_nullable_fields = ("nombre", "id_ciudad", "id_categoria_hotel", "direccion", "activo")

    @model_validator(mode="after")
    def validate_email(self):
        if "email" in self.model_fields_set and self.email is not None:
            if "@" not in self.email or "." not in self.email.split("@")[-1]:
                raise ValueError("email debe tener un formato válido")
        return self


class HotelRead(BaseModel):
    id_hotel: int
    nombre: str
    id_ciudad: int
    id_categoria_hotel: int
    direccion: str
    codigo_postal: str | None = None
    telefono: str | None = None
    email: str | None = None
    fecha_apertura: date | None = None
    activo: bool


class RoomTypeCreate(StrictModel):
    nombre: str = Field(min_length=1, max_length=60)
    descripcion: str | None = None
    capacidad_maxima: int = Field(gt=0, le=32767)


class RoomTypeUpdate(PatchModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=60)
    descripcion: str | None = None
    capacidad_maxima: int | None = Field(default=None, gt=0, le=32767)
    _non_nullable_fields = ("nombre", "capacidad_maxima")


class RoomTypeRead(BaseModel):
    id_tipo_habitacion: int
    nombre: str
    descripcion: str | None = None
    capacidad_maxima: int


class RoomCreate(StrictModel):
    id_tipo_habitacion: int = Field(gt=0)
    numero: str = Field(min_length=1, max_length=10)
    piso: int | None = Field(default=None, ge=-32768, le=32767)
    estado: RoomState = "DISPONIBLE"


class RoomUpdate(PatchModel):
    id_tipo_habitacion: int | None = Field(default=None, gt=0)
    numero: str | None = Field(default=None, min_length=1, max_length=10)
    piso: int | None = Field(default=None, ge=-32768, le=32767)
    estado: RoomState | None = None
    _non_nullable_fields = ("id_tipo_habitacion", "numero", "estado")


class RoomRead(BaseModel):
    id_habitacion: int
    id_hotel: int
    numero: str
    piso: int | None = None
    estado: RoomState
    id_tipo_habitacion: int
    tipo: str
    capacidad_maxima: int


class HotelCurrencyCreate(StrictModel):
    id_moneda: int = Field(gt=0)
    es_principal: bool = False


class HotelCurrencyUpdate(PatchModel):
    es_principal: bool
    _non_nullable_fields = ("es_principal",)


class HotelCurrencyRead(BaseModel):
    id_hotel: int
    id_moneda: int
    codigo_iso: str
    nombre: str
    simbolo: str
    decimales: int
    es_principal: bool
    fecha_habilitacion: date


class RoomRateUpdate(PatchModel):
    precio_noche: str | None = Field(default=None, pattern=r"^\d{1,10}(\.\d{1,2})?$")
    fecha_inicio: date | None = None
    fecha_fin: date | None = None

    _non_nullable_fields = ("precio_noche", "fecha_inicio")

    @model_validator(mode="after")
    def validate_dates(self):
        if self.fecha_inicio is not None and self.fecha_fin is not None and self.fecha_fin < self.fecha_inicio:
            raise ValueError("fecha_fin no puede ser anterior a fecha_inicio")
        return self


class RoomRateRead(BaseModel):
    id_tarifa_habitacion: int
    id_hotel: int
    id_tipo_habitacion: int
    id_moneda: int
    precio_noche: Decimal
    fecha_inicio: date
    fecha_fin: date | None = None
