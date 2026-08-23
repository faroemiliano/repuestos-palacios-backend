"""Restaura los precios originales desde el catálogo fuente.

No modifica códigos, nombres, categorías, tipos, líneas ni imágenes.
"""

import json
from decimal import Decimal
from pathlib import Path

from slugify import slugify

from app.database.session import SessionLocal
from app.models.producto import Producto


RUTA_CATALOGO = Path("data/productos/catalogo_completo.json")


def main() -> None:
    datos = json.loads(RUTA_CATALOGO.read_text(encoding="utf-8"))
    por_slug = {slugify(item["codigo"]): item for item in datos}
    por_descripcion: dict[str, list[dict]] = {}
    for item in datos:
        por_descripcion.setdefault(item["descripcion"], []).append(item)

    db = SessionLocal()
    try:
        productos = db.query(Producto).all()
        restaurados = 0
        for producto in productos:
            fuente = por_slug.get(producto.slug)
            if fuente is None:
                coincidencias = por_descripcion.get(producto.descripcion or "", [])
                if len(coincidencias) != 1:
                    raise ValueError(f"No se pudo identificar el precio original del producto {producto.id}.")
                fuente = coincidencias[0]

            producto.precio = Decimal(str(fuente["precio"]))
            restaurados += 1

        db.commit()
        print(f"Precios restaurados: {restaurados}")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
