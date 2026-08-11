from sqlalchemy import exists, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.categoria import Categoria
from app.models.especificacion_producto import EspecificacionProducto
from app.models.marca import Marca
from app.models.producto import Producto

from app.schemas.producto_schemas import (
    ProductoCreate,
    ProductoUpdate,
)


def create_producto(
    db: Session,
    producto_data: ProductoCreate,
    slug: str,
) -> Producto:

    producto = Producto(
        nombre=producto_data.nombre,
        codigo=producto_data.codigo,
        slug=slug,
        descripcion=producto_data.descripcion,
        marca_id=producto_data.marca_id,
        categoria_id=producto_data.categoria_id,
        destacado=producto_data.destacado,
        activo=producto_data.activo,
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    return producto

def get_producto(
    db: Session,
    producto_id: int,
) -> Producto | None:

    query = (
        select(Producto)
        .options(
            selectinload(Producto.categoria),
            selectinload(Producto.marca),
            selectinload(Producto.imagenes),
            selectinload(Producto.especificaciones),
        )
        .where(
            Producto.id == producto_id
        )
    )

    return db.scalar(query)


def get_producto_by_slug(
    db: Session,
    slug: str,
) -> Producto | None:

    return db.scalar(
        select(Producto).where(
            Producto.slug == slug
        )
    )


def get_producto_by_codigo(
    db: Session,
    codigo: str,
) -> Producto | None:

    return db.scalar(
        select(Producto).where(
            Producto.codigo == codigo
        )
    )


def get_productos(
    db: Session,
    buscar: str | None = None,
    categoria_id: int | None = None,
    marca_id: int | None = None,
    destacado: bool | None = None,
    solo_activos: bool = True,
    page: int = 1,
    limit: int = 20,
    orden: str = "nombre_asc",
) -> tuple[list[Producto], int]:

    query = (
        select(Producto)
        .options(
            selectinload(Producto.categoria),
            selectinload(Producto.marca),
            selectinload(Producto.imagenes),
            selectinload(Producto.especificaciones),
        )
    )

    count_query = select(
        func.count(Producto.id)
    )

    # =========================
    # SOLO ACTIVOS
    # =========================

    if solo_activos:

        filtro_activo = Producto.activo.is_(True)

        query = query.where(
            filtro_activo
        )

        count_query = count_query.where(
            filtro_activo
        )

    # =========================
    # CATEGORIA
    # =========================

    if categoria_id is not None:

        filtro_categoria = (
            Producto.categoria_id == categoria_id
        )

        query = query.where(
            filtro_categoria
        )

        count_query = count_query.where(
            filtro_categoria
        )

    # =========================
    # MARCA
    # =========================

    if marca_id is not None:

        filtro_marca = (
            Producto.marca_id == marca_id
        )

        query = query.where(
            filtro_marca
        )

        count_query = count_query.where(
            filtro_marca
        )

    # =========================
    # DESTACADOS
    # =========================

    if destacado is not None:

        filtro_destacado = (
            Producto.destacado.is_(destacado)
        )

        query = query.where(
            filtro_destacado
        )

        count_query = count_query.where(
            filtro_destacado
        )

    # =========================
    # BUSQUEDA
    # =========================

    if buscar:

        termino = f"%{buscar.strip()}%"

        especificacion_existe = exists(
            select(1).where(
                EspecificacionProducto.producto_id
                == Producto.id,

                or_(
                    EspecificacionProducto.nombre.ilike(
                        termino
                    ),

                    EspecificacionProducto.valor.ilike(
                        termino
                    ),
                ),
            )
        )

        filtro_busqueda = or_(
            Producto.nombre.ilike(termino),

            Producto.codigo.ilike(termino),

            Producto.descripcion.ilike(
                termino
            ),

            Producto.marca.has(
                Marca.nombre.ilike(termino)
            ),

            Producto.categoria.has(
                Categoria.nombre.ilike(termino)
            ),

            especificacion_existe,
        )

        query = query.where(
            filtro_busqueda
        )

        count_query = count_query.where(
            filtro_busqueda
        )

    # =========================
    # ORDEN
    # =========================

    if orden == "nombre_desc":

        query = query.order_by(
            Producto.nombre.desc()
        )

    elif orden == "recientes":

        query = query.order_by(
            Producto.creado_en.desc()
        )

    elif orden == "antiguos":

        query = query.order_by(
            Producto.creado_en.asc()
        )

    else:

        query = query.order_by(
            Producto.nombre.asc()
        )

    # =========================
    # PAGINACION
    # =========================

    offset = (page - 1) * limit

    query = (
        query
        .offset(offset)
        .limit(limit)
    )

    # =========================
    # EJECUCION
    # =========================

    productos = list(
        db.scalars(query).all()
    )

    total = db.scalar(
        count_query
    ) or 0

    return productos, total


def get_productos_por_categoria(
    db: Session,
    categoria_id: int,
) -> list[Producto]:

    query = (
        select(Producto)
        .where(
            Producto.categoria_id == categoria_id
        )
        .order_by(
            Producto.nombre.asc()
        )
    )

    return list(
        db.scalars(query).all()
    )


def get_productos_por_marca(
    db: Session,
    marca_id: int,
) -> list[Producto]:

    query = (
        select(Producto)
        .where(
            Producto.marca_id == marca_id
        )
        .order_by(
            Producto.nombre.asc()
        )
    )

    return list(
        db.scalars(query).all()
    )


def update_producto(
    db: Session,
    producto: Producto,
    producto_data: ProductoUpdate,
) -> Producto:

    update_data = producto_data.model_dump(
        exclude_unset=True
    )

    for campo, valor in update_data.items():

        setattr(
            producto,
            campo,
            valor,
        )

    db.commit()
    db.refresh(producto)

    return producto


def delete_producto(
    db: Session,
    producto: Producto,
) -> None:

    db.delete(producto)
    db.commit()