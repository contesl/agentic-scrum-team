"""Conocimiento de proceso de cada rol: contenido, tamaño y sala limpia (US7, FR-029, FR-030)."""

import re
from pathlib import Path

import pytest
from test_sala_limpia import terminos_en

from agente.entorno import VARIABLES
from tablero.reglas import DUENOS_DOR

RAIZ_REPO = Path(__file__).resolve().parent.parent
ROLES = ("po", "sm", "ta", "qe", "dev")
NOMBRES_ROL = {"PO": "PO", "SM": "SM", "TA": "TA", "QE": "QE", "Dev": "Devs"}
LIMITE_POR_DEFECTO = VARIABLES["MAX_CARACTERES_CONOCIMIENTO"][0]
# Documentos de las ceremonias de la spec 004: quién participa de cada una (research R22).
POR_CEREMONIA = {
    "fundamentos": ("ta", "qe", "po", "sm"),
    "story-writing": ("po", "ta", "qe", "sm"),
    "prioritization": ("po", "ta", "qe", "sm"),
    "planning": ROLES,
}
CADENA = ("ceremonias/cadena.yaml",)
AGENDAS_NUEVAS = tuple(f"ceremonias/{nombre}.yaml" for nombre in POR_CEREMONIA)


def documentos_esperados(rol):
    nombres = {"definition-of-ready.md", "formato-user-story.md", f"refinement-{rol}.md"}
    for ceremonia, roles in POR_CEREMONIA.items():
        if rol in roles:
            nombres.add(f"{ceremonia}-{rol}.md")
    return nombres


def conocimiento(rol):
    return RAIZ_REPO / "roles" / rol / "conocimiento"


@pytest.mark.parametrize("rol", ROLES)
def test_cada_rol_tiene_sus_documentos(rol):
    nombres = {ruta.name for ruta in conocimiento(rol).iterdir() if not ruta.name.startswith(".")}
    assert nombres == documentos_esperados(rol)


@pytest.mark.parametrize("rol", ROLES)
def test_el_dor_nombra_los_criterios_y_los_duenos_exclusivos(rol):
    texto = (conocimiento(rol) / "definition-of-ready.md").read_text(encoding="utf-8")
    for criterio in range(1, 11):
        assert re.search(rf"^\| {criterio} \|", texto, re.MULTILINE), criterio
    for criterio, roles in DUENOS_DOR.items():
        if len(roles) == 1:
            [dueno] = roles
            fila = re.search(rf"^\| {criterio} \|.*$", texto, re.MULTILINE).group(0)
            assert f"**{NOMBRES_ROL[dueno]}**" in fila, criterio


def test_los_documentos_comunes_son_iguales_en_todos_los_roles():
    for nombre in ("definition-of-ready.md", "formato-user-story.md"):
        textos = {(conocimiento(rol) / nombre).read_text(encoding="utf-8") for rol in ROLES}
        assert len(textos) == 1, nombre


@pytest.mark.parametrize("rol", ROLES)
def test_el_conocimiento_entra_en_el_limite(rol):
    total = sum(
        len(ruta.read_text(encoding="utf-8-sig").strip()) for ruta in conocimiento(rol).glob("*.md")
    )
    assert 0 < total <= LIMITE_POR_DEFECTO


def test_sala_limpia():
    for rol in ROLES:
        for ruta in conocimiento(rol).glob("*.md"):
            assert terminos_en(ruta) == [], ruta


@pytest.mark.parametrize("archivo", [*CADENA, *AGENDAS_NUEVAS, "ceremonias/refinement.yaml"])
def test_sala_limpia_en_la_cadena_y_las_agendas(archivo):
    assert terminos_en(RAIZ_REPO / archivo) == []


@pytest.mark.parametrize(("ceremonia", "roles"), POR_CEREMONIA.items())
def test_cada_rol_sabe_que_le_toca_en_las_ceremonias_nuevas(ceremonia, roles):
    for rol in roles:
        texto = (conocimiento(rol) / f"{ceremonia}-{rol}.md").read_text(encoding="utf-8")
        assert texto.startswith("# "), f"{ceremonia}-{rol}.md no tiene título"
        assert len(texto.strip()) > 300, f"{ceremonia}-{rol}.md es demasiado corto"
        assert len(texto) < 1800, f"{ceremonia}-{rol}.md es demasiado largo"
