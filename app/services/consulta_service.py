from sqlalchemy.orm import Session

from app.models.consulta import Consulta
from app.repositories.consulta_repository import (
    create_consulta,
    get_consulta,
    get_consultas,
    get_consultas_por_producto,
    update_consulta,
)
from app.repositories.producto_repository import (
    get_producto,
)
from app.schemas.consulta_schemas import (
    ConsultaCreate,
    ConsultaUpdate,
)


def create_consulta_service(
    db: Session,
    consulta_data: ConsultaCreate,
) -> Consulta:

    if consulta_data.producto_id is not None:

        producto = get_producto(
            db,
            consulta_data.producto_id,
        )

        if producto is None:
            raise ValueError(
                "El producto no existe."
            )

        if not producto.activo:
            raise ValueError(
                "El producto no está disponible."
            )

    return create_consulta(
        db,
        consulta_data,
    )


def get_consulta_service(
    db: Session,
    consulta_id: int,
) -> Consulta | None:

    return get_consulta(
        db,
        consulta_id,
    )


def get_consultas_service(
    db: Session,
    estado=None,
) -> list[Consulta]:

    return get_consultas(
        db,
        estado,
    )


def get_consultas_por_producto_service(
    db: Session,
    producto_id: int,
) -> list[Consulta]:

    producto = get_producto(
        db,
        producto_id,
    )

    if producto is None:
        raise ValueError(
            "El producto no existe."
        )

    return get_consultas_por_producto(
        db,
        producto_id,
    )


def update_consulta_service(
    db: Session,
    consulta_id: int,
    consulta_data: ConsultaUpdate,
) -> Consulta | None:

    consulta = get_consulta(
        db,
        consulta_id,
    )

    if consulta is None:
        return None

    return update_consulta(
        db,
        consulta,
        consulta_data,
    )