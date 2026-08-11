from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models.admin import Admin


GOOGLE_ID = "TU_GOOGLE_ID"
EMAIL = "tu_email@gmail.com"
NOMBRE = "Emiliano"


def crear_admin():
    db: Session = SessionLocal()

    try:
        admin_existente = (
            db.query(Admin)
            .filter(Admin.google_id == GOOGLE_ID)
            .first()
        )

        if admin_existente:
            print("El administrador ya existe.")
            return

        admin = Admin(
            google_id=GOOGLE_ID,
            email=EMAIL,
            nombre=NOMBRE,
            activo=True,
            creado_en=datetime.now(timezone.utc),
            actualizado_en=datetime.now(timezone.utc),
        )

        db.add(admin)
        db.commit()
        db.refresh(admin)

        print(f"Administrador creado. ID: {admin.id}")

    finally:
        db.close()


if __name__ == "__main__":
    crear_admin()