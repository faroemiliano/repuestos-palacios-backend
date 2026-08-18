import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://electrodiesel.com.ar"

CATEGORIA_ID = 107

OUTPUT_DIR = Path("data/productos")
OUTPUT_FILE = OUTPUT_DIR / f"categoria_{CATEGORIA_ID}.json"


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/149.0.0.0 Safari/537.36"
    )
}


def crear_sesion() -> requests.Session:
    session = requests.Session()
    session.headers.update(HEADERS)

    return session


def obtener_html(
    session: requests.Session,
    url: str,
) -> str:

    print(f"Descargando: {url}")

    response = session.get(
        url,
        timeout=30,
    )

    response.raise_for_status()

    return response.text


def limpiar_valor(
    valor: str | None,
) -> str | None:

    if valor is None:
        return None

    if not isinstance(valor, str):
        return valor

    valor = valor.strip()

    # Convierte secuencias como:
    #
    # \x20 -> espacio
    # \x2D -> -
    #
    try:
        valor = bytes(
            valor,
            "utf-8",
        ).decode(
            "unicode_escape"
        )
    except UnicodeDecodeError:
        pass

    return valor.strip()


def convertir_precio(
    valor: str | None,
):

    if not valor:
        return None

    valor = limpiar_valor(valor)

    if not valor:
        return None

    try:
        return float(valor)
    except ValueError:
        return None


def extraer_productos(
    html: str,
) -> list[dict]:

    soup = BeautifulSoup(
        html,
        "html.parser",
    )

    productos = []

    # =========================================================
    # IMPORTANTE
    #
    # Los productos están en:
    #
    # <a class="js-track-product"
    #    data-id="..."
    #    data-name="..."
    #    data-brand="..."
    #    data-category="..."
    #    data-price="...">
    #
    # =========================================================

    elementos = soup.select(
        "a.js-track-product[data-id]"
    )

    for elemento in elementos:

        codigo = limpiar_valor(
            elemento.get("data-id")
        )

        nombre = limpiar_valor(
            elemento.get("data-name")
        )

        marca = limpiar_valor(
            elemento.get("data-brand")
        )

        categoria = limpiar_valor(
            elemento.get("data-category")
        )

        precio = convertir_precio(
            elemento.get("data-price")
        )

        # =====================================================
        # URL DEL PRODUCTO
        # =====================================================

        href = elemento.get("href")

        url_producto = None

        if href:
            url_producto = urljoin(
                BASE_URL,
                href,
            )

        # =====================================================
        # BUSCAR CONTENEDOR DEL PRODUCTO
        # =====================================================

        contenedor = elemento.find_parent(
            class_="modern-product-card"
        )

        # =====================================================
        # IMAGEN
        # =====================================================

        imagen_url = None

        if contenedor:

            imagen = contenedor.find(
                "img",
                src=True,
            )

            if imagen:

                src = imagen.get("src")

                if src:
                    imagen_url = urljoin(
                        BASE_URL,
                        src,
                    )

        # =====================================================
        # DESCRIPCIÓN
        # =====================================================

        descripcion = None

        if contenedor:

            descripcion_elemento = contenedor.select_one(
                ".modern-card-desc"
            )

            if descripcion_elemento:

                descripcion = limpiar_valor(
                    descripcion_elemento.get_text(
                        " ",
                        strip=True,
                    )
                )

        # =====================================================
        # VALIDACIÓN
        # =====================================================

        if not codigo:
            continue

        producto = {
            "codigo": codigo,
            "nombre": nombre,
            "marca": marca,
            "categoria": categoria,
            "precio": precio,
            "url": url_producto,
            "imagen_url": imagen_url,
            "descripcion": descripcion,
        }

        productos.append(
            producto
        )

    return productos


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

        if not any(
            palabra in texto
            for palabra in [
                "siguiente",
                "next",
                "›",
                ">",
            ]
        ):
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


def eliminar_duplicados(
    productos: list[dict],
) -> list[dict]:

    productos_unicos = {}

    for producto in productos:

        codigo = producto.get(
            "codigo"
        )

        if not codigo:
            continue

        productos_unicos[codigo] = producto

    return list(
        productos_unicos.values()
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
        f"JSON generado: {OUTPUT_FILE}"
    )

    print(
        f"Productos guardados: "
        f"{len(productos)}"
    )


def mostrar_resumen(
    productos: list[dict],
):

    print()
    print(
        "=============================="
    )
    print(
        "RESUMEN"
    )
    print(
        "=============================="
    )

    print(
        f"Total productos: {len(productos)}"
    )

    campos = [
        "codigo",
        "nombre",
        "marca",
        "categoria",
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
            not in (None, "")
        )

        print(
            f"{campo:15} "
            f"{cantidad}/{len(productos)}"
        )

    print(
        "=============================="
    )


def main():

    session = crear_sesion()

    todos_los_productos = []

    pagina = 1

    while True:

        url = (
            f"{BASE_URL}/"
            f"{CATEGORIA_ID}/productos"
            f"?page={pagina}"
        )

        html = obtener_html(
            session,
            url,
        )

        productos = extraer_productos(
            html
        )

        print(
            f"Página {pagina}: "
            f"{len(productos)} productos"
        )

        todos_los_productos.extend(
            productos
        )

        siguiente = obtener_numero_siguiente(
            html,
            pagina,
        )

        if siguiente is None:
            break

        pagina = siguiente

        # Pausa para no bombardear el servidor
        time.sleep(1)

    # =========================================================
    # ELIMINAR DUPLICADOS
    # =========================================================

    productos = eliminar_duplicados(
        todos_los_productos
    )

    # =========================================================
    # MOSTRAR RESUMEN
    # =========================================================

    mostrar_resumen(
        productos
    )

    # =========================================================
    # GUARDAR JSON
    # =========================================================

    guardar_json(
        productos
    )


if __name__ == "__main__":
    main()