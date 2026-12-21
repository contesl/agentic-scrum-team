"""Interfaz común de los proveedores de modelo, el proveedor falso y la elección por entorno (R7).

Los mensajes son diccionarios neutros (data-model.md), con `rol`:
- usuario: `texto`
- asistente: `texto`, `llamadas`, `crudo`
- herramientas: `resultados`, uno por llamada, con `id`, `nombre`, `texto`, `error`
"""

import copy
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from agente.entorno import Entorno, ErrorConfiguracion

CONTEXTO_FALSO = 100_000


class ErrorModelo(Exception):
    """El modelo no pudo responder. El mensaje, en español, se le muestra a quien escribió."""


@dataclass
class Llamada:
    id: str
    nombre: str
    argumentos: Any


@dataclass
class Respuesta:
    texto: str = ""
    llamadas: list[Llamada] = field(default_factory=list)
    cortada: bool = False
    crudo: Any = None


@dataclass
class Proveedor:
    nombre: str
    modelo: str
    contexto: int  # máximo de tokens de entrada
    # (sistema, mensajes, herramientas, permitir_herramientas) -> Respuesta
    responder: Callable[[str, list[dict], list, bool], Awaitable[Respuesta]]
    pedidos: list[dict] = field(default_factory=list)  # solo lo llena el falso, para los tests


# --- falso (R10) ---


def crear_falso(id_agente: str, guion: list[dict], modelo: str = "guion") -> Proveedor:
    """Responde con el guion: la primera respuesta sin usar cuyo `cuando` esté en el mensaje."""
    pendientes = list(guion)
    pedidos: list[dict] = []
    cantidad_llamadas = 0

    async def responder(sistema, mensajes, herramientas, permitir_herramientas) -> Respuesta:
        nonlocal cantidad_llamadas
        pedidos.append(
            {
                "sistema": sistema,
                "mensajes": copy.deepcopy(mensajes),
                "herramientas": list(herramientas),
                "permitir_herramientas": permitir_herramientas,
            }
        )
        actual = next((m["texto"] for m in reversed(mensajes) if m["rol"] == "usuario"), "")
        for posicion, paso in enumerate(pendientes):
            if paso.get("cuando", "") in actual:
                del pendientes[posicion]
                break
        else:
            raise ErrorModelo(
                f"El guion del modelo falso no tiene más respuestas para {id_agente}."
            )
        llamadas = []
        for llamada in paso.get("llamadas", []):
            cantidad_llamadas += 1
            llamadas.append(
                Llamada(
                    f"llamada-{cantidad_llamadas}",
                    llamada["herramienta"],
                    copy.deepcopy(llamada.get("argumentos", {})),
                )
            )
        return Respuesta(paso.get("texto", ""), llamadas, paso.get("cortada", False))

    return Proveedor("falso", modelo, CONTEXTO_FALSO, responder, pedidos)


def _problema_paso(paso: Any) -> str | None:
    if not isinstance(paso, dict):
        return "tiene que tener 'texto' y/o 'llamadas'"
    desconocidas = set(paso) - {"cuando", "texto", "llamadas", "cortada"}
    if desconocidas:
        return f"tiene claves desconocidas: {', '.join(sorted(map(str, desconocidas)))}"
    if "texto" not in paso and "llamadas" not in paso:
        return "tiene que tener 'texto' y/o 'llamadas'"
    if not all(isinstance(paso.get(clave, ""), str) for clave in ("cuando", "texto")):
        return "tiene 'cuando' o 'texto' que no son texto"
    llamadas = paso.get("llamadas", [])
    if not isinstance(llamadas, list) or not all(
        isinstance(llamada, dict)
        and isinstance(llamada.get("herramienta"), str)
        and isinstance(llamada.get("argumentos", {}), dict)
        for llamada in llamadas
    ):
        return "tiene llamadas sin 'herramienta' o con 'argumentos' inválidos"
    return None


def leer_guion(ruta: Path, id_agente: str) -> list[dict]:
    try:
        datos = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    except OSError:
        raise ErrorConfiguracion([f"No se pudo leer el guion {ruta} (MODELO_GUION)."]) from None
    except (yaml.YAMLError, UnicodeDecodeError) as error:
        raise ErrorConfiguracion([f"El guion {ruta} está mal formado: {error}"]) from None
    if not isinstance(datos, dict) or not isinstance(datos.get(id_agente), list):
        raise ErrorConfiguracion(
            [f"El guion {ruta} no tiene una lista de respuestas para el agente '{id_agente}'."]
        )
    problemas = [
        f"La respuesta {numero} de '{id_agente}' en el guion {ruta} {problema}."
        for numero, paso in enumerate(datos[id_agente], start=1)
        if (problema := _problema_paso(paso))
    ]
    if problemas:
        raise ErrorConfiguracion(problemas)
    return datos[id_agente]


# --- elección por entorno ---


def crear_proveedor(entorno: Entorno, id_agente: str, raiz: Path) -> Proveedor:
    if entorno.modelo_proveedor == "falso":
        guion = leer_guion(raiz / entorno.modelo_guion, id_agente)
        return crear_falso(id_agente, guion, modelo=entorno.modelo_guion)
    # Cada módulo se importa solo si se usa: el SDK de Anthropic tarda en cargar.
    if entorno.modelo_proveedor == "claude":
        from agente.proveedor_claude import crear_claude

        return crear_claude(entorno)
    if entorno.modelo_proveedor == "compatible":
        from agente.proveedor_compatible import crear_compatible

        return crear_compatible(entorno)
    from agente.proveedor_ollama import crear_ollama

    return crear_ollama(entorno)
