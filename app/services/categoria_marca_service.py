from sqlalchemy.orm import Session

from app.models.marca import Marca

from app.repositories.categoria_marca_repository import (
    get_marcas_por_categoria,
)


def get_marcas_por_categoria_service(
    db: Session,
    categoria_id: int,
) -> list[Marca]:

    return get_marcas_por_categoria(
        db,
        categoria_id,
    )