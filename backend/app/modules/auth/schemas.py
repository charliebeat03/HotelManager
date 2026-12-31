from pydantic import BaseModel, ConfigDict, Field, field_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class LoginInput(StrictModel):
    email: str = Field(min_length=5, max_length=254)

    @field_validator('email')
    @classmethod
    def normalize_email(cls, value: str) -> str:
        value = value.strip().lower()
        if '@' not in value or '.' not in value.rsplit('@', 1)[-1]:
            raise ValueError('Debe indicar un correo electrónico válido.')
        return value
    password: str = Field(min_length=1, max_length=256)


class PasswordChangeInput(StrictModel):
    current_password: str = Field(min_length=1, max_length=256)
    new_password: str = Field(min_length=12, max_length=256)


class SwitchHotelInput(StrictModel):
    id_hotel: int = Field(gt=0)


class MembershipRead(BaseModel):
    id_hotel: int
    hotel: str
    rol: str


class UserRead(BaseModel):
    id_usuario: int
    nombre: str
    email: str
    debe_cambiar_password: bool


class LoginRead(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_at: str
    user: UserRead
    selected_hotel: MembershipRead
    memberships: list[MembershipRead]


class SessionRead(BaseModel):
    user: UserRead
    selected_hotel: MembershipRead
    memberships: list[MembershipRead]
