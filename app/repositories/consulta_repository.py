from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.consulta import Consulta, EstadoConsulta
from app.schemas.consulta_schemas import (
    ConsultaCreate,
    ConsultaUpdate,
)


def create_consulta(
    db: Session,
    consulta_data: ConsultaCreate,
) -> Consulta:

    consulta = Consulta(
        producto_id=consulta_data.producto_id,
        nombre=consulta_data.nombre,
        telefono=consulta_data.telefono,
        email=consulta_data.email,
        mensaje=consulta_data.mensaje,
    )

    db.add(consulta)
    db.commit()
    db.refresh(consulta)

    return consulta


def get_consulta(
    db: Session,
    consulta_id: int,
) -> Consulta | None:

    return db.scalar(
        select(Consulta).where(
            Consulta.id == consulta_id
        )
    )


def get_consultas(
    db: Session,
    estado: EstadoConsulta | None = None,
) -> list[Consulta]:

    query = select(Consulta)

    if estado is not None:
        query = query.where(
            Consulta.estado == estado
        )

    query = query.order_by(
        Consulta.creado_en.desc()
    )

    return list(
        db.scalars(query).all()
    )


def get_consultas_por_producto(
    db: Session,
    producto_id: int,
) -> list[Consulta]:

    query = (
        select(Consulta)
        .where(
            Consulta.producto_id == producto_id
        )
        .order_by(
            Consulta.creado_en.desc()
        )
    )

    return list(
        db.scalars(query).all()
    )


def update_consulta(
    db: Session,
    consulta: Consulta,
    consulta_data: ConsultaUpdate,
) -> Consulta:

    update_data = consulta_data.model_dump(
        exclude_unset=True
    )

    for campo, valor in update_data.items():
        setattr(
            consulta,
            campo,
            valor,
        )

    db.commit()
    db.refresh(consulta)

    return consulta