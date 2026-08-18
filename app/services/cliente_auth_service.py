from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import create_cliente_access_token
from app.models.cliente import Cliente
from app.services.google_auth_service import verificar_credencial_google


def perfil_completo(cliente: Cliente) -> bool:
    return bool(
        cliente.nombre
        and cliente.nombre.strip()
        and cliente.empresa
        and cliente.empresa.strip()
        and cliente.email
        and cliente.telefono
        and cliente.telefono.strip()
    )


def login_cliente_con_google(db: Session, credential: str) -> tuple[str, Cliente]:
    google_data = verificar_credencial_google(credential)
    google_id = google_data.get("sub")
    email = google_data.get("email")
    foto = google_data.get("picture")

    if not google_id or not email:
        raise ValueError("Credenciales de Google inválidas.")

    if email.lower() == settings.ADMIN_GOOGLE_EMAIL.lower():
        raise ValueError("Esta cuenta es administradora. Ingresá desde /admin/login.")

    cliente = db.query(Cliente).filter(Cliente.google_id == google_id).first()
    if cliente is None:
        cliente = db.query(Cliente).filter(Cliente.email == email.lower()).first()

    if cliente is None:
        cliente = Cliente(google_id=google_id, email=email.lower(), foto=foto, activo=True)
        db.add(cliente)
    else:
        cliente.google_id = google_id
        cliente.email = email.lower()
        cliente.foto = foto

    db.commit()
    db.refresh(cliente)

    if not cliente.activo:
        raise ValueError("Esta cuenta está desactivada.")

    return create_cliente_access_token(cliente.id), cliente


def actualizar_perfil_cliente(
    db: Session,
    cliente: Cliente,
    nombre: str,
    empresa: str,
    telefono: str,
) -> Cliente:
    cliente.nombre = nombre.strip()
    cliente.empresa = empresa.strip()
    cliente.telefono = telefono.strip()
    db.commit()
    db.refresh(cliente)
    return cliente
