from math import ceil

from slugify import slugify
from sqlalchemy.orm import Session

from app.models.producto import Producto
from app.repositories.categoria_repository import (
    get_categoria,
)
from app.repositories.marca_repository import (
    get_marca,
)
from app.repositories.producto_repository import (
    create_producto,
    delete_producto,
    get_producto,
    get_producto_by_codigo,
    get_producto_by_slug,
    get_productos,
    get_productos_por_categoria,
    get_productos_por_marca,
    update_producto,
)
from app.schemas.producto_schemas import (
    ProductoCreate,
    ProductoUpdate,
)


def create_producto_service(
    db: Session,
    producto_data: ProductoCreate,
) -> Producto:

    producto_existente = get_producto_by_codigo(
        db,
        producto_data.codigo,
    )

    if producto_existente is not None:
        raise ValueError(
            "Ya existe un producto con ese código."
        )

    slug_base = slugify(
        f"{producto_data.nombre}-{producto_data.codigo}"
    )

    slug = slug_base
    contador = 2

    while get_producto_by_slug(
        db,
        slug,
    ) is not None:

        slug = f"{slug_base}-{contador}"

        contador += 1

    return create_producto(
        db,
        producto_data,
        slug,
    )

def get_producto_service(
    db: Session,
    producto_id: int,
) -> Producto | None:

    return get_producto(
        db,
        producto_id,
    )


def get_productos_service(
    db: Session,
    buscar: str | None = None,
    categoria_id: int | None = None,
    marca_id: int | None = None,
    destacado: bool | None = None,
    solo_activos: bool = True,
    page: int = 1,
    limit: int = 20,
    orden: str = "nombre_asc",
) -> dict:

    productos, total = get_productos(
        db=db,
        buscar=buscar,
        categoria_id=categoria_id,
        marca_id=marca_id,
        destacado=destacado,
        solo_activos=solo_activos,
        page=page,
        limit=limit,
        orden=orden,
    )

    total_paginas = (
        ceil(total / limit)
        if total > 0
        else 0
    )

    return {
        "items": productos,
        "total": total,
        "page": page,
        "limit": limit,
        "total_paginas": total_paginas,
    }

def get_productos_por_categoria_service(
    db: Session,
    categoria_id: int,
) -> list[Producto]:

    categoria = get_categoria(
        db,
        categoria_id,
    )

    if categoria is None:
        raise ValueError(
            "La categoría no existe."
        )

    return get_productos_por_categoria(
        db,
        categoria_id,
    )


def get_productos_por_marca_service(
    db: Session,
    marca_id: int,
) -> list[Producto]:

    marca = get_marca(
        db,
        marca_id,
    )

    if marca is None:
        raise ValueError(
            "La marca no existe."
        )

    return get_productos_por_marca(
        db,
        marca_id,
    )


def update_producto_service(
    db: Session,
    producto_id: int,
    producto_data: ProductoUpdate,
) -> Producto | None:

    producto = get_producto(
        db,
        producto_id,
    )

    if producto is None:
        return None

    if producto_data.categoria_id is not None:

        categoria = get_categoria(
            db,
            producto_data.categoria_id,
        )

        if categoria is None:
            raise ValueError(
                "La categoría no existe."
            )

    if producto_data.marca_id is not None:

        marca = get_marca(
            db,
            producto_data.marca_id,
        )

        if marca is None:
            raise ValueError(
                "La marca no existe."
            )

    if producto_data.codigo is not None:

        producto_codigo = get_producto_by_codigo(
            db,
            producto_data.codigo,
        )

        if (
            producto_codigo
            and producto_codigo.id != producto.id
        ):
            raise ValueError(
                "Ya existe un producto con ese código."
            )

    if producto_data.slug is not None:

        producto_slug = get_producto_by_slug(
            db,
            producto_data.slug,
        )

        if (
            producto_slug
            and producto_slug.id != producto.id
        ):
            raise ValueError(
                "Ya existe un producto con ese slug."
            )

    return update_producto(
        db,
        producto,
        producto_data,
    )


def delete_producto_service(
    db: Session,
    producto_id: int,
) -> bool:

    producto = get_producto(
        db,
        producto_id,
    )

    if producto is None:
        return False

    delete_producto(
        db,
        producto,
    )

    return True


def get_producto_by_slug_service(
    db: Session,
    slug: str,
) -> Producto | None:

    producto = get_producto_by_slug(
        db,
        slug,
    )

    if producto is None:
        return None

    # Cargamos el producto completo
    return get_producto(
        db,
        producto.id,
    )