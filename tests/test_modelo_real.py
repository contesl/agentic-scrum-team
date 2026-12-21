"""Marca `modelo_real`: tests con un modelo real que no corren por defecto (FR-033, research R8)."""

import subprocess
import sys
import tomllib
from pathlib import Path
from types import SimpleNamespace

from conftest import saltear_modelo_real

RAIZ_REPO = Path(__file__).resolve().parent.parent


def item(*marcas):
    """Un item de test mínimo: `iter_markers` y `add_marker`, como el de pytest."""
    agregadas = []

    def iter_markers(name=None):
        return [SimpleNamespace(name=m) for m in marcas if name in (None, m)]

    return SimpleNamespace(
        iter_markers=iter_markers, add_marker=agregadas.append, agregadas=agregadas
    )


def test_la_marca_esta_registrada_sin_pisar_lento():
    datos = tomllib.loads((RAIZ_REPO / "pyproject.toml").read_text(encoding="utf-8"))
    marcas = datos["tool"]["pytest"]["ini_options"]["markers"]
    assert any(m.startswith("modelo_real:") for m in marcas)
    assert any(m.startswith("lento:") for m in marcas)


def test_no_se_usa_addopts_para_filtrar_por_marca():
    datos = tomllib.loads((RAIZ_REPO / "pyproject.toml").read_text(encoding="utf-8"))
    assert "-m" not in datos["tool"]["pytest"]["ini_options"].get("addopts", "")


def test_sin_la_opcion_los_tests_con_la_marca_se_saltean():
    con_marca, sin_marca = item("modelo_real"), item("lento")
    saltear_modelo_real([con_marca, sin_marca], activado=False)
    [marca] = con_marca.agregadas
    assert marca.mark.name == "skip"
    assert marca.mark.kwargs["reason"] == "usa un modelo real: correr con --modelo-real"
    assert sin_marca.agregadas == []


def test_con_la_opcion_no_se_toca_nada():
    con_marca = item("modelo_real")
    saltear_modelo_real([con_marca], activado=True)
    assert con_marca.agregadas == []


def test_la_opcion_aparece_en_la_ayuda_de_pytest():
    ayuda = subprocess.run(
        [sys.executable, "-m", "pytest", "--help"],
        cwd=RAIZ_REPO,
        capture_output=True,
        encoding="utf-8",
        check=True,
    ).stdout
    assert "--modelo-real" in ayuda
