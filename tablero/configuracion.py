"""Lectura y validación de config/*.yaml y resolución de la identidad del que llama (por clave)."""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import yaml

from tablero.claves import identificar
from tablero.reglas import ROLES


@dataclass(frozen=True)
class Identidad:
    agente: str
    nombre: str
    rol: str


IDENTIDAD_USUARIO = Identidad("usuario", "Usuario", "Usuario")

# Actor de las entradas de historial de los pedidos que no demostraron su identidad (spec 008).
ACTOR_NO_AUTENTICADO = "no autenticado"

MOTIVO_SIN_CLAVE = "Pedido rechazado: falta la clave del agente."
MOTIVO_NO_COMPROBADA = "Pedido rechazado: la identidad no pudo comprobarse."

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


def _encabezado(encabezados: Mapping[str, str], nombre: str) -> str | None:
    return next((v for k, v in encabezados.items() if k.lower() == nombre.lower()), None)


def _clave_recibida(encabezados: Mapping[str, str]) -> str | None:
    """La clave de `Authorization: Bearer <clave>`; None si falta, está vacía o no es Bearer."""
    valor = _encabezado(encabezados, "Authorization")
    if valor is None:
        return None
    esquema, _, clave = valor.strip().partition(" ")
    clave = clave.strip()
    if esquema.lower() != "bearer" or not clave:
        return None
    return clave


def resolver_identidad(
    encabezados: Mapping[str, str],
    equipo: Mapping[str, Identidad],
    claves: Mapping[str, str],
) -> Identidad | str:
    """La identidad del agente dueño de la clave o el motivo del rechazo.

    La identidad sale de la clave (`Authorization: Bearer`). `X-Agente` solo dice quién afirma ser
    el que llama y tiene que coincidir con el dueño de la clave. Con clave presente, todo fallo da
    el mismo mensaje: no se revela qué parte falló.
    """
    clave = _clave_recibida(encabezados)
    if clave is None:
        return MOTIVO_SIN_CLAVE
    dueno = identificar(claves, clave)
    declarado = (_encabezado(encabezados, "X-Agente") or "").strip()
    if dueno is None or dueno not in equipo or declarado != dueno:
        return MOTIVO_NO_COMPROBADA
    return equipo[dueno]


def validar_ceremonia(valor: str | None) -> str | None:
    """None si la ceremonia es válida o no vino; si no, el motivo del rechazo."""
    if valor is None or _PATRON_CEREMONIA.match(valor):
        return None
    return (
        f"Pedido rechazado: la ceremonia '{valor}' no tiene el formato "
        "AAAA-MM-DD_HH-MM-SS_<ceremonia> (minúsculas, números y guiones)."
    )
