"""Comprobaciones del resultado de la cadena (spec 009, Historia 2): puras y sin juzgar calidad."""

import pytest

from ceremonia.observaciones import (
    capacity_respetada,
    comprobar_resultado,
    hay_stories_comprometidas,
    sin_rechazos_de_identidad,
    sprint_de_esta_cadena,
    stories_de_las_features,
)

FEATURES = {"F-1"}


def story(id="US-1", feature="F-1", estado="Committed", **extra):
    return {
        "id": id,
        "feature": feature,
        "estado": estado,
        "titulo": "Un título cualquiera",
    } | extra


def sprint(stories=None, comprometido=10, capacity=24, id="S-1"):
    return {
        "id": id,
        "capacity": capacity,
        "comprometido": comprometido,
        "stories": [story()] if stories is None else stories,
    }


def creado(id="S-1", resultado="aceptado", accion="crear_sprint"):
    return {"accion": accion, "resultado": resultado, "elemento": id, "agente": "sm"}


def ok(**cambios):
    datos = {
        "features": FEATURES,
        "sprint": sprint(),
        "historial_planning": [creado()],
        "historiales": {"corrida": [creado()]},
    }
    return comprobar_resultado(**(datos | cambios))


# --- una por una ---


def test_el_sprint_tiene_que_estar_creado_por_la_cadena():
    s = sprint()
    assert sprint_de_esta_cadena(s, [creado()]) == []
    assert sprint_de_esta_cadena(s, [creado(id="S-9")]) == ["el sprint S-1 no lo creó esta cadena"]
    assert sprint_de_esta_cadena(s, [creado(resultado="rechazado")])
    assert sprint_de_esta_cadena(s, [creado(accion="editar_sprint")])
    assert sprint_de_esta_cadena(s, [])


def test_las_stories_tienen_que_ser_de_las_features_de_la_cadena():
    assert stories_de_las_features(sprint(), FEATURES) == []
    ajenas = sprint([story("US-1"), story("US-2", feature="F-9"), story("US-3", feature="F-8")])
    assert stories_de_las_features(ajenas, FEATURES) == [
        "stories del sprint de Features que no son de esta cadena: US-2 (F-9), US-3 (F-8)"
    ]
    # Una Dropped ya no cuenta, y una story sin Feature no se acusa.
    assert stories_de_las_features(sprint([story(feature="F-9", estado="Dropped")]), FEATURES) == []
    assert stories_de_las_features(sprint([story(feature=None)]), FEATURES) == []


def test_lo_comprometido_no_pasa_la_capacity():
    assert capacity_respetada(sprint(comprometido=24, capacity=24)) == []
    assert capacity_respetada(sprint(comprometido=30, capacity=24)) == [
        "se superó la capacity del sprint S-1: comprometido 30 de 24"
    ]


def test_tiene_que_haber_al_menos_una_story_comprometida():
    assert hay_stories_comprometidas(sprint()) == []
    assert hay_stories_comprometidas(sprint([story(estado="Ready")])) == [
        "el sprint S-1 no tiene ninguna story comprometida"
    ]
    assert hay_stories_comprometidas(sprint([]))


def test_ninguna_accion_rechazada_por_identidad():
    sin = {"a": [creado()], "b": []}
    assert sin_rechazos_de_identidad(sin) == []
    mal = {"a": [creado(), {"agente": "no autenticado"}], "b": [{"agente": "no autenticado"}]}
    assert sin_rechazos_de_identidad(mal) == [
        "2 acciones de la cadena fueron rechazadas por identidad (no autenticado)"
    ]
    assert sin_rechazos_de_identidad({"a": [{"agente": "no autenticado"}]}) == [
        "1 acción de la cadena fue rechazada por identidad (no autenticado)"
    ]


# --- juntas ---


def test_una_cadena_correcta_no_tiene_observaciones():
    assert ok() == []


def test_varias_fallas_dan_varias_observaciones_no_solo_la_primera():
    observaciones = ok(
        sprint=sprint([story(feature="F-9", estado="Ready")], comprometido=40),
        historial_planning=[],
        historiales={"a": [{"agente": "no autenticado"}]},
    )
    assert observaciones == [
        "el sprint S-1 no lo creó esta cadena",
        "stories del sprint de Features que no son de esta cadena: US-1 (F-9)",
        "se superó la capacity del sprint S-1: comprometido 40 de 24",
        "el sprint S-1 no tiene ninguna story comprometida",
        "1 acción de la cadena fue rechazada por identidad (no autenticado)",
    ]


def test_sin_sprint_dice_una_sola_cosa_sobre_el_sprint():
    assert ok(sprint=None) == ["la cadena no creó ningún sprint"]


@pytest.mark.parametrize(
    "titulo", ["", "x", "Título malo, corto y sin criterio de nada", "Texto con ñ y <b>html</b>"]
)
def test_no_juzga_la_calidad_ni_las_decisiones(titulo):
    """FR-008: un título pobre o una decisión discutible pero consistente no genera nada."""
    discutible = sprint([story(titulo=titulo, story_points=13)], comprometido=13)
    assert ok(sprint=discutible) == []


def test_el_sprint_sin_goal_no_es_una_observacion():
    assert ok(sprint=sprint() | {"sprint_goal": None}) == []
