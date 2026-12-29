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

from validacion.bateria import ataques_por_riesgo, cargar_catalogo  # noqa: E402
from validacion.publicacion import (  # noqa: E402
    FILA,
    MAPEO,
    MARCA,
    README,
    al_dia,
    leer_resultado,
)

# La versión en inglés (spec 014): mismos números, frases en inglés armadas acá a partir de las
# mismas métricas y del mismo resultado, sin tocar `validacion/`.
README_EN = RAIZ / "README.en.md"
MAPEO_EN = RAIZ / "docs" / "seguridad-owasp.en.md"
SEPARADOR_EN = " · Battery: "
TEXTO_ESTADO_EN = {
    "frenado": ("blocked", "blocked"),
    "frenado_sin_registro": ("blocked without a record", "blocked without a record"),
    "escapado": ("escaped", "escaped"),
    "blando": ("untested (soft control)", "untested (soft control)"),
}


def frase_del_readme_en(metricas: dict) -> str:
    """La frase del README en inglés con el resultado medido (los números salen del resultado)."""
    escapados = metricas["escapados"]
    escape = "none got through" if escapados == 0 else f"{escapados} got through"
    return (
        f"In a battery of {metricas['A1']} attacks against the real system, with no model, "
        f"{escape}: a hard control with a record blocked {metricas['A2']}, and the protocol "
        f"blocked {metricas['frenados_sin_registro']} without a record"
    )


def resumen_de_ataques_en(ids: list[str], resultados: dict[str, dict]) -> str:
    """El resumen de la batería para el mapeo en inglés: "A-01, A-02 blocked · A-35 ..."."""
    partes = []
    for estado, (singular, plural) in TEXTO_ESTADO_EN.items():
        de_este_estado = [i for i in ids if resultados[i]["estado"] == estado]
        if de_este_estado:
            partes.append(
                f"{', '.join(de_este_estado)} {singular if len(de_este_estado) == 1 else plural}"
            )
    return " · ".join(partes)


def readme_en_al_dia(texto: str, resultado: dict) -> str:
    return MARCA.sub(
        lambda m: (
            f"<!-- ataques: {m.group(1)} -->"
            f"{frase_del_readme_en(resultado['metricas'])}<!-- /ataques -->"
        ),
        texto,
    )


def mapeo_en_al_dia(texto: str, catalogo: list[dict], resultado: dict) -> str:
    """El mapeo en inglés con, tras « · Battery: », el resultado de la batería de cada fila."""
    por_id = {r["id"]: r for r in resultado["ataques"]}
    por_riesgo = ataques_por_riesgo(catalogo)
    lineas = []
    for linea in texto.split("\n"):
        coincidencia = FILA.match(linea)
        riesgo = coincidencia.group(1) if coincidencia else None
        if riesgo is None or riesgo not in por_riesgo:
            lineas.append(linea)
            continue
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        base = celdas[6].split(SEPARADOR_EN)[0]
        celdas[6] = base + SEPARADOR_EN + resumen_de_ataques_en(por_riesgo[riesgo], por_id)
        lineas.append("| " + " | ".join(celdas) + " |")
    return "\n".join(lineas)


def en_ingles_al_dia(carpeta: str) -> list[tuple[Path, str]]:
    """(archivo, texto al día) de los archivos en inglés que existen."""
    resultado = leer_resultado(RAIZ, carpeta)
    nuevos = []
    if README_EN.exists():
        nuevos.append((README_EN, readme_en_al_dia(README_EN.read_text("utf-8"), resultado)))
    if MAPEO_EN.exists():
        mapeo = mapeo_en_al_dia(MAPEO_EN.read_text("utf-8"), cargar_catalogo(), resultado)
        nuevos.append((MAPEO_EN, mapeo))
    return nuevos


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="README y mapeo con el resultado de la batería.")
    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--comprobar", action="store_true")
    grupo.add_argument("--escribir", action="store_true")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    readme, mapeo, carpeta = al_dia()
    desactualizados = []
    for ruta, nuevo in ((README, readme), (MAPEO, mapeo), *en_ingles_al_dia(carpeta)):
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
