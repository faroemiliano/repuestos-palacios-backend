from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EspecificacionProductoBase(BaseModel):
    nombre: str = Field(
        min_length=1,
        max_length=100,
    )

    valor: str = Field(
        min_length=1,
        max_length=500,
    )

    orden: int = Field(
        default=0,
        ge=0,
    )


class EspecificacionProductoCreate(
    EspecificacionProductoBase
):
    producto_id: int = Field(
        gt=0,
    )


class EspecificacionProductoUpdate(BaseModel):
    nombre: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )

    valor: str | None = Field(
        default=None,
        min_length=1,
        max_length=500,
    )

    orden: int | None = Field(
        default=None,
        ge=0,
    )


class EspecificacionProductoResponse(
    EspecificacionProductoBase
):
    id: int
    producto_id: int
    creado_en: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )