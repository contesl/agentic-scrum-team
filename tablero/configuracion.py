"""Lectura y validación de config/*.yaml y resolución de la identidad del que llama."""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import yaml

from tablero.reglas import ROLES


@dataclass(frozen=True)
class Identidad:
    agente: str
    nombre: str
    rol: str


IDENTIDAD_USUARIO = Identidad("usuario", "Usuario", "Usuario")

_PATRON_CEREMONIA = re.compile(r"^\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}_[a-z0-9-]+$")


def _leer_yaml(ruta: str | Path) -> dict:
    with open(ruta, encoding="utf-8") as archivo:
        datos = yaml.safe_load(archivo)
    if not isinstance(datos, dict):
        raise ValueError(f"El archivo {ruta} está vacío o no tiene el formato esperado.")
    return datos


def cargar_sistema(ruta: str | Path) -> dict:
    datos = _leer_yaml(ruta)
    tablero = datos.get("tablero")
    if not isinstance(tablero, dict):
        raise ValueError(f"Falta la sección 'tablero' en {ruta}.")
    faltan = [campo for campo in ("host", "puerto") if campo not in tablero]
    if faltan:
        raise ValueError(f"Falta {' y '.join(faltan)} en la sección 'tablero' de {ruta}.")
    puerto = tablero["puerto"]
    if type(puerto) is not int or not 1024 <= puerto <= 65535:
        raise ValueError(
            f"El puerto del tablero en {ruta} tiene que ser un entero entre 1024 y 65535 "
            f"(se leyó {puerto!r})."
        )
    return datos


def cargar_equipo(ruta: str | Path) -> dict[str, Identidad]:
    datos = _leer_yaml(ruta)
    agentes = datos.get("agentes")
    if not isinstance(agentes, list) or not agentes:
        raise ValueError(f"Falta la lista 'agentes' en {ruta}.")
    equipo: dict[str, Identidad] = {}
    for agente in agentes:
        id_agente = str(agente.get("id", "")).strip()
        nombre = str(agente.get("nombre", "")).strip()
        rol = str(agente.get("rol", "")).strip()
        if not id_agente or not nombre:
            raise ValueError(f"Cada agente de {ruta} necesita 'id' y 'nombre'.")
        if id_agente == IDENTIDAD_USUARIO.agente:
            raise ValueError(
                f"El id 'usuario' está reservado para los comandos de administración ({ruta})."
            )
        if id_agente in equipo:
            raise ValueError(f"El id de agente '{id_agente}' está repetido en {ruta}.")
        if rol not in ROLES:
            raise ValueError(
                f"El rol '{rol}' del agente '{id_agente}' no es válido. "
                f"Roles válidos: {', '.join(ROLES)}."
            )
        equipo[id_agente] = Identidad(id_agente, nombre, rol)
    return equipo


def resolver_identidad(
    encabezados: Mapping[str, str], equipo: Mapping[str, Identidad]
) -> Identidad | str:
    """Devuelve la identidad del agente del encabezado X-Agente o el motivo del rechazo."""
    id_agente = next(
        (valor for nombre, valor in encabezados.items() if nombre.lower() == "x-agente"), None
    )
    if not id_agente or not id_agente.strip():
        return (
            "Pedido rechazado: no se indicó qué agente lo hace. "
            "El programa del agente tiene que enviar su identidad."
        )
    id_agente = id_agente.strip()
    if id_agente not in equipo:
        return f"Pedido rechazado: el agente '{id_agente}' no es parte del equipo."
    return equipo[id_agente]


def validar_ceremonia(valor: str | None) -> str | None:
    """None si la ceremonia es válida o no vino; si no, el motivo del rechazo."""
    if valor is None or _PATRON_CEREMONIA.match(valor):
        return None
    return (
        f"Pedido rechazado: la ceremonia '{valor}' no tiene el formato "
        "AAAA-MM-DD_HH-MM-SS_<ceremonia> (minúsculas, números y guiones)."
    )
