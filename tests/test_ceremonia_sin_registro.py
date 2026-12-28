"""Si el tablero no registra la ceremonia en curso, la ceremonia no arranca (spec 013).

No se sigue sin la protección: la cadena se detiene con un motivo claro, y la ceremonia no habla
con ningún agente ni toca el tablero.
"""

# ruff: noqa: F811
# (`raiz` es la fixture de test_cadena_comando, importada para usarla en estas pruebas)

import pytest
from conftest import sembrar_feature, story_simulada, tablero_simulado
from test_cadena_comando import (  # noqa: F401
    cadena_json,
    esperar_estado,
    iniciar,
    levantar_todos,
    raiz,
)
from test_motor import agenda, cierre, correr, turnos

from tablero import servicio
from tablero.servicio import Rechazo

MOTIVO = "no se pudo registrar la ceremonia en curso en el tablero"


def tablero_que(registrar):
    tablero = tablero_simulado([story_simulada("US-1")])
    tablero.registrar_ceremonia = registrar
    return tablero


async def roto(_ceremonia):
    raise RuntimeError("el tablero rechazó registrar_ceremonia")


# --- el motor ---


@pytest.mark.anyio
async def test_la_ceremonia_se_registra_al_empezar_y_se_cierra_al_terminar():
    registros = []

    async def registrar(ceremonia):
        registros.append(ceremonia)

    corrida, _ = await correr(
        agenda(cierre("1")),
        {"sm": ["Decisiones: ninguna. Pendiente: nada."]},
        tablero=tablero_que(registrar),
    )
    assert registros == [corrida.id, None]
    assert corrida.como_termino != "interrumpida"


@pytest.mark.anyio
async def test_si_no_se_puede_registrar_la_ceremonia_no_arranca():
    corrida, hablar = await correr(
        agenda(), {"sm": ["No tenía que hablar."]}, tablero=tablero_que(roto)
    )
    assert corrida.como_termino == "interrumpida"
    assert corrida.motivo.startswith(MOTIVO) and "sin ese registro" in corrida.motivo
    assert "el tablero rechazó registrar_ceremonia" in corrida.motivo
    assert turnos(corrida) == []
    assert hablar.recibidos == []  # ningún agente se enteró


@pytest.mark.anyio
async def test_un_fallo_al_cerrar_el_registro_no_cambia_como_termino_la_ceremonia():
    llamadas = []

    async def registrar(ceremonia):
        llamadas.append(ceremonia)
        if ceremonia is None:
            raise RuntimeError("no se pudo cerrar")

    corrida, _ = await correr(
        agenda(cierre("1")),
        {"sm": ["Decisiones: ninguna. Pendiente: nada."]},
        tablero=tablero_que(registrar),
    )
    assert corrida.como_termino != "interrumpida"  # ya había terminado
    assert llamadas[-1] is None


# --- la cadena, de punta a punta con los seis agentes y el tablero real ---


@pytest.mark.lento
@pytest.mark.anyio
async def test_la_cadena_se_detiene_con_un_motivo_claro_si_el_tablero_no_registra_la_ceremonia(
    levantar_agente, raiz, servidor, monkeypatch
):
    def rechazar(*_, **__):
        raise Rechazo("El registro de ceremonias está caído.", "permiso_rol")

    monkeypatch.setattr(servicio, "registrar_ceremonia", rechazar)
    sembrar_feature(servidor[1])
    agentes = levantar_todos(
        levantar_agente
    )  # sin guion: si algún agente hablara, fallaría otra cosa
    respuesta, _ = await iniciar(agentes["sm"])
    id = respuesta.splitlines()[0].removeprefix("Cadena iniciada: ")
    estado = await esperar_estado(raiz, id, ("cortada",))
    primero = estado["eslabones"][0]
    assert primero["estado"] == "interrumpido"
    assert primero["motivo"].startswith(MOTIVO)
    assert "El registro de ceremonias está caído." in primero["motivo"]
    assert estado["tramos"][0]["motivo_fin"] == primero["motivo"]
    assert [e["estado"] for e in estado["eslabones"][1:]] == ["pendiente"] * 8
    for agente in agentes.values():  # nadie habló con el modelo
        assert agente.pedidos == []
    assert servidor[1].ceremonia_en_curso() is None
    # el aviso quedó en el log del SM
    assert "No se pudo registrar la ceremonia en curso" in agentes["sm"].log.read_text(
        encoding="utf-8"
    )
