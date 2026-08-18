from math import ceil

from slugify import slugify
from sqlalchemy import select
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
    get_categorias_con_productos,
    get_lineas_por_categoria_y_tipo,
    get_marcas_por_categoria_y_tipo,
    get_productos,
    get_productos_por_categoria,
    get_productos_por_marca,
    get_tipos_por_categoria,
    update_producto,
)

from app.schemas.producto_schemas import (
    ProductoCreate,
    ProductoUpdate,
)


# =========================================================
# OPCIONES PARA FILTROS DEL CATÁLOGO
# =========================================================

def _validar_jerarquia_producto(
    db: Session,
    categoria_id: int,
    tipo_id: int,
    linea_id: int | None,
) -> None:

    categoria = get_categoria(db, categoria_id)
    tipo = get_categoria(db, tipo_id)

    if categoria is None:
        raise ValueError("La categoría no existe.")

    if tipo is None:
        raise ValueError("El tipo no existe.")

    if tipo.id != categoria.id and tipo.categoria_padre_id != categoria.id:
        raise ValueError("El tipo no pertenece a la categoría seleccionada.")

    if linea_id is None:
        return

    linea = get_categoria(db, linea_id)

    if linea is None or not linea.slug.startswith("linea-"):
        raise ValueError("La línea técnica no existe.")

    existe_combinacion = db.scalar(
        select(Producto.id)
        .where(
            Producto.categoria_id == categoria_id,
            Producto.tipo_id == tipo_id,
            Producto.linea_id == linea_id,
        )
        .limit(1)
    )

    if existe_combinacion is None:
        raise ValueError(
            "La línea técnica no corresponde a la categoría y tipo seleccionados."
        )

def get_categorias_con_productos_service(
    db: Session,
):

    return get_categorias_con_productos(db)


def get_tipos_por_categoria_service(
    db: Session,
    categoria_id: int,
):

    return get_tipos_por_categoria(db, categoria_id)


def get_marcas_por_categoria_y_tipo_service(
    db: Session,
    categoria_id: int,
    tipo_id: int,
):

    return get_marcas_por_categoria_y_tipo(
        db,
        categoria_id,
        tipo_id,
    )


def get_lineas_por_categoria_y_tipo_service(
    db: Session,
    categoria_id: int,
    tipo_id: int,
):

    return get_lineas_por_categoria_y_tipo(db, categoria_id, tipo_id)


# =========================================================
# CREAR PRODUCTO
# =========================================================

def create_producto_service(
    db: Session,
    producto_data: ProductoCreate,
) -> Producto:

    # =====================================================
    # VALIDAR CÓDIGO
    # =====================================================

    producto_existente = get_producto_by_codigo(
        db,
        producto_data.codigo,
    )

    if producto_existente is not None:
        raise ValueError(
            "Ya existe un producto con ese código."
        )

    # =====================================================
    # VALIDAR CATEGORÍA
    # =====================================================

    _validar_jerarquia_producto(
        db,
        producto_data.categoria_id,
        producto_data.tipo_id,
        producto_data.linea_id,
    )

    # =====================================================
    # VALIDAR MARCA
    # =====================================================

    marca = get_marca(
        db,
        producto_data.marca_id,
    )

    if marca is None:
        raise ValueError(
            "La marca no existe."
        )

    # =====================================================
    # GENERAR SLUG
    # =====================================================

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

    # =====================================================
    # CREAR
    # =====================================================

    return create_producto(
        db,
        producto_data,
        slug,
    )


# =========================================================
# OBTENER PRODUCTO POR ID
# =========================================================

def get_producto_service(
    db: Session,
    producto_id: int,
) -> Producto | None:

    return get_producto(
        db,
        producto_id,
    )


# =========================================================
# LISTAR PRODUCTOS
# =========================================================

def get_productos_service(
    db: Session,
    buscar: str | None = None,
    categoria_id: int | None = None,
    tipo_id: int | None = None,
    marca_id: int | None = None,
    linea_id: int | None = None,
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
        tipo_id=tipo_id,
        marca_id=marca_id,
        linea_id=linea_id,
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


# =========================================================
# PRODUCTOS POR CATEGORÍA
# =========================================================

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


# =========================================================
# PRODUCTOS POR MARCA
# =========================================================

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


# =========================================================
# ACTUALIZAR PRODUCTO
# =========================================================

def update_producto_service(
    db: Session,
    producto_id: int,
    producto_data: ProductoUpdate,
) -> Producto | None:

    # =====================================================
    # BUSCAR PRODUCTO
    # =====================================================

    producto = get_producto(
        db,
        producto_id,
    )

    if producto is None:
        return None

    linea_id = (
        producto_data.linea_id
        if "linea_id" in producto_data.model_fields_set
        else producto.linea_id
    )

    _validar_jerarquia_producto(
        db,
        producto_data.categoria_id or producto.categoria_id,
        producto_data.tipo_id or producto.tipo_id,
        linea_id,
    )

    # =====================================================
    # VALIDAR MARCA
    # =====================================================

    if producto_data.marca_id is not None:

        marca = get_marca(
            db,
            producto_data.marca_id,
        )

        if marca is None:
            raise ValueError(
                "La marca no existe."
            )

    # =====================================================
    # VALIDAR CÓDIGO
    # =====================================================

    if producto_data.codigo is not None:

        producto_codigo = get_producto_by_codigo(
            db,
            producto_data.codigo,
        )

        if (
            producto_codigo is not None
            and producto_codigo.id != producto.id
        ):
            raise ValueError(
                "Ya existe un producto con ese código."
            )

    # =====================================================
    # VALIDAR SLUG
    # =====================================================

    if producto_data.slug is not None:

        producto_slug = get_producto_by_slug(
            db,
            producto_data.slug,
        )

        if (
            producto_slug is not None
            and producto_slug.id != producto.id
        ):
            raise ValueError(
                "Ya existe un producto con ese slug."
            )

    # =====================================================
    # ACTUALIZAR
    # =====================================================

    return update_producto(
        db,
        producto,
        producto_data,
    )


# =========================================================
# ELIMINAR PRODUCTO
# =========================================================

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


# =========================================================
# PRODUCTO POR SLUG
# =========================================================

def get_producto_by_slug_service(
    db: Session,
    slug: str,
) -> Producto | None:

    return get_producto_by_slug(
        db,
        slug,
    )
