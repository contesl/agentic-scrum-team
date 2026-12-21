"""Proveedor Claude, con el SDK oficial de Anthropic (R8)."""

import anthropic
import anyio
import httpx2

from agente.entorno import Entorno
from agente.proveedores import ErrorModelo, Llamada, Proveedor, Respuesta

URL_API = "https://api.anthropic.com"
# Muy por debajo del contexto del modelo: acota el costo de una conversación larga.
CONTEXTO = 150_000


def _traducir_mensaje(mensaje: dict) -> dict:
    if mensaje["rol"] == "usuario":
        return {"role": "user", "content": mensaje["texto"]}
    if mensaje["rol"] == "herramientas":
        return {
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": resultado["id"],
                    "content": resultado["texto"],
                    "is_error": resultado["error"],
                }
                for resultado in mensaje["resultados"]
            ],
        }
    if mensaje.get("crudo"):  # incluye los bloques de razonamiento, que no se pueden modificar
        return {"role": "assistant", "content": mensaje["crudo"]}
    bloques = [{"type": "text", "text": mensaje["texto"]}] if mensaje["texto"].strip() else []
    bloques += [
        {
            "type": "tool_use",
            "id": llamada.id,
            "name": llamada.nombre,
            "input": llamada.argumentos,
        }
        for llamada in mensaje["llamadas"]
    ]
    return {"role": "assistant", "content": bloques}


def _traducir_error(error: anthropic.APIError, modelo: str) -> str:
    """Del más específico al más general. El detalle de la API va solo al log."""
    match error:
        case anthropic.AuthenticationError():
            return "Claude no aceptó la API key. Revisá ANTHROPIC_API_KEY en .env."
        case anthropic.PermissionDeniedError():
            return f"la API key no tiene permiso para usar el modelo {modelo}."
        case anthropic.NotFoundError():
            return f"el modelo {modelo} no existe. Revisá CLAUDE_MODELO en .env."
        case anthropic.RateLimitError():
            return "se alcanzó el límite de uso de Claude. Probá de nuevo en unos minutos."
        case anthropic.APIStatusError() if error.status_code >= 500:
            return "Claude no está disponible en este momento. Probá de nuevo en unos minutos."
        case anthropic.APIStatusError():
            return (
                f"Claude rechazó el pedido (código {error.status_code}). "
                "El detalle está en el log del agente."
            )
        case anthropic.APIConnectionError():
            return "no hay conexión con Claude. Revisá la conexión a internet."
        case _:
            return "Claude devolvió una respuesta que no se entiende."


def crear_claude(
    entorno: Entorno, transporte: httpx2.AsyncBaseTransport | None = None
) -> Proveedor:
    """`transporte` reemplaza la red en los tests."""
    modelo, tiempo = entorno.claude_modelo, entorno.tiempo_maximo_modelo
    # La key y la URL van explícitas para que no salgan del entorno del sistema.
    cliente = anthropic.AsyncAnthropic(
        api_key=entorno.anthropic_api_key,
        base_url=URL_API,
        timeout=tiempo,
        http_client=(
            anthropic.DefaultAsyncHttpxClient(transport=transporte) if transporte else None
        ),
    )

    async def responder(sistema, mensajes, herramientas, permitir_herramientas) -> Respuesta:
        opciones = {}
        if entorno.claude_esfuerzo != "ninguno":
            opciones["output_config"] = {"effort": entorno.claude_esfuerzo}
        if herramientas:
            opciones["tools"] = [
                {
                    "name": herramienta.nombre,
                    "description": herramienta.descripcion,
                    "input_schema": herramienta.esquema,
                }
                for herramienta in herramientas
            ]
            if not permitir_herramientas:
                # Quitarlas cambiaría el pedido e invalidaría los bloques de razonamiento.
                opciones["tool_choice"] = {"type": "none"}
        try:
            with anyio.fail_after(tiempo):  # en total, con los reintentos del SDK
                mensaje = await cliente.messages.create(
                    model=modelo,
                    max_tokens=entorno.max_tokens_respuesta,
                    system=sistema,
                    messages=[_traducir_mensaje(mensaje) for mensaje in mensajes],
                    cache_control={"type": "ephemeral"},
                    **opciones,
                )
        except (TimeoutError, anthropic.APITimeoutError) as error:
            raise ErrorModelo(f"el modelo {modelo} no respondió en {tiempo:g} segundos.") from error
        except anthropic.APIError as error:
            raise ErrorModelo(_traducir_error(error, modelo)) from error
        if mensaje.stop_reason == "refusal":
            raise ErrorModelo(f"el modelo {modelo} se negó a responder este mensaje.")
        return Respuesta(
            texto="".join(b.text for b in mensaje.content if b.type == "text").strip(),
            llamadas=[
                Llamada(b.id, b.name, b.input) for b in mensaje.content if b.type == "tool_use"
            ],
            cortada=mensaje.stop_reason in ("max_tokens", "model_context_window_exceeded"),
            crudo=[bloque.to_dict() for bloque in mensaje.content],
        )

    return Proveedor("claude", modelo, CONTEXTO, responder)
