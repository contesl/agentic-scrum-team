"""Servidor A2A del agente: Agent Card, lectura de mensajes y errores en español (R1 a R3)."""

import json
import logging
import traceback
from collections.abc import Awaitable, Callable, Mapping
from contextlib import asynccontextmanager

from a2a.helpers import new_text_message
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentSkill,
    InternalError,
    InvalidParamsError,
    Role,
    UnsupportedOperationError,
)
from google.protobuf.json_format import MessageToDict
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from agente.bucle import REMITENTE_USUARIO, Pedido
from agente.configuracion import ConfigAgente
from agente.proveedores import ErrorModelo
from agente.registro import Registro
from tablero.claves import clave_a2a_valida
from tablero.configuracion import Identidad, validar_ceremonia

VERSION_AGENTE = "0.1.0"
TEXTO_PLANO = "text/plain"
ERROR_INTERNO = "No pude responder por un error interno. El detalle está en el log del agente."
ERROR_FORMATO = "El mensaje no es un pedido A2A válido."
CODIGO_INTERNO = -32603
# Marca de los errores propios: todo otro error lo generó el SDK, en inglés (R2).
PROPIO = {"origen": "agente"}


def crear_tarjeta(config: ConfigAgente) -> AgentCard:
    return AgentCard(
        name=config.identidad.nombre,
        description=config.descripcion,
        version=VERSION_AGENTE,
        supported_interfaces=[
            AgentInterface(url=config.url, protocol_binding="JSONRPC", protocol_version="1.0")
        ],
        capabilities=AgentCapabilities(streaming=False),
        default_input_modes=[TEXTO_PLANO],
        default_output_modes=[TEXTO_PLANO],
        skills=[
            AgentSkill(
                id=skill["id"],
                name=skill["nombre"],
                description=skill["descripcion"],
                tags=skill["etiquetas"],
            )
            for skill in config.skills
        ],
    )


def leer_pedido(contexto: RequestContext, equipo: Mapping[str, Identidad]) -> Pedido:
    """Datos del mensaje recibido. Levanta InvalidParamsError, en español, si no es válido."""
    if any(parte.WhichOneof("content") != "text" for parte in contexto.message.parts):
        raise InvalidParamsError("El mensaje solo puede tener partes de texto.")
    texto = contexto.get_user_input().strip()
    if not texto:
        raise InvalidParamsError("El mensaje no tiene texto.")

    metadata = MessageToDict(contexto.message.metadata)
    remitente = metadata.get("remitente", REMITENTE_USUARIO)
    if remitente != REMITENTE_USUARIO and remitente not in list(equipo):
        raise InvalidParamsError(
            f"Remitente desconocido: {remitente}. Tiene que ser '{REMITENTE_USUARIO}' o un agente "
            f"del equipo ({', '.join(equipo)})."
        )
    ceremonia = metadata.get("ceremonia")
    motivo = validar_ceremonia(None if ceremonia is None else str(ceremonia))
    if motivo is not None:
        raise InvalidParamsError(motivo)
    # Los números de la metadata llegan como float: 1 viaja como 1.0.
    profundidad = metadata.get("profundidad", 0)
    if (
        isinstance(profundidad, bool)
        or not isinstance(profundidad, int | float)
        or profundidad < 0
        or profundidad != int(profundidad)
    ):
        raise InvalidParamsError(
            f"Profundidad inválida: {profundidad}. Tiene que ser un número entero, 0 o más."
        )
    return Pedido(
        texto=texto,
        conversacion=contexto.context_id,
        remitente=remitente,
        ceremonia=ceremonia,
        profundidad=int(profundidad),
        **_leer_metadata_de_ceremonia(metadata),
    )


ACCIONES_CADENA = ("iniciar", "continuar", "descartar", "detener", "aprobar", "rechazar")


def _es_entero(valor) -> bool:
    """Los números de la metadata llegan como float: 1 viaja como 1.0."""
    return not isinstance(valor, bool) and isinstance(valor, int | float) and valor == int(valor)


def _leer_metadata_de_ceremonia(metadata: dict) -> dict:
    """facilitar, stories, detener_ceremonia, sin_consultas (003) y max_stories_nuevas (004)."""
    datos = {}
    if "facilitar" in metadata:
        facilitar = metadata["facilitar"]
        if not isinstance(facilitar, str) or not facilitar.strip():
            raise InvalidParamsError("'facilitar' tiene que ser el nombre de una ceremonia.")
        datos["facilitar"] = facilitar.strip()
    if "stories" in metadata:
        stories = metadata["stories"]
        if not _es_entero(stories) or stories < 1:
            raise InvalidParamsError("'stories' tiene que ser un número entero, 1 o más.")
        datos["stories"] = int(stories)
    if "cadena" in metadata:
        if metadata["cadena"] not in ACCIONES_CADENA:
            raise InvalidParamsError(
                "'cadena' tiene que ser iniciar, continuar, descartar, detener, aprobar o rechazar."
            )
        datos["cadena"] = metadata["cadena"]
    for campo in ("requerimientos", "requerimientos_archivo", "motivo"):
        if campo in metadata:
            if not isinstance(metadata[campo], str):
                raise InvalidParamsError(f"'{campo}' tiene que ser un texto.")
            datos[campo] = metadata[campo]
    if "max_stories_nuevas" in metadata:
        maximo = metadata["max_stories_nuevas"]
        if not _es_entero(maximo) or maximo < 0:
            raise InvalidParamsError(
                "'max_stories_nuevas' tiene que ser un número entero, 0 o más."
            )
        datos["max_stories_nuevas"] = int(maximo)
    for campo in ("detener_ceremonia", "sin_consultas"):
        if campo in metadata:
            if not isinstance(metadata[campo], bool):
                raise InvalidParamsError(f"'{campo}' tiene que ser true o false.")
            datos[campo] = metadata[campo]
    return datos


class EjecutorAgente(AgentExecutor):
    """Atiende un mensaje y responde con otro. Ninguna excepción sale sin traducir."""

    def __init__(
        self,
        equipo: Mapping[str, Identidad],
        procesar: Callable[[Pedido], Awaitable[str]],
        registro: Registro,
    ):
        self._equipo = equipo
        self._procesar = procesar
        self._registro = registro

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        pedido = None
        try:
            pedido = leer_pedido(context, self._equipo)
            texto = await self._procesar(pedido)
        except InvalidParamsError as error:
            raise self._error(InvalidParamsError, str(error), pedido) from None
        except ErrorModelo as error:
            causa = error.__cause__
            detalle = "".join(traceback.format_exception_only(causa)) if causa else None
            raise self._error(
                InternalError, f"No pude responder: {error}", pedido, detalle
            ) from None
        except Exception:
            detalle = traceback.format_exc()
            raise self._error(InternalError, ERROR_INTERNO, pedido, detalle) from None
        await event_queue.enqueue_event(
            new_text_message(
                self._registro.ocultar(texto),
                context_id=pedido.conversacion,
                role=Role.ROLE_AGENT,
            )
        )

    def _error(self, tipo, mensaje: str, pedido: Pedido | None, detalle: str | None = None):
        self._registro.evento("error", mensaje, pedido, detalle)
        return tipo(self._registro.ocultar(mensaje), data=PROPIO)

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        raise UnsupportedOperationError()


def _es_propio(error: dict) -> bool:
    return any(
        isinstance(dato, dict) and dato.get("metadata") == PROPIO for dato in error.get("data", [])
    )


def traducir_errores(
    atender: Callable[[Request], Awaitable[Response]],
) -> Callable[[Request], Awaitable[Response]]:
    """Envuelve la ruta JSON-RPC: los errores que genera el SDK salen en español y sin detalle."""

    async def atender_en_espanol(request: Request) -> Response:
        respuesta = await atender(request)
        if not isinstance(respuesta, JSONResponse):
            return respuesta
        datos = json.loads(respuesta.body)
        error = datos.get("error")
        if error is None:
            return respuesta
        if not _es_propio(error):
            es_interno = error["code"] == CODIGO_INTERNO
            error["message"] = ERROR_INTERNO if es_interno else ERROR_FORMATO
        error.pop("data", None)
        return JSONResponse(datos)

    return atender_en_espanol


NO_AUTENTICADO = (
    "No autenticado: este agente solo atiende pedidos con la clave de A2A de la levantada. "
    "Los comandos `equipo` la toman de datos/clave-a2a; si no está, levantá el equipo con: "
    "uv run python -m equipo levantar"
)


def exigir_clave(
    atender: Callable[[Request], Awaitable[Response]], clave: str, registro: Registro
) -> Callable[[Request], Awaitable[Response]]:
    """Rechaza con 401 todo pedido sin la clave de A2A de la levantada (spec 012).

    La clave no es la identidad del remitente: el campo `remitente` de la metadata sigue siendo
    autodeclarado. Prueba que el pedido viene del equipo o de la persona que lo levantó.
    """

    async def atender_con_clave(request: Request) -> Response:
        encabezado = request.headers.get("authorization", "")
        esquema, _, recibida = encabezado.partition(" ")
        if esquema.lower() != "bearer" or not clave_a2a_valida(clave, recibida.strip()):
            registro.evento("error", "Pedido rechazado: sin la clave de A2A de la levantada.")
            return JSONResponse({"error": NO_AUTENTICADO}, status_code=401)
        return await atender(request)

    return atender_con_clave


def crear_app(
    config: ConfigAgente,
    procesar: Callable[[Pedido], Awaitable[str]],
    registro: Registro,
    al_apagar: Callable[[], Awaitable[None]] | None = None,
) -> Starlette:
    """`al_apagar` corre al cerrar el servidor (p. ej. el SM completa el acta en curso)."""
    # El SDK imprime la traza de cada error, también la de un mensaje inválido.
    logging.getLogger("a2a").setLevel(logging.CRITICAL + 1)
    if not config.clave_a2a:
        raise ValueError("Falta la clave de A2A de la levantada: no se puede atender sin ella.")
    tarjeta = crear_tarjeta(config)
    manejador = DefaultRequestHandler(
        agent_executor=EjecutorAgente(config.equipo, procesar, registro),
        task_store=InMemoryTaskStore(),
        agent_card=tarjeta,
    )
    [ruta] = create_jsonrpc_routes(manejador, rpc_url="/")

    @asynccontextmanager
    async def ciclo(_app):
        yield
        if al_apagar is not None:
            await al_apagar()

    return Starlette(
        routes=[
            *create_agent_card_routes(tarjeta),
            Route(
                "/",
                exigir_clave(traducir_errores(ruta.endpoint), config.clave_a2a, registro),
                methods=["POST"],
            ),
        ],
        lifespan=ciclo,
    )
