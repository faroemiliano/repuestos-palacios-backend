import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://electrodiesel.com.ar"

CATEGORIAS_FILE = Path(
    "data/productos/categorias.json"
)

OUTPUT_DIR = Path(
    "data/productos"
)

OUTPUT_FILE = (
    OUTPUT_DIR / "catalogo_completo.json"
)


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/149.0.0.0 Safari/537.36"
    )
}


def crear_sesion() -> requests.Session:

    session = requests.Session()

    session.headers.update(
        HEADERS
    )

    return session


def obtener_html(
    session: requests.Session,
    url: str,
) -> str:

    print(
        f"      Descargando: {url}"
    )

    response = session.get(
        url,
        timeout=30,
    )

    response.raise_for_status()

    return response.text


def limpiar_texto(
    valor,
):

    if valor is None:
        return None

    if not isinstance(valor, str):
        return valor

    valor = valor.strip()

    valor = re.sub(
        r"\s+",
        " ",
        valor,
    )

    return valor


def decodificar_valor(
    valor,
):

    if not valor:
        return valor

    if not isinstance(valor, str):
        return valor

    try:

        # Convierte secuencias como:
        #
        # \x20 → espacio
        # \x2D → -
        #
        if "\\x" in valor:

            valor = bytes(
                valor,
                "utf-8",
            ).decode(
                "unicode_escape"
            )

    except (
        UnicodeDecodeError,
        UnicodeEncodeError,
    ):

        pass

    return limpiar_texto(
        valor
    )


def convertir_precio(
    valor,
):

    if not valor:
        return None

    try:

        return float(
            valor.strip()
        )

    except (
        ValueError,
        AttributeError,
    ):

        return None


def obtener_numero_siguiente(
    html: str,
    pagina_actual: int,
):

    soup = BeautifulSoup(
        html,
        "html.parser",
    )

    links = soup.find_all(
        "a",
        href=True,
    )

    for link in links:

        href = link["href"]

        texto = link.get_text(
            " ",
            strip=True,
        ).lower()

        if "page=" not in href:
            continue

        es_siguiente = any(
            palabra in texto
            for palabra in [
                "siguiente",
                "next",
                "›",
                ">",
            ]
        )

        if not es_siguiente:
            continue

        match = re.search(
            r"[?&]page=(\d+)",
            href,
        )

        if not match:
            continue

        siguiente = int(
            match.group(1)
        )

        if siguiente > pagina_actual:

            return siguiente

    return None


def extraer_productos(
    html: str,
    categoria_id: int,
) -> list[dict]:

    soup = BeautifulSoup(
        html,
        "html.parser",
    )

    productos = []

    elementos = soup.find_all(
        attrs={
            "data-id": True,
        }
    )

    productos_vistos = set()

    for elemento in elementos:

        # =====================================================
        # DATOS DEL PRODUCTO
        # =====================================================

        codigo = decodificar_valor(
            elemento.get("data-id")
        )

        nombre = decodificar_valor(
            elemento.get("data-name")
        )

        marca = decodificar_valor(
            elemento.get("data-brand")
        )

        categoria = decodificar_valor(
            elemento.get("data-category")
        )

        precio = convertir_precio(
            elemento.get("data-price")
        )

        # =====================================================
        # VALIDACIÓN
        # =====================================================

        if not codigo:
            continue

        if not any(
            [
                nombre,
                marca,
                precio,
            ]
        ):
            continue

        # =====================================================
        # EVITAR DUPLICADOS DENTRO DE LA PÁGINA
        # =====================================================

        if codigo in productos_vistos:
            continue

        productos_vistos.add(
            codigo
        )

        # =====================================================
        # CONTENEDOR DEL PRODUCTO
        # =====================================================

        tarjeta = elemento.find_parent(
            class_="modern-product-card"
        )

        if tarjeta is None:

            # Si por alguna razón no encontramos
            # la tarjeta, usamos el propio elemento.

            tarjeta = elemento

        # =====================================================
        # URL DEL PRODUCTO
        # =====================================================

        url = None

        # El elemento que contiene data-id
        # normalmente ya es un <a href="...">

        if elemento.name == "a":

            href = elemento.get(
                "href"
            )

            if href:

                url = urljoin(
                    BASE_URL,
                    href,
                )

        else:

            link = tarjeta.find(
                "a",
                href=True,
            )

            if link:

                url = urljoin(
                    BASE_URL,
                    link["href"],
                )

        # =====================================================
        # IMAGEN
        # =====================================================

        imagen_url = None

        imagen = tarjeta.find(
            "img",
            src=True,
        )

        if imagen:

            src = imagen.get(
                "src"
            )

            if src:

                imagen_url = urljoin(
                    BASE_URL,
                    src,
                )

        # =====================================================
        # DESCRIPCIÓN
        # =====================================================

        descripcion = None

        descripcion_elemento = tarjeta.find(
            class_="modern-card-desc"
        )

        if descripcion_elemento:

            descripcion = limpiar_texto(
                descripcion_elemento.get_text(
                    " ",
                    strip=True,
                )
            )

        # =====================================================
        # PRODUCTO FINAL
        # =====================================================

        producto = {
            "codigo": codigo,
            "nombre": nombre,
            "marca": marca,
            "categoria": categoria,
            "categoria_id": categoria_id,
            "precio": precio,
            "url": url,
            "imagen_url": imagen_url,
            "descripcion": descripcion,
        }

        productos.append(
            producto
        )

    return productos


def scrapear_categoria(
    session: requests.Session,
    categoria: dict,
) -> list[dict]:

    categoria_id = categoria["id"]

    categoria_nombre = categoria["nombre"]

    print()
    print(
        "========================================"
    )

    print(
        f"CATEGORÍA {categoria_id}: "
        f"{categoria_nombre}"
    )

    print(
        "========================================"
    )

    productos_categoria = []

    pagina = 1

    while True:

        url = (
            f"{BASE_URL}/"
            f"{categoria_id}/productos"
            f"?page={pagina}"
        )

        try:

            html = obtener_html(
                session,
                url,
            )

        except requests.RequestException as error:

            print(
                f"      ERROR descargando página "
                f"{pagina}: {error}"
            )

            break

        productos = extraer_productos(
            html,
            categoria_id,
        )

        print(
            f"      Página {pagina}: "
            f"{len(productos)} productos"
        )

        if not productos:
            break

        productos_categoria.extend(
            productos
        )

        siguiente = obtener_numero_siguiente(
            html,
            pagina,
        )

        if siguiente is None:
            break

        pagina = siguiente

        time.sleep(1)

    return productos_categoria


def cargar_categorias():

    if not CATEGORIAS_FILE.exists():

        raise FileNotFoundError(
            f"No existe: {CATEGORIAS_FILE}"
        )

    with CATEGORIAS_FILE.open(
        encoding="utf-8"
    ) as archivo:

        return json.load(
            archivo
        )


def guardar_json(
    productos: list[dict],
):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8",
    ) as archivo:

        json.dump(
            productos,
            archivo,
            ensure_ascii=False,
            indent=2,
        )

    print()
    print(
        "========================================"
    )

    print(
        "JSON GENERADO"
    )

    print(
        "========================================"
    )

    print(
        f"Archivo: {OUTPUT_FILE}"
    )

    print(
        f"Productos: {len(productos)}"
    )


def generar_resumen(
    productos: list[dict],
):

    total = len(productos)

    print()
    print(
        "========================================"
    )

    print(
        "RESUMEN FINAL"
    )

    print(
        "========================================"
    )

    print(
        f"Total productos únicos: {total}"
    )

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

    for campo in campos:

        cantidad = sum(
            1
            for producto in productos
            if producto.get(campo)
            not in (
                None,
                "",
            )
        )

        print(
            f"{campo:15} "
            f"{cantidad}/{total}"
        )

    print(
        "========================================"
    )


def main():

    categorias = cargar_categorias()
    

    print()
    print(
        "========================================"
    )

    print(
        "SCRAPER COMPLETO ELECTRODIESEL"
    )

    print(
        "========================================"
    )

    print(
        f"Categorías a procesar: "
        f"{len(categorias)}"
    )

    session = crear_sesion()

    todos_los_productos = []

    for indice, categoria in enumerate(
        categorias,
        start=1,
    ):

        print()
        print(
            f"[{indice}/{len(categorias)}]"
        )

        productos = scrapear_categoria(
            session,
            categoria,
        )

        todos_los_productos.extend(
            productos
        )

    # =========================================
    # ELIMINAR DUPLICADOS GLOBALES
    # =========================================

    productos_unicos = {}

    for producto in todos_los_productos:

        codigo = producto.get(
            "codigo"
        )

        if not codigo:
            continue

        # Si el mismo producto aparece
        # en varias categorías, conservamos
        # la primera aparición.

        if codigo not in productos_unicos:

            productos_unicos[codigo] = producto

    resultado = list(
        productos_unicos.values()
    )

    generar_resumen(
        resultado
    )

    guardar_json(
        resultado
    )


if __name__ == "__main__":
    main()