import json
import re
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://electrodiesel.com.ar"

URL_INICIAL = f"{BASE_URL}/107/productos"

OUTPUT_DIR = Path("data/productos")
OUTPUT_FILE = OUTPUT_DIR / "categorias.json"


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


def limpiar_texto(
    texto: str | None,
) -> str | None:

    if not texto:
        return None

    texto = texto.strip()

    texto = re.sub(
        r"\s+",
        " ",
        texto,
    )

    return texto


def extraer_id_categoria(
    href: str,
) -> int | None:

    if not href:
        return None

    parsed = urlparse(href)

    match = re.match(
        r"^/(\d+)/productos/?$",
        parsed.path,
    )

    if not match:
        return None

    try:
        return int(
            match.group(1)
        )
    except ValueError:
        return None


def obtener_nombre_categoria_107(
    html: str,
) -> str | None:

    soup = BeautifulSoup(
        html,
        "html.parser",
    )

    # Buscamos específicamente el nombre
    # de la categoría dentro de los productos.
    #
    # En la página 107 los productos contienen:
    #
    # data-category="ALTERNADORES COMPLETOS - BOSCH"

    elemento_producto = soup.find(
        attrs={
            "data-category": True,
        }
    )

    if elemento_producto:

        categoria = elemento_producto.get(
            "data-category"
        )

        categoria = limpiar_texto(
            categoria
        )

        if categoria:
            return categoria

    return None


def extraer_categorias(
    html: str,
) -> list[dict]:

    soup = BeautifulSoup(
        html,
        "html.parser",
    )

    categorias = {}

    enlaces = soup.find_all(
        "a",
        href=True,
    )

    for enlace in enlaces:

        href = enlace.get(
            "href"
        )

        categoria_id = extraer_id_categoria(
            href
        )

        if categoria_id is None:
            continue

        nombre = limpiar_texto(
            enlace.get_text(
                " ",
                strip=True,
            )
        )

        if not nombre:
            continue

        # =====================================================
        # IGNORAR PAGINACIÓN
        # =====================================================

        nombre_lower = nombre.lower()

        if any(
            texto in nombre_lower
            for texto in [
                "siguiente",
                "anterior",
                "next",
                "previous",
            ]
        ):
            continue

        # =====================================================
        # IGNORAR TEXTOS QUE NO SON CATEGORÍAS
        # =====================================================

        if nombre in [
            ">",
            "›",
            "<",
            "‹",
        ]:
            continue

        url = urljoin(
            BASE_URL,
            href,
        )

        categorias[categoria_id] = {
            "id": categoria_id,
            "nombre": nombre,
            "url": url,
        }

    # =========================================================
    # CORREGIR CATEGORÍA 107
    # =========================================================

    nombre_107 = obtener_nombre_categoria_107(
        html
    )

    if nombre_107:

        categorias[107] = {
            "id": 107,
            "nombre": nombre_107,
            "url": f"{BASE_URL}/107/productos",
        }

    return sorted(
        categorias.values(),
        key=lambda categoria: categoria["id"],
    )


def guardar_json(
    categorias: list[dict],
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
            categorias,
            archivo,
            ensure_ascii=False,
            indent=2,
        )

    print()
    print(
        f"JSON generado: {OUTPUT_FILE}"
    )

    print(
        f"Categorías encontradas: "
        f"{len(categorias)}"
    )


def main():

    session = crear_sesion()

    html = obtener_html(
        session,
        URL_INICIAL,
    )

    categorias = extraer_categorias(
        html
    )

    print()
    print(
        "=============================="
    )

    print(
        "CATEGORÍAS ENCONTRADAS"
    )

    print(
        "=============================="
    )

    for categoria in categorias:

        print(
            f'{categoria["id"]:>5} → '
            f'{categoria["nombre"]}'
        )

    print(
        "=============================="
    )

    guardar_json(
        categorias
    )


if __name__ == "__main__":
    main()