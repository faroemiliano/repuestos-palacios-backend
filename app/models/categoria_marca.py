from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class CategoriaMarca(Base):
    __tablename__ = "categoria_marca"

    categoria_id: Mapped[int] = mapped_column(
        ForeignKey(
            "categorias.id",
            ondelete="CASCADE",
        ),
        primary_key=True,
    )

    marca_id: Mapped[int] = mapped_column(
        ForeignKey(
            "marcas.id",
            ondelete="CASCADE",
        ),
        primary_key=True,
    )