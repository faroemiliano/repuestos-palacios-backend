from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.especificacion_producto import (
    EspecificacionProducto,
)
from app.schemas.especificacion_producto_schemas import (
    EspecificacionProductoCreate,
    EspecificacionProductoUpdate,
)


def create_especificacion_producto(
    db: Session,
    especificacion_data: EspecificacionProductoCreate,
) -> EspecificacionProducto:

    especificacion = EspecificacionProducto(
        producto_id=especificacion_data.producto_id,
        nombre=especificacion_data.nombre,
        valor=especificacion_data.valor,
        orden=especificacion_data.orden,
    )

    db.add(especificacion)
    db.commit()
    db.refresh(especificacion)

    return especificacion


def get_especificacion_producto(
    db: Session,
    especificacion_id: int,
) -> EspecificacionProducto | None:

    return db.scalar(
        select(EspecificacionProducto).where(
            EspecificacionProducto.id
            == especificacion_id
        )
    )


def get_especificaciones_producto(
    db: Session,
    producto_id: int,
) -> list[EspecificacionProducto]:

    query = (
        select(EspecificacionProducto)
        .where(
            EspecificacionProducto.producto_id
            == producto_id
        )
        .order_by(
            EspecificacionProducto.orden.asc(),
            EspecificacionProducto.id.asc(),
        )
    )

    return list(
        db.scalars(query).all()
    )


def update_especificacion_producto(
    db: Session,
    especificacion: EspecificacionProducto,
    especificacion_data: EspecificacionProductoUpdate,
) -> EspecificacionProducto:

    update_data = especificacion_data.model_dump(
        exclude_unset=True
    )

    for campo, valor in update_data.items():
        setattr(
            especificacion,
            campo,
            valor,
        )

    db.commit()
    db.refresh(especificacion)

    return especificacion


def delete_especificacion_producto(
    db: Session,
    especificacion: EspecificacionProducto,
) -> None:

    db.delete(especificacion)
    db.commit()