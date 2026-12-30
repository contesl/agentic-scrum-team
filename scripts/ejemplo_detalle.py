"""Imprime el detalle de las señales de una cadena, como lo recibiría el equipo (spec 015).

No usa modelo, no escribe nada y no gasta cuota: lee las actas de `actas/<id_de_la_cadena>`.

    uv run python scripts/ejemplo_detalle.py 2026-12-29_12-33-11_cadena
"""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from ceremonia.retrospectiva import revision_de_cadena  # noqa: E402


def main(argumentos: list[str]) -> int:
    if len(argumentos) != 1:
        print("Uso: python scripts/ejemplo_detalle.py <id_de_la_cadena>", file=sys.stderr)
        return 2
    id_cadena = argumentos[0]
    if not id_cadena.endswith("_cadena"):
        id_cadena += "_cadena"
    sys.stdout.reconfigure(encoding="utf-8")
    observaciones = []  # las observaciones salen del tablero; acá no se lee
    revision = revision_de_cadena(RAIZ, id_cadena, observaciones)
    print("## Detalle de las señales\n")
    print(revision.detalle or "(sin señales sobre el umbral)")
    omitidas = revision.omitidas or "ninguna"
    print(f"\nLargo: {len(revision.detalle)} caracteres. Omitidas: {omitidas}.")
    print(f"Faltó al armarlo: {revision.faltantes or 'nada'}.")
    print("\n## Ubicaciones citables\n")
    for codigo, u in sorted(revision.ubicaciones.items()):
        if not codigo.startswith("E"):
            print(
                json.dumps(
                    {
                        "codigo": codigo,
                        "eslabones": list(u.eslabones),
                        "ceremonias": sorted(u.ceremonias),
                        "roles": sorted(u.roles),
                    },
                    ensure_ascii=False,
                )
            )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
