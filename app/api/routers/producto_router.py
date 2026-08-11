from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.schemas.producto_schemas import (
    ProductoCreate,
    ProductoDetalleResponse,
    ProductoListadoResponse,
    ProductoResponse,
    ProductoUpdate,
)

from app.services.producto_service import (
    create_producto_service,
    delete_producto_service,
    get_producto_by_slug_service,
    get_producto_service,
    get_productos_por_categoria_service,
    get_productos_por_marca_service,
    get_productos_service,
    update_producto_service,
)


router = APIRouter(
    prefix="/api/productos",
    tags=["Productos"],
)


# =========================================================
# CREAR PRODUCTO
# =========================================================

@router.post(
    "/",
    response_model=ProductoResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_producto(
    producto_data: ProductoCreate,
    db: Session = Depends(get_db),
):
    try:
        return create_producto_service(
            db,
            producto_data,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


# =========================================================
# LISTAR PRODUCTOS
# =========================================================

@router.get(
    "/",
    response_model=ProductoListadoResponse,
)
def get_productos(
    buscar: str | None = None,
    categoria_id: int | None = None,
    marca_id: int | None = None,
    destacado: bool | None = None,
    solo_activos: bool = True,
    page: int = 1,
    limit: int = 20,
    orden: str = "nombre_asc",
    db: Session = Depends(get_db),
):
    if page < 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La página debe ser mayor a 0.",
        )

    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El límite debe estar entre 1 y 100.",
        )

    return get_productos_service(
        db=db,
        buscar=buscar,
        categoria_id=categoria_id,
        marca_id=marca_id,
        destacado=destacado,
        solo_activos=solo_activos,
        page=page,
        limit=limit,
        orden=orden,
    )


# =========================================================
# PRODUCTOS POR CATEGORIA
# =========================================================

@router.get(
    "/categoria/{categoria_id}",
    response_model=list[ProductoResponse],
)
def get_productos_por_categoria(
    categoria_id: int,
    db: Session = Depends(get_db),
):
    try:
        return get_productos_por_categoria_service(
            db,
            categoria_id,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


# =========================================================
# PRODUCTOS POR MARCA
# =========================================================

@router.get(
    "/marca/{marca_id}",
    response_model=list[ProductoResponse],
)
def get_productos_por_marca(
    marca_id: int,
    db: Session = Depends(get_db),
):
    try:
        return get_productos_por_marca_service(
            db,
            marca_id,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


# =========================================================
# PRODUCTO POR ID
# =========================================================

@router.get(
    "/{producto_id}",
    response_model=ProductoDetalleResponse,
)
def get_producto(
    producto_id: int,
    db: Session = Depends(get_db),
):
    producto = get_producto_service(
        db,
        producto_id,
    )

    if producto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado.",
        )

    return producto


# =========================================================
# ACTUALIZAR PRODUCTO
# =========================================================

@router.put(
    "/{producto_id}",
    response_model=ProductoResponse,
)
def update_producto(
    producto_id: int,
    producto_data: ProductoUpdate,
    db: Session = Depends(get_db),
):
    try:
        producto = update_producto_service(
            db,
            producto_id,
            producto_data,
        )

        if producto is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Producto no encontrado.",
            )

        return producto

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


# =========================================================
# ELIMINAR PRODUCTO
# =========================================================

@router.delete(
    "/{producto_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_producto(
    producto_id: int,
    db: Session = Depends(get_db),
):
    eliminado = delete_producto_service(
        db,
        producto_id,
    )

    if not eliminado:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado.",
        )


# =========================================================
# PRODUCTO POR SLUG
# =========================================================

@router.get(
    "/slug/{slug}",
    response_model=ProductoDetalleResponse,
)
def get_producto_por_slug(
    slug: str,
    db: Session = Depends(get_db),
):
    producto = get_producto_by_slug_service(
        db,
        slug,
    )

    if producto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado.",
        )

    return producto