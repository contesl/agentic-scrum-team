"""Claves de los agentes: generarlas, leerlas del entorno del tablero y comprobar una recibida.

Cada agente que se levanta tiene una clave aleatoria que solo él y el tablero conocen. Viven en el
entorno de los procesos hijos del lanzador: nunca se escriben en archivos ni se muestran (spec 008).
"""

import hmac
import json
import secrets
from collections.abc import Collection, Mapping

NOMBRE_VARIABLE_TABLERO = "TABLERO_CLAVES"
NOMBRE_VARIABLE_AGENTE = "AGENTE_CLAVE"
BYTES_ALEATORIOS = 32


def generar_claves(ids: Collection[str]) -> dict[str, str]:
    """Una clave aleatoria distinta por agente, nueva en cada llamada."""
    return {id: secrets.token_urlsafe(BYTES_ALEATORIOS) for id in ids}


def leer_claves(entorno: Mapping[str, str], equipo: Collection[str]) -> dict[str, str]:
    """El mapa id → clave que el lanzador le entregó al tablero; si no sirve, ValueError."""
    variable = NOMBRE_VARIABLE_TABLERO
    texto = entorno.get(variable)
    if texto is None or not texto.strip():
        raise ValueError(
            f"Falta la variable de entorno {variable}: las claves de los agentes se la entrega "
            "el lanzador. Levantá el tablero con `uv run python -m equipo levantar`."
        )
    try:
        datos = json.loads(texto)
    except ValueError:
        raise ValueError(f"{variable} no tiene el formato esperado (un JSON id → clave).") from None
    if not isinstance(datos, dict) or not datos:
        raise ValueError(f"{variable} está vacía: tiene que traer la clave de cada agente.")
    desconocidos = sorted(str(id) for id in datos if id not in equipo)
    if desconocidos:
        raise ValueError(
            f"{variable} trae agentes que no son del equipo: {', '.join(desconocidos)}."
        )
    vacias = sorted(id for id, clave in datos.items() if not isinstance(clave, str) or not clave)
    if vacias:
        raise ValueError(f"{variable} trae claves vacías para: {', '.join(vacias)}.")
    return dict(datos)


def identificar(claves: Mapping[str, str], recibida: str) -> str | None:
    """El id del agente dueño de la clave recibida, o None. Tiempo constante.

    Recorre siempre todas las claves, sin cortar en el primer acierto, para que el tiempo de
    respuesta no diga cuál agente es ni cuántos caracteres coinciden.
    """
    buscada = recibida.encode("utf-8")
    dueno = None
    for id, clave in claves.items():
        if hmac.compare_digest(buscada, clave.encode("utf-8")):
            dueno = id
    return dueno
