from pydantic import BaseModel, EmailStr, Field


class ClienteGoogleLoginRequest(BaseModel):
    credential: str


class ClientePerfilUpdate(BaseModel):
    nombre: str = Field(min_length=2, max_length=150)
    empresa: str = Field(min_length=2, max_length=150)
    telefono: str = Field(min_length=6, max_length=50)


class ClientePerfilResponse(BaseModel):
    id: int
    nombre: str | None
    empresa: str | None
    email: EmailStr
    telefono: str | None
    foto: str | None
    estado: str
    perfil_completo: bool

    model_config = {"from_attributes": True}


class ClienteTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    cliente: ClientePerfilResponse


class ClienteSolicitudResponse(ClientePerfilResponse):
    creado_en: str
