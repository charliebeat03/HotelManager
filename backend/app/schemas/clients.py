import re
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class PersonClientData(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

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
    def validate_email(cls, value: str | None) -> str | None:
        if value is not None and not re.fullmatch(r"[^@\s]+@[^@\s]+", value):
            raise ValueError("El email no tiene un formato válido")
        return value


class CompanyClientData(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    razon_social: str = Field(min_length=1, max_length=200)
    identificador_fiscal: str = Field(min_length=1, max_length=30)
    email: str | None = Field(default=None, max_length=150)
    telefono: str | None = Field(default=None, max_length=30)
    direccion: str | None = Field(default=None, max_length=200)
    id_ciudad: int | None = Field(default=None, gt=0)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str | None) -> str | None:
        if value is not None and not re.fullmatch(r"[^@\s]+@[^@\s]+", value):
            raise ValueError("El email no tiene un formato válido")
        return value


class ClientCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tipo_cliente: Literal["PERSONA", "EMPRESA"]
    persona: PersonClientData | None = None
    empresa: CompanyClientData | None = None

    @model_validator(mode="after")
    def validate_client_kind(self):
        if self.tipo_cliente == "PERSONA":
            if self.persona is None or self.empresa is not None:
                raise ValueError("Para tipo_cliente PERSONA debe enviarse solo persona")
        elif self.empresa is None or self.persona is not None:
            raise ValueError("Para tipo_cliente EMPRESA debe enviarse solo empresa")
        return self


class PersonClientRead(BaseModel):
    id_persona: int
    nombres: str
    apellidos: str
    tipo_documento: str
    numero_documento: str
    fecha_nacimiento: date | None = None
    id_pais_nacionalidad: int | None = None
    email: str | None = None
    telefono: str | None = None


class CompanyClientRead(BaseModel):
    id_empresa: int
    razon_social: str
    identificador_fiscal: str
    email: str | None = None
    telefono: str | None = None
    direccion: str | None = None
    id_ciudad: int | None = None


class ClientRead(BaseModel):
    id_cliente: int
    tipo_cliente: Literal["PERSONA", "EMPRESA"]
    fecha_registro: date
    persona: PersonClientRead | None = None
    empresa: CompanyClientRead | None = None


class ClientCreated(BaseModel):
    id_cliente: int
    tipo_cliente: Literal["PERSONA", "EMPRESA"]
    fecha_registro: date
    id_persona: int | None = None
    id_empresa: int | None = None
