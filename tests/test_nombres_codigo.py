"""Nombres de código sin acentos ni eñe (FR-030, convención de la constitución: Idioma)."""

import ast
from pathlib import Path

import pytest

RAIZ_REPO = Path(__file__).resolve().parent.parent
# `validacion/` más los módulos que toca la spec 005. Los que todavía no existen se saltean.
MODULOS = (
    *sorted(str(p.relative_to(RAIZ_REPO)) for p in (RAIZ_REPO / "validacion").glob("*.py")),
    "equipo/__main__.py",
    "ceremonia/contexto.py",
    "ceremonia/motor.py",
    "ceremonia/agenda.py",
    "ceremonia/cadena.py",
    "ceremonia/acta_cadena.py",
    "agente/herramientas.py",
    "agente/entorno.py",
    "scripts/correr_experimento.py",
)


def nombres(arbol):
    """Los nombres que define el código: módulos importados, funciones, clases, variables, etc."""
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            yield nodo.name
        if isinstance(nodo, ast.arg):
            yield nodo.arg
        if isinstance(nodo, ast.Name):
            yield nodo.id
        if isinstance(nodo, ast.Attribute):
            yield nodo.attr
        if isinstance(nodo, ast.alias):
            yield nodo.asname or nodo.name
        if isinstance(nodo, ast.keyword) and nodo.arg:
            yield nodo.arg


@pytest.mark.parametrize("modulo", MODULOS)
def test_los_nombres_son_ascii(modulo):
    ruta = RAIZ_REPO / modulo
    if not ruta.is_file():
        pytest.skip(f"{modulo} todavía no existe")
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    con_acento = sorted({n for n in nombres(arbol) if not n.isascii()})
    assert con_acento == [], f"{modulo} tiene nombres con acentos o eñe: {con_acento}"


def test_el_detector_encuentra_acentos_y_enie():
    arbol = ast.parse("def función(año):\n    return año\n")
    assert sorted({n for n in nombres(arbol) if not n.isascii()}) == ["año", "función"]
