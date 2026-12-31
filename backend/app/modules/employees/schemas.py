from datetime import date, time
from typing import ClassVar

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class PatchModel(StrictModel):
    """Partial update payload with explicit null support for nullable columns."""

    _non_nullable_fields: ClassVar[tuple[str, ...]] = ()

    @model_validator(mode="after")
    def validate_patch(self):
        if not self.model_fields_set:
            raise ValueError("Debe enviar al menos un campo para actualizar")
        for field_name in self._non_nullable_fields:
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(f"{field_name} no puede ser null")
        return self


# ---------------------------------------------------------------------------
# Departamentos
# ---------------------------------------------------------------------------


class DepartmentCreate(StrictModel):
    nombre: str = Field(min_length=1, max_length=80)
    descripcion: str | None = None


class DepartmentUpdate(PatchModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=80)
    descripcion: str | None = None

    _non_nullable_fields = ("nombre",)


class DepartmentRead(BaseModel):
    id_departamento: int
    nombre: str
    descripcion: str | None = None


# ---------------------------------------------------------------------------
# Cargos
# ---------------------------------------------------------------------------


class PositionCreate(StrictModel):
    id_departamento: int = Field(gt=0)
    nombre: str = Field(min_length=1, max_length=80)
    descripcion: str | None = None


class PositionUpdate(PatchModel):
    id_departamento: int | None = Field(default=None, gt=0)
    nombre: str | None = Field(default=None, min_length=1, max_length=80)
    descripcion: str | None = None

    _non_nullable_fields = ("id_departamento", "nombre")


class PositionRead(BaseModel):
    id_cargo: int
    id_departamento: int
    departamento_nombre: str
    nombre: str
    descripcion: str | None = None


# ---------------------------------------------------------------------------
# Empleados
# ---------------------------------------------------------------------------


class EmployeeCreate(StrictModel):
    id_persona: int = Field(gt=0)
    id_hotel: int = Field(gt=0)
    id_cargo: int = Field(gt=0)
    codigo_empleado: str = Field(min_length=1, max_length=20)
    fecha_contratacion: date
    fecha_baja: date | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.fecha_baja is not None and self.fecha_baja < self.fecha_contratacion:
            raise ValueError("fecha_baja no puede ser anterior a fecha_contratacion")
        return self


class EmployeeUpdate(PatchModel):
    id_persona: int | None = Field(default=None, gt=0)
    id_hotel: int | None = Field(default=None, gt=0)
    id_cargo: int | None = Field(default=None, gt=0)
    codigo_empleado: str | None = Field(default=None, min_length=1, max_length=20)
    fecha_contratacion: date | None = None
    fecha_baja: date | None = None

    _non_nullable_fields = (
        "id_persona",
        "id_hotel",
        "id_cargo",
        "codigo_empleado",
        "fecha_contratacion",
    )


class EmployeeRead(BaseModel):
    id_empleado: int
    id_persona: int
    nombres: str
    apellidos: str
    id_hotel: int
    hotel_nombre: str
    id_cargo: int
    cargo_nombre: str
    id_departamento: int
    departamento_nombre: str
    codigo_empleado: str
    fecha_contratacion: date
    fecha_baja: date | None = None


# ---------------------------------------------------------------------------
# Horarios de empleados
# ---------------------------------------------------------------------------


class ScheduleCreate(StrictModel):
    id_empleado: int = Field(gt=0)
    dia_semana: int = Field(ge=1, le=7)
    hora_inicio: time
    hora_fin: time
    vigente_desde: date
    vigente_hasta: date | None = None

    @model_validator(mode="after")
    def validate_schedule(self):
        if self.hora_inicio == self.hora_fin:
            raise ValueError("hora_inicio y hora_fin no pueden ser iguales")
        if self.vigente_hasta is not None and self.vigente_hasta < self.vigente_desde:
            raise ValueError("vigente_hasta no puede ser anterior a vigente_desde")
        return self


class ScheduleUpdate(PatchModel):
    id_empleado: int | None = Field(default=None, gt=0)
    dia_semana: int | None = Field(default=None, ge=1, le=7)
    hora_inicio: time | None = None
    hora_fin: time | None = None
    vigente_desde: date | None = None
    vigente_hasta: date | None = None

    _non_nullable_fields = (
        "id_empleado",
        "dia_semana",
        "hora_inicio",
        "hora_fin",
        "vigente_desde",
    )


class ScheduleRead(BaseModel):
    id_horario_empleado: int
    id_empleado: int
    dia_semana: int
    hora_inicio: time
    hora_fin: time
    vigente_desde: date
    vigente_hasta: date | None = None
