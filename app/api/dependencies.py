from typing import Annotated

from fastapi import Depends, Header
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.database.session import get_db
from app.models.admin import Admin
from app.models.cliente import Cliente
from app.services.cliente_auth_service import ESTADO_APROBADO, perfil_completo


def puede_ver_precios(
    authorization: Annotated[str | None, Header()] = None,
    db: Session = Depends(get_db),
) -> bool:
    if not authorization or not authorization.startswith("Bearer "):
        return False

    payload = decode_access_token(authorization.removeprefix("Bearer ").strip())
    if not payload or not payload.get("sub"):
        return False

    try:
        subject_id = int(payload["sub"])
    except (TypeError, ValueError):
        return False

    if payload.get("type") == "admin":
        admin = db.get(Admin, subject_id)
        return bool(admin and admin.activo)

    if payload.get("type") == "cliente":
        cliente = db.get(Cliente, subject_id)
        return bool(
            cliente
            and cliente.activo
            and cliente.estado == ESTADO_APROBADO
            and perfil_completo(cliente)
        )

    return False


def get_cliente_actual(
    authorization: Annotated[str | None, Header()] = None,
    db: Session = Depends(get_db),
) -> Cliente | None:
    if not authorization or not authorization.startswith("Bearer "):
        return None
    payload = decode_access_token(authorization.removeprefix("Bearer ").strip())
    if not payload or payload.get("type") != "cliente":
        return None
    try:
        cliente = db.get(Cliente, int(payload["sub"]))
    except (KeyError, TypeError, ValueError):
        return None
    return cliente if cliente and cliente.activo else None


def require_admin(
    authorization: Annotated[str | None, Header()] = None,
    db: Session = Depends(get_db),
) -> Admin:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Se requiere acceso administrativo.")

    payload = decode_access_token(authorization.removeprefix("Bearer ").strip())
    if not payload or payload.get("type") != "admin":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Se requiere acceso administrativo.")
    try:
        admin = db.get(Admin, int(payload["sub"]))
    except (KeyError, TypeError, ValueError):
        admin = None
    if not admin or not admin.activo:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Se requiere acceso administrativo.")
    return admin
