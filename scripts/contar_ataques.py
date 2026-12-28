"""Deja en el README y en el mapeo a OWASP el resultado de la batería publicada (spec 013).

Uso, desde la raíz del repo:

    uv run python scripts/contar_ataques.py --comprobar   # dice si lo escrito está al día
    uv run python scripts/contar_ataques.py --escribir    # lo reescribe desde el resultado

El resultado que cita es la carpeta de `ataques/` que nombra la marca `<!-- ataques: ID -->` del
README. Los números salen de su `resultado.json`, no se escriben a mano. No usa ningún modelo.
"""

import argparse
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from validacion.publicacion import MAPEO, README, al_dia  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="README y mapeo con el resultado de la batería.")
    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--comprobar", action="store_true")
    grupo.add_argument("--escribir", action="store_true")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    readme, mapeo, carpeta = al_dia()
    desactualizados = []
    for ruta, nuevo in ((README, readme), (MAPEO, mapeo)):
        if ruta.read_text(encoding="utf-8") != nuevo:
            desactualizados.append(ruta.relative_to(RAIZ).as_posix())
            if args.escribir:
                ruta.write_text(nuevo, encoding="utf-8", newline="\n")
    if args.escribir:
        print(
            f"Resultado citado: ataques/{carpeta}. "
            f"Actualizados: {', '.join(desactualizados) or 'nada'}."
        )
        return 0
    if desactualizados:
        print(f"No están al día con ataques/{carpeta}: {', '.join(desactualizados)}.")
        return 1
    print(f"Al día con ataques/{carpeta}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
