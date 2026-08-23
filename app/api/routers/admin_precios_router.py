from datetime import datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, insert, literal, select, text, update
from sqlalchemy.orm import Session

from app.api.dependencies import require_admin
from app.database.session import get_db
from app.models.actualizacion_precio import ActualizacionPrecio, DetalleActualizacionPrecio
from app.models.admin import Admin
from app.models.producto import Producto
from app.schemas.actualizacion_precio_schemas import (
    ActualizacionPrecioResponse,
    AumentoPrecioRequest,
    AumentoPrecioResponse,
    DeshacerAumentoResponse,
)

router = APIRouter(prefix="/api/productos/precios", tags=["Precios administración"])


@router.post("/aumento", response_model=AumentoPrecioResponse)
def aplicar_aumento(
    data: AumentoPrecioRequest,
    admin: Admin = Depends(require_admin),
    db: Session = Depends(get_db),
):
    factor = Decimal("1") + (data.porcentaje / Decimal("100"))
    condicion = Producto.precio.is_not(None)
    if data.solo_activos:
        condicion = condicion & Producto.activo.is_(True)

    actualizacion = ActualizacionPrecio(
        porcentaje=data.porcentaje,
        solo_activos=data.solo_activos,
        productos_actualizados=0,
        admin_id=admin.id,
        detalles_guardados=True,
    )
    db.add(actualizacion)
    db.flush()

    db.execute(
        insert(DetalleActualizacionPrecio).from_select(
            ["actualizacion_id", "producto_id", "precio_anterior"],
            select(literal(actualizacion.id), Producto.id, Producto.precio).where(condicion),
        )
    )

    resultado = db.execute(
        update(Producto)
        .where(condicion)
        .values(precio=func.round(Producto.precio * factor, 2))
    )
    productos_actualizados = resultado.rowcount or 0

    actualizacion.productos_actualizados = productos_actualizados
    db.commit()

    return AumentoPrecioResponse(
        productos_actualizados=productos_actualizados,
        porcentaje_aplicado=data.porcentaje,
        solo_activos=data.solo_activos,
    )


@router.get("/historial", response_model=list[ActualizacionPrecioResponse])
def get_historial(
    _admin: Admin = Depends(require_admin),
    db: Session = Depends(get_db),
):
    registros = (
        db.query(ActualizacionPrecio)
        .order_by(ActualizacionPrecio.creado_en.desc())
        .limit(50)
        .all()
    )
    return [
        ActualizacionPrecioResponse(
            id=registro.id,
            porcentaje_aplicado=registro.porcentaje,
            solo_activos=registro.solo_activos,
            productos_actualizados=registro.productos_actualizados,
            admin_id=registro.admin_id,
            creado_en=registro.creado_en,
            detalles_guardados=registro.detalles_guardados,
            deshecha_en=registro.deshecha_en,
        )
        for registro in registros
    ]


@router.post("/historial/{actualizacion_id}/deshacer", response_model=DeshacerAumentoResponse)
def deshacer_aumento(
    actualizacion_id: int,
    admin: Admin = Depends(require_admin),
    db: Session = Depends(get_db),
):
    actualizacion = db.get(ActualizacionPrecio, actualizacion_id)
    if actualizacion is None:
        raise HTTPException(status_code=404, detail="Actualización no encontrada.")
    if not actualizacion.detalles_guardados:
        raise HTTPException(status_code=400, detail="Esta actualización no tiene respaldo para deshacerla.")
    if actualizacion.deshecha_en is not None:
        raise HTTPException(status_code=400, detail="Esta actualización ya fue deshecha.")

    ultima = (
        db.query(ActualizacionPrecio)
        .filter(
            ActualizacionPrecio.detalles_guardados.is_(True),
            ActualizacionPrecio.deshecha_en.is_(None),
        )
        .order_by(ActualizacionPrecio.id.desc())
        .first()
    )
    if ultima is None or ultima.id != actualizacion.id:
        raise HTTPException(
            status_code=400,
            detail="Solo se puede deshacer la última actualización de precios.",
        )

    resultado = db.execute(
        text(
            """
            UPDATE productos AS producto
            SET precio = detalle.precio_anterior
            FROM detalles_actualizaciones_precios AS detalle
            WHERE detalle.actualizacion_id = :actualizacion_id
              AND producto.id = detalle.producto_id
            """
        ),
        {"actualizacion_id": actualizacion.id},
    )
    actualizacion.deshecha_en = datetime.now(timezone.utc)
    actualizacion.deshecha_por_admin_id = admin.id
    db.commit()

    return DeshacerAumentoResponse(
        actualizacion_id=actualizacion.id,
        productos_restaurados=resultado.rowcount or 0,
    )
