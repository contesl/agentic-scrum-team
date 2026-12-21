"""Servicio: historial y trazabilidad (US6, principio V)."""

import re

import pytest
from conftest import historial, sembrar_dor_completo, sembrar_feature, sembrar_story

from tablero import servicio
from tablero.servicio import Rechazo

REFINEMENT = "2026-11-13_10-00-00_refinement"
PLANNING = "2026-11-14_09-30-00_sprint-planning"
MOMENTO_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$")


@pytest.fixture
def feature(almacen):
    return sembrar_feature(almacen)


def crear(almacen, po, ceremonia=None):
    return servicio.crear_story(
        almacen,
        po,
        ceremonia,
        feature="F-1",
        titulo="Exportar movimientos",
        descripcion="Como cliente quiero exportar mis movimientos a un archivo de planilla.",
        criterios_aceptacion="Dado un mes con movimientos, cuando exporto, obtengo todos.",
    )


def assert_entrada_aceptada(entrada, accion, agente, rol, ceremonia):
    assert entrada["elemento"] == "US-1"
    assert entrada["accion"] == accion
    assert entrada["resultado"] == "aceptado"
    assert entrada["motivo_rechazo"] is None
    assert (entrada["agente"], entrada["rol"]) == (agente, rol)
    assert entrada["ceremonia"] == ceremonia
    assert MOMENTO_ISO.match(entrada["momento"])
    assert entrada["intervencion_humana"] is False
    assert entrada["cambios"]
    for cambio in entrada["cambios"]:
        assert set(cambio) == {"campo", "antes", "despues"}


def test_cada_cambio_aceptado_queda_con_sus_datos(almacen, feature, po, sm, ta):
    """US6 escenario 1 (FR-027): crear, cambiar estado, editar campo y registrar DoR."""
    crear(almacen, po, REFINEMENT)
    servicio.cambiar_estado(almacen, po, REFINEMENT, "US-1", "Prioritized")
    servicio.editar_story(almacen, po, None, "US-1", prioridad=2)
    servicio.registrar_dor(almacen, ta, PLANNING, "US-1", 7, True, "Arquitectura revisada.")
    servicio.estimar_story(almacen, ta, PLANNING, "US-1", story_points=3)

    creacion, estado, edicion, dor, estimacion = historial(almacen, "US-1")

    assert_entrada_aceptada(creacion, "crear_story", "po", "PO", REFINEMENT)
    assert {"campo": "titulo", "antes": None, "despues": "Exportar movimientos"} in (
        creacion["cambios"]
    )
    assert_entrada_aceptada(estado, "cambiar_estado", "po", "PO", REFINEMENT)
    assert estado["cambios"] == [{"campo": "estado", "antes": "Draft", "despues": "Prioritized"}]
    assert_entrada_aceptada(edicion, "editar_story", "po", "PO", None)
    assert edicion["cambios"] == [{"campo": "prioridad", "antes": 3, "despues": 2}]
    assert_entrada_aceptada(dor, "registrar_dor", "ta", "TA", PLANNING)
    assert dor["cambios"][0]["campo"] == "dor criterio 7"
    assert_entrada_aceptada(estimacion, "estimar_story", "ta", "TA", PLANNING)
    assert estimacion["pedido"] == {"story": "US-1", "story_points": 3, "riesgo": None}


def test_un_rechazo_queda_con_pedido_y_motivo(almacen, feature, dev_ana):
    """US6 escenario 2 (FR-028)."""
    story = sembrar_story(almacen, feature)

    with pytest.raises(Rechazo) as error:
        servicio.cambiar_estado(almacen, dev_ana, REFINEMENT, story, "Prioritized")

    [entrada] = historial(almacen)
    assert entrada["resultado"] == "rechazado"
    assert entrada["motivo_rechazo"] == str(error.value)
    assert entrada["cambios"] == []
    assert entrada["pedido"] == {
        "story": "US-1",
        "estado": "Prioritized",
        "motivo_excepcion_dor": None,
    }
    assert (entrada["agente"], entrada["rol"], entrada["ceremonia"]) == (
        "dev-ana",
        "Dev",
        REFINEMENT,
    )
    assert entrada["elemento"] == "US-1"
    assert MOMENTO_ISO.match(entrada["momento"])


def test_filtros_por_ceremonia_y_story(almacen, feature, po, qe):
    """US6 escenario 3 (FR-029): solo las entradas de la ceremonia y/o la story pedidas."""
    otra = sembrar_story(almacen, feature)  # US-1, sembrada: no deja historial
    crear(almacen, po, REFINEMENT)  # US-2
    servicio.estimar_story(almacen, qe, REFINEMENT, otra, riesgo=2)
    servicio.estimar_story(almacen, qe, PLANNING, "US-2", riesgo=1)
    servicio.estimar_story(almacen, qe, None, "US-2", riesgo=3)

    def ver(**filtros):
        return servicio.ver_historial(almacen, qe, None, **filtros)

    todas = ver()
    assert [e["id"] for e in todas] == sorted(e["id"] for e in todas)
    assert len(todas) == 4
    assert [(e["elemento"], e["ceremonia"]) for e in ver(ceremonia=REFINEMENT)] == [
        ("US-2", REFINEMENT),
        ("US-1", REFINEMENT),
    ]
    assert [e["ceremonia"] for e in ver(story="US-2")] == [REFINEMENT, PLANNING, None]
    assert [e["accion"] for e in ver(story="US-2", ceremonia=REFINEMENT)] == ["crear_story"]


def test_editar_en_ready_deja_una_sola_entrada(almacen, feature, po):
    """SC-003: el campo, el estado y el DoR borrado van en la misma entrada."""
    story = sembrar_story(almacen, feature, estado="Ready", story_points=3)
    sembrar_dor_completo(almacen, story)

    servicio.editar_story(almacen, po, REFINEMENT, story, criterios_aceptacion="Nuevos criterios.")

    [entrada] = servicio.ver_historial(almacen, po, None, story=story)
    assert [cambio["campo"] for cambio in entrada["cambios"]] == [
        "criterios_aceptacion",
        "estado",
        "dor",
    ]
    assert len(entrada["cambios"][2]["antes"]) == 10


def test_una_lectura_rechazada_queda_en_el_historial(almacen, dev_ana):
    """FR-028: un id inexistente puede indicar que el agente lo inventó."""
    with pytest.raises(Rechazo) as error:
        servicio.ver_story(almacen, dev_ana, REFINEMENT, "US-99")

    [entrada] = historial(almacen)
    assert entrada["resultado"] == "rechazado"
    assert entrada["accion"] == "ver_story"
    assert (entrada["agente"], entrada["rol"], entrada["ceremonia"]) == (
        "dev-ana",
        "Dev",
        REFINEMENT,
    )
    assert entrada["pedido"] == {"story": "US-99"}
    assert entrada["motivo_rechazo"] == str(error.value)


def test_una_lectura_aceptada_no_deja_entrada(almacen, feature, sm):
    story = sembrar_story(almacen, feature)

    servicio.ver_story(almacen, sm, REFINEMENT, story)
    servicio.ver_historial(almacen, sm, REFINEMENT, story=story)

    assert historial(almacen) == []


def test_ver_historial_de_story_inexistente(almacen, sm):
    with pytest.raises(Rechazo, match=r"^No existe la story US-7\.$"):
        servicio.ver_historial(almacen, sm, None, story="US-7")

    [entrada] = historial(almacen)
    assert entrada["accion"] == "ver_historial"
    assert entrada["resultado"] == "rechazado"


def test_ver_historial_con_ceremonia_mal_escrita(almacen, sm):
    with pytest.raises(Rechazo, match="no tiene el formato"):
        servicio.ver_historial(almacen, sm, None, ceremonia="refinement")

    assert historial(almacen)[-1]["pedido"] == {"story": None, "ceremonia": "refinement"}
