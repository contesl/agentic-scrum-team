"""La retrospectiva no cambia el tablero: lo impone el sistema (spec 010, FR-004, research R6)."""

import pytest
from conftest import EQUIPO, historial, sembrar_feature, sembrar_sprint, sembrar_story

from tablero import servicio
from tablero.servicio import Rechazo

RETRO = "2026-12-25_10-00-00_retrospectiva"
TEXTO = "La retrospectiva es de solo lectura: no se cambian stories, sprints ni registros."

ESCRITURAS = {
    "crear_story": lambda a, c: servicio.crear_story(
        a, EQUIPO["po"], c, "F-1", "Título", "Descripción de prueba.", "Criterios de prueba."
    ),
    "editar_story": lambda a, c: servicio.editar_story(
        a, EQUIPO["po"], c, "US-1", titulo="Otro título"
    ),
    "cambiar_estado": lambda a, c: servicio.cambiar_estado(
        a, EQUIPO["po"], c, "US-1", "Prioritized", None
    ),
    "estimar_story": lambda a, c: servicio.estimar_story(a, EQUIPO["qe"], c, "US-1", 3),
    "registrar_dor": lambda a, c: servicio.registrar_dor(
        a, EQUIPO["po"], c, "US-1", 1, True, "Revisado."
    ),
    "asignar_sprint": lambda a, c: servicio.asignar_sprint(a, EQUIPO["dev-ana"], c, "US-1", "S-1"),
    "quitar_sprint": lambda a, c: servicio.quitar_sprint(a, EQUIPO["sm"], c, "US-1"),
    "marcar_bloqueo": lambda a, c: servicio.marcar_bloqueo(
        a, EQUIPO["sm"], c, "US-1", True, "Motivo."
    ),
    "crear_registro": lambda a, c: servicio.crear_registro(
        a, EQUIPO["sm"], c, "US-1", "riesgo", "Riesgo de prueba.", "sm", set(EQUIPO)
    ),
    "cerrar_registro": lambda a, c: servicio.cerrar_registro(a, EQUIPO["sm"], c, "R-1"),
    "crear_sprint": lambda a, c: servicio.crear_sprint(
        a, EQUIPO["sm"], c, "Sprint", "2026-12-28", "2027-01-08", 20
    ),
    "editar_sprint": lambda a, c: servicio.editar_sprint(
        a, EQUIPO["sm"], c, "S-1", sprint_goal="Objetivo."
    ),
}


@pytest.fixture
def sembrado(almacen):
    feature = sembrar_feature(almacen)
    sembrar_story(almacen, feature, estado="Draft")
    sembrar_sprint(almacen)
    return almacen


def foto(almacen):
    return (
        almacen.obtener_story("US-1"),
        len(servicio.listar_stories(almacen, EQUIPO["sm"], None)),
        servicio.listar_sprints(almacen, EQUIPO["sm"], None),
    )


@pytest.mark.parametrize("accion", ESCRITURAS)
def test_cada_escritura_de_un_agente_se_rechaza_y_queda_en_el_historial(sembrado, accion):
    antes = foto(sembrado)
    with pytest.raises(Rechazo) as error:
        ESCRITURAS[accion](sembrado, RETRO)
    assert str(error.value) == TEXTO
    assert foto(sembrado) == antes
    [entrada] = historial(sembrado)
    assert (entrada["accion"], entrada["resultado"]) == (accion, "rechazado")
    assert (entrada["motivo_rechazo"], entrada["ceremonia"]) == (TEXTO, RETRO)


def test_las_lecturas_funcionan_durante_la_retrospectiva(sembrado):
    assert servicio.ver_story(sembrado, EQUIPO["sm"], RETRO, "US-1")["id"] == "US-1"
    assert servicio.listar_stories(sembrado, EQUIPO["sm"], RETRO)
    assert servicio.ver_resumen(sembrado, EQUIPO["sm"], RETRO)


@pytest.mark.parametrize("ceremonia", [None, "2026-12-25_10-00-00_planning"])
def test_fuera_de_la_retrospectiva_todo_sigue_igual(sembrado, ceremonia):
    ESCRITURAS["cambiar_estado"](sembrado, ceremonia)
    assert sembrado.obtener_story("US-1")["estado"] == "Prioritized"
