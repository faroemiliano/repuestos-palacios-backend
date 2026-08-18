from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base

from typing import TYPE_CHECKING

from sqlalchemy.orm import relationship

if TYPE_CHECKING:
    from app.models.producto import Producto
    from app.models.marca import Marca

class Categoria(Base):
    __tablename__ = "categorias"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    nombre: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
        index=True,
    )

    slug: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
        unique=True,
        index=True,
    )

    descripcion: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    imagen: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    activo: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    categoria_padre_id: Mapped[int | None] = mapped_column(
        ForeignKey("categorias.id"),
        nullable=True,
        index=True,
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

    categoria_padre: Mapped["Categoria | None"] = relationship(
        "Categoria",
        remote_side="Categoria.id",
        back_populates="subcategorias",
    )

    subcategorias: Mapped[list["Categoria"]] = relationship(
        "Categoria",
        back_populates="categoria_padre",
    )

    productos: Mapped[list["Producto"]] = relationship(
        "Producto",
        foreign_keys="Producto.categoria_id",
        back_populates="categoria",
    )

    marcas: Mapped[list["Marca"]] = relationship(
        secondary="categoria_marca",
        back_populates="categorias",
    )