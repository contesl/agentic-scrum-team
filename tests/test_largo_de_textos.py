"""Los textos que escribe un agente en el tablero tienen un largo máximo (spec 012, hallazgo H4).

Sin tope, un agente (o un texto malicioso de la Feature que lo manipule) podía escribir textos
enormes en el tablero: llenan el historial, las actas y el contexto de los demás agentes. El tope es
generoso: las stories de las actas publicadas miden unos cientos de caracteres (el máximo medido en
los criterios de aceptación es de 1875).
"""

import pytest
from conftest import sembrar_feature, sembrar_story

from tablero import servicio
from tablero.reglas import LARGOS_MAXIMOS, validar_largo
from tablero.servicio import Rechazo

TEXTOS = {
    "titulo": "Consultar el saldo",
    "descripcion": "Como cliente quiero ver mi saldo.",
    "criterios_aceptacion": "Dado un cliente, cuando entra, ve su saldo.",
}


def demasiado(campo):
    return "x" * (LARGOS_MAXIMOS[campo] + 1)


@pytest.mark.parametrize("campo", ["titulo", "descripcion", "criterios_aceptacion"])
def test_crear_story_rechaza_un_texto_demasiado_largo(almacen, po, campo):
    sembrar_feature(almacen)
    with pytest.raises(Rechazo, match="demasiado largo"):
        textos = TEXTOS | {campo: demasiado(campo)}
        servicio.crear_story(almacen, po, None, feature="F-1", **textos)
    assert almacen.listar_stories() == []


@pytest.mark.parametrize("campo", ["titulo", "descripcion", "criterios_aceptacion"])
def test_crear_story_acepta_un_texto_justo_en_el_tope(almacen, po, campo):
    sembrar_feature(almacen)
    texto = "x" * LARGOS_MAXIMOS[campo]
    story = servicio.crear_story(almacen, po, None, feature="F-1", **(TEXTOS | {campo: texto}))
    assert story[campo] == texto


def test_editar_story_rechaza_un_texto_demasiado_largo(almacen, po):
    story = sembrar_story(almacen, sembrar_feature(almacen))
    antes = almacen.obtener_story(story)["descripcion"]
    with pytest.raises(Rechazo, match="demasiado largo"):
        servicio.editar_story(almacen, po, None, story, descripcion=demasiado("descripcion"))
    assert almacen.obtener_story(story)["descripcion"] == antes


def test_un_motivo_demasiado_largo_se_rechaza(almacen, sm):
    story = sembrar_story(almacen, sembrar_feature(almacen))
    with pytest.raises(Rechazo, match="demasiado largo"):
        servicio.marcar_bloqueo(almacen, sm, None, story, True, demasiado("motivo"))
    assert not almacen.obtener_story(story)["bloqueada"]


def test_el_mensaje_dice_el_campo_el_largo_y_el_maximo():
    mensaje = validar_largo("titulo", "x" * 300)
    assert "título" in mensaje and "300" in mensaje and str(LARGOS_MAXIMOS["titulo"]) in mensaje
    assert validar_largo("titulo", "x" * LARGOS_MAXIMOS["titulo"]) is None
    assert validar_largo("titulo", None) is None  # lo vacío lo trata otra regla
