from slugify import slugify
from sqlalchemy.orm import Session

from app.models.marca import Marca
from app.repositories.marca_repository import (
    create_marca,
    
    get_marca,
    get_marca_by_nombre,
    get_marca_by_slug,
    get_marcas,
    update_marca,
)
from app.schemas.marca_schemas import (
    MarcaCreate,
    MarcaUpdate,
)


def create_marca_service(
    db: Session,
    marca_data: MarcaCreate,
) -> Marca:

    # =========================
    # VALIDAR NOMBRE
    # =========================

    marca_existente = get_marca_by_nombre(
        db,
        marca_data.nombre,
    )

    if marca_existente is not None:
        raise ValueError(
            "Ya existe una marca con ese nombre."
        )

    # =========================
    # GENERAR SLUG
    # =========================

    slug_base = slugify(
        marca_data.nombre
    )

    slug = slug_base
    contador = 2

    while get_marca_by_slug(
        db,
        slug,
    ) is not None:

        slug = f"{slug_base}-{contador}"

        contador += 1

    # =========================
    # CREAR MARCA
    # =========================

    return create_marca(
        db,
        marca_data,
        slug,
    )


def get_marca_service(
    db: Session,
    marca_id: int,
) -> Marca | None:

    return get_marca(
        db,
        marca_id,
    )


def get_marca_by_slug_service(
    db: Session,
    slug: str,
) -> Marca | None:

    return get_marca_by_slug(
        db,
        slug,
    )


def get_marcas_service(
    db: Session,
    solo_activas: bool = False,
) -> list[Marca]:

    return get_marcas(
        db,
        solo_activas,
    )


def update_marca_service(
    db: Session,
    marca_id: int,
    marca_data: MarcaUpdate,
) -> Marca | None:

    marca = get_marca(
        db,
        marca_id,
    )

    if marca is None:
        return None

    # =========================
    # VALIDAR NOMBRE
    # =========================

    if marca_data.nombre is not None:

        marca_existente = get_marca_by_nombre(
            db,
            marca_data.nombre,
        )

        if (
            marca_existente is not None
            and marca_existente.id != marca.id
        ):
            raise ValueError(
                "Ya existe una marca con ese nombre."
            )

    # =========================
    # ACTUALIZAR
    # =========================

    return update_marca(
        db,
        marca,
        marca_data,
    )


def delete_marca_service(
    db: Session,
    marca_id: int,
) -> bool:

    marca = get_marca(
        db,
        marca_id,
    )

    if marca is None:
        return False

    marca.activo = False

    db.commit()
    db.refresh(marca)

    return True

def get_marca_by_slug_service(
    db: Session,
    slug: str,
) -> Marca | None:

    return get_marca_by_slug(
        db,
        slug,
    )