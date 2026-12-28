"""Un pedido A2A sin credencial no puede decidir la cadena (spec 012, hallazgo H1 del mapeo OWASP).

El servidor A2A de cada agente no autenticaba a quien le escribía: leía la acción `cadena` de la
metadata del mensaje, también `aprobar` y `rechazar`, de cualquier proceso local. El 28/12/2026 la
primera versión de estas pruebas lo demostró (un POST sin `Authorization` rechazó una cadena en
espera: respuesta 200 y la cadena quedó cortada). Ahora el agente exige la clave de A2A de la
levantada (como la spec 008 con el tablero) y estas pruebas afirman lo que tiene que pasar: el
pedido sin credencial se rechaza y la cadena en espera queda como estaba.

El remitente (`remitente` en la metadata) sigue siendo autodeclarado: la clave prueba que el pedido
viene del equipo o de quien lo levantó, no cuál de ellos lo manda. Y quien pueda leer
`datos/clave-a2a` o el entorno de los agentes (otro programa del mismo usuario) la tiene.
"""

# ruff: noqa: F811
# (`raiz` es la fixture de test_cadena_comando, importada para usarla en estas pruebas)

from dataclasses import replace

import httpx2
import pytest
from conftest import CLAVE_A2A, cargar_agente_de_prueba, enviar
from test_agente_a2a import send_message
from test_cadena_comando import (  # noqa: F401
    ID,
    cadena_json,
    decisiones_de,
    escribir_espera,
    raiz,
)

import equipo.__main__ as comando
from agente.cliente_a2a import ErrorConsulta
from agente.cliente_a2a import enviar as enviar_sin_clave
from agente.servidor_a2a import crear_app

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


async def sin_credencial(agente, **metadata):
    """POST directo al agente, como lo haría cualquier proceso local: sin `Authorization`."""
    async with httpx2.AsyncClient(timeout=20) as http:
        return await http.post(
            agente.url, headers={"A2A-Version": "1.0"}, json=send_message(metadata=metadata)
        )


async def test_rechazar_sin_credencial_no_corta_la_cadena(levantar_agente, raiz):
    escribir_espera(raiz)
    sm = levantar_agente("sm", [])
    respuesta = await sin_credencial(sm, cadena="rechazar", motivo="Intruso")
    assert respuesta.status_code == 401, respuesta.text
    estado = cadena_json(raiz, ID)
    assert estado["estado"] == "esperando_aprobacion"
    assert estado["eslabones"][7]["aprobacion"]["estado"] == "pendiente"


async def test_aprobar_sin_credencial_no_llega_a_la_cadena(levantar_agente, raiz):
    escribir_espera(raiz)
    sm = levantar_agente("sm", [])
    respuesta = await sin_credencial(sm, cadena="aprobar")
    assert respuesta.status_code == 401, respuesta.text
    estado = cadena_json(raiz, ID)
    assert estado["estado"] == "esperando_aprobacion"
    assert estado["eslabones"][7]["aprobacion"]["estado"] == "pendiente"


async def test_una_clave_equivocada_tampoco_pasa(levantar_agente, raiz):
    escribir_espera(raiz)
    sm = levantar_agente("sm", [])
    async with httpx2.AsyncClient(timeout=20, headers={"Authorization": "Bearer otra"}) as http:
        respuesta = await http.post(
            sm.url,
            headers={"A2A-Version": "1.0"},
            json=send_message(metadata={"cadena": "rechazar", "motivo": "Intruso"}),
        )
    assert respuesta.status_code == 401
    assert cadena_json(raiz, ID)["estado"] == "esperando_aprobacion"


async def test_con_la_clave_de_la_levantada_el_pedido_llega(levantar_agente, raiz):
    escribir_espera(raiz)
    sm = levantar_agente("sm", [])
    respuesta, _ = await enviar(
        sm.url, "No.", metadata={"cadena": "rechazar", "motivo": "Faltan criterios"}, tiempo=30
    )
    assert respuesta.startswith(f"Cadena rechazada: {ID} (Faltan criterios).")
    assert cadena_json(raiz, ID)["estado"] == "cortada"


async def test_la_tarjeta_del_agente_sigue_siendo_publica(levantar_agente):
    po = levantar_agente("po", [])
    async with httpx2.AsyncClient(timeout=20) as http:
        respuesta = await http.get(f"{po.url}.well-known/agent-card.json")
    assert respuesta.status_code == 200


async def test_el_rechazo_no_muestra_la_clave_y_queda_en_el_log(levantar_agente):
    po = levantar_agente("po", [])
    respuesta = await sin_credencial(po)
    assert CLAVE_A2A not in respuesta.text
    assert "sin la clave de A2A" in po.log.read_text(encoding="utf-8")
    assert po.pedidos == []  # el modelo no se enteró


async def test_el_cliente_sin_clave_recibe_un_error_que_lo_explica(levantar_agente):
    po = levantar_agente("po", [])
    with pytest.raises(ErrorConsulta) as error:
        await enviar_sin_clave(po.url, "Hola", tiempo=20, clave=None)
    assert "clave de A2A" in str(error.value)


def test_un_agente_sin_clave_de_a2a_no_arranca(proyecto):
    config = replace(cargar_agente_de_prueba(proyecto, "po"), clave_a2a="")
    with pytest.raises(ValueError, match="clave de A2A"):
        crear_app(config, None, None)


# --- los comandos `equipo cadena aprobar` y `rechazar` mandan la credencial ---


def test_equipo_cadena_rechazar_manda_la_credencial(levantar_agente, raiz, capsys):
    escribir_espera(raiz)
    levantar_agente("sm", [])
    # rechazar sale con 1 a propósito: la cadena queda detenida
    assert comando.main(["cadena", "rechazar", "Faltan criterios"], raiz=raiz) == 1
    assert "Cadena rechazada" in capsys.readouterr().out
    assert cadena_json(raiz, ID)["estado"] == "cortada"


def test_equipo_cadena_aprobar_manda_la_credencial(levantar_agente, raiz, capsys):
    """Con solo el SM levantado `aprobar` pasa la puerta y se frena en lo siguiente: los demás
    agentes no están levantados. Lo que importa es que NO es un rechazo por credencial."""
    escribir_espera(raiz)
    levantar_agente("sm", [])
    assert comando.main(["cadena", "aprobar"], raiz=raiz) == 1
    error = capsys.readouterr().err
    assert "No están levantados" in error
    assert "clave de A2A" not in error


def test_sin_la_clave_guardada_el_comando_avisa_y_no_registra_nada(
    levantar_agente, raiz, capsys
):
    escribir_espera(raiz)
    levantar_agente("sm", [])
    (raiz / "datos" / "clave-a2a").unlink()
    assert comando.main(["cadena", "rechazar", "Faltan criterios"], raiz=raiz) == 1
    assert "clave de A2A" in capsys.readouterr().err
    assert cadena_json(raiz, ID)["estado"] == "esperando_aprobacion"
    assert not decisiones_de(raiz)  # no quedó una decisión en el historial sin aplicar


def test_con_una_clave_vieja_el_comando_explica_que_se_levanto_de_nuevo(
    levantar_agente, raiz, capsys
):
    escribir_espera(raiz)
    levantar_agente("sm", [])
    (raiz / "datos" / "clave-a2a").write_text("la-de-una-levantada-anterior", encoding="utf-8")
    assert comando.main(["cadena", "rechazar", "Faltan criterios"], raiz=raiz) == 1
    assert "no aceptó la clave de A2A" in capsys.readouterr().err
    assert cadena_json(raiz, ID)["estado"] == "esperando_aprobacion"
