from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import require_admin
from app.database.session import get_db
from app.models.admin import Admin
from app.models.cliente import Cliente
from app.schemas.cliente_auth_schemas import ClienteSolicitudResponse
from app.services.cliente_auth_service import (
    get_clientes_registrados,
    get_solicitudes_pendientes,
    perfil_completo,
    responder_solicitud,
)

router = APIRouter(prefix="/api/admin/clientes", tags=["Admin Clientes"])


def _respuesta(cliente: Cliente) -> ClienteSolicitudResponse:
    return ClienteSolicitudResponse(
        id=cliente.id,
        nombre=cliente.nombre,
        empresa=cliente.empresa,
        email=cliente.email,
        telefono=cliente.telefono,
        foto=cliente.foto,
        estado=cliente.estado,
        perfil_completo=perfil_completo(cliente),
        creado_en=cliente.creado_en.isoformat(),
    )


@router.get("/pendientes", response_model=list[ClienteSolicitudResponse])
def listar_pendientes(
    _admin: Admin = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return [_respuesta(cliente) for cliente in get_solicitudes_pendientes(db)]


@router.get("/", response_model=list[ClienteSolicitudResponse])
def listar_clientes(
    _admin: Admin = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return [_respuesta(cliente) for cliente in get_clientes_registrados(db)]


@router.put("/{cliente_id}/aprobar", response_model=ClienteSolicitudResponse)
def aprobar(
    cliente_id: int,
    _admin: Admin = Depends(require_admin),
    db: Session = Depends(get_db),
):
    try:
        cliente = responder_solicitud(db, cliente_id, aprobar=True)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))
    if cliente is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente no encontrado.")
    return _respuesta(cliente)


@router.put("/{cliente_id}/rechazar", response_model=ClienteSolicitudResponse)
def rechazar(
    cliente_id: int,
    _admin: Admin = Depends(require_admin),
    db: Session = Depends(get_db),
):
    try:
        cliente = responder_solicitud(db, cliente_id, aprobar=False)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))
    if cliente is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente no encontrado.")
    return _respuesta(cliente)
