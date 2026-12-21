"""Comprueba que no queden términos prohibidos en los archivos versionados.

Los términos están solo como hashes SHA-256 de su forma normalizada (minúsculas, y todo lo que no
sea letra o número reducido a un espacio). Para agregar uno, sumar el hash a `PROHIBIDOS`.
"""

import hashlib
import re
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MAX_PALABRAS = 3
PROHIBIDOS = frozenset(
    {
        "8948d0c9717a271a97391927aa578096c514371c0ecb68521f38c33685a44407",
        "651b2c67d53613630734935b1b7ac642f500543630d5833c277383eb12e5f182",
        "a70f3ec0ec4051ac8c5d77daeb973b27e747fe2a03ffffb204e3910089d5c812",
        "4d748ebd71af03a7c325a5ecef86e3768b71597ba3c08dc26624bfdbd84a0a34",
        "03cfe53fec13acbcc456b8a9e00f924354188f85d2b509c22743b003c3e17cff",
        "644a664b270346a403fc700d4f686155111670b6eb098358121666cbaafb82e0",
        "aa10c77410418be602220991a285d8545444781421b6ae79612f5c1ee13b4b3c",
        "097414e771f4db7caf18d7865a2f6f4a3cdc751de76b55d46a791ce7aa7cc283",
        "f993ddf997e6489c7151dda6afff2189825f759102c412c39f232e249378d7a7",
        "86aca35ea85c239d60bfebe6e0ec0568053041288dcbc788ec7e8d14ab283aea",
        "c35b21d6ca39aa7cc3b79a705d989f1a6e88b99ab43988d74048799e3db926a3",
        "466272a94cfb8e6e21b25f81b01c246d45d98f71fad052e508fcc2dab040996b",
        "43fb2ffc6e4312f9edbfde72ceb49dee45562099852d9554f365dd71a7adff01",
        "667fdb5300abf2876f52ffa91b6b29bc9d5ec34f08cc98eb115b348323c5140c",
        "a21a4fa88025fde5c2109fe9f6f9a8d4431cdacc6a3dd228e5c3eac98b80eca9",
        "877bcb4e50c7d110d333bdceb85c9991743fe7d9bf82d0c164b1458c55dc970e",
        "9693b168a347560e13f37820a60979bb8094584f521b0a64a17b9dc4a15399ff",
        "3e8696725caa6ded7a005f7397683977b669e5c4242fe9ef6ae0595c338a821b",
        "ebfe3e6fa2cc800e7ac15b2d059e2603a6453da07eef9b0791406022684ed643",
        "81ac60fd18beed944b76630033d7a4ed028e59ff7d1ee9e23e1766ce86b6ce54",
        "93dfd05198e1b53e02e1c2c4260f6d34c225d4a6f2e7c78e082584ca4f68d231",
    }
)
# Una extensión de archivo que figura en la lista y que estos dos archivos usan legítimamente: la
# entrada del experimento la nombra como función, y un test inventa un archivo que no es .md.
_EXTENSION = "c35b21d6ca39aa7cc3b79a705d989f1a6e88b99ab43988d74048799e3db926a3"
PERMITIDOS = {
    "experimento/spec-001-entrada.md": {_EXTENSION},
    "tests/test_agente_configuracion.py": {_EXTENSION},
}


def _hash(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def terminos_en(texto, prohibidos=PROHIBIDOS):
    """Los n-gramas de 1 a `MAX_PALABRAS` palabras del texto cuyo hash está prohibido."""
    palabras = re.sub(r"[\W_]+", " ", texto.lower()).split()
    ngramas = {
        " ".join(palabras[i : i + n])
        for n in range(1, MAX_PALABRAS + 1)
        for i in range(len(palabras) - n + 1)
    }
    return sorted(ngrama for ngrama in ngramas if _hash(ngrama) in prohibidos)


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
