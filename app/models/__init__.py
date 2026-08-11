from app.models.categoria import Categoria
from app.models.marca import Marca
from app.models.producto import Producto
from app.models.imagen_producto import ImagenProducto
from app.models.especificacion_producto import (
    EspecificacionProducto,
)
from app.models.consulta import Consulta
from app.models.admin import Admin


__all__ = [
    "Categoria",
    "Marca",
    "Producto",
    "ImagenProducto",
    "EspecificacionProducto",
    "Consulta",
    "Admin",
]