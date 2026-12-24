"""Herramientas del modelo: el tablero por MCP y las consultas por A2A (US3, US4 y US5)."""

import json
from dataclasses import replace
from types import SimpleNamespace

import anyio
import pytest
from conftest import (
    CLAVES,
    EQUIPO,
    editar_yaml,
    llamar,
    sembrar_feature,
    sembrar_story,
    servir_en_hilo,
    usar_tablero,
)
from conftest import (
    cargar_agente_de_prueba as cargar_agente,
)

from agente.__main__ import armar_app
from agente.bucle import Pedido
from agente.entorno import cargar_entorno
from agente.herramientas import (
    herramientas_consulta,
    herramientas_tablero,
    listar_herramientas_tablero,
)
from tablero.almacen_sqlite import AlmacenSqlite
from tablero.servidor_mcp import crear_servidor

pytestmark = pytest.mark.anyio

CEREMONIA = "2026-01-02_10-00-00_refinement"
STORY = {
    "feature": "F-1",
    "titulo": "Story de prueba",
    "descripcion": "Como usuario quiero probar para ver.",
    "criterios_aceptacion": "Dado algo, cuando pasa, entonces se ve.",
}


@pytest.fixture
def anyio_backend():
    return "asyncio"


def pedido(**cambios):
    base = Pedido(
        texto="Hola", conversacion="c1", remitente="usuario", ceremonia=None, profundidad=0
    )
    return replace(base, **cambios)


@pytest.fixture
def tablero(proyecto, servidor):
    """Función que devuelve las herramientas del tablero de un agente, por nombre."""
    url, _ = servidor
    usar_tablero(proyecto, url)

    async def armar(id):
        config = cargar_agente(proyecto, id)
        disponibles = await listar_herramientas_tablero(url, id, CLAVES[id])
        return {h.nombre: h for h in herramientas_tablero(config, disponibles)}

    return armar


# --- historial acotado en ver_story (spec 005, research R4) ---


async def _story_con_historial(servidor, tablero, entradas):
    _, almacen = servidor
    sembrar_feature(almacen)
    po = await tablero("po")
    await po["crear_story"].ejecutar(STORY, pedido())
    for n in range(entradas - 1):
        almacen.agregar_historial(
            {
                "momento": f"2026-01-02T10:00:{n:02d}",
                "agente": "po",
                "rol": "PO",
                "ceremonia": None,
                "elemento": "US-1",
                "accion": f"accion_{n}",
                "cambios": [],
                "pedido": {},
                "resultado": "aceptado",
                "motivo_rechazo": None,
                "intervencion_humana": False,
            }
        )
    return almacen


async def _ver_story(proyecto, servidor, limite):
    url, _ = servidor
    config = cargar_agente(proyecto, "ta")
    disponibles = await listar_herramientas_tablero(url, "ta", CLAVES["ta"])
    herramientas = {h.nombre: h for h in herramientas_tablero(config, disponibles, limite)}
    resultado = await herramientas["ver_story"].ejecutar({"story": "US-1"}, pedido())
    assert not resultado.error
    return json.loads(resultado.texto), herramientas


async def test_ver_story_acota_el_historial(proyecto, servidor, tablero):
    almacen = await _story_con_historial(servidor, tablero, 20)
    completo = almacen.listar_historial(story="US-1")
    datos, herramientas = await _ver_story(proyecto, servidor, 6)
    story = datos["story"]
    assert len(completo) >= 20
    assert story["historial"] == completo[-6:]
    assert story["historial_nota"] == (
        f"historial: últimas 6 de {len(completo)} entradas; "
        'el resto con ver_historial(story="US-1")'
    )
    assert story["criterios_aceptacion"] == STORY["criterios_aceptacion"]
    assert "dor" in story and "registros" in story
    # las demás herramientas no se tocan: ver_historial devuelve todo
    if "ver_historial" in herramientas:
        resultado = await herramientas["ver_historial"].ejecutar({"story": "US-1"}, pedido())
        assert len(json.loads(resultado.texto)["historial"]) >= 20


async def test_ver_story_con_pocas_entradas_no_cambia(proyecto, servidor, tablero):
    await _story_con_historial(servidor, tablero, 3)
    acotado, _ = await _ver_story(proyecto, servidor, 6)
    sin_limite, _ = await _ver_story(proyecto, servidor, None)
    assert acotado == sin_limite
    assert "historial_nota" not in acotado["story"]


async def test_ver_story_sin_limite_no_cambia_nada(proyecto, servidor, tablero):
    almacen = await _story_con_historial(servidor, tablero, 20)
    datos, _ = await _ver_story(proyecto, servidor, None)
    assert datos["story"]["historial"] == almacen.listar_historial(story="US-1")
    assert "historial_nota" not in datos["story"]


# --- tablero (US3) ---


@pytest.mark.parametrize("id", EQUIPO)
async def test_se_ofrecen_las_de_agente_yaml_sin_cambios(proyecto, servidor, tablero, id):
    """SC-002: ni una más ni una menos, con la descripción y el esquema del tablero."""
    herramientas = await tablero(id)
    assert tuple(herramientas) == cargar_agente(proyecto, id).herramientas
    originales = await listar_herramientas_tablero(servidor[0], id, CLAVES[id])
    for nombre, herramienta in herramientas.items():
        assert herramienta.descripcion == originales[nombre].description
        assert herramienta.esquema == originales[nombre].input_schema
        assert herramienta.consultado is None


async def test_pedido_aceptado(servidor, tablero):
    _, almacen = servidor
    sembrar_feature(almacen)
    resultado = await (await tablero("po"))["crear_story"].ejecutar(STORY, pedido())
    assert not resultado.error
    assert "Story US-1 creada en Draft." in resultado.texto
    assert almacen.obtener_story("US-1")["titulo"] == "Story de prueba"


async def test_la_identidad_no_la_elige_el_modelo(servidor, tablero):
    """SC-003: aunque los argumentos traigan otra identidad, el pedido es del agente."""
    _, almacen = servidor
    sembrar_feature(almacen)
    argumentos = STORY | {"agente": "sm", "rol": "SM", "X-Agente": "sm"}
    await (await tablero("po"))["crear_story"].ejecutar(argumentos, pedido())
    [entrada] = almacen.listar_historial()
    assert (entrada["agente"], entrada["rol"], entrada["resultado"]) == ("po", "PO", "aceptado")


async def test_el_rechazo_llega_sin_modificar(servidor, tablero):
    """FR-017"""
    url, almacen = servidor
    story = sembrar_story(almacen, sembrar_feature(almacen))
    argumentos = {"story": story, "estado": "Prioritized"}
    directo = await llamar(url, "cambiar_estado", argumentos, agente="dev-ana")
    resultado = await (await tablero("dev-ana"))["cambiar_estado"].ejecutar(argumentos, pedido())
    assert resultado.error
    assert resultado.texto == directo.content[0].text
    assert almacen.obtener_story(story)["estado"] == "Draft"


async def test_el_tablero_manda_aunque_agente_yaml_permita(proyecto, servidor, tablero):
    """FR-018: doble control."""
    _, almacen = servidor
    sembrar_feature(almacen)
    editar_yaml(
        proyecto / "roles" / "qe" / "agente.yaml",
        lambda datos: datos["herramientas"].append("crear_story"),
    )
    resultado = await (await tablero("qe"))["crear_story"].ejecutar(STORY, pedido())
    assert resultado.error and "PO" in resultado.texto
    assert almacen.listar_stories() == []


async def test_argumentos_invalidos(tablero):
    resultado = await (await tablero("po"))["crear_story"].ejecutar({"titulo": 5}, pedido())
    assert resultado.error and resultado.texto


async def test_tablero_caido_y_de_vuelta(proyecto):
    """FR-019: el agente vuelve a usarlo sin recrear nada."""
    almacen = AlmacenSqlite(proyecto / "tablero.db")
    config = cargar_agente(proyecto, "po")
    puerto = int(config.url_tablero.split(":")[2].split("/")[0])

    def app():
        return crear_servidor(almacen, dict(EQUIPO), dict(CLAVES)).streamable_http_app()

    with servir_en_hilo(app(), puerto):
        disponibles = await listar_herramientas_tablero(config.url_tablero, "po", CLAVES["po"])
    [listar, *_] = herramientas_tablero(config, disponibles)
    caido = await listar.ejecutar({}, pedido())
    assert caido.error
    assert caido.texto == "El tablero no responde. No se pudo usar listar_features."
    with servir_en_hilo(app(), puerto):
        assert not (await listar.ejecutar({}, pedido())).error


# --- ceremonia (US5) ---


async def test_la_ceremonia_sale_como_encabezado(proyecto):
    recibidos = []
    almacen = AlmacenSqlite(proyecto / "tablero.db")
    app = crear_servidor(almacen, dict(EQUIPO), dict(CLAVES)).streamable_http_app()

    async def app_espia(scope, receive, send):
        if scope["type"] == "http":
            recibidos.append(dict(scope["headers"]))
        await app(scope, receive, send)

    config = cargar_agente(proyecto, "po")
    puerto = int(config.url_tablero.split(":")[2].split("/")[0])
    with servir_en_hilo(app_espia, puerto):
        disponibles = await listar_herramientas_tablero(config.url_tablero, "po", CLAVES["po"])
        [listar, *_] = herramientas_tablero(config, disponibles)
        recibidos.clear()
        await listar.ejecutar({}, pedido(ceremonia=CEREMONIA))
        con_ceremonia = list(recibidos)
        recibidos.clear()
        await listar.ejecutar({}, pedido())
    assert con_ceremonia and recibidos
    assert all(e[b"x-ceremonia"] == CEREMONIA.encode() for e in con_ceremonia)
    assert all(b"x-ceremonia" not in encabezados for encabezados in recibidos)
    assert all(e[b"x-agente"] == b"po" for e in con_ceremonia + recibidos)


# --- consultas (US4) ---


def consultas(proyecto, id, **cambios_entorno):
    entorno = replace(cargar_entorno(proyecto), **cambios_entorno)
    return {h.nombre: h for h in herramientas_consulta(cargar_agente(proyecto, id), entorno)}


@pytest.mark.parametrize(
    ("id", "esperadas"),
    [
        ("po", ["sm", "ta", "qe", "dev-ana", "dev-bruno"]),
        ("dev-ana", ["sm", "po", "ta", "qe", "dev-bruno"]),
        ("dev-bruno", ["sm", "po", "ta", "qe", "dev-ana"]),
    ],
)
async def test_una_consulta_por_agente_consultable(proyecto, id, esperadas):
    """FR-020"""
    assert list(consultas(proyecto, id)) == [f"consultar_{otro}" for otro in esperadas]


async def test_solo_se_consulta_a_los_listados(proyecto):
    editar_yaml(proyecto / "roles" / "po" / "agente.yaml", lambda d: d.update(consultas=["qe"]))
    assert list(consultas(proyecto, "po")) == ["consultar_qe"]


async def test_descripcion_y_esquema_de_una_consulta(proyecto):
    herramienta = consultas(proyecto, "qe")["consultar_po"]
    assert herramienta.descripcion == (
        "Le hace una pregunta a Product Owner (PO) y devuelve su respuesta. "
        "Conviene usarla para: Dudas de prueba sobre po."
    )
    assert list(herramienta.esquema["properties"]) == ["pregunta"]
    assert herramienta.esquema["properties"]["pregunta"]["type"] == "string"
    assert herramienta.esquema["required"] == ["pregunta"]
    assert herramienta.consultado == "Product Owner"


async def test_consulta_con_respuesta(proyecto, levantar_agente):
    po = levantar_agente("po", [{"texto": "Se muestra un mensaje."}])
    resultado = await consultas(proyecto, "qe")["consultar_po"].ejecutar(
        {"pregunta": "¿Qué pasa si falla?"}, pedido()
    )
    assert (resultado.texto, resultado.error) == ("Se muestra un mensaje.", False)
    [mensaje] = po.pedidos[0]["mensajes"]
    assert mensaje["texto"] == "[Mensaje de Quality Engineer (qe)]\n¿Qué pasa si falla?"


@pytest.mark.parametrize("argumentos", [{}, {"pregunta": "  "}, {"pregunta": 5}])
async def test_consulta_sin_pregunta(proyecto, argumentos):
    resultado = await consultas(proyecto, "qe")["consultar_po"].ejecutar(argumentos, pedido())
    assert (resultado.texto, resultado.error) == ("Falta la pregunta para Product Owner.", True)


@pytest.mark.parametrize(("maximo", "profundidad"), [(2, 2), (2, 3), (0, 0)])
async def test_limite_de_profundidad(proyecto, levantar_agente, maximo, profundidad):
    """FR-022: al llegar al máximo no se envía nada, pida lo que pida el modelo."""
    po = levantar_agente("po", [{"texto": "No tenía que llegar."}])
    herramienta = consultas(proyecto, "qe", max_profundidad_consultas=maximo)["consultar_po"]
    resultado = await herramienta.ejecutar(
        {"pregunta": "¿?", "profundidad": 0}, pedido(profundidad=profundidad)
    )
    assert resultado.error
    assert resultado.texto == (
        f"No podés consultar a Product Owner: esta conversación ya tiene {profundidad} consultas "
        "encadenadas, que es el máximo. Respondé con lo que sabés."
    )
    assert po.pedidos == []


async def test_consulta_a_un_agente_no_levantado(proyecto):
    """FR-023"""
    resultado = await consultas(proyecto, "qe")["consultar_po"].ejecutar(
        {"pregunta": "¿?"}, pedido()
    )
    assert resultado.error
    assert resultado.texto == "Product Owner no está disponible. Seguí sin su respuesta."


async def test_consulta_que_no_responde_a_tiempo(proyecto, levantar_agente):
    def demorar(responder):
        async def responder_lento(*argumentos):
            await anyio.sleep(3)
            return await responder(*argumentos)

        return responder_lento

    levantar_agente("po", [{"texto": "Tarde."}], envolver=demorar)
    herramienta = consultas(proyecto, "qe", tiempo_maximo_consulta=1.5)["consultar_po"]
    resultado = await herramienta.ejecutar({"pregunta": "¿?"}, pedido())
    assert resultado.error
    assert resultado.texto == (
        "Product Owner no respondió en 1.5 segundos. Seguí sin su respuesta."
    )


async def test_consulta_que_devuelve_un_error(proyecto, levantar_agente):
    levantar_agente("po", [])
    resultado = await consultas(proyecto, "qe")["consultar_po"].ejecutar(
        {"pregunta": "¿?"}, pedido()
    )
    assert resultado.error
    assert resultado.texto.startswith("Product Owner no pudo responder: ")
    assert "guion" in resultado.texto


def test_el_agente_pasa_el_limite_de_historial(monkeypatch):
    recibido = []

    class Cortar(Exception):
        pass

    def espia(config, disponibles, max_entradas_historial=None):
        recibido.append(max_entradas_historial)
        raise Cortar  # no hace falta armar el resto de la app

    monkeypatch.setattr("agente.__main__.herramientas_tablero", espia)
    entorno = SimpleNamespace(max_entradas_historial=3)
    with pytest.raises(Cortar):
        armar_app(None, entorno, None, {}, None)
    assert recibido == [3]
