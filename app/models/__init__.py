from app.models.categoria import Categoria
from app.models.marca import Marca
from app.models.producto import Producto
from app.models.imagen_producto import ImagenProducto
from app.models.especificacion_producto import (
    EspecificacionProducto,
)
from app.models.consulta import Consulta
from app.models.admin import Admin
from app.models.cliente import Cliente
from app.models.categoria_marca import CategoriaMarca
from app.models.actualizacion_precio import ActualizacionPrecio, DetalleActualizacionPrecio


__all__ = [
    "Categoria",
    "Marca",
    "Producto",
    "ImagenProducto",
    "EspecificacionProducto",
    "Consulta",
    "Admin",
    "Cliente",
    "CategoriaMarca",
    "ActualizacionPrecio",
    "DetalleActualizacionPrecio",
]
