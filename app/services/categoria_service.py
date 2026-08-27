from slugify import slugify
from sqlalchemy import or_, select, update
from sqlalchemy.orm import Session

from app.models.categoria import Categoria
from app.models.producto import Producto

from app.repositories.categoria_repository import (
    create_categoria,
    get_categoria,
    get_categoria_by_nombre,
    get_categoria_by_slug,
    get_categorias,
    get_categorias_raiz,
    get_subcategorias,
    update_categoria,
)

from app.schemas.categoria_schemas import (
    CategoriaCreate,
    CategoriaUpdate,
)


def create_categoria_service(
    db: Session,
    categoria_data: CategoriaCreate,
) -> Categoria:

    # =========================
    # VALIDAR NOMBRE
    # =========================

    categoria_existente = get_categoria_by_nombre(
        db,
        categoria_data.nombre,
    )

    if categoria_existente is not None:
        raise ValueError(
            "Ya existe una categoría con ese nombre."
        )

    # =========================
    # VALIDAR PADRE
    # =========================

    if categoria_data.categoria_padre_id is not None:

        padre = get_categoria(
            db,
            categoria_data.categoria_padre_id,
        )

        if padre is None:
            raise ValueError(
                "La categoría padre no existe."
            )

    # =========================
    # GENERAR SLUG
    # =========================

    slug_base = slugify(
        categoria_data.nombre
    )

    slug = slug_base
    contador = 2

    while get_categoria_by_slug(
        db,
        slug,
    ) is not None:

        slug = f"{slug_base}-{contador}"

        contador += 1

    return create_categoria(
        db,
        categoria_data,
        slug,
    )


def get_categoria_service(
    db: Session,
    categoria_id: int,
) -> Categoria | None:

    return get_categoria(
        db,
        categoria_id,
    )


def get_categoria_by_slug_service(
    db: Session,
    slug: str,
) -> Categoria | None:

    return get_categoria_by_slug(
        db,
        slug,
    )


def get_categorias_service(
    db: Session,
    solo_activas: bool = True,
) -> list[Categoria]:

    return get_categorias(
        db,
        solo_activas,
    )


def get_categorias_raiz_service(
    db: Session,
) -> list[Categoria]:

    return get_categorias_raiz(
        db,
    )


def get_subcategorias_service(
    db: Session,
    categoria_padre_id: int,
) -> list[Categoria]:

    return get_subcategorias(
        db,
        categoria_padre_id,
    )


def _es_descendiente(
    db: Session,
    categoria_id: int,
    posible_padre_id: int,
) -> bool:

    categoria = get_categoria(
        db,
        posible_padre_id,
    )

    while categoria is not None:

        if categoria.id == categoria_id:
            return True

        if categoria.categoria_padre_id is None:
            break

        categoria = get_categoria(
            db,
            categoria.categoria_padre_id,
        )

    return False


def update_categoria_service(
    db: Session,
    categoria_id: int,
    categoria_data: CategoriaUpdate,
) -> Categoria | None:

    categoria = get_categoria(
        db,
        categoria_id,
    )

    if categoria is None:
        return None

    # Desactivar una categoría/tipo/línea retira también sus productos.
    # Al reactivarla, los productos conservan su estado para poder
    # habilitarlos individualmente desde el panel.
    if categoria_data.activo is False and categoria.activo:
        db.execute(
            update(Producto)
            .where(
                or_(
                    Producto.categoria_id == categoria.id,
                    Producto.tipo_id == categoria.id,
                    Producto.linea_id == categoria.id,
                )
            )
            .values(activo=False)
        )

    # =========================
    # VALIDAR NOMBRE
    # =========================

    if categoria_data.nombre is not None:

        existente = get_categoria_by_nombre(
            db,
            categoria_data.nombre,
        )

        if (
            existente is not None
            and existente.id != categoria.id
        ):
            raise ValueError(
                "Ya existe una categoría con ese nombre."
            )

        # =========================
        # GENERAR NUEVO SLUG
        # =========================

        slug_base = slugify(
            categoria_data.nombre
        )

        nuevo_slug = slug_base
        contador = 2

        while True:

            slug_existente = get_categoria_by_slug(
                db,
                nuevo_slug,
            )

            if (
                slug_existente is None
                or slug_existente.id == categoria.id
            ):
                break

            nuevo_slug = (
                f"{slug_base}-{contador}"
            )

            contador += 1

        categoria.slug = nuevo_slug

    # =========================
    # VALIDAR PADRE
    # =========================

    if categoria_data.categoria_padre_id is not None:

        if (
            categoria_data.categoria_padre_id
            == categoria.id
        ):
            raise ValueError(
                "Una categoría no puede ser padre de sí misma."
            )

        padre = get_categoria(
            db,
            categoria_data.categoria_padre_id,
        )

        if padre is None:
            raise ValueError(
                "La categoría padre no existe."
            )

        if _es_descendiente(
            db,
            categoria.id,
            categoria_data.categoria_padre_id,
        ):
            raise ValueError(
                "No se puede asignar una categoría descendiente como padre."
            )

    # =========================
    # GUARDAR CAMBIOS
    # =========================

    return update_categoria(
        db,
        categoria,
        categoria_data,
    )


def delete_categoria_service(
    db: Session,
    categoria_id: int,
) -> bool:

    categoria = get_categoria(
        db,
        categoria_id,
    )

    if categoria is None:
        return False

    if categoria.activo:
        raise ValueError("Solo se pueden eliminar categorías inactivas.")

    producto_asociado = db.scalar(
        select(Producto.id).where(
            or_(
                Producto.categoria_id == categoria.id,
                Producto.tipo_id == categoria.id,
                Producto.linea_id == categoria.id,
            )
        ).limit(1)
    )
    if producto_asociado is not None:
        raise ValueError("No se puede eliminar: la categoría tiene productos asociados.")

    subcategoria = db.scalar(
        select(Categoria.id)
        .where(Categoria.categoria_padre_id == categoria.id)
        .limit(1)
    )
    if subcategoria is not None:
        raise ValueError("No se puede eliminar: la categoría tiene subcategorías.")

    db.delete(categoria)
    db.commit()

    return True
