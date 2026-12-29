"""Cuenta las pruebas con pytest y deja los números en README.md y CLAUDE.md (spec 011).

Uso, desde la raíz del repo:

    uv run python scripts/contar_pruebas.py --comprobar   # dice si los números están al día
    uv run python scripts/contar_pruebas.py --escribir    # los reescribe con los de pytest

Los números salen de `pytest --collect-only -q` (la suite completa y la de `-m "not lento"`), no
de una constante ni de una cuenta a mano. Solo cambia el número que va antes de « tests»: los
minutos de cada suite se miden corriéndola y se anotan aparte. No usa ningún modelo.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVOS = ("README.md", "README.en.md", "CLAUDE.md")
# «suite completa (2439 tests, …» en el README y «suite completa: 2439 tests, …» en CLAUDE.md
_COMPLETA = re.compile(r"((?:suite completa|full suite)[ (:]+)(\d+)( tests)")
_RAPIDA = re.compile(r"((?:suite rápida|la rápida|fast suite)[ (:]+)(\d+)( tests)")
_TOTAL = re.compile(r"(?:(\d+)/)?(\d+) tests? collected")


def leer_total(salida: str) -> int:
    """Las pruebas que quedan elegidas, de la última línea de `pytest --collect-only -q`."""
    hallados = _TOTAL.findall(salida)
    if not hallados:
        raise ValueError("pytest no informó cuántas pruebas recolectó")
    elegidas, total = hallados[-1]
    return int(elegidas or total)


def reemplazar(texto: str, completa: int, rapida: int) -> str:
    """El texto con los dos números nuevos; no toca nada más (ni los minutos ni la insignia)."""
    texto = _COMPLETA.sub(lambda m: f"{m[1]}{completa}{m[3]}", texto)
    return _RAPIDA.sub(lambda m: f"{m[1]}{rapida}{m[3]}", texto)


def numeros_de(texto: str) -> tuple[list[int], list[int]]:
    """Los números que dice el texto: (suite completa, suite rápida)."""
    completas = [int(m[2]) for m in _COMPLETA.finditer(texto)]
    rapidas = [int(m[2]) for m in _RAPIDA.finditer(texto)]
    return completas, rapidas


def recolectar(*argumentos: str) -> int:
    proceso = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--collect-only",
            "-q",
            "-p",
            "no:cacheprovider",
            *argumentos,
        ],
        cwd=RAIZ,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    return leer_total(proceso.stdout)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    modo = parser.add_mutually_exclusive_group(required=True)
    modo.add_argument("--escribir", action="store_true", help="reescribe los números")
    modo.add_argument("--comprobar", action="store_true", help="solo informa si difieren")
    args = parser.parse_args(argv)

    completa = recolectar()
    rapida = recolectar("-m", "not lento")
    print(f"pytest recolecta: suite completa {completa}, suite rápida {rapida}.")
    difieren = []
    for nombre in ARCHIVOS:
        ruta = RAIZ / nombre
        if not ruta.exists():  # README.en.md puede faltar en una copia o en una prueba
            continue
        texto = ruta.read_text(encoding="utf-8")
        nuevo = reemplazar(texto, completa, rapida)
        if nuevo == texto:
            continue
        difieren.append(nombre)
        if args.escribir:
            ruta.write_text(nuevo, encoding="utf-8", newline="")
            print(f"{nombre}: números actualizados.")
        else:
            dicen = numeros_de(texto)
            print(f"{nombre} dice completa {dicen[0]} y rápida {dicen[1]}: no coincide.")
    if args.comprobar and difieren:
        return 1
    if not difieren:
        print("README.md y CLAUDE.md ya dicen estos números.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
