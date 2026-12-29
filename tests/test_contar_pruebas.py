"""`scripts/contar_pruebas.py`: los números de pruebas salen de pytest (spec 011, FR-022)."""

import importlib.util
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
ESPECIFICACION = importlib.util.spec_from_file_location(
    "contar_pruebas", RAIZ / "scripts" / "contar_pruebas.py"
)
contar = importlib.util.module_from_spec(ESPECIFICACION)
sys.modules["contar_pruebas"] = contar
ESPECIFICACION.loader.exec_module(contar)

README = (
    "![Tests](https://img.shields.io/badge/tests-2000%2B-2da44e)\n"
    "| ✅ **Tests** | `uv run pytest` corre la suite completa (2439 tests, unos 21 minutos). "
    '`uv run pytest -m "not lento"` corre la rápida (2246 tests, unos 12 minutos). |\n'
    "Una cadena de 3 stories usa unos 210 a 300 pedidos.\n"
)
CLAUDE = (
    '```\nuv run pytest -m "not lento"   # suite rápida: 2246 tests, unos 12 minutos\n'
    "uv run pytest                  # suite completa: 2439 tests, unos 21 minutos\n```\n"
)


@pytest.mark.parametrize(
    ("salida", "esperado"),
    [
        ("\n2538 tests collected in 14.91s\n", 2538),
        ("2343/2538 tests collected (195 deselected) in 13.51s", 2343),
        ("1 test collected in 0.01s", 1),
    ],
)
def test_lee_el_total_de_la_salida_de_pytest(salida, esperado):
    assert contar.leer_total(salida) == esperado


def test_sin_total_avisa():
    with pytest.raises(ValueError, match="no informó"):
        contar.leer_total("error de recolección")


def test_reemplaza_solo_los_dos_numeros_en_el_readme():
    nuevo = contar.reemplazar(README, 2600, 2400)
    assert "suite completa (2600 tests, unos 21 minutos)" in nuevo
    assert "la rápida (2400 tests, unos 12 minutos)" in nuevo
    assert nuevo.replace("2600", "2439").replace("2400", "2246") == README
    assert "tests-2000%2B" in nuevo and "unos 210 a 300 pedidos" in nuevo


def test_reemplaza_solo_los_dos_numeros_en_claude_md():
    nuevo = contar.reemplazar(CLAUDE, 2600, 2400)
    assert "suite rápida: 2400 tests, unos 12 minutos" in nuevo
    assert "suite completa: 2600 tests, unos 21 minutos" in nuevo
    assert nuevo.replace("2600", "2439").replace("2400", "2246") == CLAUDE


def test_con_los_numeros_al_dia_el_texto_no_cambia():
    assert contar.reemplazar(README, 2439, 2246) == README
    assert contar.numeros_de(CLAUDE) == ([2439], [2246])


def prueba_de_comando(monkeypatch, tmp_path, completa=2600, rapida=2400):
    for nombre, texto in (("README.md", README), ("CLAUDE.md", CLAUDE)):
        (tmp_path / nombre).write_text(texto, encoding="utf-8")
    monkeypatch.setattr(contar, "RAIZ", tmp_path)
    monkeypatch.setattr(contar, "recolectar", lambda *a: rapida if a else completa)


def test_comprobar_informa_la_diferencia_y_sale_con_1_sin_escribir(monkeypatch, tmp_path, capsys):
    prueba_de_comando(monkeypatch, tmp_path)
    assert contar.main(["--comprobar"]) == 1
    salida = capsys.readouterr().out
    assert "README.md dice completa [2439] y rápida [2246]: no coincide." in salida
    assert (tmp_path / "README.md").read_text(encoding="utf-8") == README


def test_escribir_deja_los_numeros_de_pytest_y_despues_comprobar_sale_con_0(
    monkeypatch, tmp_path, capsys
):
    prueba_de_comando(monkeypatch, tmp_path)
    assert contar.main(["--escribir"]) == 0
    assert "2600 tests" in (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")
    assert contar.main(["--comprobar"]) == 0
    assert "ya dicen estos números" in capsys.readouterr().out


def test_el_script_usa_solo_la_biblioteca_estandar():
    fuente = (RAIZ / "scripts" / "contar_pruebas.py").read_text(encoding="utf-8")
    importados = {
        linea.split()[1].split(".")[0]
        for linea in fuente.splitlines()
        if linea.startswith(("import ", "from "))
    }
    assert importados <= set(sys.stdlib_module_names)


# --- spec 014: el README en inglés lleva los mismos números ---

README_EN = (
    "| ✅ **Tests** | `uv run pytest` runs the full suite (2439 tests, about 21 minutes). "
    '`uv run pytest -m "not lento"` runs the fast suite (2246 tests, about 12 minutes). |\n'
)


def test_reemplaza_los_dos_numeros_en_el_readme_en_ingles():
    nuevo = contar.reemplazar(README_EN, 2600, 2400)
    assert "full suite (2600 tests" in nuevo
    assert "fast suite (2400 tests" in nuevo
    assert contar.numeros_de(README_EN) == ([2439], [2246])
    assert contar.reemplazar(README_EN, 2439, 2246) == README_EN


def test_el_script_tambien_actualiza_README_en_md(monkeypatch, tmp_path):
    prueba_de_comando(monkeypatch, tmp_path)
    (tmp_path / "README.en.md").write_text(README_EN, encoding="utf-8")
    assert "README.en.md" in contar.ARCHIVOS
    assert contar.main(["--comprobar"]) == 1
    assert contar.main(["--escribir"]) == 0
    assert "full suite (2600 tests" in (tmp_path / "README.en.md").read_text(encoding="utf-8")
    assert contar.main(["--comprobar"]) == 0
