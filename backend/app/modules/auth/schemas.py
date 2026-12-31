from pydantic import BaseModel, ConfigDict, EmailStr, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class LoginInput(StrictModel):
    email: EmailStr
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
