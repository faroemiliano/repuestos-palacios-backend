from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import require_admin

from app.schemas.marca_schemas import (
    MarcaCreate,
    MarcaResponse,
    MarcaUpdate,
)

from app.services.marca_service import (
    create_marca_service,
    delete_marca_service,
    get_marca_service,
    get_marca_by_slug_service,
    get_marcas_by_categoria_service,
    get_marcas_service,
    update_marca_service,
)


router = APIRouter(
    prefix="/api/marcas",
    tags=["Marcas"],
)


@router.post(
    "/",
    response_model=MarcaResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_marca(
    marca_data: MarcaCreate,
    _admin=Depends(require_admin),
    db: Session = Depends(get_db),
):

    try:

        return create_marca_service(
            db,
            marca_data,
        )

    except ValueError as e:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get(
    "/",
    response_model=list[MarcaResponse],
)
def get_marcas(
    solo_activas: bool = False,
    db: Session = Depends(get_db),
):

    return get_marcas_service(
        db,
        solo_activas,
    )

@router.get(
    "/categoria/{categoria_id}",
    response_model=list[MarcaResponse],
)
def get_marcas_por_categoria(
    categoria_id: int,
    solo_activas: bool = True,
    db: Session = Depends(get_db),
):

    return get_marcas_by_categoria_service(
        db,
        categoria_id,
        solo_activas,
    )

@router.get(
    "/slug/{slug}",
    response_model=MarcaResponse,
)
def get_marca_by_slug(
    slug: str,
    db: Session = Depends(get_db),
):

    marca = get_marca_by_slug_service(
        db,
        slug,
    )

    if marca is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marca no encontrada.",
        )

    return marca


@router.get(
    "/{marca_id}",
    response_model=MarcaResponse,
)
def get_marca(
    marca_id: int,
    db: Session = Depends(get_db),
):

    marca = get_marca_service(
        db,
        marca_id,
    )

    if marca is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marca no encontrada.",
        )

    return marca


@router.put(
    "/{marca_id}",
    response_model=MarcaResponse,
)
def update_marca(
    marca_id: int,
    marca_data: MarcaUpdate,
    _admin=Depends(require_admin),
    db: Session = Depends(get_db),
):

    try:

        marca = update_marca_service(
            db,
            marca_id,
            marca_data,
        )

        if marca is None:

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Marca no encontrada.",
            )

        return marca

    except ValueError as e:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete(
    "/{marca_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_marca(
    marca_id: int,
    _admin=Depends(require_admin),
    db: Session = Depends(get_db),
):

    eliminado = delete_marca_service(
        db,
        marca_id,
    )

    if not eliminado:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Marca no encontrada.",
        )
