"""El mapeo a NIST AI RMF (docs/gobierno-ia.md) es verificable.

Comprueba que la matriz cubre las 19 categorías del AI RMF 1.0, que cada fila tiene un estado
válido y evidencia, y que todo lo que cita existe en el repositorio. También que el README enlaza
el documento y no afirma cumplimiento ni certificación.
"""

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "docs" / "gobierno-ia.md"
README = RAIZ / "README.md"

CATEGORIAS = {
    "GOVERN": 6,
    "MAP": 5,
    "MEASURE": 4,
    "MANAGE": 4,
}
ESTADOS = {"Cubierto", "Parcial", "Brecha", "No aplica"}
FILA = re.compile(r"^\| (GOVERN|MAP|MEASURE|MANAGE) (\d)(?:\.(\d+))? \|")
PROHIBIDAS = (
    "cumple con el eu ai act",
    "certificado",
    "certificación nist",
    "conforme al eu ai act",
)


def _filas() -> list[list[str]]:
    filas = []
    for linea in DOC.read_text(encoding="utf-8").splitlines():
        if FILA.match(linea):
            filas.append([c.strip() for c in linea.strip().strip("|").split("|")])
    return filas


def _subcomandos() -> set[str]:
    fuente = (RAIZ / "equipo" / "__main__.py").read_text(encoding="utf-8")
    return set(re.findall(r'add_parser\(\s*"([\w-]+)"', fuente))


def test_cubre_las_diecinueve_categorias():
    cubiertas = set()
    for fila in _filas():
        funcion, numero = fila[0].split(" ")
        cubiertas.add((funcion, numero.split(".")[0]))
    esperadas = {(f, str(n)) for f, total in CATEGORIAS.items() for n in range(1, total + 1)}
    assert esperadas == cubiertas


def test_cada_fila_tiene_cinco_columnas_y_estado_valido():
    filas = _filas()
    assert filas
    for fila in filas:
        assert len(fila) == 5, fila[0]
        assert fila[4] in ESTADOS, f"{fila[0]}: estado {fila[4]!r}"


def test_cubierto_y_parcial_citan_evidencia():
    for fila in _filas():
        evidencia = fila[3]
        if fila[4] in {"Cubierto", "Parcial"} and fila[0] != "GOVERN 1.1":
            assert "`" in evidencia, f"{fila[0]} está {fila[4]} y no cita evidencia"


def test_la_evidencia_citada_existe():
    comandos = _subcomandos()
    for fila in _filas():
        for cita in re.findall(r"`([^`]+)`", fila[3]):
            if cita.startswith("equipo "):
                assert cita.split()[1] in comandos, f"{fila[0]}: comando {cita!r}"
            else:
                assert list(RAIZ.glob(cita)), f"{fila[0]}: no existe {cita!r}"


def test_las_brechas_no_citan_evidencia_falsa():
    for fila in _filas():
        if fila[4] in {"Brecha", "No aplica"}:
            assert fila[3] in {"—", ""} or "`" not in fila[3], fila[0]


def test_el_readme_enlaza_el_documento_y_no_promete_cumplimiento():
    texto = README.read_text(encoding="utf-8")
    assert "docs/gobierno-ia.md" in texto
    bajo = texto.lower()
    for frase in PROHIBIDAS:
        assert frase not in bajo, f"el README no debe decir {frase!r}"
