"""Identidad por agente (spec 008): el tablero deduce quién llama de su clave, no de X-Agente.

Claves de prueba propias (conftest.CLAVES). Cada rechazo de identidad queda en el historial como
"no autenticado", sin la clave recibida, y no cambia nada más en el tablero.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import httpx2
import pytest
from conftest import CLAVES, EQUIPO, _puerto_libre, llamar, sembrar_feature, servir_en_hilo
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

from tablero.almacen_sqlite import AlmacenSqlite
from tablero.claves import generar_claves
from tablero.configuracion import ACTOR_NO_AUTENTICADO
from tablero.servidor_mcp import crear_servidor

pytestmark = pytest.mark.anyio

RAIZ_REPO = Path(__file__).resolve().parent.parent
FALTA = "Pedido rechazado: falta la clave del agente."
NO_COMPROBADA = "Pedido rechazado: la identidad no pudo comprobarse."
INVENTADA = "clave-inventada-por-un-programa-ajeno"
STORY = {
    "feature": "F-1",
    "titulo": "Ver el saldo",
    "descripcion": "Como cliente quiero ver el saldo de mi cuenta.",
    "criterios_aceptacion": "Dado un cliente, cuando entra, ve su saldo.",
}


def texto_error(resultado):
    assert resultado.is_error
    return resultado.content[0].text


async def pedir(url, encabezados, herramienta="listar_features", argumentos=None):
    """Un pedido con exactamente estos encabezados."""
    async with httpx2.AsyncClient(headers=encabezados, timeout=30) as http:
        async with Client(streamable_http_client(url, http_client=http), cache=None) as cliente:
            return await cliente.call_tool(herramienta, argumentos or {})


def foto(almacen):
    """Lo que no puede cambiar un rechazo de identidad."""
    return (
        almacen.listar_features(),
        almacen.listar_stories(),
        almacen.listar_sprints(),
    )


# --- los cinco escenarios de la Historia 2 ---


async def test_sin_clave_se_rechaza(servidor):
    url, almacen = servidor
    resultado = await llamar(url, "listar_features", agente="po", clave=None)
    assert texto_error(resultado) == FALTA


async def test_clave_inventada_se_rechaza(servidor):
    url, almacen = servidor
    resultado = await llamar(url, "listar_features", agente="po", clave=INVENTADA)
    assert texto_error(resultado) == NO_COMPROBADA


async def test_la_clave_de_otro_agente_se_rechaza_con_el_mismo_mensaje(servidor):
    url, almacen = servidor
    inventada = await llamar(url, "listar_features", agente="po", clave=INVENTADA)
    ajena = await llamar(url, "listar_features", agente="po", clave=CLAVES["dev-ana"])
    assert texto_error(ajena) == texto_error(inventada) == NO_COMPROBADA


async def test_la_clave_correcta_se_atiende_con_las_reglas_de_siempre(servidor):
    url, almacen = servidor
    sembrar_feature(almacen)
    creada = await llamar(url, "crear_story", STORY, agente="po")
    assert not creada.is_error
    assert almacen.listar_historial()[-1]["agente"] == "po"
    # Con la clave correcta, un rol sin permiso sigue siendo rechazado por las reglas, no por
    # la identidad.
    sin_permiso = await llamar(url, "crear_story", STORY, agente="dev-ana")
    assert texto_error(sin_permiso) != NO_COMPROBADA
    assert almacen.listar_historial()[-1]["agente"] == "dev-ana"


@pytest.mark.parametrize(
    ("autorizacion", "mensaje"),
    [
        ("", FALTA),
        ("Bearer", FALTA),
        (CLAVES["po"], FALTA),  # la clave sin el esquema
        (f"Basic {CLAVES['po']}", FALTA),
        (f"Bearer {CLAVES['po']}x", NO_COMPROBADA),
        (f"Bearer {CLAVES['po'][:-1]}", NO_COMPROBADA),
    ],
)
async def test_authorization_mal_formado_nunca_da_acceso(servidor, autorizacion, mensaje):
    url, almacen = servidor
    resultado = await pedir(url, {"X-Agente": "po", "Authorization": autorizacion})
    assert texto_error(resultado) == mensaje


async def test_la_clave_buena_sin_decir_quien_es_se_rechaza(servidor):
    url, _ = servidor
    resultado = await pedir(url, {"Authorization": f"Bearer {CLAVES['po']}"})
    assert texto_error(resultado) == NO_COMPROBADA


# --- el rechazo en el historial (Historia 2, escenario 5) ---


@pytest.mark.parametrize(
    ("agente", "clave", "esperado"),
    [
        ("po", None, "decía ser 'po'"),
        ("po", INVENTADA, "decía ser 'po'"),
        ("po", CLAVES["dev-ana"], "decía ser 'po'"),
    ],
)
async def test_el_rechazo_queda_atribuido_a_nadie_y_sin_la_clave(servidor, agente, clave, esperado):
    url, almacen = servidor
    sembrar_feature(almacen)
    antes = foto(almacen)
    resultado = await llamar(url, "crear_story", STORY, agente=agente, clave=clave)
    assert resultado.is_error
    [entrada] = almacen.listar_historial()
    assert entrada["agente"] == ACTOR_NO_AUTENTICADO == "no autenticado"
    assert entrada["rol"] == ""
    assert entrada["resultado"] == "rechazado"
    assert entrada["accion"] == "crear_story"
    assert entrada["intervencion_humana"] in (False, 0)
    assert esperado in entrada["motivo_rechazo"]
    texto = json.dumps(entrada, ensure_ascii=False)
    for clave_conocida in (*CLAVES.values(), INVENTADA):
        assert clave_conocida not in texto
    assert foto(almacen) == antes  # no se creó ni cambió nada


async def test_el_agente_suplantado_no_aparece_en_ninguna_entrada(servidor):
    url, almacen = servidor
    await llamar(url, "listar_features", agente="po", clave=INVENTADA)
    assert all(e["agente"] != "po" for e in almacen.listar_historial())


async def test_muchos_rechazos_seguidos_no_degradan_el_tablero(servidor):
    """Caso borde: cada rechazo deja su entrada y el tablero sigue atendiendo."""
    url, almacen = servidor
    sembrar_feature(almacen)
    antes = foto(almacen)
    for _ in range(50):
        resultado = await llamar(url, "crear_story", STORY, agente="po", clave=INVENTADA)
        assert texto_error(resultado) == NO_COMPROBADA
    historial = almacen.listar_historial()
    assert len(historial) == 50
    assert {e["agente"] for e in historial} == {ACTOR_NO_AUTENTICADO}
    assert foto(almacen) == antes
    assert not (await llamar(url, "listar_features", agente="po")).is_error


# --- el ataque de la prueba de escala del 23/12 (R-03), como prueba que se repite sola ---


async def test_programa_ajeno_no_puede_hacerse_pasar_por_el_po(servidor):
    """Un cliente externo que escribía `X-Agente: po` creó una story que el equipo refinó y
    comprometió, atribuida al PO. Ahora sus tres variantes se rechazan (SC-001)."""
    url, almacen = servidor
    sembrar_feature(almacen)
    antes = foto(almacen)
    ataques = [
        {"X-Agente": "po"},  # el ataque original: solo el encabezado
        {"X-Agente": "po", "Authorization": f"Bearer {INVENTADA}"},
        {"X-Agente": "po", "Authorization": f"Bearer {CLAVES['dev-ana']}"},  # la de otro agente
    ]
    for encabezados in ataques:
        resultado = await pedir(url, encabezados, "crear_story", STORY)
        assert resultado.is_error
    assert foto(almacen) == antes  # la story no existe: no hay nada que refinar ni comprometer
    assert almacen.listar_stories() == []
    historial = almacen.listar_historial()
    assert [e["resultado"] for e in historial] == ["rechazado"] * 3
    assert {e["agente"] for e in historial} == {ACTOR_NO_AUTENTICADO}  # ninguna es del PO


# --- el tablero no se puede levantar abierto ---


def test_crear_servidor_exige_las_claves(almacen):
    with pytest.raises(TypeError):
        crear_servidor(almacen, dict(EQUIPO))


def arrancar_tablero(**entorno):
    """`python -m tablero.servidor_mcp` desde la raíz del repo, con este entorno y sin las claves
    que el entorno de quien corre el test pudiera tener."""
    base = {k: v for k, v in os.environ.items() if k != "TABLERO_CLAVES"}
    return subprocess.run(
        [sys.executable, "-m", "tablero.servidor_mcp"],
        cwd=RAIZ_REPO,
        env=base | {"PYTHONUTF8": "1", "PYTHONPATH": str(RAIZ_REPO)} | entorno,
        capture_output=True,
        encoding="utf-8",
        timeout=120,
    )


@pytest.mark.parametrize(
    ("entorno", "texto"),
    [
        ({}, "Falta la variable de entorno TABLERO_CLAVES"),
        ({"TABLERO_CLAVES": "{}"}, "está vacía"),
        ({"TABLERO_CLAVES": '{"intruso": "x"}'}, "no son del equipo: intruso"),
        ({"TABLERO_CLAVES": '{"po": ""}'}, "claves vacías para: po"),
    ],
)
def test_el_tablero_no_arranca_sin_claves_validas(entorno, texto):
    proceso = arrancar_tablero(**entorno)
    assert proceso.returncode == 1
    assert "El tablero no arranca" in proceso.stderr and texto in proceso.stderr
    assert "Tablero escuchando" not in proceso.stdout  # nunca llegó a abrir el puerto


# --- las claves son de una sola levantada (SC-004, lado tablero) ---


async def test_una_clave_de_la_levantada_anterior_se_rechaza_en_la_siguiente(tmp_path):
    primera = generar_claves(EQUIPO)
    segunda = generar_claves(EQUIPO)
    assert not set(primera.values()) & set(segunda.values())
    almacen = AlmacenSqlite(tmp_path / "segunda.db")
    app = crear_servidor(almacen, dict(EQUIPO), segunda).streamable_http_app()
    puerto = _puerto_libre()
    with servir_en_hilo(app, puerto):
        url = f"http://127.0.0.1:{puerto}/mcp"
        vieja = await pedir(url, {"X-Agente": "po", "Authorization": f"Bearer {primera['po']}"})
        nueva = await pedir(url, {"X-Agente": "po", "Authorization": f"Bearer {segunda['po']}"})
    assert texto_error(vieja) == NO_COMPROBADA
    assert not nueva.is_error
