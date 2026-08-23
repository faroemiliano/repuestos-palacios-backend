from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.imagen_producto import ImagenProducto
    from app.models.especificacion_producto import EspecificacionProducto
    from app.models.consulta import Consulta


class Producto(Base):
    __tablename__ = "productos"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    nombre: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        index=True,
    )

    slug: Mapped[str] = mapped_column(
        String(220),
        nullable=False,
        unique=True,
        index=True,
    )

    codigo: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
        index=True,
    )

    descripcion: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    equivalencias: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    precio: Mapped[Decimal | None] = mapped_column(
        Numeric(14, 2),
        nullable=True,
    )

    categoria_id: Mapped[int] = mapped_column(
        ForeignKey(
            "categorias.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    tipo_id: Mapped[int] = mapped_column(
        ForeignKey(
            "categorias.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    linea_id: Mapped[int | None] = mapped_column(
        ForeignKey("categorias.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )

    marca_id: Mapped[int] = mapped_column(
        ForeignKey(
            "marcas.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    activo: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    destacado: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false",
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

    categoria: Mapped["Categoria"] = relationship(
        "Categoria",
        foreign_keys=[categoria_id],
        back_populates="productos",
    )

    tipo: Mapped["Categoria"] = relationship(
        "Categoria",
        foreign_keys=[tipo_id],
    )

    linea: Mapped["Categoria | None"] = relationship(
        "Categoria",
        foreign_keys=[linea_id],
    )
   

    marca: Mapped["Marca"] = relationship(
        back_populates="productos",
    )

    imagenes: Mapped[list["ImagenProducto"]] = relationship(
        back_populates="producto",
        cascade="all, delete-orphan",
        order_by="ImagenProducto.orden",
    )

    especificaciones: Mapped[
        list["EspecificacionProducto"]
    ] = relationship(
        back_populates="producto",
        cascade="all, delete-orphan",
        order_by="EspecificacionProducto.orden",
    )

    consultas: Mapped[list["Consulta"]] = relationship(
        back_populates="producto",
    )
