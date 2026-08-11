from google.oauth2 import id_token
from google.auth.transport import requests
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import create_access_token
from app.models.admin import Admin


def login_with_google(
    db: Session,
    credential: str,
) -> str:

    google_data = id_token.verify_oauth2_token(
        credential,
        requests.Request(),
        settings.GOOGLE_CLIENT_ID,
    )

    google_id = google_data.get("sub")
    email = google_data.get("email")
    nombre = google_data.get("name")
    foto = google_data.get("picture")

    if not google_id or not email:
        raise ValueError("Credenciales de Google inválidas.")

    if email.lower() != settings.ADMIN_GOOGLE_EMAIL.lower():
        raise ValueError("Esta cuenta no está autorizada.")

    admin = (
        db.query(Admin)
        .filter(Admin.google_id == google_id)
        .first()
    )

    if admin is None:
        admin = Admin(
            google_id=google_id,
            email=email,
            nombre=nombre or email,
            foto=foto,
            activo=True,
        )

        db.add(admin)
        db.commit()
        db.refresh(admin)

    if not admin.activo:
        raise ValueError("El administrador está desactivado.")

    return create_access_token(admin.id)