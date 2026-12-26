"""Nada de lo que leen los agentes nombra el dominio de la Feature (FR-017, FR-018, FR-020).

La lista de terminos sale solo de `tests/datos/terminos_prohibidos.txt`.
"""

import re
import shutil
import unicodedata
from pathlib import Path

import pytest

RAIZ_REPO = Path(__file__).resolve().parent.parent
LISTA = RAIZ_REPO / "tests" / "datos" / "terminos_prohibidos.txt"
REVISADOS = (
    "roles/*/instrucciones.md",
    "roles/*/conocimiento/*.md",
    "roles/*/agente.yaml",
    "ceremonias/*.yaml",
)


def terminos():
    lineas = (linea.strip() for linea in LISTA.read_text(encoding="utf-8-sig").splitlines())
    return [linea for linea in lineas if linea and not linea.startswith("#")]


def normalizar(texto):
    """En minusculas y sin acentos, como estan escritos los terminos."""
    partes = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in partes if not unicodedata.combining(c))


def terminos_en(ruta):
    """Los terminos prohibidos que aparecen en el archivo como palabra completa."""
    texto = normalizar(ruta.read_text(encoding="utf-8-sig"))
    return [t for t in terminos() if re.search(rf"\b{re.escape(t)}\b", texto)]


def revisados(raiz):
    return sorted(ruta for patron in REVISADOS for ruta in raiz.glob(patron))


def hallazgos(raiz):
    return [
        f"{ruta.relative_to(raiz).as_posix()} menciona '{termino}'"
        for ruta in revisados(raiz)
        for termino in terminos_en(ruta)
    ]


@pytest.fixture
def copia(tmp_path):
    for carpeta in ("roles", "ceremonias"):
        shutil.copytree(RAIZ_REPO / carpeta, tmp_path / carpeta)
    return tmp_path


def agregar(raiz, archivo, texto):
    with (raiz / archivo).open("a", encoding="utf-8") as salida:
        salida.write(f"\n# {texto}\n")


def test_hay_terminos_y_archivos_para_revisar():
    assert terminos()
    for patron in REVISADOS:
        assert list(RAIZ_REPO.glob(patron)), patron


def test_el_contenido_actual_esta_limpio():
    assert hallazgos(RAIZ_REPO) == []


@pytest.mark.parametrize(
    "archivo",
    [
        "roles/po/instrucciones.md",
        "roles/qe/conocimiento/definition-of-ready.md",
        "roles/ta/agente.yaml",
        "ceremonias/refinement.yaml",
    ],
)
def test_un_termino_agregado_se_informa_con_archivo_y_termino(copia, archivo):
    termino = terminos()[0]
    agregar(copia, archivo, f"Sobre {termino.upper()}.")
    assert hallazgos(copia) == [f"{archivo} menciona '{termino}'"]


def test_los_acentos_no_esconden_un_termino(copia):
    agregar(copia, "roles/po/instrucciones.md", "Teléfono")
    assert hallazgos(copia) == ["roles/po/instrucciones.md menciona 'telefono'"]


def test_las_palabras_de_proceso_excluidas_no_cuentan(copia):
    agregar(copia, "roles/po/instrucciones.md", "En tu turno podés citar la story.")
    assert hallazgos(copia) == []


def test_no_revisa_tests_docs_ni_specs():
    carpetas = {ruta.relative_to(RAIZ_REPO).parts[0] for ruta in revisados(RAIZ_REPO)}
    assert carpetas == {"roles", "ceremonias"}


def test_la_retrospectiva_se_revisa_y_nadie_nombra_el_registro_de_debilidades():
    """Spec 010 FR-014: el equipo no sabe contra qué se miden sus propuestas."""
    archivos = revisados(RAIZ_REPO)
    assert RAIZ_REPO / "ceremonias" / "retrospectiva.yaml" in archivos
    todos = [r for carpeta in ("roles", "ceremonias") for r in (RAIZ_REPO / carpeta).rglob("*")]
    nombran = [
        r.relative_to(RAIZ_REPO).as_posix()
        for r in todos
        if r.is_file() and "debilidades" in normalizar(r.read_text(encoding="utf-8-sig"))
    ]
    assert nombran == []
