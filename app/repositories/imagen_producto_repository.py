from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.imagen_producto import ImagenProducto
from app.schemas.imagen_producto_schemas import (
    ImagenProductoCreate,
    ImagenProductoUpdate,
)


def create_imagen_producto(
    db: Session,
    imagen_data: ImagenProductoCreate,
) -> ImagenProducto:

    imagen = ImagenProducto(
        producto_id=imagen_data.producto_id,
        url=imagen_data.url,
        orden=imagen_data.orden,
        principal=imagen_data.principal,
    )

    db.add(imagen)
    db.commit()
    db.refresh(imagen)

    return imagen


def get_imagen_producto(
    db: Session,
    imagen_id: int,
) -> ImagenProducto | None:

    return db.scalar(
        select(ImagenProducto).where(
            ImagenProducto.id == imagen_id
        )
    )


def get_imagenes_producto(
    db: Session,
    producto_id: int,
) -> list[ImagenProducto]:

    query = (
        select(ImagenProducto)
        .where(
            ImagenProducto.producto_id == producto_id
        )
        .order_by(
            ImagenProducto.orden.asc(),
            ImagenProducto.id.asc(),
        )
    )

    return list(
        db.scalars(query).all()
    )


def get_imagen_principal(
    db: Session,
    producto_id: int,
) -> ImagenProducto | None:

    return db.scalar(
        select(ImagenProducto)
        .where(
            ImagenProducto.producto_id == producto_id,
            ImagenProducto.principal.is_(True),
        )
        .order_by(
            ImagenProducto.id.asc()
        )
    )


def update_imagen_producto(
    db: Session,
    imagen: ImagenProducto,
    imagen_data: ImagenProductoUpdate,
) -> ImagenProducto:

    update_data = imagen_data.model_dump(
        exclude_unset=True
    )

    for campo, valor in update_data.items():
        setattr(imagen, campo, valor)

    db.commit()
    db.refresh(imagen)

    return imagen


def delete_imagen_producto(
    db: Session,
    imagen: ImagenProducto,
) -> None:

    db.delete(imagen)
    db.commit()