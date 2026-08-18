import json
import re
from pathlib import Path

from sqlalchemy import select

from app.database.session import SessionLocal
from app.models.producto import Producto
from app.models.categoria import Categoria
from app.models.marca import Marca
from app.models.imagen_producto import ImagenProducto

ARCHIVO = Path("data/productos/catalogo_completo.json")


# ============================================================
# CONFIGURACIÓN
# ============================================================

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

    texto = re.sub(r"[^a-z0-9áéíóúüñ]+", "-", texto)
    texto = texto.strip("-")

    return texto


def separar_categoria(valor: str):
    """
    Ejemplo:

        ALTERNADORES COMPLETOS - BOSCH

    devuelve:

        categoria = ALTERNADORES COMPLETOS
        marca = BOSCH
    """

    valor = normalizar_texto(valor)

    # Solamente consideramos separador un guion
    # rodeado por espacios.
    partes = re.split(r"\s+-\s+", valor, maxsplit=1)

    if len(partes) == 2:
        categoria = partes[0].strip()
        marca = partes[1].strip()

        return categoria, marca

    return valor, None


# ============================================================
# CARGAR JSON
# ============================================================

def cargar_catalogo():

    if not ARCHIVO.exists():
        raise FileNotFoundError(
            f"No se encontró el catálogo: {ARCHIVO}"
        )

    with ARCHIVO.open("r", encoding="utf-8") as archivo:
        datos = json.load(archivo)

    if not isinstance(datos, list):
        raise ValueError(
            "El catálogo debe contener una lista de productos."
        )

    return datos


# ============================================================
# BUSCAR / CREAR CATEGORÍA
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
# BUSCAR / CREAR MARCA
# ============================================================

def obtener_marca(
    db,
    nombre: str,
    cache: dict[str, Marca],
):
    nombre = normalizar_texto(nombre)
    slug = generar_slug(nombre)

    if slug in cache:
        return cache[slug]

    marca = db.scalar(
        select(Marca).where(
            Marca.slug == slug
        )
    )

    if marca is None:

        marca = Marca(
            nombre=nombre,
            slug=slug,
            activo=True,
        )

        db.add(marca)
        db.flush()

        print(f"  + Marca: {nombre}")

    cache[slug] = marca

    return marca

# ============================================================
# ANALIZAR PRODUCTO
# ============================================================

def transformar_producto(producto):

    codigo = normalizar_texto(
        producto.get("codigo")
    )

    nombre = normalizar_texto(
        producto.get("nombre")
    )

    marca = normalizar_texto(
        producto.get("marca")
    )

    categoria = normalizar_texto(
        producto.get("categoria")
    )

    descripcion = normalizar_texto(
        producto.get("descripcion")
    )

    return {
        "codigo": codigo,
        "nombre": nombre,
        "descripcion": descripcion,
        "categoria": categoria,
        "marca": marca,
        "imagen_url": normalizar_texto(
        producto.get("imagen_url")
    ),
    }


# ============================================================
# IMPORTACIÓN
# ============================================================

def importar_catalogo():

    productos = cargar_catalogo()

    print()
    print("=" * 70)
    print("IMPORTACIÓN DEL CATÁLOGO")
    print("=" * 70)
    print(f"Productos encontrados: {len(productos)}")
    print(f"Modo prueba: {MODO_PRUEBA}")
    print("=" * 70)

    db = SessionLocal()

    categorias_cache = {}
    marcas_cache = {}

    nuevos = 0
    existentes = 0
    errores = 0

    try:

        for posicion, producto_original in enumerate(
            productos,
            start=1,
        ):

            try:

                producto = transformar_producto(
                    producto_original
                )

                codigo = producto["codigo"]

                if not codigo:
                    print(
                        f"[{posicion}] ERROR: producto sin código"
                    )

                    errores += 1
                    continue

                if not producto["nombre"]:
                    print(
                        f"[{posicion}] ERROR: "
                        f"{codigo} sin nombre"
                    )

                    errores += 1
                    continue

                if not producto["categoria"]:
                    print(
                        f"[{posicion}] ERROR: "
                        f"{codigo} sin categoría"
                    )

                    errores += 1
                    continue

                # ----------------------------------------
                # BUSCAR PRODUCTO EXISTENTE
                # ----------------------------------------

                existente = db.scalar(
                    select(Producto).where(
                        Producto.codigo == codigo
                    )
                )

                if existente:

                    existentes += 1

                    continue

                # ----------------------------------------
                # CATEGORÍA
                # ----------------------------------------

                categoria = obtener_categoria(
                    db,
                    producto["categoria"],
                    categorias_cache,
                )

                # ----------------------------------------
                # MARCA
                # ----------------------------------------

                if not producto["marca"]:

                    print(
                        f"[{posicion}] AVISO: "
                        f"{codigo} → "
                        f"categoría sin marca derivable: "
                        f"{producto_original.get('categoria')}"
                    )

                    errores += 1
                    continue

                marca = obtener_marca(
                    db,
                    producto["marca"],
                    marcas_cache,
                )

                # ----------------------------------------
                # SLUG
                # ----------------------------------------

                slug = generar_slug(
                    producto["codigo"]
                )

                # ----------------------------------------
                # PRODUCTO
                # ----------------------------------------

                nuevo_producto = Producto(
                    nombre=producto["nombre"],
                    slug=slug,
                    codigo=producto["codigo"],
                    descripcion=producto["descripcion"],
                    categoria_id=categoria.id,
                    marca_id=marca.id,
                    activo=True,
                    destacado=False,
                )

                db.add(nuevo_producto)

                if producto["imagen_url"]:
                    nueva_imagen = ImagenProducto(
                        producto=nuevo_producto,
                        url=producto["imagen_url"],
                        orden=0,
                        principal=True,
                    )

                    db.add(nueva_imagen)

                nuevos += 1

                # ----------------------------------------
                # MOSTRAR PROGRESO
                # ----------------------------------------

                if nuevos <= 20 or nuevos % 500 == 0:

                    print(
                        f"[{posicion}/{len(productos)}] "
                        f"{producto['codigo']} | "
                        f"{producto['nombre']} | "
                        f"{producto['categoria']} | "
                        f"{producto['marca']}"
                    )

            except Exception as error:

                errores += 1

                print(
                    f"[{posicion}] ERROR: "
                    f"{error}"
                )

        # ====================================================
        # RESULTADO
        # ====================================================

        print()
        print("=" * 70)
        print("RESULTADO")
        print("=" * 70)
        print(f"Productos nuevos:     {nuevos}")
        print(f"Productos existentes: {existentes}")
        print(f"Errores/avisos:       {errores}")
        print("=" * 70)

        # ====================================================
        # MODO PRUEBA
        # ====================================================

        if MODO_PRUEBA:

            print()
            print("⚠️ MODO PRUEBA ACTIVADO")
            print("No se guardaron cambios en PostgreSQL.")

            db.rollback()

        else:

            db.commit()

            print()
            print("✅ IMPORTACIÓN CONFIRMADA EN PostgreSQL.")

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    importar_catalogo()