from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.categoria import Categoria
from app.schemas.categoria_schemas import (
    CategoriaCreate,
    CategoriaUpdate,
)


def create_categoria(
    db: Session,
    categoria_data: CategoriaCreate,
    slug: str,
) -> Categoria:

    categoria = Categoria(
        nombre=categoria_data.nombre,
        slug=slug,
        descripcion=categoria_data.descripcion,
        imagen=categoria_data.imagen,
        activo=categoria_data.activo,
        categoria_padre_id=categoria_data.categoria_padre_id,
    )

    db.add(categoria)
    db.commit()
    db.refresh(categoria)

    return categoria


def get_categoria(
    db: Session,
    categoria_id: int,
) -> Categoria | None:

    return db.scalar(
        select(Categoria).where(
            Categoria.id == categoria_id
        )
    )


def get_categoria_by_slug(
    db: Session,
    slug: str,
) -> Categoria | None:

    return db.scalar(
        select(Categoria).where(
            Categoria.slug == slug
        )
    )


def get_categoria_by_nombre(
    db: Session,
    nombre: str,
) -> Categoria | None:

    return db.scalar(
        select(Categoria).where(
            Categoria.nombre.ilike(nombre)
        )
    )


def get_categorias(
    db: Session,
    solo_activas: bool = True,
) -> list[Categoria]:

    query = select(Categoria)

    query = query.where(
        ~Categoria.slug.startswith("linea-")
    )

    if solo_activas:
        query = query.where(
            Categoria.activo.is_(True)
        )

    query = query.order_by(
        Categoria.nombre.asc()
    )

    return list(
        db.scalars(query).all()
    )


def get_subcategorias(
    db: Session,
    categoria_padre_id: int,
) -> list[Categoria]:

    query = (
        select(Categoria)
        .where(
            Categoria.categoria_padre_id
            == categoria_padre_id
        )
        .where(
            Categoria.activo.is_(True)
        )
        .order_by(
            Categoria.nombre.asc()
        )
    )

    return list(
        db.scalars(query).all()
    )


def get_categorias_raiz(
    db: Session,
) -> list[Categoria]:

    query = (
        select(Categoria)
        .where(
            Categoria.categoria_padre_id.is_(None)
        )
        .where(
            ~Categoria.slug.startswith("linea-")
        )
        .where(
            Categoria.activo.is_(True)
        )
        .order_by(
            Categoria.nombre.asc()
        )
    )

    return list(
        db.scalars(query).all()
    )


def update_categoria(
    db: Session,
    categoria: Categoria,
    categoria_data: CategoriaUpdate,
) -> Categoria:

    update_data = categoria_data.model_dump(
        exclude_unset=True
    )

    for campo, valor in update_data.items():
        setattr(
            categoria,
            campo,
            valor,
        )

    db.commit()
    db.refresh(categoria)

    return categoria
