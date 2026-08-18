import json
import re
from pathlib import Path

from sqlalchemy import select

from app.database.session import SessionLocal
from app.models.producto import Producto
from app.models.categoria import Categoria


ARCHIVO = Path("data/productos/catalogo_completo.json")

MODO_PRUEBA = False


# ============================================================
# UTILIDADES
# ============================================================

def normalizar_texto(valor: str | None) -> str:
    if not valor:
        return ""

    return " ".join(valor.strip().split())


def generar_slug(texto: str) -> str:
    texto = normalizar_texto(texto).lower()

    texto = re.sub(
        r"[^a-z0-9áéíóúüñ]+",
        "-",
        texto,
    )

    return texto.strip("-")


def separar_categoria_tipo(valor: str):
    """
    Ejemplo:

        ALTERNADORES COMPLETOS - BOSCH

    devuelve:

        categoria = ALTERNADORES
        tipo = ALTERNADORES COMPLETOS

    """

    valor = normalizar_texto(valor)

    if " - " not in valor:
        return valor, valor

    primera_parte, segunda_parte = valor.split(
        " - ",
        1,
    )

    primera_parte = normalizar_texto(primera_parte)
    segunda_parte = normalizar_texto(segunda_parte)

    # --------------------------------------------------------
    # CASO:
    #
    # ALTERNADORES COMPLETOS - BOSCH
    #
    # categoria -> ALTERNADORES
    # tipo      -> ALTERNADORES COMPLETOS
    # --------------------------------------------------------

    palabras = primera_parte.split()

    if len(palabras) >= 2:
        categoria = primera_parte

        # Eliminamos COMPLETOS, COMPLETAS, etc.
        tipo = primera_parte

        palabras_categoria = palabras[:-1]

        if palabras[-1].upper() in {
            "COMPLETOS",
            "COMPLETAS",
        }:
            categoria = " ".join(palabras_categoria)

        return categoria, tipo

    return primera_parte, primera_parte


# ============================================================
# CATEGORÍA
# ============================================================

def obtener_categoria(
    db,
    nombre: str,
    cache: dict[str, Categoria],
):
    nombre = normalizar_texto(nombre)
    slug = generar_slug(nombre)

    if slug in cache:
        return cache[slug]

    categoria = db.scalar(
        select(Categoria).where(
            Categoria.slug == slug
        )
    )

    if categoria is None:

        categoria = Categoria(
            nombre=nombre,
            slug=slug,
            activo=True,
        )

        db.add(categoria)
        db.flush()

        print(f"  + Categoría: {nombre}")

    cache[slug] = categoria

    return categoria


# ============================================================
# TIPO
# ============================================================

def obtener_tipo(
    db,
    nombre: str,
    categoria: Categoria,
    cache: dict[str, Categoria],
):
    nombre = normalizar_texto(nombre)
    slug = generar_slug(nombre)

    cache_key = f"{categoria.id}:{slug}"

    if cache_key in cache:
        return cache[cache_key]

    tipo = db.scalar(
        select(Categoria).where(
            Categoria.slug == slug
        )
    )

    if tipo is None:

        tipo = Categoria(
            nombre=nombre,
            slug=slug,
            categoria_padre_id=categoria.id,
            activo=True,
        )

        db.add(tipo)
        db.flush()

        print(
            f"  + Tipo: {nombre}"
            f" → categoría: {categoria.nombre}"
        )

    cache[cache_key] = tipo

    return tipo


# ============================================================
# CARGAR JSON
# ============================================================

def cargar_catalogo():

    if not ARCHIVO.exists():
        raise FileNotFoundError(
            f"No se encontró: {ARCHIVO}"
        )

    with ARCHIVO.open(
        "r",
        encoding="utf-8",
    ) as archivo:

        datos = json.load(archivo)

    if not isinstance(datos, list):
        raise ValueError(
            "El catálogo debe ser una lista."
        )

    return datos


# ============================================================
# REORGANIZAR
# ============================================================

def reorganizar_catalogo():

    productos_json = cargar_catalogo()

    print()
    print("=" * 70)
    print("REORGANIZACIÓN DEL CATÁLOGO")
    print("=" * 70)
    print(
        f"Productos encontrados: "
        f"{len(productos_json)}"
    )
    print(
        f"Modo prueba: "
        f"{MODO_PRUEBA}"
    )
    print("=" * 70)

    db = SessionLocal()

    categorias_cache = {}
    tipos_cache = {}

    actualizados = 0
    errores = 0

    try:

        for posicion, producto_json in enumerate(
            productos_json,
            start=1,
        ):

            try:

                codigo = normalizar_texto(
                    producto_json.get("codigo")
                )

                categoria_original = normalizar_texto(
                    producto_json.get("categoria")
                )

                if not codigo:
                    errores += 1
                    continue

                if not categoria_original:
                    errores += 1
                    continue

                # ------------------------------------------------
                # BUSCAR PRODUCTO
                # ------------------------------------------------

                producto = db.scalar(
                    select(Producto).where(
                        Producto.codigo == codigo
                    )
                )

                if producto is None:

                    print(
                        f"[{posicion}] "
                        f"Producto no encontrado: "
                        f"{codigo}"
                    )

                    errores += 1
                    continue

                # ------------------------------------------------
                # SEPARAR CATEGORÍA / TIPO
                # ------------------------------------------------

                nombre_categoria, nombre_tipo = (
                    separar_categoria_tipo(
                        categoria_original
                    )
                )

                # ------------------------------------------------
                # CATEGORÍA
                # ------------------------------------------------

                categoria = obtener_categoria(
                    db,
                    nombre_categoria,
                    categorias_cache,
                )

                # ------------------------------------------------
                # TIPO
                # ------------------------------------------------

                tipo = obtener_tipo(
                    db,
                    nombre_tipo,
                    categoria,
                    tipos_cache,
                )

                # ------------------------------------------------
                # ACTUALIZAR PRODUCTO
                # ------------------------------------------------

                producto.categoria_id = categoria.id
                producto.tipo_id = tipo.id

                actualizados += 1

                if (
                    actualizados <= 20
                    or actualizados % 500 == 0
                ):

                    print(
                        f"[{posicion}/"
                        f"{len(productos_json)}] "
                        f"{codigo} | "
                        f"{categoria.nombre} | "
                        f"{tipo.nombre}"
                    )

            except Exception as error:

                errores += 1

                print(
                    f"[{posicion}] ERROR: "
                    f"{error}"
                )

        # ========================================================
        # RESULTADO
        # ========================================================

        print()
        print("=" * 70)
        print("RESULTADO")
        print("=" * 70)
        print(
            f"Productos reorganizados: {actualizados}"
        )
        print(
            f"Errores:                 {errores}"
        )
        print("=" * 70)

        # ========================================================
        # COMMIT / ROLLBACK
        # ========================================================

        if MODO_PRUEBA:

            print()
            print("⚠️ MODO PRUEBA")
            print(
                "No se guardaron cambios."
            )

            db.rollback()

        else:

            db.commit()

            print()
            print(
                "✅ REORGANIZACIÓN CONFIRMADA."
            )

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    reorganizar_catalogo()