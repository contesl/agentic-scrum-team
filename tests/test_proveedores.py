"""Proveedores de modelo (FR-026 a FR-028, FR-030). Sin red."""

import json
import time
from pathlib import Path

import anyio
import httpx2
import pytest

from agente import proveedor_compatible
from agente.entorno import ErrorConfiguracion, cargar_entorno
from agente.herramientas import Herramienta
from agente.proveedor_claude import crear_claude
from agente.proveedor_compatible import crear_compatible
from agente.proveedor_ollama import crear_ollama
from agente.proveedores import (
    ErrorModelo,
    Llamada,
    crear_falso,
    crear_proveedor,
    leer_guion,
)

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


def usuario(texto):
    return {"rol": "usuario", "texto": texto}


async def responder(proveedor, *textos):
    return await proveedor.responder("Instrucciones", [usuario(t) for t in textos], [], True)


# --- falso (research R10) ---


async def test_falso_responde_en_orden():
    proveedor = crear_falso(
        "po",
        [
            {"llamadas": [{"herramienta": "ver_resumen"}, {"herramienta": "ver_story"}]},
            {"texto": "Miro.", "llamadas": [{"herramienta": "x", "argumentos": {"a": 1}}]},
            {"texto": "Listo."},
        ],
    )
    primera = await responder(proveedor, "hola")
    assert primera.texto == ""
    assert [llamada.nombre for llamada in primera.llamadas] == ["ver_resumen", "ver_story"]
    assert primera.llamadas[0].argumentos == {}

    segunda = await responder(proveedor, "hola")
    assert segunda.texto == "Miro."
    assert segunda.llamadas[0].argumentos == {"a": 1}

    tercera = await responder(proveedor, "hola")
    assert (tercera.texto, tercera.llamadas, tercera.cortada) == ("Listo.", [], False)

    ids = [llamada.id for respuesta in (primera, segunda) for llamada in respuesta.llamadas]
    assert len(set(ids)) == 3


async def test_falso_cuando_elige_segun_el_ultimo_mensaje_del_usuario():
    proveedor = crear_falso(
        "po",
        [
            {"cuando": "uno", "texto": "Para uno"},
            {"cuando": "dos", "texto": "Para dos"},
            {"texto": "Para cualquiera"},
        ],
    )
    assert (await responder(proveedor, "mensaje uno", "mensaje dos")).texto == "Para dos"
    assert (await responder(proveedor, "mensaje dos")).texto == "Para cualquiera"
    assert (await responder(proveedor, "mensaje uno")).texto == "Para uno"


async def test_falso_cortada():
    proveedor = crear_falso("po", [{"texto": "A med", "cortada": True}])
    assert (await responder(proveedor, "hola")).cortada is True


async def test_falso_guion_agotado():
    proveedor = crear_falso("po", [{"texto": "Única"}])
    await responder(proveedor, "hola")
    with pytest.raises(ErrorModelo) as error:
        await responder(proveedor, "hola")
    assert str(error.value) == "El guion del modelo falso no tiene más respuestas para po."


async def test_falso_guarda_los_pedidos_recibidos():
    proveedor = crear_falso("po", [{"texto": "Hola"}])
    mensajes = [usuario("hola")]
    await proveedor.responder("Instrucciones", mensajes, [], False)
    mensajes.append(usuario("otro"))
    [pedido] = proveedor.pedidos
    assert pedido["sistema"] == "Instrucciones"
    assert pedido["mensajes"] == [usuario("hola")]
    assert pedido["permitir_herramientas"] is False


async def test_falso_es_repetible():
    guion = [{"llamadas": [{"herramienta": "x"}]}, {"texto": "Fin"}]
    corridas = []
    for _ in range(2):
        proveedor = crear_falso("po", guion)
        corridas.append([await responder(proveedor, "hola") for _ in guion])
    assert corridas[0] == corridas[1]


# --- guion en YAML ---

GUION = """\
po:
  - cuando: criterio
    llamadas:
      - herramienta: listar_features
        argumentos: {}
  - texto: Hay una Feature cargada.
qe:
  - texto: El PO respondió.
"""


async def test_guion_yaml_con_varios_agentes(tmp_path):
    (tmp_path / "guion.yaml").write_text(GUION, encoding="utf-8")
    (tmp_path / ".env").write_text(
        "MODELO_PROVEEDOR=falso\nMODELO_GUION=guion.yaml\n", encoding="utf-8"
    )
    entorno = cargar_entorno(tmp_path)
    po = crear_proveedor(entorno, "po", tmp_path)
    qe = crear_proveedor(entorno, "qe", tmp_path)
    assert po.nombre == "falso"
    assert (await responder(po, "un criterio")).llamadas[0].nombre == "listar_features"
    assert (await responder(qe, "hola")).texto == "El PO respondió."


@pytest.mark.parametrize(
    "texto",
    [
        None,
        "",
        "po: [",
        "- lista",
        "qe:\n  - texto: Solo QE\n",
        "po: texto suelto",
        "po:\n  - suelto\n",
        "po:\n  - cuando: algo\n",
        "po:\n  - textos: mal escrito\n",
        "po:\n  - llamadas: [{argumentos: {}}]\n",
        "po:\n  - llamadas: [{herramienta: x, argumentos: 3}]\n",
    ],
)
async def test_guion_invalido_nombra_el_archivo(tmp_path, texto):
    ruta = tmp_path / "guion.yaml"
    if texto is not None:
        ruta.write_text(texto, encoding="utf-8")
    with pytest.raises(ErrorConfiguracion) as error:
        leer_guion(ruta, "po")
    assert "guion.yaml" in str(error.value)


@pytest.mark.parametrize("id", ["sm", "po", "ta", "qe", "dev-ana", "dev-bruno"])
async def test_guion_de_ejemplo(id):
    """El del quickstart sirve para los seis agentes."""
    assert leer_guion(Path(__file__).parent / "guiones" / "ejemplo.yaml", id)


# --- traducción de Ollama, Claude y compatible, con la red simulada ---

CLAVE = "sk-ant-clave-de-prueba"
ESQUEMA = {"type": "object", "properties": {"story": {"type": "string"}}, "required": ["story"]}
VER = Herramienta("ver_story", "Muestra una story.", ESQUEMA, None)
# Conversación neutra: un mensaje, dos llamadas y sus resultados.
CONVERSACION = [
    usuario("Revisá US-1 y US-2"),
    {
        "rol": "asistente",
        "texto": "Miro.",
        "llamadas": [
            Llamada("id-1", "ver_story", {"story": "US-1"}),
            Llamada("id-2", "ver_story", {"story": "US-2"}),
        ],
        "crudo": None,
    },
    {
        "rol": "herramientas",
        "resultados": [
            {"id": "id-1", "nombre": "ver_story", "texto": "Story US-1", "error": False},
            {"id": "id-2", "nombre": "ver_story", "texto": "No existe US-2", "error": True},
        ],
    },
]


def red(respuesta, estado=200):
    """Transporte simulado: anota los pedidos y devuelve siempre lo mismo (o levanta un error)."""
    pedidos = []

    def atender(pedido):
        pedidos.append(pedido)
        if isinstance(respuesta, Exception):
            raise respuesta
        contenido = {"content": respuesta} if isinstance(respuesta, bytes) else {"json": respuesta}
        # x-should-retry evita las esperas de los reintentos del SDK de Anthropic
        return httpx2.Response(estado, headers={"x-should-retry": "false"}, **contenido)

    return httpx2.MockTransport(atender), pedidos


def entorno(tmp_path, **variables):
    texto = "".join(f"{nombre}={valor}\n" for nombre, valor in variables.items())
    (tmp_path / ".env").write_text(texto, encoding="utf-8")
    return cargar_entorno(tmp_path)


def cuerpo(pedido):
    return json.loads(pedido.content)


# --- Ollama (research R9) ---


def respuesta_ollama(done_reason="stop", **mensaje):
    mensaje = {"role": "assistant", "content": "Hola."} | mensaje
    return {"model": "m", "message": mensaje, "done": True, "done_reason": done_reason}


async def test_ollama_pedido(tmp_path):
    transporte, pedidos = red(respuesta_ollama())
    valores = entorno(
        tmp_path,
        OLLAMA_URL="http://ollama.prueba:1/",
        OLLAMA_MODELO="otro:1b",
        OLLAMA_RAZONAMIENTO="no",
        OLLAMA_CONTEXTO=8000,
        MAX_TOKENS_RESPUESTA=1000,
    )
    proveedor = crear_ollama(valores, transporte)
    assert (proveedor.nombre, proveedor.modelo, proveedor.contexto) == ("ollama", "otro:1b", 7000)
    await proveedor.responder("Instrucciones", CONVERSACION, [VER], True)
    [pedido] = pedidos
    assert str(pedido.url) == "http://ollama.prueba:1/api/chat"
    assert cuerpo(pedido) == {
        "model": "otro:1b",
        "stream": False,
        "think": False,
        "options": {"num_ctx": 8000, "num_predict": 1000},
        "tools": [
            {
                "type": "function",
                "function": {
                    "name": "ver_story",
                    "description": "Muestra una story.",
                    "parameters": ESQUEMA,
                },
            }
        ],
        "messages": [
            {"role": "system", "content": "Instrucciones"},
            {"role": "user", "content": "Revisá US-1 y US-2"},
            {
                "role": "assistant",
                "content": "Miro.",
                "tool_calls": [
                    {"function": {"name": "ver_story", "arguments": {"story": "US-1"}}},
                    {"function": {"name": "ver_story", "arguments": {"story": "US-2"}}},
                ],
            },
            {"role": "tool", "tool_name": "ver_story", "content": "Story US-1"},
            {"role": "tool", "tool_name": "ver_story", "content": "No existe US-2"},
        ],
    }


async def test_ollama_respuesta_con_llamadas(tmp_path):
    llamada = {"function": {"name": "ver_story", "arguments": {"story": "US-1"}}}
    original = {"content": "", "thinking": "Pienso…", "tool_calls": [llamada, llamada]}
    transporte, pedidos = red(respuesta_ollama(**original))
    proveedor = crear_ollama(entorno(tmp_path), transporte)
    respuesta = await proveedor.responder("", [usuario("Hola")], [VER], True)
    assert respuesta.texto == "" and not respuesta.cortada
    assert [(c.nombre, c.argumentos) for c in respuesta.llamadas] == [
        ("ver_story", {"story": "US-1"})
    ] * 2
    assert respuesta.llamadas[0].id != respuesta.llamadas[1].id

    # la respuesta original se reenvía tal como llegó, con su razonamiento
    asistente = {
        "rol": "asistente",
        "texto": "",
        "llamadas": respuesta.llamadas,
        "crudo": respuesta.crudo,
    }
    await proveedor.responder("", [usuario("Hola"), asistente], [VER], True)
    assert cuerpo(pedidos[1])["messages"][-1] == {"role": "assistant", **original}


async def test_ollama_texto_y_corte(tmp_path):
    transporte, _ = red(respuesta_ollama(content="\n\nHola ñ.\n", done_reason="length"))
    proveedor = crear_ollama(entorno(tmp_path), transporte)
    respuesta = await proveedor.responder("", [usuario("Hola")], [], True)
    assert (respuesta.texto, respuesta.llamadas, respuesta.cortada) == ("Hola ñ.", [], True)


async def test_ollama_ultima_llamada_sin_herramientas(tmp_path):
    transporte, pedidos = red(respuesta_ollama())
    await crear_ollama(entorno(tmp_path), transporte).responder("", [usuario("a")], [VER], False)
    assert "tools" not in cuerpo(pedidos[0])


@pytest.mark.parametrize(
    ("respuesta", "estado", "esperado"),
    [
        (httpx2.ConnectError("x"), 0, "Ollama no está disponible en http://127.0.0.1:11434."),
        (httpx2.ConnectTimeout("x"), 0, "Ollama no está disponible en http://127.0.0.1:11434."),
        (httpx2.ReadTimeout("x"), 0, "el modelo qwen3:8b no respondió en 300 segundos."),
        ({"error": "model not found"}, 404, "ollama pull qwen3:8b"),
        ({"error": "fallo interno"}, 500, "código 500"),
        (b"no es json", 200, "Ollama devolvió una respuesta que no se entiende."),
        ({"otra": "cosa"}, 200, "Ollama devolvió una respuesta que no se entiende."),
        ({"message": None}, 200, "Ollama devolvió una respuesta que no se entiende."),
    ],
)
async def test_ollama_errores(tmp_path, respuesta, estado, esperado):
    """FR-030: en español y sin el detalle de Ollama."""
    proveedor = crear_ollama(entorno(tmp_path), red(respuesta, estado)[0])
    with pytest.raises(ErrorModelo) as error:
        await proveedor.responder("", [usuario("Hola")], [], True)
    assert esperado in str(error.value)
    assert "not found" not in str(error.value) and "fallo interno" not in str(error.value)


# --- Claude (research R8) ---


def respuesta_claude(*contenido, stop_reason="end_turn"):
    return {
        "id": "msg_1",
        "type": "message",
        "role": "assistant",
        "model": "claude-opus-5-5",
        "content": list(contenido),
        "stop_reason": stop_reason,
        "stop_sequence": None,
        "usage": {"input_tokens": 1, "output_tokens": 1},
    }


TEXTO = {"type": "text", "text": "Hola."}


def claude(tmp_path, transporte, **variables):
    base = {"MODELO_PROVEEDOR": "claude", "ANTHROPIC_API_KEY": CLAVE}
    return crear_claude(entorno(tmp_path, **(base | variables)), transporte)


async def test_claude_pedido(tmp_path, monkeypatch):
    for variable in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
        monkeypatch.setenv(variable, "otra-credencial")
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "http://otro.lugar")
    transporte, pedidos = red(respuesta_claude(TEXTO))
    proveedor = claude(tmp_path, transporte)
    assert (proveedor.nombre, proveedor.modelo) == ("claude", "claude-opus-5-5")
    await proveedor.responder("Instrucciones", CONVERSACION, [VER], True)
    [pedido] = pedidos
    assert str(pedido.url) == "https://api.anthropic.com/v1/messages"
    assert pedido.headers["authorization"] == f"Bearer {CLAVE}"
    assert "otra-credencial" not in str(dict(pedido.headers))
    assert cuerpo(pedido) == {
        "model": "claude-opus-5-5",
        "max_tokens": 16000,
        "system": "Instrucciones",
        "cache_control": {"type": "ephemeral"},
        "output_config": {"effort": "medium"},
        "tools": [
            {"name": "ver_story", "description": "Muestra una story.", "input_schema": ESQUEMA}
        ],
        "messages": [
            {"role": "user", "content": "Revisá US-1 y US-2"},
            {
                "role": "assistant",
                "content": [
                    {"type": "text", "text": "Miro."},
                    {
                        "type": "tool_use",
                        "id": "id-1",
                        "name": "ver_story",
                        "input": {"story": "US-1"},
                    },
                    {
                        "type": "tool_use",
                        "id": "id-2",
                        "name": "ver_story",
                        "input": {"story": "US-2"},
                    },
                ],
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": "id-1",
                        "content": "Story US-1",
                        "is_error": False,
                    },
                    {
                        "type": "tool_result",
                        "tool_use_id": "id-2",
                        "content": "No existe US-2",
                        "is_error": True,
                    },
                ],
            },
        ],
    }


async def test_claude_sin_esfuerzo_y_sin_herramientas(tmp_path):
    transporte, pedidos = red(respuesta_claude(TEXTO))
    proveedor = claude(tmp_path, transporte, CLAUDE_ESFUERZO="ninguno", CLAUDE_MODELO="otro")
    await proveedor.responder("", [usuario("Hola")], [], False)
    enviado = cuerpo(pedidos[0])
    assert enviado["model"] == "otro"
    assert not {"output_config", "tools", "tool_choice", "thinking", "temperature"} & set(enviado)


async def test_claude_reenvia_el_razonamiento_sin_cambios(tmp_path):
    bloques = [
        {"type": "thinking", "thinking": "", "signature": "firma-ñ=="},
        {"type": "text", "text": "Miro."},
        {"type": "tool_use", "id": "toolu_1", "name": "ver_story", "input": {"story": "US-1"}},
    ]
    transporte, pedidos = red(respuesta_claude(*bloques, stop_reason="tool_use"))
    proveedor = claude(tmp_path, transporte)
    respuesta = await proveedor.responder("", [usuario("Hola")], [VER], True)
    assert (respuesta.texto, respuesta.cortada) == ("Miro.", False)
    assert respuesta.llamadas == [Llamada("toolu_1", "ver_story", {"story": "US-1"})]
    asistente = {
        "rol": "asistente",
        "texto": respuesta.texto,
        "llamadas": respuesta.llamadas,
        "crudo": respuesta.crudo,
    }
    await proveedor.responder("", [usuario("Hola"), asistente], [VER], True)
    assert cuerpo(pedidos[1])["messages"][1] == {"role": "assistant", "content": bloques}


async def test_claude_sin_bloques_de_texto_vacios(tmp_path):
    transporte, pedidos = red(respuesta_claude(TEXTO))
    asistente = {"rol": "asistente", "texto": "", "llamadas": [Llamada("id-1", "ver_story", {})]}
    await claude(tmp_path, transporte).responder("", [usuario("Hola"), asistente], [VER], True)
    [bloque] = cuerpo(pedidos[0])["messages"][1]["content"]
    assert bloque["type"] == "tool_use"


async def test_claude_ultima_llamada_conserva_las_herramientas(tmp_path):
    transporte, pedidos = red(respuesta_claude(TEXTO))
    await claude(tmp_path, transporte).responder("", [usuario("Hola")], [VER], False)
    enviado = cuerpo(pedidos[0])
    assert enviado["tool_choice"] == {"type": "none"}
    assert [h["name"] for h in enviado["tools"]] == ["ver_story"]


@pytest.mark.parametrize(("stop_reason", "cortada"), [("end_turn", False), ("max_tokens", True)])
async def test_claude_corte(tmp_path, stop_reason, cortada):
    transporte, _ = red(respuesta_claude(TEXTO, stop_reason=stop_reason))
    respuesta = await claude(tmp_path, transporte).responder("", [usuario("Hola")], [], True)
    assert (respuesta.texto, respuesta.cortada) == ("Hola.", cortada)


async def test_claude_se_niega(tmp_path):
    transporte, _ = red(respuesta_claude(stop_reason="refusal"))
    with pytest.raises(ErrorModelo) as error:
        await claude(tmp_path, transporte).responder("", [usuario("Hola")], [], True)
    assert str(error.value) == "el modelo claude-opus-5-5 se negó a responder este mensaje."


@pytest.mark.parametrize(
    ("respuesta", "estado", "esperado"),
    [
        (None, 400, "código 400"),
        (None, 401, "ANTHROPIC_API_KEY"),
        (None, 403, "no tiene permiso"),
        (None, 404, "CLAUDE_MODELO"),
        (None, 429, "límite de uso"),
        (None, 500, "no está disponible"),
        (httpx2.ConnectError("x"), 0, "no hay conexión con Claude"),
        (httpx2.ReadTimeout("x"), 0, "no respondió en"),
    ],
)
async def test_claude_errores(tmp_path, monkeypatch, respuesta, estado, esperado):
    """FR-030: en español, sin el detalle de la API ni la key."""
    if respuesta is None:
        detalle = f"internal detail {CLAVE}"
        respuesta = {"type": "error", "error": {"type": "api_error", "message": detalle}}
    transporte, _ = red(respuesta, estado)
    proveedor = claude(tmp_path, transporte, TIEMPO_MAXIMO_MODELO=20)
    with pytest.raises(ErrorModelo) as error:
        await proveedor.responder("", [usuario("Hola")], [], True)
    assert esperado in str(error.value)
    assert CLAVE not in str(error.value) and "internal detail" not in str(error.value)


# --- compatible con OpenAI (FR-028a, research R19) ---

URL_COMPATIBLE = "http://compatible.prueba/v1"
COMPATIBLE = {
    "MODELO_PROVEEDOR": "compatible",
    "COMPATIBLE_URL": f"{URL_COMPATIBLE}/",
    "COMPATIBLE_MODELO": "modelo-x",
    "COMPATIBLE_API_KEY": CLAVE,
}


def respuesta_compatible(finish_reason="stop", **mensaje):
    mensaje = {"role": "assistant", "content": "Hola."} | mensaje
    return {"choices": [{"index": 0, "message": mensaje, "finish_reason": finish_reason}]}


def llamada_compatible(id="call_1", argumentos='{"story": "US-1"}', **extra):
    funcion = {"name": "ver_story", "arguments": argumentos}
    return {"id": id, "type": "function", "function": funcion, **extra}


def compatible(tmp_path, transporte, **variables):
    return crear_compatible(entorno(tmp_path, **(COMPATIBLE | variables)), transporte)


def red_en_orden(*respuestas):
    """Cada respuesta es (estado, encabezados, json). La última se repite."""
    pedidos = []

    def atender(pedido):
        estado, encabezados, datos = respuestas[min(len(pedidos), len(respuestas) - 1)]
        pedidos.append(pedido)
        return httpx2.Response(estado, headers=encabezados, json=datos)

    return httpx2.MockTransport(atender), pedidos


async def test_compatible_pedido(tmp_path):
    transporte, pedidos = red(respuesta_compatible())
    proveedor = compatible(
        tmp_path, transporte, COMPATIBLE_CONTEXTO=8000, MAX_TOKENS_RESPUESTA=1000
    )
    assert (proveedor.nombre, proveedor.modelo) == ("compatible", "modelo-x")
    assert proveedor.contexto == 7000
    await proveedor.responder("Instrucciones", CONVERSACION, [VER], True)
    [pedido] = pedidos
    assert (pedido.method, str(pedido.url)) == ("POST", f"{URL_COMPATIBLE}/chat/completions")
    assert pedido.headers["authorization"] == f"Bearer {CLAVE}"
    assert cuerpo(pedido) == {
        "model": "modelo-x",
        "max_tokens": 1000,
        "tools": [
            {
                "type": "function",
                "function": {
                    "name": "ver_story",
                    "description": "Muestra una story.",
                    "parameters": ESQUEMA,
                },
            }
        ],
        "messages": [
            {"role": "system", "content": "Instrucciones"},
            {"role": "user", "content": "Revisá US-1 y US-2"},
            {
                "role": "assistant",
                "content": "Miro.",
                "tool_calls": [
                    llamada_compatible("id-1"),
                    llamada_compatible("id-2", '{"story": "US-2"}'),
                ],
            },
            {"role": "tool", "tool_call_id": "id-1", "content": "Story US-1"},
            {"role": "tool", "tool_call_id": "id-2", "content": "No existe US-2"},
        ],
    }


async def test_compatible_ultima_llamada_sin_herramientas(tmp_path):
    transporte, pedidos = red(respuesta_compatible())
    await compatible(tmp_path, transporte).responder("", [usuario("a")], [VER], False)
    assert "tools" not in cuerpo(pedidos[0])


@pytest.mark.parametrize(("finish_reason", "cortada"), [("stop", False), ("length", True)])
async def test_compatible_texto_y_corte(tmp_path, finish_reason, cortada):
    transporte, _ = red(respuesta_compatible(finish_reason, content="\nHola ñ.\n"))
    respuesta = await compatible(tmp_path, transporte).responder("", [usuario("a")], [], True)
    assert (respuesta.texto, respuesta.llamadas, respuesta.cortada) == ("Hola ñ.", [], cortada)


async def test_compatible_respuesta_con_llamadas(tmp_path):
    """Las firmas de razonamiento de Gemini se reenvían: sin ellas rechaza el pedido siguiente."""
    firma = {"extra_content": {"google": {"thought_signature": "firma=="}}}
    llamadas = [llamada_compatible(**firma), llamada_compatible("call_2", "")]
    original = respuesta_compatible("tool_calls", content=None, tool_calls=llamadas, refusal=None)
    transporte, pedidos = red(original)
    proveedor = compatible(tmp_path, transporte)
    respuesta = await proveedor.responder("", [usuario("Hola")], [VER], True)
    assert (respuesta.texto, respuesta.cortada) == ("", False)
    assert respuesta.llamadas == [
        Llamada("call_1", "ver_story", {"story": "US-1"}),
        Llamada("call_2", "ver_story", {}),
    ]
    asistente = {
        "rol": "asistente",
        "texto": respuesta.texto,
        "llamadas": respuesta.llamadas,
        "crudo": respuesta.crudo,
    }
    await proveedor.responder("", [usuario("Hola"), asistente], [VER], True)
    assert cuerpo(pedidos[1])["messages"][-1] == {
        "role": "assistant",
        "content": None,
        "tool_calls": [llamadas[0], llamada_compatible("call_2", "{}")],
    }


async def test_compatible_llamadas_sin_id(tmp_path):
    """El id inventado es el mismo en la llamada y en lo que se reenvía."""
    llamadas = [llamada_compatible(""), llamada_compatible(None)]
    transporte, _ = red(respuesta_compatible(tool_calls=llamadas))
    respuesta = await compatible(tmp_path, transporte).responder("", [usuario("a")], [VER], True)
    ids = [llamada.id for llamada in respuesta.llamadas]
    assert all(ids) and len(set(ids)) == 2
    assert [llamada["id"] for llamada in respuesta.crudo["tool_calls"]] == ids


@pytest.mark.parametrize("argumentos", ['{"story": ', "[1]", '"US-1"'])
async def test_compatible_argumentos_invalidos(tmp_path, argumentos):
    """El bucle no ejecuta lo que no es un objeto (test_argumentos_que_no_son_un_objeto)."""
    llamadas = [llamada_compatible(argumentos=argumentos)]
    transporte, _ = red(respuesta_compatible(tool_calls=llamadas))
    respuesta = await compatible(tmp_path, transporte).responder("", [usuario("a")], [VER], True)
    assert not isinstance(respuesta.llamadas[0].argumentos, dict)
    assert respuesta.crudo["tool_calls"] == [llamada_compatible(argumentos="{}")]


@pytest.mark.parametrize(
    ("encabezados", "minimo"),
    [({}, 0), ({"retry-after": "0.3"}, 0.25), ({"retry-after": "Fri, 04 Dec 2026"}, 0)],
)
@pytest.mark.parametrize("estado", [429, 500, 502, 503, 504])
async def test_compatible_reintenta(tmp_path, monkeypatch, estado, encabezados, minimo):
    monkeypatch.setattr(proveedor_compatible, "ESPERA_INICIAL", 0.01)
    transporte, pedidos = red_en_orden(
        (estado, encabezados, {"error": "high demand"}), (200, {}, respuesta_compatible())
    )
    inicio = time.monotonic()
    respuesta = await compatible(tmp_path, transporte).responder("", [usuario("a")], [], True)
    assert time.monotonic() - inicio >= minimo
    assert (respuesta.texto, len(pedidos)) == ("Hola.", 2)


@pytest.mark.parametrize(("encabezados", "reintenta"), [({}, True), ({"retry-after": "60"}, False)])
@pytest.mark.parametrize(
    ("estado", "esperado"),
    [
        (429, "límite de uso del plan gratuito"),
        *((estado, "no está disponible en este momento") for estado in (500, 502, 503, 504)),
    ],
)
async def test_compatible_falla_persistente(
    tmp_path, monkeypatch, estado, esperado, encabezados, reintenta
):
    """Si la espera no entra en TIEMPO_MAXIMO_MODELO, no espera."""
    monkeypatch.setattr(proveedor_compatible, "ESPERA_INICIAL", 0.1)
    transporte, pedidos = red_en_orden((estado, encabezados, {"error": "high demand"}))
    proveedor = compatible(tmp_path, transporte, TIEMPO_MAXIMO_MODELO=2)
    with anyio.fail_after(2.5), pytest.raises(ErrorModelo) as error:
        await proveedor.responder("", [usuario("Hola")], [], True)
    assert esperado in str(error.value)
    assert "high demand" not in str(error.value)
    assert (len(pedidos) > 1) == reintenta


# Así responde Gemini a una key inválida: con 400 y una lista.
KEY_INVALIDA_GEMINI = [{"error": {"code": 400, "message": "Please pass a valid API key"}}]


@pytest.mark.parametrize(
    ("respuesta", "estado", "esperado"),
    [
        (None, 400, "código 400"),
        (KEY_INVALIDA_GEMINI, 400, "COMPATIBLE_API_KEY"),
        (None, 401, "COMPATIBLE_API_KEY"),
        (None, 403, "COMPATIBLE_API_KEY"),
        (None, 404, "COMPATIBLE_MODELO"),
        (httpx2.ConnectError("x"), 0, f"no hay conexión con {URL_COMPATIBLE}."),
        (httpx2.ConnectTimeout("x"), 0, f"no hay conexión con {URL_COMPATIBLE}."),
        (httpx2.ReadTimeout("x"), 0, "el modelo modelo-x no respondió en 300 segundos."),
        (b"no es json", 200, "no se entiende"),
        ({"choices": []}, 200, "no se entiende"),
        ({"choices": [{"message": None}]}, 200, "no se entiende"),
        ([], 200, "no se entiende"),
    ],
)
async def test_compatible_errores(tmp_path, respuesta, estado, esperado):
    """FR-030, FR-031: en español, sin el detalle del servicio ni la key."""
    if respuesta is None:
        respuesta = {"error": {"message": f"internal detail {CLAVE}"}}
    transporte, pedidos = red(respuesta, estado)
    with pytest.raises(ErrorModelo) as error:
        await compatible(tmp_path, transporte).responder("", [usuario("Hola")], [], True)
    assert esperado in str(error.value)
    assert CLAVE not in str(error.value) and "internal detail" not in str(error.value)
    assert len(pedidos) == 1


# --- elección por entorno (FR-026) ---


async def test_el_proveedor_se_elige_en_env(tmp_path):
    ollama = crear_proveedor(entorno(tmp_path, OLLAMA_MODELO="otro:1b"), "po", tmp_path)
    assert (ollama.nombre, ollama.modelo) == ("ollama", "otro:1b")
    valores = entorno(tmp_path, MODELO_PROVEEDOR="claude", ANTHROPIC_API_KEY=CLAVE)
    assert crear_proveedor(valores, "po", tmp_path).nombre == "claude"
    compatible = crear_proveedor(entorno(tmp_path, **COMPATIBLE), "po", tmp_path)
    assert (compatible.nombre, compatible.modelo) == ("compatible", "modelo-x")
