from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.consulta import EstadoConsulta
from app.schemas.consulta_schemas import (
    ConsultaCreate,
    ConsultaResponse,
    ConsultaUpdate,
)
from app.services.consulta_service import (
    create_consulta_service,
    get_consulta_service,
    get_consultas_por_producto_service,
    get_consultas_service,
    update_consulta_service,
)


router = APIRouter(
    prefix="/api/consultas",
    tags=["Consultas"],
)


@router.post(
    "/",
    response_model=ConsultaResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_consulta(
    consulta_data: ConsultaCreate,
    db: Session = Depends(get_db),
):
    try:

        return create_consulta_service(
            db,
            consulta_data,
        )

    except ValueError as e:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get(
    "/",
    response_model=list[ConsultaResponse],
)
def get_consultas(
    estado: EstadoConsulta | None = None,
    db: Session = Depends(get_db),
):
    return get_consultas_service(
        db,
        estado,
    )


@router.get(
    "/producto/{producto_id}",
    response_model=list[ConsultaResponse],
)
def get_consultas_por_producto(
    producto_id: int,
    db: Session = Depends(get_db),
):
    try:

        return get_consultas_por_producto_service(
            db,
            producto_id,
        )

    except ValueError as e:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.get(
    "/{consulta_id}",
    response_model=ConsultaResponse,
)
def get_consulta(
    consulta_id: int,
    db: Session = Depends(get_db),
):
    consulta = get_consulta_service(
        db,
        consulta_id,
    )

    if consulta is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Consulta no encontrada.",
        )

    return consulta


@router.patch(
    "/{consulta_id}",
    response_model=ConsultaResponse,
)
def update_consulta(
    consulta_id: int,
    consulta_data: ConsultaUpdate,
    db: Session = Depends(get_db),
):
    consulta = update_consulta_service(
        db,
        consulta_id,
        consulta_data,
    )

    if consulta is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Consulta no encontrada.",
        )

    return consulta