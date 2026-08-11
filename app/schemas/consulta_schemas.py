from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.consulta import EstadoConsulta


class ConsultaCreate(BaseModel):

    producto_id: int | None = Field(
        default=None,
        gt=0,
    )

    nombre: str = Field(
        min_length=2,
        max_length=150,
    )

    telefono: str = Field(
        min_length=6,
        max_length=50,
    )

    email: EmailStr | None = None

    mensaje: str = Field(
        min_length=5,
        max_length=2000,
    )


class ConsultaUpdate(BaseModel):

    estado: EstadoConsulta | None = None


class ConsultaResponse(BaseModel):

    id: int
    producto_id: int | None

    nombre: str
    telefono: str
    email: EmailStr | None
    mensaje: str

    estado: EstadoConsulta

    creado_en: datetime
    actualizado_en: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )