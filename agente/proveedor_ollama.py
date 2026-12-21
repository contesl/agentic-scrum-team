"""Proveedor Ollama: su API HTTP local, /api/chat con herramientas (R9)."""

import uuid

import anyio
import httpx2

from agente.entorno import Entorno
from agente.proveedores import ErrorModelo, Llamada, Proveedor, Respuesta


def _traducir_mensaje(mensaje: dict) -> list[dict]:
    if mensaje["rol"] == "usuario":
        return [{"role": "user", "content": mensaje["texto"]}]
    if mensaje["rol"] == "herramientas":
        return [
            {"role": "tool", "tool_name": resultado["nombre"], "content": resultado["texto"]}
            for resultado in mensaje["resultados"]
        ]
    if mensaje.get("crudo"):
        return [mensaje["crudo"]]
    traducido = {"role": "assistant", "content": mensaje["texto"]}
    if mensaje["llamadas"]:
        traducido["tool_calls"] = [
            {"function": {"name": llamada.nombre, "arguments": llamada.argumentos}}
            for llamada in mensaje["llamadas"]
        ]
    return [traducido]


def _leer_respuesta(datos: dict) -> Respuesta:
    mensaje = datos["message"]
    return Respuesta(
        texto=(mensaje.get("content") or "").strip(),
        llamadas=[
            # Ollama no identifica las llamadas.
            Llamada(
                uuid.uuid4().hex,
                llamada["function"]["name"],
                llamada["function"].get("arguments") or {},
            )
            for llamada in mensaje.get("tool_calls") or []
        ],
        cortada=datos.get("done_reason") == "length",
        crudo=mensaje,
    )


def crear_ollama(
    entorno: Entorno, transporte: httpx2.AsyncBaseTransport | None = None
) -> Proveedor:
    """`transporte` reemplaza la red en los tests."""
    url, modelo = entorno.ollama_url, entorno.ollama_modelo
    tiempo = entorno.tiempo_maximo_modelo

    async def pedir(cuerpo: dict) -> httpx2.Response:
        try:
            with anyio.fail_after(tiempo):
                async with httpx2.AsyncClient(transport=transporte, timeout=tiempo) as http:
                    return await http.post(f"{url}/api/chat", json=cuerpo)
        except httpx2.ConnectTimeout as error:
            raise ErrorModelo(f"Ollama no está disponible en {url}.") from error
        except (TimeoutError, httpx2.TimeoutException) as error:
            raise ErrorModelo(f"el modelo {modelo} no respondió en {tiempo:g} segundos.") from error
        except httpx2.RequestError as error:
            raise ErrorModelo(f"Ollama no está disponible en {url}.") from error

    async def responder(sistema, mensajes, herramientas, permitir_herramientas) -> Respuesta:
        cuerpo = {
            "model": modelo,
            "stream": False,
            "think": entorno.ollama_razonamiento,
            "options": {
                "num_ctx": entorno.ollama_contexto,
                "num_predict": entorno.max_tokens_respuesta,
            },
            "messages": [
                {"role": "system", "content": sistema},
                *(traducido for mensaje in mensajes for traducido in _traducir_mensaje(mensaje)),
            ],
        }
        if herramientas and permitir_herramientas:
            cuerpo["tools"] = [
                {
                    "type": "function",
                    "function": {
                        "name": herramienta.nombre,
                        "description": herramienta.descripcion,
                        "parameters": herramienta.esquema,
                    },
                }
                for herramienta in herramientas
            ]
        respuesta = await pedir(cuerpo)
        try:
            respuesta.raise_for_status()
        except httpx2.HTTPStatusError as error:
            error.add_note(respuesta.text)  # el detalle de Ollama va solo al log
            if respuesta.status_code == 404:
                raise ErrorModelo(
                    f"el modelo {modelo} no está instalado en Ollama. Descargalo con: "
                    f"ollama pull {modelo}"
                ) from error
            raise ErrorModelo(
                f"Ollama rechazó el pedido (código {respuesta.status_code}). Revisá OLLAMA_MODELO, "
                "OLLAMA_RAZONAMIENTO y OLLAMA_CONTEXTO en .env."
            ) from error
        try:
            return _leer_respuesta(respuesta.json())
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            raise ErrorModelo("Ollama devolvió una respuesta que no se entiende.") from error

    contexto = entorno.ollama_contexto - entorno.max_tokens_respuesta
    return Proveedor("ollama", modelo, contexto, responder)
