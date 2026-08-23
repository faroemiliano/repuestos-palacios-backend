from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class AumentoPrecioRequest(BaseModel):
    porcentaje: Decimal = Field(gt=0, le=1000, decimal_places=2)
    solo_activos: bool = True


class AumentoPrecioResponse(BaseModel):
    productos_actualizados: int
    porcentaje_aplicado: Decimal
    solo_activos: bool


class ActualizacionPrecioResponse(AumentoPrecioResponse):
    id: int
    admin_id: int
    creado_en: datetime
    detalles_guardados: bool
    deshecha_en: datetime | None

    model_config = {"from_attributes": True}


class DeshacerAumentoResponse(BaseModel):
    actualizacion_id: int
    productos_restaurados: int
