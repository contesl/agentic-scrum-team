"""El registro de debilidades esta completo (FR-013, FR-014, FR-016, SC-003).

No revisa terminos prohibidos: este documento no lo leen los agentes.
"""

import re
from pathlib import Path

import pytest

RUTA = Path(__file__).resolve().parents[1] / "docs" / "debilidades-agentes.md"

COLUMNAS = [
    "#",
    "Qué se vio",
    "Dónde se corrige",
    "Qué se cambia",
    "Métrica",
    "Tipo de meta",
    "Meta",
    "Valor antes",
    "Estado",
]
DONDE = {"instrucciones", "agenda", "motor/contexto", "límite del modelo", "no es un defecto"}
TIPOS = {"fija", "relativa", "revisión"}
ESTADOS = {
    "abierta",
    "abierta, corrección aplicada, falta la corrida 2",
    "abierta, corrección aplicada, falta medirla en la corrida siguiente",
    "corregida",
    "corregida, pendiente de medir",
    "corregida, mejora parcial",
    "mejorada",
    "sin cambio, límite del modelo",
    "empeoró",
    "no es un defecto",
}
METRICA = re.compile(r"^M(?:[1-8]|3b|4b)$")


def _celdas(linea: str) -> list[str]:
    return [c.strip() for c in linea.strip().strip("|").split("|")]


def _tabla() -> tuple[list[str], dict[str, dict[str, str]]]:
    lineas = RUTA.read_text(encoding="utf-8").splitlines()
    inicio = next(i for i, linea in enumerate(lineas) if linea.startswith("| #"))
    encabezado = _celdas(lineas[inicio])
    filas: dict[str, dict[str, str]] = {}
    for linea in lineas[inicio + 2 :]:
        if not linea.startswith("|"):
            break
        celdas = _celdas(linea)
        filas[celdas[0]] = dict(zip(encabezado, celdas, strict=False))
    return encabezado, filas


def _metricas(texto: str) -> list[str]:
    return [m.strip() for m in re.split(r"[,;/ y]+", texto) if m.strip()]


def test_columnas_del_registro():
    encabezado, _ = _tabla()
    assert encabezado == COLUMNAS


def test_existen_d1_a_d22():
    _, filas = _tabla()
    assert [f"D{n}" for n in range(1, 23)] == [k for k in filas if k.startswith("D")]


@pytest.mark.parametrize("numero", range(1, 23))
def test_fila_completa(numero):
    _, filas = _tabla()
    fila = filas[f"D{numero}"]
    assert fila["Dónde se corrige"] in DONDE
    assert fila["Qué se cambia"] not in ("", "—")
    assert fila["Tipo de meta"] in TIPOS
    assert fila["Meta"]
    assert fila["Valor antes"]
    assert fila["Estado"] in ESTADOS
    if fila["Estado"] == "no es un defecto":
        return
    texto = fila["Métrica"]
    if texto == "revisión":
        assert fila["Tipo de meta"] == "revisión"
    else:
        metricas = _metricas(texto)
        assert metricas
        assert all(METRICA.match(m) for m in metricas), texto


def test_d14_no_es_un_defecto():
    _, filas = _tabla()
    assert filas["D14"]["Estado"] == "no es un defecto"
    assert filas["D14"]["Dónde se corrige"] == "no es un defecto"


def test_meta_fija_solo_en_m1_y_m5():
    _, filas = _tabla()
    for clave, fila in filas.items():
        metricas = set(_metricas(fila["Métrica"])) if METRICA.match(fila["Métrica"][:2]) else set()
        if fila["Tipo de meta"] == "fija":
            assert metricas and metricas <= {"M1", "M5"}, clave
        elif fila["Tipo de meta"] == "relativa":
            assert not metricas & {"M1", "M5"}, clave
