"""Claves de los agentes: generarlas, leerlas del entorno del tablero y comprobar una recibida.

Cada agente que se levanta tiene una clave aleatoria que solo él y el tablero conocen. Viven en el
entorno de los procesos hijos del lanzador: nunca se escriben en archivos ni se muestran (spec 008).

Además hay una clave de A2A por levantada (spec 012), que los agentes exigen en todo mensaje que
reciben. Es una sola para todo el equipo: prueba que el pedido viene del equipo o de la persona que
lo levantó, no quién del equipo lo manda. Los agentes la reciben por el entorno, como la anterior.
La persona la necesita para los comandos `equipo`, que corren en otro proceso: por eso el lanzador
la deja en un archivo de `datos/` mientras el equipo está levantado y lo borra al detenerlo.
"""

import contextlib
import hmac
import json
import os
import secrets
from collections.abc import Collection, Mapping
from pathlib import Path

NOMBRE_VARIABLE_TABLERO = "TABLERO_CLAVES"
NOMBRE_VARIABLE_AGENTE = "AGENTE_CLAVE"
NOMBRE_VARIABLE_A2A = "A2A_CLAVE"
ARCHIVO_CLAVE_A2A = Path("datos") / "clave-a2a"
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


def generar_clave_a2a() -> str:
    """La clave de A2A de esta levantada, nueva en cada llamada."""
    return secrets.token_urlsafe(BYTES_ALEATORIOS)


def clave_a2a_valida(esperada: str, recibida: str) -> bool:
    """Si la clave recibida es la esperada. Tiempo constante; una clave vacía nunca vale."""
    if not esperada or not recibida:
        return False
    return hmac.compare_digest(recibida.encode("utf-8"), esperada.encode("utf-8"))


def guardar_clave_a2a(raiz: Path, clave: str) -> None:
    """Deja la clave en `datos/clave-a2a`, solo legible por quien levantó el equipo."""
    ruta = raiz / ARCHIVO_CLAVE_A2A
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.unlink(missing_ok=True)
    descriptor = os.open(ruta, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as archivo:
        archivo.write(clave)


def leer_clave_a2a(raiz: Path) -> str | None:
    """La clave que dejó el lanzador, o None si el equipo no está levantado."""
    try:
        clave = (raiz / ARCHIVO_CLAVE_A2A).read_text(encoding="utf-8").strip()
    except OSError:
        return None
    return clave or None


def borrar_clave_a2a(raiz: Path) -> None:
    with contextlib.suppress(OSError):
        (raiz / ARCHIVO_CLAVE_A2A).unlink(missing_ok=True)
