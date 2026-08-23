from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class ActualizacionPrecio(Base):
    __tablename__ = "actualizaciones_precios"

    id: Mapped[int] = mapped_column(primary_key=True)
    porcentaje: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    solo_activos: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    productos_actualizados: Mapped[int] = mapped_column(Integer, nullable=False)
    admin_id: Mapped[int] = mapped_column(ForeignKey("admins.id", ondelete="RESTRICT"), nullable=False)
    detalles_guardados: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    deshecha_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    deshecha_por_admin_id: Mapped[int | None] = mapped_column(
        ForeignKey("admins.id", ondelete="RESTRICT"), nullable=True
    )
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class DetalleActualizacionPrecio(Base):
    __tablename__ = "detalles_actualizaciones_precios"
    __table_args__ = (UniqueConstraint("actualizacion_id", "producto_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    actualizacion_id: Mapped[int] = mapped_column(
        ForeignKey("actualizaciones_precios.id", ondelete="CASCADE"), nullable=False, index=True
    )
    producto_id: Mapped[int] = mapped_column(
        ForeignKey("productos.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    precio_anterior: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
