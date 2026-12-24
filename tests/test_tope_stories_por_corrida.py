"""El tope de stories nuevas se cuenta por corrida (FR-024, research R7, D14).

Prueba que D14 no es un defecto del motor: el historial que lee el motor ya viene filtrado por
la ceremonia en curso. Usa el tablero real por HTTP y ningún agente.
"""

import pytest
from conftest import cargar_agente_de_prueba as cargar_agente
from conftest import llamar, sembrar_feature, usar_tablero
from test_motor import agenda, cierre, correr, paso
from test_servidor_mcp import STORY

from ceremonia.compuerta import Parametros
from ceremonia.facilitador import _tablero

pytestmark = pytest.mark.anyio

ID_A = "2026-12-06_10-00-00_story-writing"
ID_B = "2026-12-06_10-30-00_story-writing"


@pytest.fixture
def anyio_backend():
    return "asyncio"


async def crear_dos_en_a(servidor, proyecto):
    url, almacen = servidor
    sembrar_feature(almacen)
    usar_tablero(proyecto, url)
    for _ in range(2):
        await llamar(url, "crear_story", STORY, agente="po", ceremonia=ID_A)
    return _tablero(cargar_agente(proyecto, "sm"), ID_A), _tablero(
        cargar_agente(proyecto, "sm"), ID_B
    )


async def test_el_historial_del_tablero_se_filtra_por_ceremonia(servidor, proyecto):
    tablero_a, tablero_b = await crear_dos_en_a(servidor, proyecto)
    en_a = [h for h in await tablero_a.ver_historial() if h["accion"] == "crear_story"]
    assert len(en_a) == 2
    assert [h for h in await tablero_b.ver_historial() if h["accion"] == "crear_story"] == []


async def test_el_motor_informa_el_maximo_restante_por_corrida(servidor, proyecto):
    tablero_a, tablero_b = await crear_dos_en_a(servidor, proyecto)
    informados = {}
    for id, tablero in ((ID_A, tablero_a), (ID_B, tablero_b)):
        _, hablar = await correr(
            agenda(
                paso("1", "Escritura", "discusion", "po", ("po", "qe"), max_vueltas=1),
                cierre("2"),
                features=True,
                max_stories_nuevas=True,
            ),
            {"po": "Listo.", "qe": "Listo.", "sm": "Listo."},
            tablero=tablero,
            parametros=Parametros(max_stories_nuevas=2),
            puede_crear=("po",),
        )
        informados[id] = [m for quien, m in hablar.max_stories if quien == "po"]
    assert informados[ID_A] == [0]
    assert informados[ID_B] == [2]
