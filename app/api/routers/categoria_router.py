from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import require_admin

from app.schemas.categoria_schemas import (
    CategoriaCreate,
    CategoriaResponse,
    CategoriaUpdate,
)

from app.services.categoria_service import (
    create_categoria_service,
    delete_categoria_service,
    get_categoria_by_slug_service,
    get_categoria_service,
    get_categorias_raiz_service,
    get_categorias_service,
    get_subcategorias_service,
    update_categoria_service,
)


router = APIRouter(
    prefix="/api/categorias",
    tags=["Categorias"],
)

@router.post(
    "/",
    response_model=CategoriaResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_categoria(
    categoria_data: CategoriaCreate,
    _admin=Depends(require_admin),
    db: Session = Depends(get_db),
):

    try:

        return create_categoria_service(
            db,
            categoria_data,
        )

    except ValueError as e:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

@router.get(
    "/",
    response_model=list[CategoriaResponse],
)
def get_categorias(
    solo_activas: bool = True,
    db: Session = Depends(get_db),
):

    return get_categorias_service(
        db,
        solo_activas,
    )

@router.get(
    "/slug/{slug}",
    response_model=CategoriaResponse,
)
def get_categoria_por_slug(
    slug: str,
    db: Session = Depends(get_db),
):

    categoria = get_categoria_by_slug_service(
        db,
        slug,
    )

    if categoria is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoría no encontrada.",
        )

    return categoria

@router.get(
    "/raices",
    response_model=list[CategoriaResponse],
)
def get_categorias_raiz(
    db: Session = Depends(get_db),
):

    return get_categorias_raiz_service(
        db,
    )

@router.get(
    "/{categoria_id}/subcategorias",
    response_model=list[CategoriaResponse],
)
def get_subcategorias(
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

    return get_subcategorias_service(
        db,
        categoria_id,
    )

@router.get(
    "/{categoria_id}",
    response_model=CategoriaResponse,
)
def get_categoria(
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

    return categoria

@router.put(
    "/{categoria_id}",
    response_model=CategoriaResponse,
)
def update_categoria(
    categoria_id: int,
    categoria_data: CategoriaUpdate,
    _admin=Depends(require_admin),
    db: Session = Depends(get_db),
):

    try:

        categoria = update_categoria_service(
            db,
            categoria_id,
            categoria_data,
        )

    except ValueError as e:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    if categoria is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoría no encontrada.",
        )

    return categoria

@router.delete(
    "/{categoria_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_categoria(
    categoria_id: int,
    _admin=Depends(require_admin),
    db: Session = Depends(get_db),
):
    try:
        eliminado = delete_categoria_service(db, categoria_id)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    if not eliminado:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoría no encontrada.",
        )
