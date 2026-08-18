import json
from collections import Counter
from pathlib import Path


# ========================================
# CONFIGURACIÓN
# ========================================

ARCHIVO = Path("data/productos/catalogo_completo.json")


# ========================================
# CARGAR CATÁLOGO
# ========================================

def cargar_catalogo():
    if not ARCHIVO.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {ARCHIVO}"
        )

    with ARCHIVO.open("r", encoding="utf-8") as f:
        return json.load(f)


# ========================================
# ANÁLISIS
# ========================================

def analizar(productos):

    print()
    print("=" * 50)
    print("ANÁLISIS DEL CATÁLOGO")
    print("=" * 50)

    print(f"Total productos: {len(productos)}")

    # ------------------------------------
    # CATEGORÍAS
    # ------------------------------------

    categorias = Counter(
        producto.get("categoria")
        for producto in productos
        if producto.get("categoria")
    )

    print()
    print("-" * 50)
    print(f"CATEGORÍAS: {len(categorias)}")
    print("-" * 50)

    for categoria, cantidad in categorias.most_common():
        print(f"{cantidad:5} → {categoria}")

    # ------------------------------------
    # MARCAS
    # ------------------------------------

    marcas = Counter(
        producto.get("marca")
        for producto in productos
        if producto.get("marca")
    )

    print()
    print("-" * 50)
    print(f"MARCAS: {len(marcas)}")
    print("-" * 50)

    for marca, cantidad in marcas.most_common():
        print(f"{cantidad:5} → {marca}")

    # ------------------------------------
    # CÓDIGOS DUPLICADOS
    # ------------------------------------

    codigos = [
        producto.get("codigo")
        for producto in productos
        if producto.get("codigo")
    ]

    contador_codigos = Counter(codigos)

    duplicados = {
        codigo: cantidad
        for codigo, cantidad in contador_codigos.items()
        if cantidad > 1
    }

    print()
    print("-" * 50)
    print("DUPLICADOS POR CÓDIGO")
    print("-" * 50)

    if duplicados:
        print(f"Encontrados: {len(duplicados)}")

        for codigo, cantidad in duplicados.items():
            print(f"{cantidad:5} → {codigo}")
    else:
        print("No hay códigos duplicados.")

    # ------------------------------------
    # CAMPOS VACÍOS
    # ------------------------------------

    campos = [
        "codigo",
        "nombre",
        "marca",
        "categoria",
        "categoria_id",
        "precio",
        "url",
        "imagen_url",
        "descripcion",
    ]

    print()
    print("-" * 50)
    print("CAMPOS VACÍOS")
    print("-" * 50)

    for campo in campos:

        faltantes = sum(
            1
            for producto in productos
            if producto.get(campo) is None
            or producto.get(campo) == ""
        )

        print(f"{campo:15} → {faltantes}")

    # ------------------------------------
    # PRECIOS
    # ------------------------------------

    precios = [
        producto.get("precio")
        for producto in productos
        if isinstance(producto.get("precio"), (int, float))
    ]

    print()
    print("-" * 50)
    print("PRECIOS")
    print("-" * 50)

    if precios:
        print(f"Mínimo: ${min(precios):,.2f}")
        print(f"Máximo: ${max(precios):,.2f}")
        print(f"Promedio: ${sum(precios) / len(precios):,.2f}")

    # ------------------------------------
    # PRODUCTOS POR CATEGORÍA
    # ------------------------------------

    print()
    print("-" * 50)
    print("TOP 20 CATEGORÍAS")
    print("-" * 50)

    for categoria, cantidad in categorias.most_common(20):
        print(f"{categoria:45} {cantidad:5}")

    # ------------------------------------
    # PRODUCTOS POR MARCA
    # ------------------------------------

    print()
    print("-" * 50)
    print("TOP 20 MARCAS")
    print("-" * 50)

    for marca, cantidad in marcas.most_common(20):
        print(f"{marca:45} {cantidad:5}")

    print()
    print("=" * 50)
    print("ANÁLISIS FINALIZADO")
    print("=" * 50)
    print()


# ========================================
# MAIN
# ========================================

def main():

    productos = cargar_catalogo()

    analizar(productos)


if __name__ == "__main__":
    main()