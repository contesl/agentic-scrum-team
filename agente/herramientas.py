"""Herramientas que ve el modelo: el tablero por MCP (R6) y las consultas por A2A (R4, R5).

La identidad sale de la configuración del agente; la ceremonia y la profundidad, del pedido en
curso. Los argumentos del modelo no pueden cambiar ninguna de las tres.
"""

import json
from collections.abc import AsyncIterator, Awaitable, Callable, Mapping
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from mcp_types import TextContent, Tool

from agente.cliente_a2a import ErrorConsulta, enviar
from agente.configuracion import ConfigAgente, Consultable
from agente.entorno import Entorno, ErrorConfiguracion

if TYPE_CHECKING:
    from agente.bucle import Pedido

TIEMPO_TABLERO = 30


@dataclass(frozen=True)
class Resultado:
    texto: str
    error: bool


@dataclass(frozen=True)
class Herramienta:
    nombre: str
    descripcion: str
    esquema: dict[str, Any]
    ejecutar: "Callable[[dict[str, Any], Pedido], Awaitable[Resultado]]"
    consultado: str | None = None  # nombre del agente, si es una consulta


# --- tablero ---


@asynccontextmanager
async def conectar_tablero(
    url: str,
    id_agente: str,
    clave: str,
    ceremonia: str | None = None,
    tiempo: float = TIEMPO_TABLERO,
) -> AsyncIterator[Client]:
    """Conexión al tablero: quién dice ser, su clave y la ceremonia, en los encabezados."""
    encabezados = {"X-Agente": id_agente, "Authorization": f"Bearer {clave}"}
    if ceremonia is not None:
        encabezados["X-Ceremonia"] = ceremonia
    async with httpx2.AsyncClient(headers=encabezados, timeout=tiempo) as http:
        async with Client(streamable_http_client(url, http_client=http), cache=None) as cliente:
            yield cliente


async def listar_herramientas_tablero(url: str, id_agente: str, clave: str) -> dict[str, Tool]:
    try:
        async with conectar_tablero(url, id_agente, clave) as cliente:
            herramientas = (await cliente.list_tools()).tools
    except Exception:  # sin conexión, el SDK levanta un ExceptionGroup
        raise ErrorConfiguracion(
            [
                f"El tablero no responde en {url}. Levantá el equipo, que reparte las claves "
                "de los agentes, con: uv run python -m equipo levantar"
            ]
        ) from None
    return {herramienta.name: herramienta for herramienta in herramientas}


def _acotar_historial(texto: str, limite: int) -> str:
    """El resultado de `ver_story` con solo las últimas `limite` entradas de historial.

    Si no es el JSON esperado o el historial entra, devuelve el texto sin cambios.
    """
    try:
        datos = json.loads(texto)
        story = datos["story"]
        historial = story["historial"]
    except (ValueError, KeyError, TypeError):
        return texto
    if not isinstance(historial, list) or len(historial) <= limite:
        return texto
    story["historial"] = historial[-limite:]
    story["historial_nota"] = (
        f"historial: últimas {limite} de {len(historial)} entradas; "
        f'el resto con ver_historial(story="{story.get("id")}")'
    )
    return json.dumps(datos, ensure_ascii=False)


def _herramienta_tablero(
    config: ConfigAgente, original: Tool, limite_historial: int | None = None
) -> Herramienta:
    async def ejecutar(argumentos: dict[str, Any], pedido: "Pedido") -> Resultado:
        respuesta = None
        try:
            async with conectar_tablero(
                config.url_tablero,
                config.identidad.agente,
                config.clave_tablero,
                pedido.ceremonia,
            ) as cliente:
                respuesta = await cliente.call_tool(original.name, argumentos)
        except Exception:
            # Si la falla fue al cerrar la conexión, el pedido ya está hecho y la respuesta vale.
            if respuesta is None:
                return Resultado(
                    f"El tablero no responde. No se pudo usar {original.name}.", error=True
                )
        partes = [parte.text for parte in respuesta.content if isinstance(parte, TextContent)]
        texto = "\n".join(partes)
        if original.name == "ver_story" and limite_historial and not respuesta.is_error:
            texto = _acotar_historial(texto, limite_historial)
        return Resultado(texto, bool(respuesta.is_error))

    return Herramienta(original.name, original.description or "", original.input_schema, ejecutar)


def herramientas_tablero(
    config: ConfigAgente, disponibles: Mapping[str, Tool], limite_historial: int | None = None
) -> list[Herramienta]:
    """Solo las de agente.yaml, en ese orden, como las publica el tablero.

    `limite_historial` acota el historial que ve el modelo en `ver_story` (research R4).
    """
    return [
        _herramienta_tablero(config, disponibles[nombre], limite_historial)
        for nombre in config.herramientas
    ]


# --- consultas a otros agentes ---


def _herramienta_consulta(config: ConfigAgente, otro: Consultable, entorno: Entorno) -> Herramienta:
    propio = config.identidad.agente

    async def ejecutar(argumentos: dict[str, Any], pedido: "Pedido") -> Resultado:
        pregunta = argumentos.get("pregunta")
        if not isinstance(pregunta, str) or not pregunta.strip():
            return Resultado(f"Falta la pregunta para {otro.nombre}.", error=True)
        if pedido.profundidad >= entorno.max_profundidad_consultas:
            return Resultado(
                f"No podés consultar a {otro.nombre}: esta conversación ya tiene "
                f"{pedido.profundidad} consultas encadenadas, que es el máximo. "
                "Respondé con lo que sabés.",
                error=True,
            )
        metadata = {"remitente": propio, "profundidad": pedido.profundidad + 1}
        if pedido.ceremonia is not None:
            metadata["ceremonia"] = pedido.ceremonia
        try:
            texto, _ = await enviar(
                otro.url,
                pregunta,
                conversacion=f"{pedido.conversacion}>{propio}",
                metadata=metadata,
                tiempo=entorno.tiempo_maximo_consulta,
                clave=config.clave_a2a,
            )
        except ErrorConsulta as error:
            textos = {
                "no_disponible": f"{otro.nombre} no está disponible. Seguí sin su respuesta.",
                "tiempo": (
                    f"{otro.nombre} no respondió en {entorno.tiempo_maximo_consulta:g} segundos. "
                    "Seguí sin su respuesta."
                ),
                "error": f"{otro.nombre} no pudo responder: {error}",
            }
            return Resultado(textos[error.tipo], error=True)
        return Resultado(texto, error=False)

    return Herramienta(
        nombre=f"consultar_{otro.id}",
        descripcion=(
            f"Le hace una pregunta a {otro.nombre} ({otro.rol}) y devuelve su respuesta. "
            f"Conviene usarla para: {otro.cuando_consultarlo}"
        ),
        esquema={
            "type": "object",
            "properties": {
                "pregunta": {
                    "type": "string",
                    "description": "La pregunta, con el contexto necesario para responderla.",
                }
            },
            "required": ["pregunta"],
        },
        ejecutar=ejecutar,
        consultado=otro.nombre,
    )


def herramientas_consulta(config: ConfigAgente, entorno: Entorno) -> list[Herramienta]:
    """Una por agente consultable. Siempre se ofrecen: el límite lo explica el resultado (R4)."""
    return [_herramienta_consulta(config, otro, entorno) for otro in config.consultables]
