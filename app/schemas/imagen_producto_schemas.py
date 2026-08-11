from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ImagenProductoBase(BaseModel):
    url: str = Field(
        min_length=1,
        max_length=500,
    )

    orden: int = Field(
        default=0,
        ge=0,
    )

    principal: bool = False


class ImagenProductoCreate(ImagenProductoBase):
    producto_id: int = Field(
        gt=0,
    )


class ImagenProductoUpdate(BaseModel):
    url: str | None = Field(
        default=None,
        min_length=1,
        max_length=500,
    )

    orden: int | None = Field(
        default=None,
        ge=0,
    )

    principal: bool | None = None


class ImagenProductoResponse(ImagenProductoBase):
    id: int
    producto_id: int
    creado_en: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )