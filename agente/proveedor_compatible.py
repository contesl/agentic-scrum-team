"""Proveedor compatible con la API de OpenAI (Chat Completions), como Google Gemini (R19)."""

import json
import uuid
from typing import Any

import anyio
import httpx2

from agente.entorno import Entorno
from agente.proveedores import ErrorModelo, Llamada, Proveedor, Respuesta

# Límite de uso y fallas transitorias del servicio (Gemini responde 503 si tiene mucha demanda).
REINTENTABLES = (429, 500, 502, 503, 504)
# Segundos entre reintentos: se duplican hasta el máximo.
ESPERA_INICIAL = 2.0
ESPERA_MAXIMA = 60.0


def _a_json(argumentos: Any) -> str:
    """Los argumentos inválidos se reenvían vacíos: el servicio podría rechazar el pedido."""
    return json.dumps(argumentos if isinstance(argumentos, dict) else {}, ensure_ascii=False)


def _traducir_mensaje(mensaje: dict) -> list[dict]:
    if mensaje["rol"] == "usuario":
        return [{"role": "user", "content": mensaje["texto"]}]
    if mensaje["rol"] == "herramientas":
        return [
            {"role": "tool", "tool_call_id": resultado["id"], "content": resultado["texto"]}
            for resultado in mensaje["resultados"]
        ]
    if mensaje.get("crudo"):
        return [mensaje["crudo"]]
    traducido = {"role": "assistant", "content": mensaje["texto"] or None}
    if mensaje["llamadas"]:
        traducido["tool_calls"] = [
            {
                "id": llamada.id,
                "type": "function",
                "function": {"name": llamada.nombre, "arguments": _a_json(llamada.argumentos)},
            }
            for llamada in mensaje["llamadas"]
        ]
    return [traducido]


def _leer_argumentos(texto: str | None) -> Any:
    """Si no son JSON, el texto tal como llegó: el bucle rechaza lo que no es un objeto."""
    if not texto:
        return {}
    try:
        return json.loads(texto)
    except ValueError:
        return texto


def _leer_respuesta(datos: dict) -> Respuesta:
    eleccion = datos["choices"][0]
    mensaje = eleccion["message"]
    # Solo lo que el servicio acepta de vuelta. `extra_content` lleva las firmas de razonamiento
    # de Gemini, que rechaza el pedido siguiente si falta la de una llamada.
    crudo = {"role": "assistant", "content": mensaje.get("content")}
    if mensaje.get("extra_content"):
        crudo["extra_content"] = mensaje["extra_content"]
    llamadas = []
    for original in mensaje.get("tool_calls") or []:
        funcion = original["function"]
        llamada = Llamada(
            original.get("id") or uuid.uuid4().hex,
            funcion["name"],
            _leer_argumentos(funcion.get("arguments")),
        )
        llamadas.append(llamada)
        enviada = funcion | {"arguments": _a_json(llamada.argumentos)}
        crudo.setdefault("tool_calls", []).append(
            original | {"id": llamada.id, "function": enviada}
        )
    return Respuesta(
        texto=(mensaje.get("content") or "").strip(),
        llamadas=llamadas,
        cortada=eleccion.get("finish_reason") == "length",
        crudo=crudo,
    )


def _segundos_de_espera(respuesta: httpx2.Response, intento: int) -> float:
    try:
        return max(float(respuesta.headers["retry-after"]), ESPERA_INICIAL)
    except (KeyError, ValueError):  # no vino, o es una fecha
        return min(ESPERA_INICIAL * 2**intento, ESPERA_MAXIMA)


def traducir_error(respuesta: httpx2.Response, url: str, modelo: str) -> str:
    """El detalle del servicio no se muestra."""
    estado = respuesta.status_code
    # Gemini responde 400, y no 401, si la key no es válida.
    if estado in (401, 403) or (estado == 400 and "api key" in respuesta.text.lower()):
        return f"{url} no aceptó la API key. Revisá COMPATIBLE_API_KEY en .env."
    if estado == 404:
        return f"el modelo {modelo} no existe en {url}. Revisá COMPATIBLE_MODELO en .env."
    if estado == 429:
        return (
            "se llegó al límite de uso del plan gratuito (por minuto o por día). Probá de nuevo en "
            "unos minutos; si sigue igual, mañana."
        )
    if estado >= 500:
        return f"{url} no está disponible en este momento. Probá de nuevo en unos minutos."
    return f"{url} rechazó el pedido (código {estado})."


def crear_compatible(
    entorno: Entorno, transporte: httpx2.AsyncBaseTransport | None = None
) -> Proveedor:
    """`transporte` reemplaza la red en los tests."""
    url, modelo = entorno.compatible_url, entorno.compatible_modelo
    tiempo = entorno.tiempo_maximo_modelo
    encabezados = {"Authorization": f"Bearer {entorno.compatible_api_key}"}
    sin_conexion = f"no hay conexión con {url}. Revisá la conexión a internet y COMPATIBLE_URL."

    async def pedir(cuerpo: dict) -> httpx2.Response:
        """Ante un estado de REINTENTABLES, espera y reintenta mientras quede tiempo."""
        limite = anyio.current_time() + tiempo
        intento = 0
        async with httpx2.AsyncClient(
            transport=transporte, timeout=tiempo, headers=encabezados
        ) as http:
            while True:
                respuesta = await http.post(f"{url}/chat/completions", json=cuerpo)
                if respuesta.status_code not in REINTENTABLES:
                    return respuesta
                espera = _segundos_de_espera(respuesta, intento)
                if anyio.current_time() + espera >= limite:
                    return respuesta
                await anyio.sleep(espera)
                intento += 1

    async def responder(sistema, mensajes, herramientas, permitir_herramientas) -> Respuesta:
        cuerpo = {
            "model": modelo,
            "max_tokens": entorno.max_tokens_respuesta,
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
        try:
            with anyio.fail_after(tiempo):  # en total, con los reintentos
                respuesta = await pedir(cuerpo)
        except httpx2.ConnectTimeout as error:
            raise ErrorModelo(sin_conexion) from error
        except (TimeoutError, httpx2.TimeoutException) as error:
            raise ErrorModelo(f"el modelo {modelo} no respondió en {tiempo:g} segundos.") from error
        except httpx2.RequestError as error:
            raise ErrorModelo(sin_conexion) from error
        try:
            respuesta.raise_for_status()
        except httpx2.HTTPStatusError as error:
            error.add_note(respuesta.text)  # el detalle va solo al log, que oculta la key
            raise ErrorModelo(traducir_error(respuesta, url, modelo)) from error
        try:
            return _leer_respuesta(respuesta.json())
        except (ValueError, LookupError, TypeError, AttributeError) as error:
            raise ErrorModelo(f"{url} devolvió una respuesta que no se entiende.") from error

    contexto = entorno.compatible_contexto - entorno.max_tokens_respuesta
    return Proveedor("compatible", modelo, contexto, responder)
