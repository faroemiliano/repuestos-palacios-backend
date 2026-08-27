from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.dependencies import puede_ver_precios, require_admin

from app.schemas.producto_schemas import (
    ProductoCreate,
    ProductoDetalleResponse,
    ProductoListadoResponse,
    ProductoResponse,
    ProductoUpdate,
)
from app.schemas.categoria_schemas import CategoriaResponse
from app.schemas.marca_schemas import MarcaResponse

from app.services.producto_service import (
    create_producto_service,
    delete_producto_service,
    get_producto_by_slug_service,
    get_categorias_con_productos_service,
    get_marcas_por_categoria_y_tipo_service,
    get_lineas_por_categoria_y_tipo_service,
    get_producto_service,
    get_productos_por_categoria_service,
    get_productos_por_marca_service,
    get_tipos_por_categoria_service,
    get_productos_service,
    update_producto_service,
)


router = APIRouter(
    prefix="/api/productos",
    tags=["Productos"],
)


def _ocultar_precio(respuesta, mostrar_precios: bool):
    """Convierte la respuesta antes de enviarla, sin modificar el ORM."""
    if mostrar_precios:
        return respuesta

    if isinstance(respuesta, ProductoListadoResponse):
        for producto in respuesta.items:
            producto.precio = None
    elif isinstance(respuesta, list):
        for producto in respuesta:
            producto.precio = None
    else:
        respuesta.precio = None
    return respuesta


# =========================================================
# OPCIONES PARA FILTROS DEL CATÁLOGO
# =========================================================

@router.get(
    "/filtros/categorias",
    response_model=list[CategoriaResponse],
)
def get_categorias_para_filtros(
    db: Session = Depends(get_db),
):

    return get_categorias_con_productos_service(db)


@router.get(
    "/filtros/categorias/{categoria_id}/tipos",
    response_model=list[CategoriaResponse],
)
def get_tipos_para_filtros(
    categoria_id: int,
    db: Session = Depends(get_db),
):

    return get_tipos_por_categoria_service(
        db,
        categoria_id,
    )


@router.get(
    "/filtros/categorias/{categoria_id}/tipos/{tipo_id}/marcas",
    response_model=list[MarcaResponse],
)
def get_marcas_para_filtros(
    categoria_id: int,
    tipo_id: int,
    db: Session = Depends(get_db),
):

    return get_marcas_por_categoria_y_tipo_service(
        db,
        categoria_id,
        tipo_id,
    )


@router.get(
    "/filtros/categorias/{categoria_id}/tipos/{tipo_id}/lineas",
    response_model=list[CategoriaResponse],
)
def get_lineas_para_filtros(
    categoria_id: int,
    tipo_id: int,
    db: Session = Depends(get_db),
):

    return get_lineas_por_categoria_y_tipo_service(db, categoria_id, tipo_id)


@router.get(
    "/slug/{slug}",
    response_model=ProductoDetalleResponse,
)
def get_producto_por_slug(
    slug: str,
    mostrar_precios: bool = Depends(puede_ver_precios),
    db: Session = Depends(get_db),
):
    producto = get_producto_by_slug_service(db, slug)
    if (
        producto is None
        or not producto.activo
        or not producto.categoria.activo
        or not producto.tipo.activo
        or not producto.marca.activo
        or (producto.linea is not None and not producto.linea.activo)
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado.",
        )
    return _ocultar_precio(ProductoDetalleResponse.model_validate(producto), mostrar_precios)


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
    _admin=Depends(require_admin),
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
    tipo_id: int | None = None,
    marca_id: int | None = None,
    linea_id: int | None = None,
    destacado: bool | None = None,
    solo_activos: bool = True,
    page: int = 1,
    limit: int = 20,
    orden: str = "nombre_asc",
    mostrar_precios: bool = Depends(puede_ver_precios),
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

    respuesta = ProductoListadoResponse.model_validate(get_productos_service(
        db=db,
        buscar=buscar,
        categoria_id=categoria_id,
        tipo_id=tipo_id,
        marca_id=marca_id,
        linea_id=linea_id,
        destacado=destacado,
        solo_activos=solo_activos,
        page=page,
        limit=limit,
        orden=orden,
    ))
    return _ocultar_precio(respuesta, mostrar_precios)


# =========================================================
# PRODUCTOS POR CATEGORIA
# =========================================================

@router.get(
    "/categoria/{categoria_id}",
    response_model=list[ProductoResponse],
)
def get_productos_por_categoria(
    categoria_id: int,
    mostrar_precios: bool = Depends(puede_ver_precios),
    db: Session = Depends(get_db),
):
    try:
        respuesta = [ProductoResponse.model_validate(producto) for producto in get_productos_por_categoria_service(
            db,
            categoria_id,
        )]
        return _ocultar_precio(respuesta, mostrar_precios)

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
    mostrar_precios: bool = Depends(puede_ver_precios),
    db: Session = Depends(get_db),
):
    try:
        respuesta = [ProductoResponse.model_validate(producto) for producto in get_productos_por_marca_service(
            db,
            marca_id,
        )]
        return _ocultar_precio(respuesta, mostrar_precios)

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
    mostrar_precios: bool = Depends(puede_ver_precios),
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

    return _ocultar_precio(ProductoDetalleResponse.model_validate(producto), mostrar_precios)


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
    _admin=Depends(require_admin),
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
    _admin=Depends(require_admin),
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
