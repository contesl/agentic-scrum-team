"""Cliente A2A: mandarle un mensaje a un agente y recibir su respuesta (R1)."""

import uuid
from typing import Any

import anyio
import httpx2
from a2a.client import (
    A2ACardResolver,
    A2AClientError,
    A2AClientTimeoutError,
    ClientConfig,
    ClientFactory,
)
from a2a.helpers import get_message_text
from a2a.types import Message, Part, Role, SendMessageRequest
from a2a.utils.errors import A2AError


class ErrorConsulta(Exception):
    """No hubo respuesta. `tipo`: "no_disponible", "tiempo" o "error" (lo dijo el otro agente)."""

    def __init__(self, tipo: str, mensaje: str):
        super().__init__(mensaje)
        self.tipo = tipo


async def enviar(
    url: str,
    texto: str,
    *,
    conversacion: str | None = None,
    metadata: dict[str, Any] | None = None,
    tiempo: float,
    clave: str | None = None,
) -> tuple[str, str]:
    """Devuelve el texto de la respuesta y la conversación. Levanta ErrorConsulta si falla."""
    mensaje = Message(
        role=Role.ROLE_USER,
        message_id=str(uuid.uuid4()),
        context_id=conversacion or "",
        parts=[Part(text=texto)],
    )
    mensaje.metadata.update(metadata or {})
    try:
        with anyio.fail_after(tiempo):
            encabezados = {"Authorization": f"Bearer {clave}"} if clave else {}
            async with httpx2.AsyncClient(timeout=tiempo, headers=encabezados) as http:
                tarjeta = await A2ACardResolver(http, url).get_agent_card()
                fabrica = ClientFactory(ClientConfig(httpx_client=http, streaming=False))
                cliente = fabrica.create(tarjeta)
                eventos = [
                    e async for e in cliente.send_message(SendMessageRequest(message=mensaje))
                ]
    except (TimeoutError, A2AClientTimeoutError):
        raise ErrorConsulta("tiempo", f"No hubo respuesta en {tiempo:g} segundos.") from None
    except A2AClientError as error:
        if "HTTP Error 401" in str(error) or error.status_code == 401:
            raise ErrorConsulta(
                "error",
                "El agente no aceptó la clave de A2A. ¿Se levantó el equipo de nuevo? "
                "Los comandos `equipo` toman la clave de datos/clave-a2a.",
            ) from None
        raise ErrorConsulta("no_disponible", f"No hay un agente disponible en {url}.") from error
    except A2AError as error:
        raise ErrorConsulta("error", str(error)) from None
    if not eventos or not eventos[-1].HasField("message"):
        raise ErrorConsulta("error", "La respuesta no es un mensaje de texto.")
    respuesta = eventos[-1].message
    return get_message_text(respuesta), respuesta.context_id
