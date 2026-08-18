from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.services.categoria_marca_service import (
    get_marcas_por_categoria_service,
)

from app.services.categoria_service import (
    get_categoria_service,
)

from app.schemas.marca_schemas import MarcaResponse


router = APIRouter(
    prefix="/api/categorias",
    tags=["Categoría - Marcas"],
)


@router.get(
    "/{categoria_id}/marcas",
    response_model=list[MarcaResponse],
)
def get_marcas_por_categoria(
    categoria_id: int,
    db: Session = Depends(get_db),
):

    categoria = get_categoria_service(
        db,
        categoria_id,
    )

    if categoria is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoría no encontrada.",
        )

    return get_marcas_por_categoria_service(
        db,
        categoria_id,
    )