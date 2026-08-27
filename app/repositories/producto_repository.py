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


# =========================================================
# CREAR PRODUCTO
# =========================================================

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
        equivalencias=producto_data.equivalencias,
        precio=producto_data.precio,

        categoria_id=producto_data.categoria_id,
        tipo_id=producto_data.tipo_id,
        linea_id=producto_data.linea_id,
        marca_id=producto_data.marca_id,

        destacado=producto_data.destacado,
        activo=producto_data.activo,
    )

    db.add(producto)
    db.commit()
    db.refresh(producto)

    return producto


# =========================================================
# OPCIONES PARA FILTROS DEL CATÁLOGO
# =========================================================

def get_categorias_con_productos(
    db: Session,
) -> list[Categoria]:

    query = (
        select(Categoria)
        .join(
            Producto,
            Producto.categoria_id == Categoria.id,
        )
        .where(
            Categoria.activo.is_(True),
            Producto.activo.is_(True),
            Producto.tipo.has(Categoria.activo.is_(True)),
            Producto.marca.has(Marca.activo.is_(True)),
            or_(
                Producto.linea_id.is_(None),
                Producto.linea.has(Categoria.activo.is_(True)),
            ),
        )
        .distinct()
        .order_by(Categoria.nombre.asc())
    )

    return list(db.scalars(query).all())


def get_tipos_por_categoria(
    db: Session,
    categoria_id: int,
) -> list[Categoria]:

    query = (
        select(Categoria)
        .join(
            Producto,
            Producto.tipo_id == Categoria.id,
        )
        .where(
            Producto.categoria_id == categoria_id,
            Producto.tipo_id != categoria_id,
            Categoria.activo.is_(True),
            Producto.activo.is_(True),
            Producto.categoria.has(Categoria.activo.is_(True)),
            Producto.marca.has(Marca.activo.is_(True)),
            or_(
                Producto.linea_id.is_(None),
                Producto.linea.has(Categoria.activo.is_(True)),
            ),
        )
        .distinct()
        .order_by(Categoria.nombre.asc())
    )

    return list(db.scalars(query).all())


def get_marcas_por_categoria_y_tipo(
    db: Session,
    categoria_id: int,
    tipo_id: int,
) -> list[Marca]:

    query = (
        select(Marca)
        .join(
            Producto,
            Producto.marca_id == Marca.id,
        )
        .where(
            Producto.categoria_id == categoria_id,
            Producto.tipo_id == tipo_id,
            Marca.activo.is_(True),
            Producto.activo.is_(True),
            Producto.categoria.has(Categoria.activo.is_(True)),
            Producto.tipo.has(Categoria.activo.is_(True)),
            or_(
                Producto.linea_id.is_(None),
                Producto.linea.has(Categoria.activo.is_(True)),
            ),
        )
        .distinct()
        .order_by(Marca.nombre.asc())
    )

    return list(db.scalars(query).all())


def get_lineas_por_categoria_y_tipo(
    db: Session,
    categoria_id: int,
    tipo_id: int,
) -> list[Categoria]:

    query = (
        select(Categoria)
        .join(Producto, Producto.linea_id == Categoria.id)
        .where(
            Producto.categoria_id == categoria_id,
            Producto.tipo_id == tipo_id,
            Producto.activo.is_(True),
            Categoria.activo.is_(True),
            Producto.categoria.has(Categoria.activo.is_(True)),
            Producto.tipo.has(Categoria.activo.is_(True)),
            Producto.marca.has(Marca.activo.is_(True)),
        )
        .distinct()
        .order_by(Categoria.nombre.asc())
    )

    return list(db.scalars(query).all())


# =========================================================
# OBTENER PRODUCTO POR ID
# =========================================================

def get_producto(
    db: Session,
    producto_id: int,
) -> Producto | None:

    query = (
        select(Producto)
        .options(
            selectinload(Producto.categoria),
            selectinload(Producto.tipo),
            selectinload(Producto.linea),
            selectinload(Producto.marca),
            selectinload(Producto.imagenes),
            selectinload(Producto.especificaciones),
        )
        .where(
            Producto.id == producto_id
        )
    )

    return db.scalar(query)


# =========================================================
# OBTENER PRODUCTO POR SLUG
# =========================================================

def get_producto_by_slug(
    db: Session,
    slug: str,
) -> Producto | None:

    query = (
        select(Producto)
        .options(
            selectinload(Producto.categoria),
            selectinload(Producto.tipo),
            selectinload(Producto.linea),
            selectinload(Producto.marca),
            selectinload(Producto.imagenes),
            selectinload(Producto.especificaciones),
        )
        .where(
            Producto.slug == slug
        )
    )

    return db.scalar(query)


# =========================================================
# OBTENER PRODUCTO POR CÓDIGO
# =========================================================

def get_producto_by_codigo(
    db: Session,
    codigo: str,
) -> Producto | None:

    return db.scalar(
        select(Producto)
        .where(
            Producto.codigo == codigo
        )
    )


# =========================================================
# LISTAR PRODUCTOS
# =========================================================

def get_productos(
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
) -> tuple[list[Producto], int]:

    # =====================================================
    # QUERY PRINCIPAL
    # =====================================================

    query = (
        select(Producto)
        .options(
            selectinload(Producto.categoria),
            selectinload(Producto.tipo),
            selectinload(Producto.linea),
            selectinload(Producto.marca),
            selectinload(Producto.imagenes),
            selectinload(Producto.especificaciones),
        )
    )

    # =====================================================
    # QUERY COUNT
    # =====================================================

    count_query = select(
        func.count(Producto.id)
    )

    # =====================================================
    # SOLO ACTIVOS
    # =====================================================

    if solo_activos:

        filtro_activo = (
            Producto.activo.is_(True)
            & Producto.categoria.has(Categoria.activo.is_(True))
            & Producto.tipo.has(Categoria.activo.is_(True))
            & Producto.marca.has(Marca.activo.is_(True))
            & or_(
                Producto.linea_id.is_(None),
                Producto.linea.has(Categoria.activo.is_(True)),
            )
        )

        query = query.where(
            filtro_activo
        )

        count_query = count_query.where(
            filtro_activo
        )

    # =====================================================
    # CATEGORÍA
    # =====================================================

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

    # =====================================================
    # TIPO
    # =====================================================

    if tipo_id is not None:

        filtro_tipo = (
            Producto.tipo_id == tipo_id
        )

        query = query.where(
            filtro_tipo
        )

        count_query = count_query.where(
            filtro_tipo
        )

    # =====================================================
    # MARCA
    # =====================================================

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

    if linea_id is not None:

        filtro_linea = Producto.linea_id == linea_id

        query = query.where(filtro_linea)
        count_query = count_query.where(filtro_linea)

    # =====================================================
    # DESTACADOS
    # =====================================================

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

    # =====================================================
    # BÚSQUEDA
    # =====================================================

    if buscar:

        termino_limpio = buscar.strip()

        if termino_limpio:

            termino = f"%{termino_limpio}%"

            # -------------------------------------------------
            # BUSCAR EN ESPECIFICACIONES
            # -------------------------------------------------

            especificacion_existe = exists(
                select(1)
                .where(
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

            # -------------------------------------------------
            # BUSCAR EN PRODUCTO
            # CATEGORÍA
            # TIPO
            # MARCA
            # ESPECIFICACIONES
            # -------------------------------------------------

            filtro_busqueda = or_(
                Producto.nombre.ilike(
                    termino
                ),

                Producto.codigo.ilike(
                    termino
                ),

                Producto.descripcion.ilike(
                    termino
                ),

                Producto.marca.has(
                    Marca.nombre.ilike(
                        termino
                    )
                ),

                Producto.categoria.has(
                    Categoria.nombre.ilike(
                        termino
                    )
                ),

                Producto.tipo.has(
                    Categoria.nombre.ilike(
                        termino
                    )
                ),

                especificacion_existe,
            )

            query = query.where(
                filtro_busqueda
            )

            count_query = count_query.where(
                filtro_busqueda
            )

    # =====================================================
    # ORDEN
    # =====================================================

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

    # =====================================================
    # PAGINACIÓN
    # =====================================================

    offset = (page - 1) * limit

    query = (
        query
        .offset(offset)
        .limit(limit)
    )

    # =====================================================
    # EJECUCIÓN
    # =====================================================

    productos = list(
        db.scalars(query).all()
    )

    total = db.scalar(
        count_query
    ) or 0

    return productos, total


# =========================================================
# PRODUCTOS POR CATEGORÍA
# =========================================================

def get_productos_por_categoria(
    db: Session,
    categoria_id: int,
) -> list[Producto]:

    query = (
        select(Producto)
        .options(
            selectinload(Producto.categoria),
            selectinload(Producto.tipo),
            selectinload(Producto.marca),
            selectinload(Producto.imagenes),
            selectinload(Producto.especificaciones),
        )
        .where(
            Producto.categoria_id == categoria_id,
            Producto.activo.is_(True),
            Producto.categoria.has(Categoria.activo.is_(True)),
            Producto.tipo.has(Categoria.activo.is_(True)),
            Producto.marca.has(Marca.activo.is_(True)),
            or_(
                Producto.linea_id.is_(None),
                Producto.linea.has(Categoria.activo.is_(True)),
            ),
        )
        .order_by(
            Producto.nombre.asc()
        )
    )

    return list(
        db.scalars(query).all()
    )


# =========================================================
# PRODUCTOS POR MARCA
# =========================================================

def get_productos_por_marca(
    db: Session,
    marca_id: int,
) -> list[Producto]:

    query = (
        select(Producto)
        .options(
            selectinload(Producto.categoria),
            selectinload(Producto.tipo),
            selectinload(Producto.marca),
            selectinload(Producto.imagenes),
            selectinload(Producto.especificaciones),
        )
        .where(
            Producto.marca_id == marca_id,
            Producto.activo.is_(True),
            Producto.categoria.has(Categoria.activo.is_(True)),
            Producto.tipo.has(Categoria.activo.is_(True)),
            Producto.marca.has(Marca.activo.is_(True)),
            or_(
                Producto.linea_id.is_(None),
                Producto.linea.has(Categoria.activo.is_(True)),
            ),
        )
        .order_by(
            Producto.nombre.asc()
        )
    )

    return list(
        db.scalars(query).all()
    )


# =========================================================
# ACTUALIZAR PRODUCTO
# =========================================================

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


# =========================================================
# ELIMINAR PRODUCTO
# =========================================================

def delete_producto(
    db: Session,
    producto: Producto,
) -> None:

    db.delete(producto)
    db.commit()
