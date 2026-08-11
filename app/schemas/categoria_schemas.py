from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CategoriaBase(BaseModel):

    nombre: str = Field(
        min_length=2,
        max_length=100,
    )

    descripcion: str | None = None

    imagen: str | None = Field(
        default=None,
        max_length=500,
    )

    activo: bool = True

    categoria_padre_id: int | None = None


class CategoriaCreate(CategoriaBase):
    pass


class CategoriaUpdate(BaseModel):

    nombre: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    descripcion: str | None = None

    imagen: str | None = Field(
        default=None,
        max_length=500,
    )

    activo: bool | None = None

    categoria_padre_id: int | None = None


class CategoriaResponse(CategoriaBase):

    id: int

    slug: str

    creado_en: datetime
    actualizado_en: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )