from sqlalchemy.orm import Session

from app.models.especificacion_producto import (
    EspecificacionProducto,
)
from app.repositories.especificacion_producto_repository import (
    create_especificacion_producto,
    delete_especificacion_producto,
    get_especificacion_producto,
    get_especificaciones_producto,
    update_especificacion_producto,
)
from app.repositories.producto_repository import (
    get_producto,
)
from app.schemas.especificacion_producto_schemas import (
    EspecificacionProductoCreate,
    EspecificacionProductoUpdate,
)


def create_especificacion_producto_service(
    db: Session,
    especificacion_data: EspecificacionProductoCreate,
) -> EspecificacionProducto:

    producto = get_producto(
        db,
        especificacion_data.producto_id,
    )

    if producto is None:
        raise ValueError(
            "El producto no existe."
        )

    return create_especificacion_producto(
        db,
        especificacion_data,
    )


def get_especificacion_producto_service(
    db: Session,
    especificacion_id: int,
) -> EspecificacionProducto | None:

    return get_especificacion_producto(
        db,
        especificacion_id,
    )


def get_especificaciones_producto_service(
    db: Session,
    producto_id: int,
) -> list[EspecificacionProducto]:

    producto = get_producto(
        db,
        producto_id,
    )

    if producto is None:
        raise ValueError(
            "El producto no existe."
        )

    return get_especificaciones_producto(
        db,
        producto_id,
    )


def update_especificacion_producto_service(
    db: Session,
    especificacion_id: int,
    especificacion_data: EspecificacionProductoUpdate,
) -> EspecificacionProducto | None:

    especificacion = get_especificacion_producto(
        db,
        especificacion_id,
    )

    if especificacion is None:
        return None

    return update_especificacion_producto(
        db,
        especificacion,
        especificacion_data,
    )


def delete_especificacion_producto_service(
    db: Session,
    especificacion_id: int,
) -> bool:

    especificacion = get_especificacion_producto(
        db,
        especificacion_id,
    )

    if especificacion is None:
        return False

    delete_especificacion_producto(
        db,
        especificacion,
    )

    return True