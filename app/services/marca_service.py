from slugify import slugify
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.models.marca import Marca
from app.models.producto import Producto
from app.repositories.marca_repository import (
    create_marca,
    get_marca,
    get_marca_by_nombre,
    get_marca_by_slug,
    get_marcas,
    get_marcas_by_categoria,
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

    marca_existente = get_marca_by_nombre(
        db,
        marca_data.nombre,
    )

    if marca_existente is not None:
        raise ValueError(
            "Ya existe una marca con ese nombre."
        )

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

    # Desactivar una marca retira todos sus productos. Reactivarla no cambia
    # productos: el administrador decide cuáles habilitar uno por uno.
    if marca_data.activo is False and marca.activo:
        db.execute(
            update(Producto)
            .where(Producto.marca_id == marca.id)
            .values(activo=False)
        )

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
        # ACTUALIZAR SLUG
        # =========================

        slug_base = slugify(
            marca_data.nombre
        )

        slug = slug_base
        contador = 2

        while True:

            marca_slug = get_marca_by_slug(
                db,
                slug,
            )

            if (
                marca_slug is None
                or marca_slug.id == marca.id
            ):
                break

            slug = f"{slug_base}-{contador}"
            contador += 1

        marca_data = marca_data.model_copy(
            update={
                "nombre": marca_data.nombre,
            }
        )

        update_data = marca_data.model_dump(
            exclude_unset=True
        )

        update_data["slug"] = slug

        for campo, valor in update_data.items():
            setattr(marca, campo, valor)

        db.commit()
        db.refresh(marca)

        return marca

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

    # Eliminación lógica
    marca.activo = False

    db.commit()
    db.refresh(marca)

    return True

def get_marcas_by_categoria_service(
    db: Session,
    categoria_id: int,
    solo_activas: bool = True,
) -> list[Marca]:

    return get_marcas_by_categoria(
        db,
        categoria_id,
        solo_activas,
    )
