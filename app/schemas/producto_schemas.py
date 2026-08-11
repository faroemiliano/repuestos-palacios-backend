from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProductoBase(BaseModel):
    nombre: str = Field(
        min_length=2,
        max_length=200,
    )

    slug: str = Field(
        min_length=2,
        max_length=220,
    )

    codigo: str = Field(
        min_length=1,
        max_length=100,
    )

    descripcion: str | None = None

    categoria_id: int = Field(
        gt=0,
    )

    marca_id: int = Field(
        gt=0,
    )

    activo: bool = True

    destacado: bool = False


class ProductoCreate(BaseModel):
    nombre: str = Field(
        min_length=2,
        max_length=150,
    )

    codigo: str = Field(
        min_length=1,
        max_length=100,
    )

    descripcion: str | None = None

    categoria_id: int

    marca_id: int

    activo: bool = True

    destacado: bool = False


class ProductoUpdate(BaseModel):
    nombre: str | None = Field(
        default=None,
        min_length=2,
        max_length=200,
    )

    slug: str | None = Field(
        default=None,
        min_length=2,
        max_length=220,
    )

    codigo: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )

    descripcion: str | None = None

    categoria_id: int | None = Field(
        default=None,
        gt=0,
    )

    marca_id: int | None = Field(
        default=None,
        gt=0,
    )

    activo: bool | None = None

    destacado: bool | None = None


class ProductoImagenResponse(BaseModel):
    id: int
    url: str
    orden: int
    principal: bool

    model_config = ConfigDict(
        from_attributes=True,
    )


class ProductoResponse(ProductoBase):
    id: int

    creado_en: datetime
    actualizado_en: datetime

    imagenes: list[ProductoImagenResponse] = []

    model_config = ConfigDict(
        from_attributes=True,
    )


class ProductoCategoriaResponse(BaseModel):
    id: int
    nombre: str

    model_config = ConfigDict(
        from_attributes=True,
    )


class ProductoMarcaResponse(BaseModel):
    id: int
    nombre: str

    model_config = ConfigDict(
        from_attributes=True,
    )


class ProductoEspecificacionResponse(BaseModel):
    id: int
    nombre: str
    valor: str
    orden: int

    model_config = ConfigDict(
        from_attributes=True,
    )


class ProductoDetalleResponse(ProductoResponse):
    categoria: ProductoCategoriaResponse
    marca: ProductoMarcaResponse
    imagenes: list[ProductoImagenResponse] = []
    especificaciones: list[ProductoEspecificacionResponse] = []


class ProductoListadoResponse(BaseModel):
    items: list[ProductoResponse]
    total: int
    page: int
    limit: int
    total_paginas: int