"""Genera códigos correlativos por categoría principal.

Uso:
    .venv/bin/python -m app.scripts.recodificar_productos_por_categoria --apply
"""

import argparse
import re
import unicodedata
from collections import defaultdict

from app.database.session import SessionLocal
from app.models.categoria import Categoria
from app.models.producto import Producto


PREFIJOS_ESPECIALES = {
    "ELECTROVALVULAS Y VALVULAS": "ELV",
    "ELECTROVENTILADORES": "EVE",
}


def obtener_prefijo(nombre_categoria: str) -> str:
    if nombre_categoria.upper() in PREFIJOS_ESPECIALES:
        return PREFIJOS_ESPECIALES[nombre_categoria.upper()]

    nombre_normalizado = unicodedata.normalize("NFKD", nombre_categoria)
    caracteres = re.findall(r"[A-Z0-9]", nombre_normalizado.upper())
    return "".join(caracteres[:3])


def construir_cambios(db) -> list[tuple[Producto, str]]:
    productos = (
        db.query(Producto)
        .join(Categoria, Producto.categoria_id == Categoria.id)
        .order_by(Categoria.nombre.asc(), Producto.nombre.asc(), Producto.id.asc())
        .all()
    )

    correlativos: dict[str, int] = defaultdict(int)
    cambios: list[tuple[Producto, str]] = []

    for producto in productos:
        prefijo = obtener_prefijo(producto.categoria.nombre)
        correlativos[prefijo] += 1
        cambios.append((producto, f"{prefijo}-{correlativos[prefijo]:04d}"))

    codigos_nuevos = [codigo for _, codigo in cambios]
    if len(codigos_nuevos) != len(set(codigos_nuevos)):
        raise ValueError("La configuración produjo códigos duplicados.")

    return cambios


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Aplica los cambios. Sin esta opción solo muestra el resumen.",
    )
    args = parser.parse_args()

    db = SessionLocal()
    try:
        cambios = construir_cambios(db)
        por_prefijo: dict[str, int] = defaultdict(int)
        for _, codigo in cambios:
            por_prefijo[codigo.split("-", maxsplit=1)[0]] += 1

        print(f"Productos a recodificar: {len(cambios)}")
        print(" | ".join(f"{prefijo}: {cantidad}" for prefijo, cantidad in sorted(por_prefijo.items())))

        if not args.apply:
            print("Vista previa completada. Ejecutá con --apply para confirmar.")
            return

        # Se liberan todos los códigos actuales antes de asignar los nuevos,
        # evitando conflictos con la restricción UNIQUE de la base de datos.
        for producto, _ in cambios:
            producto.codigo = f"__RECODIFICANDO__{producto.id}"
        db.flush()

        for producto, codigo_nuevo in cambios:
            producto.codigo = codigo_nuevo
        db.commit()

        print("Recodificación aplicada correctamente.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
