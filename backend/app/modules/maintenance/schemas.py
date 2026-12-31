from datetime import date, datetime
from decimal import Decimal
from typing import ClassVar, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator

EquipmentState = Literal["OPERATIVO", "EN_REPARACION", "BAJA"]
IncidentPriority = Literal["BAJA", "MEDIA", "ALTA", "CRITICA"]
IncidentStatus = Literal["ABIERTA", "EN_PROCESO", "RESUELTA", "CERRADA"]

RESOLVED_STATUSES = ("RESUELTA", "CERRADA")

MAX_HOURS = Decimal("999.99")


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
# Tipos de instalación
# ---------------------------------------------------------------------------


class FacilityTypeCreate(StrictModel):
    nombre: str = Field(min_length=1, max_length=60)


class FacilityTypeUpdate(PatchModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=60)

    _non_nullable_fields = ("nombre",)


class FacilityTypeRead(BaseModel):
    id_tipo_instalacion: int
    nombre: str


# ---------------------------------------------------------------------------
# Instalaciones
# ---------------------------------------------------------------------------


class FacilityCreate(StrictModel):
    id_hotel: int = Field(gt=0)
    id_tipo_instalacion: int = Field(gt=0)
    nombre: str = Field(min_length=1, max_length=100)
    ubicacion: str | None = Field(default=None, max_length=100)
    capacidad: int | None = Field(default=None, gt=0, le=32767)


class FacilityUpdate(PatchModel):
    id_hotel: int | None = Field(default=None, gt=0)
    id_tipo_instalacion: int | None = Field(default=None, gt=0)
    nombre: str | None = Field(default=None, min_length=1, max_length=100)
    ubicacion: str | None = Field(default=None, max_length=100)
    capacidad: int | None = Field(default=None, gt=0, le=32767)

    _non_nullable_fields = ("id_hotel", "id_tipo_instalacion", "nombre")


class FacilityRead(BaseModel):
    id_instalacion: int
    id_hotel: int
    hotel_nombre: str
    id_tipo_instalacion: int
    tipo_instalacion_nombre: str
    nombre: str
    ubicacion: str | None = None
    capacidad: int | None = None


# ---------------------------------------------------------------------------
# Tipos de equipamiento
# ---------------------------------------------------------------------------


class EquipmentTypeCreate(StrictModel):
    nombre: str = Field(min_length=1, max_length=80)


class EquipmentTypeUpdate(PatchModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=80)

    _non_nullable_fields = ("nombre",)


class EquipmentTypeRead(BaseModel):
    id_tipo_equipamiento: int
    nombre: str


# ---------------------------------------------------------------------------
# Equipamiento
# ---------------------------------------------------------------------------


def _validate_single_location(id_instalacion, id_habitacion) -> None:
    if (id_instalacion is None) == (id_habitacion is None):
        raise ValueError(
            "El equipamiento debe ubicarse en una instalación o en una habitación, no en ambas ni en ninguna"
        )


class EquipmentCreate(StrictModel):
    id_tipo_equipamiento: int = Field(gt=0)
    id_instalacion: int | None = Field(default=None, gt=0)
    id_habitacion: int | None = Field(default=None, gt=0)
    nombre: str = Field(min_length=1, max_length=100)
    marca: str | None = Field(default=None, max_length=60)
    modelo: str | None = Field(default=None, max_length=60)
    numero_serie: str | None = Field(default=None, max_length=60)
    fecha_adquisicion: date | None = None
    estado: EquipmentState = "OPERATIVO"

    @model_validator(mode="after")
    def validate_location(self):
        _validate_single_location(self.id_instalacion, self.id_habitacion)
        return self


class EquipmentUpdate(PatchModel):
    id_tipo_equipamiento: int | None = Field(default=None, gt=0)
    id_instalacion: int | None = Field(default=None, gt=0)
    id_habitacion: int | None = Field(default=None, gt=0)
    nombre: str | None = Field(default=None, min_length=1, max_length=100)
    marca: str | None = Field(default=None, max_length=60)
    modelo: str | None = Field(default=None, max_length=60)
    numero_serie: str | None = Field(default=None, max_length=60)
    fecha_adquisicion: date | None = None
    estado: EquipmentState | None = None

    _non_nullable_fields = ("id_tipo_equipamiento", "nombre", "estado")


class EquipmentRead(BaseModel):
    id_equipamiento: int
    id_tipo_equipamiento: int
    tipo_equipamiento_nombre: str
    id_instalacion: int | None = None
    id_habitacion: int | None = None
    id_hotel: int
    nombre: str
    marca: str | None = None
    modelo: str | None = None
    numero_serie: str | None = None
    fecha_adquisicion: date | None = None
    estado: EquipmentState


# ---------------------------------------------------------------------------
# Incidencias
# ---------------------------------------------------------------------------


def _validate_single_affected_element(id_habitacion, id_instalacion, id_equipamiento) -> None:
    affected = (id_habitacion, id_instalacion, id_equipamiento)
    if sum(value is not None for value in affected) != 1:
        raise ValueError(
            "La incidencia debe afectar a exactamente un elemento: habitación, instalación o equipamiento"
        )


class IncidentCreate(StrictModel):
    id_habitacion: int | None = Field(default=None, gt=0)
    id_instalacion: int | None = Field(default=None, gt=0)
    id_equipamiento: int | None = Field(default=None, gt=0)
    titulo: str = Field(min_length=1, max_length=150)
    descripcion: str | None = None
    prioridad: IncidentPriority = "MEDIA"
    estado: IncidentStatus = "ABIERTA"
    id_empleado_reporta: int | None = Field(default=None, gt=0)
    fecha_resolucion: AwareDatetime | None = None

    @model_validator(mode="after")
    def validate_incident(self):
        _validate_single_affected_element(
            self.id_habitacion, self.id_instalacion, self.id_equipamiento
        )
        if self.estado not in RESOLVED_STATUSES and self.fecha_resolucion is not None:
            raise ValueError(
                "fecha_resolucion solo puede indicarse cuando el estado es RESUELTA o CERRADA"
            )
        return self


class IncidentUpdate(PatchModel):
    id_habitacion: int | None = Field(default=None, gt=0)
    id_instalacion: int | None = Field(default=None, gt=0)
    id_equipamiento: int | None = Field(default=None, gt=0)
    titulo: str | None = Field(default=None, min_length=1, max_length=150)
    descripcion: str | None = None
    prioridad: IncidentPriority | None = None
    estado: IncidentStatus | None = None
    id_empleado_reporta: int | None = Field(default=None, gt=0)
    fecha_resolucion: AwareDatetime | None = None

    _non_nullable_fields = ("titulo", "prioridad", "estado")

    @model_validator(mode="after")
    def validate_resolution(self):
        if (
            self.estado is not None
            and self.estado not in RESOLVED_STATUSES
            and self.fecha_resolucion is not None
        ):
            raise ValueError(
                "fecha_resolucion solo puede indicarse cuando el estado es RESUELTA o CERRADA"
            )
        return self


class IncidentRead(BaseModel):
    id_incidencia: int
    id_habitacion: int | None = None
    id_instalacion: int | None = None
    id_equipamiento: int | None = None
    id_hotel: int
    titulo: str
    descripcion: str | None = None
    prioridad: IncidentPriority
    estado: IncidentStatus
    id_empleado_reporta: int | None = None
    fecha_reporte: datetime
    fecha_resolucion: datetime | None = None


# ---------------------------------------------------------------------------
# Intervenciones de mantenimiento
# ---------------------------------------------------------------------------


class InterventionEmployeeInput(StrictModel):
    id_empleado: int = Field(gt=0)
    horas_trabajadas: Decimal | None = Field(
        default=None, ge=0, le=MAX_HOURS, max_digits=5, decimal_places=2
    )


def _validate_unique_employees(empleados: list[InterventionEmployeeInput]) -> None:
    ids = [item.id_empleado for item in empleados]
    if len(ids) != len(set(ids)):
        raise ValueError("No se puede asignar al mismo empleado más de una vez a la intervención")


class InterventionCreate(StrictModel):
    id_incidencia: int = Field(gt=0)
    descripcion_trabajo: str = Field(min_length=1)
    fecha_inicio: AwareDatetime
    fecha_fin: AwareDatetime | None = None
    resultado: str | None = Field(default=None, max_length=200)
    empleados: list[InterventionEmployeeInput] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_intervention(self):
        if self.fecha_fin is not None and self.fecha_fin < self.fecha_inicio:
            raise ValueError("fecha_fin no puede ser anterior a fecha_inicio")
        _validate_unique_employees(self.empleados)
        return self


class InterventionUpdate(PatchModel):
    descripcion_trabajo: str | None = Field(default=None, min_length=1)
    fecha_fin: AwareDatetime | None = None
    resultado: str | None = Field(default=None, max_length=200)
    empleados: list[InterventionEmployeeInput] | None = None

    _non_nullable_fields = ("descripcion_trabajo", "empleados")

    @model_validator(mode="after")
    def validate_employees(self):
        if self.empleados is not None:
            _validate_unique_employees(self.empleados)
        return self


class InterventionEmployeeCreate(StrictModel):
    id_empleado: int = Field(gt=0)
    horas_trabajadas: Decimal | None = Field(
        default=None, ge=0, le=MAX_HOURS, max_digits=5, decimal_places=2
    )


class InterventionEmployeeUpdate(StrictModel):
    horas_trabajadas: Decimal | None = Field(
        default=None, ge=0, le=MAX_HOURS, max_digits=5, decimal_places=2
    )

    @model_validator(mode="after")
    def require_hours_field(self):
        if "horas_trabajadas" not in self.model_fields_set:
            raise ValueError("Debe enviar horas_trabajadas")
        return self


class InterventionEmployeeRead(BaseModel):
    id_empleado: int
    horas_trabajadas: Decimal | None = None


class InterventionRead(BaseModel):
    id_intervencion: int
    id_incidencia: int
    id_hotel: int
    descripcion_trabajo: str
    fecha_inicio: datetime
    fecha_fin: datetime | None = None
    resultado: str | None = None
    empleados: list[InterventionEmployeeRead] = Field(default_factory=list)
