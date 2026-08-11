from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.especificacion_producto_schemas import (
    EspecificacionProductoCreate,
    EspecificacionProductoResponse,
    EspecificacionProductoUpdate,
)
from app.services.especificacion_producto_service import (
    create_especificacion_producto_service,
    delete_especificacion_producto_service,
    get_especificacion_producto_service,
    get_especificaciones_producto_service,
    update_especificacion_producto_service,
)


router = APIRouter(
    prefix="/api/especificaciones-productos",
    tags=["Especificaciones de productos"],
)


@router.post(
    "/",
    response_model=EspecificacionProductoResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_especificacion_producto(
    especificacion_data: EspecificacionProductoCreate,
    db: Session = Depends(get_db),
):
    try:
        return create_especificacion_producto_service(
            db,
            especificacion_data,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.get(
    "/producto/{producto_id}",
    response_model=list[EspecificacionProductoResponse],
)
def get_especificaciones_producto(
    producto_id: int,
    db: Session = Depends(get_db),
):
    try:
        return get_especificaciones_producto_service(
            db,
            producto_id,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.get(
    "/{especificacion_id}",
    response_model=EspecificacionProductoResponse,
)
def get_especificacion_producto(
    especificacion_id: int,
    db: Session = Depends(get_db),
):
    especificacion = get_especificacion_producto_service(
        db,
        especificacion_id,
    )

    if especificacion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Especificación no encontrada.",
        )

    return especificacion


@router.put(
    "/{especificacion_id}",
    response_model=EspecificacionProductoResponse,
)
def update_especificacion_producto(
    especificacion_id: int,
    especificacion_data: EspecificacionProductoUpdate,
    db: Session = Depends(get_db),
):
    especificacion = (
        update_especificacion_producto_service(
            db,
            especificacion_id,
            especificacion_data,
        )
    )

    if especificacion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Especificación no encontrada.",
        )

    return especificacion


@router.delete(
    "/{especificacion_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_especificacion_producto(
    especificacion_id: int,
    db: Session = Depends(get_db),
):
    eliminado = delete_especificacion_producto_service(
        db,
        especificacion_id,
    )

    if not eliminado:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Especificación no encontrada.",
        )