from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# =========================================================
# PRODUCTO BASE
# =========================================================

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

    equivalencias: str | None = None

    precio: float | None = Field(default=None, ge=0)

    categoria_id: int = Field(
        gt=0,
    )

    tipo_id: int = Field(
        gt=0,
    )

    linea_id: int | None = Field(default=None, gt=0)

    marca_id: int = Field(
        gt=0,
    )

    activo: bool = True

    destacado: bool = False


# =========================================================
# CREAR PRODUCTO
# =========================================================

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

    equivalencias: str | None = None

    precio: float | None = Field(default=None, ge=0)

    categoria_id: int = Field(
        gt=0,
    )

    tipo_id: int = Field(
        gt=0,
    )

    linea_id: int | None = Field(default=None, gt=0)

    marca_id: int = Field(
        gt=0,
    )

    activo: bool = True

    destacado: bool = False


# =========================================================
# ACTUALIZAR PRODUCTO
# =========================================================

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

    equivalencias: str | None = None

    precio: float | None = Field(default=None, ge=0)

    categoria_id: int | None = Field(
        default=None,
        gt=0,
    )

    tipo_id: int | None = Field(
        default=None,
        gt=0,
    )

    linea_id: int | None = Field(default=None, gt=0)

    marca_id: int | None = Field(
        default=None,
        gt=0,
    )

    activo: bool | None = None

    destacado: bool | None = None


# =========================================================
# IMAGEN
# =========================================================

class ProductoImagenResponse(BaseModel):
    id: int
    url: str
    orden: int
    principal: bool

    model_config = ConfigDict(
        from_attributes=True,
    )


# =========================================================
# PRODUCTO RESPONSE
# =========================================================

class ProductoResponse(ProductoBase):
    id: int

    creado_en: datetime
    actualizado_en: datetime

    imagenes: list[ProductoImagenResponse] = []

    model_config = ConfigDict(
        from_attributes=True,
    )


# =========================================================
# CATEGORIA
# =========================================================

class ProductoCategoriaResponse(BaseModel):
    id: int
    nombre: str

    model_config = ConfigDict(
        from_attributes=True,
    )


# =========================================================
# TIPO
# =========================================================

class ProductoTipoResponse(BaseModel):
    id: int
    nombre: str

    model_config = ConfigDict(
        from_attributes=True,
    )


class ProductoLineaResponse(BaseModel):
    id: int
    nombre: str

    model_config = ConfigDict(from_attributes=True)


# =========================================================
# MARCA
# =========================================================

class ProductoMarcaResponse(BaseModel):
    id: int
    nombre: str

    model_config = ConfigDict(
        from_attributes=True,
    )


# =========================================================
# ESPECIFICACION
# =========================================================

class ProductoEspecificacionResponse(BaseModel):
    id: int
    nombre: str
    valor: str
    orden: int

    model_config = ConfigDict(
        from_attributes=True,
    )


# =========================================================
# PRODUCTO DETALLE
# =========================================================

class ProductoDetalleResponse(ProductoResponse):
    categoria: ProductoCategoriaResponse
    tipo: ProductoTipoResponse
    linea: ProductoLineaResponse | None = None
    marca: ProductoMarcaResponse

    imagenes: list[ProductoImagenResponse] = []

    especificaciones: list[
        ProductoEspecificacionResponse
    ] = []


# =========================================================
# PRODUCTO LISTADO
# =========================================================

class ProductoListadoItemResponse(ProductoResponse):
    categoria: ProductoCategoriaResponse
    tipo: ProductoTipoResponse
    linea: ProductoLineaResponse | None = None
    marca: ProductoMarcaResponse

    model_config = ConfigDict(
        from_attributes=True,
    )


# =========================================================
# RESPUESTA PAGINADA
# =========================================================

class ProductoListadoResponse(BaseModel):
    items: list[ProductoListadoItemResponse]

    total: int
    page: int
    limit: int
    total_paginas: int

    model_config = ConfigDict(
        from_attributes=True,
    )
