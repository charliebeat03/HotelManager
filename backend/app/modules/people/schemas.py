import re
from datetime import date
from typing import ClassVar, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class PersonCreate(StrictModel):
    nombres: str = Field(min_length=1, max_length=100)
    apellidos: str = Field(min_length=1, max_length=100)
    tipo_documento: Literal["DNI", "PASAPORTE", "NIE", "CARNE_IDENTIDAD", "OTRO"]
    numero_documento: str = Field(min_length=1, max_length=30)
    fecha_nacimiento: date | None = None
    id_pais_nacionalidad: int | None = Field(default=None, gt=0)
    email: str | None = Field(default=None, max_length=150)
    telefono: str | None = Field(default=None, max_length=30)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        if value is not None and not re.fullmatch(r"[^@\s]+@[^@\s]+", value):
            raise ValueError("El email no tiene un formato válido")
        return value


class PersonUpdate(StrictModel):
    nombres: str | None = Field(default=None, min_length=1, max_length=100)
    apellidos: str | None = Field(default=None, min_length=1, max_length=100)
    tipo_documento: Literal["DNI", "PASAPORTE", "NIE", "CARNE_IDENTIDAD", "OTRO"] | None = None
    numero_documento: str | None = Field(default=None, min_length=1, max_length=30)
    fecha_nacimiento: date | None = None
    id_pais_nacionalidad: int | None = Field(default=None, gt=0)
    email: str | None = Field(default=None, max_length=150)
    telefono: str | None = Field(default=None, max_length=30)

    @model_validator(mode="after")
    def validate_patch(self):
        if not self.model_fields_set:
            raise ValueError("Debe enviar al menos un campo")
        for name in ("nombres", "apellidos", "tipo_documento", "numero_documento"):
            if name in self.model_fields_set and getattr(self, name) is None:
                raise ValueError(f"{name} no puede ser null")
        if self.email is not None and not re.fullmatch(r"[^@\s]+@[^@\s]+", self.email):
            raise ValueError("El email no tiene un formato válido")
        return self


class PersonRead(BaseModel):
    id_persona: int
    nombres: str
    apellidos: str
    tipo_documento: str
    numero_documento: str
    fecha_nacimiento: date | None = None
    id_pais_nacionalidad: int | None = None
    email: str | None = None
    telefono: str | None = None
