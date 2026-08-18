from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.categoria_marca import CategoriaMarca
from app.models.marca import Marca
from app.schemas.marca_schemas import (
    MarcaCreate,
    MarcaUpdate,
)


def create_marca(
    db: Session,
    marca_data: MarcaCreate,
    slug: str,
) -> Marca:

    marca = Marca(
        nombre=marca_data.nombre,
        slug=slug,
        descripcion=marca_data.descripcion,
        logo=marca_data.logo,
        activo=marca_data.activo,
    )

    db.add(marca)
    db.commit()
    db.refresh(marca)

    return marca


def get_marca(
    db: Session,
    marca_id: int,
) -> Marca | None:

    return db.scalar(
        select(Marca).where(
            Marca.id == marca_id
        )
    )


def get_marca_by_nombre(
    db: Session,
    nombre: str,
) -> Marca | None:

    return db.scalar(
        select(Marca).where(
            Marca.nombre == nombre
        )
    )


def get_marca_by_slug(
    db: Session,
    slug: str,
) -> Marca | None:

    return db.scalar(
        select(Marca).where(
            Marca.slug == slug
        )
    )


def get_marcas(
    db: Session,
    solo_activas: bool = False,
) -> list[Marca]:

    query = select(Marca)

    if solo_activas:
        query = query.where(
            Marca.activo.is_(True)
        )

    query = query.order_by(
        Marca.nombre.asc()
    )

    return list(
        db.scalars(query).all()
    )


def update_marca(
    db: Session,
    marca: Marca,
    marca_data: MarcaUpdate,
) -> Marca:

    update_data = marca_data.model_dump(
        exclude_unset=True
    )

    for campo, valor in update_data.items():
        setattr(marca, campo, valor)

    db.commit()
    db.refresh(marca)

    return marca


def delete_marca(
    db: Session,
    marca: Marca,
) -> None:

    db.delete(marca)
    db.commit()

def get_marcas_by_categoria(
    db: Session,
    categoria_id: int,
    solo_activas: bool = True,
) -> list[Marca]:

    query = (
        select(Marca)
        .join(
            CategoriaMarca,
            CategoriaMarca.marca_id == Marca.id,
        )
        .where(
            CategoriaMarca.categoria_id == categoria_id,
        )
    )

    if solo_activas:
        query = query.where(
            Marca.activo.is_(True)
        )

    query = query.order_by(
        Marca.nombre.asc()
    )

    return list(
        db.scalars(query).all()
    )