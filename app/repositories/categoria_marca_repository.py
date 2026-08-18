from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.categoria_marca import CategoriaMarca
from app.models.marca import Marca


def get_marcas_por_categoria(
    db: Session,
    categoria_id: int,
) -> list[Marca]:

    query = (
        select(Marca)
        .join(
            CategoriaMarca,
            CategoriaMarca.marca_id == Marca.id,
        )
        .where(
            CategoriaMarca.categoria_id == categoria_id,
            Marca.activo.is_(True),
        )
        .order_by(
            Marca.nombre.asc()
        )
    )

    return list(
        db.scalars(query).all()
    )