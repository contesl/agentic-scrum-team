"""Apertura de la segunda ronda según `segunda_ronda_desde` (spec 005, FR-023, D12)."""

import pytest
from test_motor import ESTIMADORES, agenda, bloque, cierre, correr, paso, textos

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


def guion(primera, segunda=None):
    """Primera ronda, y si se da la segunda, también la explicación y la re-estimación."""
    respuestas = {"sm": "Resumen."}
    for posicion, agente in enumerate(ESTIMADORES):
        respuestas[agente] = [f"Estimación: {primera[posicion]}"]
        if segunda is not None:
            respuestas[agente] += [f"Explica {agente}.", f"Estimación: {segunda[posicion]}"]
    respuestas["dev-ana"].append("Registrado.")
    return respuestas


async def estimar(respuestas, max_story=40, **extra):
    corrida, hablar = await correr(
        agenda(
            bloque(
                paso(
                    "2.1", "Estimación", "ronda_independiente", "sm", ESTIMADORES, estimacion=True
                ),
                max_turnos=max_story,
            ),
            cierre("3"),
            **extra,
        ),
        respuestas,
        puede_estimar=ESTIMADORES,
    )
    return corrida, corrida.pasos[0], hablar


async def test_con_1_una_posicion_de_distancia_abre_la_segunda_ronda():
    corrida, registro, hablar = await estimar(
        guion((5, 8, 5, 5), (5, 8, 8, 8)), segunda_ronda_desde=1
    )
    assert len(registro.estimacion.rondas) == 2
    assert len(registro.turnos) == 13  # ronda, discusión, ronda y registro
    assert (registro.estimacion.divergente, registro.estimacion.final) == (False, 8)
    _, discusion, _ = textos(hablar, "qe")
    assert "Las estimaciones fueron distintas:" in discusion
    assert "Dev Ana (el más bajo, 5) y Dev Bruno (el más alto, 8): expliquen" in discusion
    assert corrida.como_termino == "completa"


async def test_por_defecto_una_posicion_no_la_abre():
    _, registro, _ = await estimar(guion((5, 8, 5, 5)))
    assert len(registro.estimacion.rondas) == 1
    assert registro.estimacion.final == 5


async def test_una_primera_ronda_unanime_nunca_la_abre():
    _, registro, _ = await estimar(guion((5, 5, 5, 5)), segunda_ronda_desde=1)
    assert len(registro.estimacion.rondas) == 1


async def test_hay_una_sola_ronda_extra_y_ante_empate_gana_la_mayor():
    _, registro, _ = await estimar(guion((5, 8, 5, 5), (5, 8, 5, 8)), segunda_ronda_desde=1)
    estimacion = registro.estimacion
    assert len(estimacion.rondas) == 2
    assert (estimacion.divergente, estimacion.final, estimacion.diferencia_anotada) == (
        False,
        8,
        None,
    )


async def test_el_maximo_solo_si_despues_la_distancia_supera_2():
    _, registro, _ = await estimar(guion((5, 8, 5, 5), (2, 8, 2, 2)), segunda_ronda_desde=1)
    estimacion = registro.estimacion
    assert (estimacion.divergente, estimacion.final) == (True, 8)
    assert estimacion.diferencia_anotada == "Dev Ana 2, Dev Bruno 8"


async def test_sin_turnos_en_la_story_la_segunda_ronda_corta_como_cualquier_limite():
    corrida, registro, _ = await estimar(guion((5, 8, 5, 5)), max_story=6, segunda_ronda_desde=1)
    assert registro.termino_por == "limite_story"
    assert len(registro.estimacion.rondas) == 1
    assert (registro.estimacion.final, registro.estimacion.diferencia_anotada) == (5, None)
    assert corrida.como_termino == "completa"
