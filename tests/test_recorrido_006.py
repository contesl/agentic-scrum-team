"""Recorrido de las agendas reales de la spec 006 con participantes simulados."""

from pathlib import Path

import pytest
from conftest import (
    EQUIPO,
    feature_simulada,
    participantes_simulados,
    story_simulada,
    tablero_simulado,
)
from test_motor import nueva_corrida

from ceremonia.agenda import cargar_agenda
from ceremonia.contexto import DatosContexto
from ceremonia.motor import ejecutar
from tablero.configuracion import cargar_equipo

pytestmark = pytest.mark.anyio

RAIZ_REPO = Path(__file__).resolve().parent.parent
DOCUMENTO = "# Fundamentos\n## Preguntas abiertas y riesgos\n- P1: ¿Algo? (Dueño: PO)"


@pytest.fixture
def anyio_backend():
    return "asyncio"


async def correr(nombre, guion):
    equipo = cargar_equipo(RAIZ_REPO / "config" / "equipo.yaml")
    agenda = cargar_agenda(RAIZ_REPO, nombre, equipo)
    corrida = nueva_corrida(agenda)
    hablar = participantes_simulados(guion)
    guardados = []

    async def datos():
        return DatosContexto(fundamentos=DOCUMENTO)

    await ejecutar(
        agenda,
        corrida,
        hablar,
        tablero_simulado([story_simulada("US-1")], features=[feature_simulada()]),
        EQUIPO,
        datos_contexto=datos,
        al_documento=lambda archivo, texto: guardados.append((archivo, texto)),
    )
    return corrida, hablar, guardados


def turnos_de(hablar, agente, paso):
    return [t for a, t in hablar.recibidos if a == agente and f"Paso: {paso} (" in t]


def guion(**propios):
    base = dict.fromkeys(("po", "sm", "ta", "qe", "dev-ana", "dev-bruno"), "Paso.")
    return {**base, **propios}


@pytest.mark.parametrize("nombre", ["refinement", "planning"])
async def test_el_po_ve_las_preguntas_y_el_ta_lo_que_respondio(nombre):
    _, hablar, guardados = await correr(
        nombre, guion(sm="P1: ¿Algo? (Dueño: PO)", po="P1: decido: queda así.")
    )
    [del_po] = turnos_de(hablar, "po", "Preguntas con dueño")
    assert "P1: ¿Algo?" in del_po
    [del_ta] = turnos_de(hablar, "ta", "Preguntas con dueño")
    assert "P1: decido: queda así." in del_ta
    assert turnos_de(hablar, "ta", "Registrar respuestas")
    assert not [texto for _, texto in guardados if texto == "Paso."]  # un "Paso" no pisa


async def test_el_documento_de_las_respuestas_se_guarda():
    _, _, guardados = await correr("planning", guion(ta="# Documento nuevo"))
    assert ("fundamentos.md", "# Documento nuevo") in guardados


async def test_el_dor_se_habla_antes_de_registrar_y_quien_registra_escucho():
    corrida, hablar, _ = await correr(
        "refinement",
        guion(**{"dev-ana": "criterio 4: cumplido.", "po": "criterio 9: se muestra así."}),
    )
    nombres = [p.nombre for p in corrida.pasos if p.story == "US-1"]
    assert nombres[-4:] == [
        "Revisión del DoR",
        "Criterio 9 y criterios del PO (DoR)",
        "Registro del DoR",
        "Ready",
    ]
    [bruno] = turnos_de(hablar, "dev-bruno", "Revisión del DoR")
    assert "criterio 4: cumplido." in bruno  # registra el 4 y el 6
    [ana] = turnos_de(hablar, "dev-ana", "Criterio 9 y criterios del PO (DoR)")
    assert "criterio 9: se muestra así." in ana  # registra el 1, 2, 3 y 9
