import json
from pathlib import Path


ARCHIVO = Path("data/productos/catalogo_completo.json")


def main():

    with ARCHIVO.open("r", encoding="utf-8") as f:
        productos = json.load(f)

    print(f"Total productos: {len(productos)}")
    print()

    for i, producto in enumerate(productos[:10], start=1):

        print("=" * 70)
        print(f"PRODUCTO {i}")
        print("=" * 70)

        print(json.dumps(
            producto,
            indent=2,
            ensure_ascii=False
        ))

        print()


if __name__ == "__main__":
    main()