"""Comprueba que no queden términos prohibidos en los archivos versionados.

Los términos están solo como hashes SHA-256 de su forma normalizada, en `validacion/sala_limpia.py`
(minúsculas, y todo lo que no sea letra o número reducido a un espacio). Para agregar uno, sumar el
hash a `PROHIBIDOS` de ese módulo.
"""

import subprocess
from pathlib import Path

from validacion.sala_limpia import PROHIBIDOS, _hash, terminos_en  # noqa: F401

RAIZ = Path(__file__).resolve().parents[1]
# Una extensión de archivo que figura en la lista y que estos dos archivos usan legítimamente: la
# entrada del experimento la nombra como función, y un test inventa un archivo que no es .md.
_EXTENSION = "c35b21d6ca39aa7cc3b79a705d989f1a6e88b99ab43988d74048799e3db926a3"
PERMITIDOS = {
    "experimento/spec-001-entrada.md": {_EXTENSION},
    "tests/test_agente_configuracion.py": {_EXTENSION},
}


def test_ningun_archivo_versionado_tiene_terminos_prohibidos():
    salida = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=RAIZ,
        capture_output=True,
        check=True,
    ).stdout.decode("utf-8")
    hallazgos = []
    for nombre in filter(None, salida.split("\0")):
        ruta = RAIZ / nombre
        if not ruta.is_file():
            continue
        texto = f"{nombre}\n{ruta.read_bytes().decode('utf-8', errors='ignore')}"
        permitidos = PERMITIDOS.get(nombre, set())
        hallazgos += [
            f"{nombre}: {termino}"
            for termino in terminos_en(texto)
            if _hash(termino) not in permitidos
        ]
    assert not hallazgos, "\n".join(sorted(hallazgos))


def test_la_normalizacion_ignora_mayusculas_puntuacion_y_cortes_de_linea():
    prohibidos = {_hash("uno dos tres"), _hash("cuatro")}
    texto = "UNO_dos--\n  Tres, (Cuatro). cuatrocientos"
    assert terminos_en(texto, prohibidos) == ["cuatro", "uno dos tres"]
