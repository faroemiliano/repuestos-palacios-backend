from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class MarcaBase(BaseModel):

    nombre: str = Field(
        min_length=2,
        max_length=100,
    )

    descripcion: str | None = None

    logo: str | None = Field(
        default=None,
        max_length=500,
    )

    activo: bool = True


class MarcaCreate(MarcaBase):
    pass


class MarcaUpdate(BaseModel):

    nombre: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    descripcion: str | None = None

    logo: str | None = Field(
        default=None,
        max_length=500,
    )

    activo: bool | None = None


class MarcaResponse(MarcaBase):

    id: int

    slug: str

    creado_en: datetime
    actualizado_en: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )