from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session
from pathlib import Path
from uuid import uuid4

from app.database.session import get_db
from app.schemas.imagen_producto_schemas import (
    ImagenProductoCreate,
    ImagenProductoResponse,
    ImagenProductoUpdate,
)
from app.services.imagen_producto_service import (
    create_imagen_producto_service,
    delete_imagen_producto_service,
    get_imagen_producto_service,
    get_imagenes_producto_service,
    update_imagen_producto_service,
)


router = APIRouter(
    prefix="/api/imagenes-productos",
    tags=["Imágenes de productos"],
)


@router.post(
    "/",
    response_model=ImagenProductoResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_imagen_producto(
    imagen_data: ImagenProductoCreate,
    db: Session = Depends(get_db),
):
    try:
        return create_imagen_producto_service(
            db,
            imagen_data,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )

@router.post(
    "/upload",
    response_model=ImagenProductoResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_imagen_producto(
    producto_id: int = Form(...),
    orden: int = Form(0),
    principal: bool = Form(False),
    archivo: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not archivo.content_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El archivo no tiene un tipo válido.",
        )

    tipos_permitidos = {
        "image/jpeg",
        "image/png",
        "image/webp",
    }

    if archivo.content_type not in tipos_permitidos:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Solo se permiten imágenes JPG, PNG o WEBP.",
        )

    extension = Path(archivo.filename or "").suffix.lower()

    if extension not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Extensión de imagen no válida.",
        )

    nombre_archivo = f"{uuid4()}{extension}"

    carpeta = Path("uploads/productos")
    carpeta.mkdir(
        parents=True,
        exist_ok=True,
    )

    ruta_archivo = carpeta / nombre_archivo

    contenido = await archivo.read()

    with open(ruta_archivo, "wb") as buffer:
        buffer.write(contenido)

    imagen_data = ImagenProductoCreate(
        producto_id=producto_id,
        url=f"/uploads/productos/{nombre_archivo}",
        orden=orden,
        principal=principal,
    )

    try:
        return create_imagen_producto_service(
            db,
            imagen_data,
        )

    except ValueError as e:
        ruta_archivo.unlink(
            missing_ok=True,
        )

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.get(
    "/producto/{producto_id}",
    response_model=list[ImagenProductoResponse],
)
def get_imagenes_producto(
    producto_id: int,
    db: Session = Depends(get_db),
):
    try:
        return get_imagenes_producto_service(
            db,
            producto_id,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.get(
    "/{imagen_id}",
    response_model=ImagenProductoResponse,
)
def get_imagen_producto(
    imagen_id: int,
    db: Session = Depends(get_db),
):
    imagen = get_imagen_producto_service(
        db,
        imagen_id,
    )

    if imagen is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Imagen no encontrada.",
        )

    return imagen


@router.put(
    "/{imagen_id}",
    response_model=ImagenProductoResponse,
)
def update_imagen_producto(
    imagen_id: int,
    imagen_data: ImagenProductoUpdate,
    db: Session = Depends(get_db),
):
    imagen = update_imagen_producto_service(
        db,
        imagen_id,
        imagen_data,
    )

    if imagen is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Imagen no encontrada.",
        )

    return imagen


@router.delete(
    "/{imagen_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_imagen_producto(
    imagen_id: int,
    db: Session = Depends(get_db),
):
    eliminado = delete_imagen_producto_service(
        db,
        imagen_id,
    )

    if not eliminado:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Imagen no encontrada.",
        )