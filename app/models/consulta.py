from datetime import datetime
from enum import Enum

from sqlalchemy import (
    DateTime,
    Enum as SQLEnum,
    ForeignKey,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class EstadoConsulta(str, Enum):
    PENDIENTE = "PENDIENTE"
    CONTACTADO = "CONTACTADO"
    CERRADO = "CERRADO"


class Consulta(Base):
    __tablename__ = "consultas"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    producto_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "productos.id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    nombre: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    telefono: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    email: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    mensaje: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    estado: Mapped[EstadoConsulta] = mapped_column(
        SQLEnum(
            EstadoConsulta,
            name="estadoconsulta",
        ),
        nullable=False,
        default=EstadoConsulta.PENDIENTE,
        server_default=EstadoConsulta.PENDIENTE.value,
    )

    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    producto: Mapped["Producto | None"] = relationship(
        back_populates="consultas",
    )