"""Reasigna categoría y tipo según el catálogo de origen.

Ejecutar con: python -m app.scripts.reorganizar_filtros_catalogo
"""

import json
from pathlib import Path

from slugify import slugify
from sqlalchemy import select

from app.database.session import SessionLocal
from app.models.categoria import Categoria
from app.models.producto import Producto


ARCHIVO_CATALOGO = Path("data/productos/catalogo_completo.json")

# Las familias que toman el texto anterior al separador como tipo.
PREFIJOS_ARRANQUES = {
    "ARRANQUES COMPLETOS",
    "CAMPOS DE ARRANQUE",
    "ESCOBILLAS DE ARRANQUE",
    "HORQUILLAS",
    "IMPULSORES Y REDUCTORES",
    "INDUCIDOS",
    "PORTAESCOBILLAS DE ARRANQUE",
    "SOLENOIDES",
    "TAPAS DE ARRANQUE",
    "DESPIECE DE ARRANQUES",
}

FAMILIAS_POR_SUFIX = {
    "LAMPARAS Y LEDS": "lamparas-y-leds",
    "INSTRUMENTAL": "instrumental",
    "RODAMIENTOS Y RETENES": "rodamientos-y-retenes",
    "RELES, DESTELLADORES, TEMPORIZADORES": "reles-destelladores-temporizadores",
    "FAROS Y LENTES": "faros-y-lentes",
    "LLAVES, CONTACTORES, PALANCAS": "llaves-contactores-palancas",
    "INTERRUPTORES STOP, TEMP Y OTROS": "interruptores-stop-temp-y-otros",
    "TERMINALES DE INSTALACION Y BATERIA": "terminales-de-instalacion-y-bateria",
    "OTROS ACCESORIOS": "mas-repuestos",
}

TIPOS_ENCENDIDO = {
    "ENCENDIDO - BOMBAS DE COMB. Y FLOTANTES": "bombas-de-comb-y-flotantes",
    "BOBINAS DE IGNICION": "bobinas-de-ignicion",
    "BUJIAS DE ENCENDIDO": "bujias-de-encendido",
    "CABLES DE BUJIAS": "cables-de-bujias",
    "INYECTORES": "inyectores",
    "MODULOS DE ENCENDIDO": "modulos-de-encendido",
    "MOTORES PASO A PASO": "motores-paso-a-paso",
    "SENSOR RPM, MAP, MAF, MARIPOSA": "sensor-rpm-map-maf-mariposa",
    "SONDAS LAMBDA": "sondas-lambda",
    "VALVULAS DE MARCHA LENTA": "valvulas-de-marcha-lenta",
}

SLUGS_TIPO_EQUIVALENTES = {
    "rigido-de-bolas": "rigidos-de-bolas",
    "rodillos-o-agujas": "rodillos-y-agujas",
    "universales": "universal",
}


def categoria_y_tipo(categoria_origen: str) -> tuple[str, str] | None:
    categoria_origen = categoria_origen.strip().upper().replace(" -", " - ")
    categoria_origen = " ".join(categoria_origen.split())

    if categoria_origen in TIPOS_ENCENDIDO:
        return "encendido", TIPOS_ENCENDIDO[categoria_origen]

    if categoria_origen == "ESPEJOS":
        return "mas-repuestos", "espejos"

    prefijo, separador, sufijo = categoria_origen.partition(" - ")

    if prefijo in PREFIJOS_ARRANQUES:
        return "arranques", slugify(prefijo)

    if prefijo in FAMILIAS_POR_SUFIX and separador:
        slug_tipo = slugify(sufijo)
        return (
            FAMILIAS_POR_SUFIX[prefijo],
            SLUGS_TIPO_EQUIVALENTES.get(slug_tipo, slug_tipo),
        )

    return None


def reorganizar_filtros_catalogo() -> None:
    with ARCHIVO_CATALOGO.open(encoding="utf-8") as archivo:
        productos_origen = json.load(archivo)

    db = SessionLocal()

    try:
        categorias = {
            categoria.slug: categoria
            for categoria in db.scalars(select(Categoria)).all()
        }
        actualizados = 0
        sin_tipo = []

        for producto_origen in productos_origen:
            destino = categoria_y_tipo(producto_origen.get("categoria", ""))

            if destino is None:
                continue

            slug_categoria, slug_tipo = destino
            categoria = categorias.get(slug_categoria)
            tipo = categorias.get(slug_tipo)

            if categoria is None or tipo is None:
                sin_tipo.append((producto_origen["categoria"], slug_tipo))
                continue

            producto = db.scalar(
                select(Producto).where(
                    Producto.codigo == producto_origen["codigo"]
                )
            )

            if producto is None:
                raise ValueError(
                    f"Producto no encontrado: {producto_origen['codigo']}"
                )

            tipo.categoria_padre_id = categoria.id
            producto.categoria_id = categoria.id
            producto.tipo_id = tipo.id
            actualizados += 1

        if sin_tipo:
            ejemplos = ", ".join(
                f"{origen} ({slug})" for origen, slug in sin_tipo[:5]
            )
            raise ValueError(f"No se encontraron tipos: {ejemplos}")

        db.commit()
        print(f"Productos reorganizados: {actualizados}")

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    reorganizar_filtros_catalogo()
