"""Restaura los códigos originales desde el catálogo fuente.

No modifica nombres, precios, categorías, tipos, líneas ni slugs.
"""

import json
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
        cambios: list[tuple[Producto, str]] = []

        for producto in productos:
            fuente = por_slug.get(producto.slug)
            if fuente is None:
                coincidencias = por_descripcion.get(producto.descripcion or "", [])
                if len(coincidencias) != 1:
                    raise ValueError(
                        f"No se pudo identificar el código original del producto {producto.id}."
                    )
                fuente = coincidencias[0]
            cambios.append((producto, fuente["codigo"]))

        codigos = [codigo for _, codigo in cambios]
        if len(codigos) != len(set(codigos)):
            raise ValueError("El catálogo fuente contiene códigos duplicados.")

        # Libera la restricción UNIQUE antes de reasignar los códigos originales.
        for producto, _ in cambios:
            producto.codigo = f"__RESTAURANDO__{producto.id}"
        db.flush()

        for producto, codigo_original in cambios:
            producto.codigo = codigo_original
        db.commit()
        print(f"Códigos restaurados: {len(cambios)}")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
