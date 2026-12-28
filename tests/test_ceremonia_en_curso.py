"""El tablero conoce la ceremonia en curso y no acepta escrituras que no la declaran (spec 013).

La registra el programa que facilita las ceremonias, con la credencial del SM; ningún rol tiene esa
herramienta. Mientras hay una ceremonia en curso, un agente que escribe tiene que declarar esa
misma; durante una retrospectiva en curso, ningún agente escribe, declare lo que declare.
"""

import asyncio

import pytest
from conftest import CLAVES, EQUIPO, sembrar_feature, sembrar_story

from agente.herramientas import conectar_tablero
from tablero import servicio
from tablero.integridad import verificar_historial
from tablero.servicio import Rechazo

REFINEMENT = "2026-12-28_10-00-00_refinement"
RETRO = "2026-12-28_11-00-00_retrospectiva"


def _story(almacen):
    existentes = almacen.listar_stories()
    return existentes[0]["id"] if existentes else sembrar_story(almacen, sembrar_feature(almacen))


def escribir(almacen, ceremonia, identidad="po"):
    story = _story(almacen)
    return servicio.editar_story(almacen, EQUIPO[identidad], ceremonia, story, titulo="Otro")


def regla_del_rechazo(almacen, ceremonia, identidad="po"):
    with pytest.raises(Rechazo):
        escribir(almacen, ceremonia, identidad)
    return [e for e in almacen.listar_historial() if e["resultado"] == "rechazado"][-1]["regla"]


def test_sin_ceremonia_en_curso_rige_lo_de_siempre(almacen):
    assert almacen.ceremonia_en_curso() is None
    escribir(almacen, None)  # sin declarar nada
    escribir(almacen, REFINEMENT)  # declarando una ceremonia cualquiera
    assert regla_del_rechazo(almacen, RETRO) == "solo_lectura"  # la regla de la spec 010


def test_el_sm_registra_y_cierra_la_ceremonia_en_curso(almacen):
    servicio.registrar_ceremonia(almacen, EQUIPO["sm"], None, REFINEMENT)
    assert almacen.ceremonia_en_curso() == REFINEMENT
    servicio.registrar_ceremonia(almacen, EQUIPO["sm"], None, None)
    assert almacen.ceremonia_en_curso() is None
    entradas = [e for e in almacen.listar_historial() if e["accion"] == "registrar_ceremonia"]
    assert [e["resultado"] for e in entradas] == ["aceptado", "aceptado"]


@pytest.mark.parametrize("agente", ["po", "dev-ana", "ta", "qe"])
def test_los_demas_roles_no_pueden_registrar_la_ceremonia(almacen, agente):
    with pytest.raises(Rechazo):
        servicio.registrar_ceremonia(almacen, EQUIPO[agente], None, REFINEMENT)
    assert almacen.ceremonia_en_curso() is None
    ultima = almacen.listar_historial()[-1]
    assert ultima["regla"] == "permiso_rol" and ultima["agente"] == agente


def test_una_ceremonia_con_formato_invalido_se_rechaza(almacen):
    with pytest.raises(Rechazo):
        servicio.registrar_ceremonia(almacen, EQUIPO["sm"], None, "no-es-una-ceremonia")
    assert almacen.listar_historial()[-1]["regla"] == "ceremonia_invalida"


def test_con_una_ceremonia_en_curso_hay_que_declarar_esa_misma(almacen):
    servicio.registrar_ceremonia(almacen, EQUIPO["sm"], None, REFINEMENT)
    escribir(almacen, REFINEMENT)  # la declara bien: pasa
    assert regla_del_rechazo(almacen, None) == "ceremonia_en_curso"  # omitiéndola
    assert regla_del_rechazo(almacen, "2026-12-28_10-30-00_planning") == "ceremonia_en_curso"


def test_durante_la_retrospectiva_nadie_escribe_declare_lo_que_declare(almacen):
    servicio.registrar_ceremonia(almacen, EQUIPO["sm"], None, RETRO)
    for declarada in (None, RETRO, REFINEMENT):
        assert regla_del_rechazo(almacen, declarada) == "solo_lectura"
    assert regla_del_rechazo(almacen, REFINEMENT, identidad="sm") == "solo_lectura"
    story = _story(almacen)
    assert servicio.ver_story(almacen, EQUIPO["po"], None, story)  # leer, sí


def test_la_persona_no_queda_afectada_y_puede_cerrar_una_ceremonia_colgada(almacen):
    servicio.registrar_ceremonia(almacen, EQUIPO["sm"], None, RETRO)
    assert servicio.cerrar_ceremonia_en_curso(almacen) == RETRO
    assert almacen.ceremonia_en_curso() is None
    escribir(almacen, None)


def test_registrar_y_rechazar_dejan_un_historial_integro(almacen):
    servicio.registrar_ceremonia(almacen, EQUIPO["sm"], None, RETRO)
    regla_del_rechazo(almacen, None)
    servicio.registrar_ceremonia(almacen, EQUIPO["sm"], None, None)
    assert verificar_historial(almacen.listar_historial_con_hash()).integro


def test_por_http_el_tablero_aplica_la_regla_a_quien_escribe(servidor):
    url, almacen = servidor
    story = sembrar_story(almacen, sembrar_feature(almacen))

    async def llamar(id_agente, herramienta, argumentos, ceremonia=None):
        async with conectar_tablero(url, id_agente, CLAVES[id_agente], ceremonia) as c:
            return await c.call_tool(herramienta, argumentos)

    registrado = asyncio.run(llamar("sm", "registrar_ceremonia", {"ceremonia": RETRO}))
    assert not registrado.is_error
    editar = {"story": story, "titulo": "Otro"}
    for ceremonia in (None, REFINEMENT, RETRO):
        assert asyncio.run(llamar("po", "editar_story", editar, ceremonia)).is_error
    intruso = asyncio.run(llamar("po", "registrar_ceremonia", {"ceremonia": None}))
    assert intruso.is_error and almacen.ceremonia_en_curso() == RETRO
    asyncio.run(llamar("sm", "registrar_ceremonia", {"ceremonia": None}))
    assert not asyncio.run(llamar("po", "editar_story", editar)).is_error
