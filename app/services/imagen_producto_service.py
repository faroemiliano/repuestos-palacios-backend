from pathlib import Path
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.models.imagen_producto import ImagenProducto
from app.repositories.imagen_producto_repository import (
    create_imagen_producto,
    delete_imagen_producto,
    get_imagen_producto,
    get_imagenes_producto,
    update_imagen_producto,
)
from app.repositories.producto_repository import (
    get_producto,
)
from app.schemas.imagen_producto_schemas import (
    ImagenProductoCreate,
    ImagenProductoUpdate,
)


def create_imagen_producto_service(
    db: Session,
    imagen_data: ImagenProductoCreate,
) -> ImagenProducto:

    producto = get_producto(
        db,
        imagen_data.producto_id,
    )

    if producto is None:
        raise ValueError(
            "El producto no existe."
        )

    if imagen_data.principal:

        db.execute(
            update(ImagenProducto)
            .where(
                ImagenProducto.producto_id
                == imagen_data.producto_id
            )
            .values(principal=False)
        )

        db.flush()

    return create_imagen_producto(
        db,
        imagen_data,
    )


def get_imagen_producto_service(
    db: Session,
    imagen_id: int,
) -> ImagenProducto | None:

    return get_imagen_producto(
        db,
        imagen_id,
    )


def get_imagenes_producto_service(
    db: Session,
    producto_id: int,
) -> list[ImagenProducto]:

    producto = get_producto(
        db,
        producto_id,
    )

    if producto is None:
        raise ValueError(
            "El producto no existe."
        )

    return get_imagenes_producto(
        db,
        producto_id,
    )


def update_imagen_producto_service(
    db: Session,
    imagen_id: int,
    imagen_data: ImagenProductoUpdate,
) -> ImagenProducto | None:

    imagen = get_imagen_producto(
        db,
        imagen_id,
    )

    if imagen is None:
        return None

    if imagen_data.principal is True:

        db.execute(
            update(ImagenProducto)
            .where(
                ImagenProducto.producto_id
                == imagen.producto_id,
                ImagenProducto.id != imagen.id,
            )
            .values(principal=False)
        )

        db.flush()

    return update_imagen_producto(
        db,
        imagen,
        imagen_data,
    )


def delete_imagen_producto_service(
    db: Session,
    imagen_id: int,
) -> bool:

    imagen = get_imagen_producto(
        db,
        imagen_id,
    )

    if imagen is None:
        return False

    # =========================
    # ELIMINAR ARCHIVO FÍSICO
    # =========================

    if imagen.url.startswith("/uploads/"):

        ruta_archivo = Path(
            imagen.url.lstrip("/")
        )

        if ruta_archivo.exists():
            ruta_archivo.unlink()

    # =========================
    # ELIMINAR REGISTRO BD
    # =========================

    delete_imagen_producto(
        db,
        imagen,
    )

    return True