from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_cliente_actual
from app.database.session import get_db
from app.models.cliente import Cliente
from app.schemas.cliente_auth_schemas import (
    ClienteGoogleLoginRequest,
    ClientePerfilResponse,
    ClientePerfilUpdate,
    ClienteTokenResponse,
)
from app.services.cliente_auth_service import (
    actualizar_perfil_cliente,
    login_cliente_con_google,
    perfil_completo,
)

router = APIRouter(prefix="/api/clientes", tags=["Clientes"])


def _perfil_response(cliente: Cliente) -> ClientePerfilResponse:
    return ClientePerfilResponse(
        id=cliente.id,
        nombre=cliente.nombre,
        empresa=cliente.empresa,
        email=cliente.email,
        telefono=cliente.telefono,
        foto=cliente.foto,
        estado=cliente.estado,
        perfil_completo=perfil_completo(cliente),
    )


@router.post("/auth/google", response_model=ClienteTokenResponse)
def login_google(data: ClienteGoogleLoginRequest, db: Session = Depends(get_db)):
    try:
        token, cliente = login_cliente_con_google(db, data.credential)
        return ClienteTokenResponse(access_token=token, cliente=_perfil_response(cliente))
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(error))


@router.get("/perfil", response_model=ClientePerfilResponse)
def get_perfil(cliente: Cliente | None = Depends(get_cliente_actual)):
    if cliente is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Iniciá sesión como cliente.")
    return _perfil_response(cliente)


@router.put("/perfil", response_model=ClientePerfilResponse)
def update_perfil(
    data: ClientePerfilUpdate,
    cliente: Cliente | None = Depends(get_cliente_actual),
    db: Session = Depends(get_db),
):
    if cliente is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Iniciá sesión como cliente.")
    return _perfil_response(
        actualizar_perfil_cliente(db, cliente, data.nombre, data.empresa, data.telefono)
    )
