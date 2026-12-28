"""Levanta un agente: uv run python -m agente --agente <id>."""

import argparse
import asyncio
import os
import sys
from collections.abc import Callable, Mapping
from dataclasses import replace
from pathlib import Path

import uvicorn
from mcp_types import Tool
from starlette.applications import Starlette

from agente.bucle import crear_agente
from agente.configuracion import (
    SISTEMA_YAML,
    ConfigAgente,
    cargar_agente,
    puerto_libre,
    ruta_rol,
    validar_herramientas,
)
from agente.entorno import Entorno, ErrorConfiguracion, cargar_entorno
from agente.herramientas import (
    herramientas_consulta,
    herramientas_tablero,
    listar_herramientas_tablero,
)
from agente.proveedores import Proveedor, crear_proveedor
from agente.registro import Registro
from agente.servidor_a2a import crear_app
from ceremonia.agenda import CADENA, cargar_agenda
from ceremonia.cadena import cargar_cadena
from ceremonia.facilitador import crear_facilitador, rechazar_ceremonias
from tablero.claves import NOMBRE_VARIABLE_A2A, NOMBRE_VARIABLE_AGENTE


def cargar(raiz: Path, id: str) -> tuple[ConfigAgente, Entorno, Proveedor]:
    """Todo lo que se valida sin red. Junta los problemas de config/, roles/ y .env."""
    problemas = []
    config = entorno = proveedor = None
    try:
        config = cargar_agente(raiz, id)
    except ErrorConfiguracion as error:
        problemas += error.problemas
    try:
        entorno = cargar_entorno(raiz)
        if config is not None:
            proveedor = crear_proveedor(entorno, id, raiz)
    except ErrorConfiguracion as error:
        problemas += error.problemas
    if (
        config is not None
        and entorno is not None
        and config.caracteres_conocimiento > entorno.max_caracteres_conocimiento
    ):
        problemas.append(
            f"{ruta_rol(config.identidad.rol)}/conocimiento/ tiene "
            f"{config.caracteres_conocimiento} caracteres; el máximo es "
            f"{entorno.max_caracteres_conocimiento} (MAX_CARACTERES_CONOCIMIENTO)."
        )
    for nombre in config.facilita if config is not None else ():
        try:
            if nombre == CADENA:
                cargar_cadena(raiz, config.equipo)
            else:
                cargar_agenda(raiz, nombre, config.equipo)
        except ErrorConfiguracion as error:
            problemas += error.problemas
    if problemas:
        raise ErrorConfiguracion(problemas)
    return config, entorno, proveedor


def tomar_clave() -> str:
    """La clave que el lanzador le entregó a este proceso. La saca del entorno: no queda a mano
    de nada que este proceso lance después."""
    clave = os.environ.pop(NOMBRE_VARIABLE_AGENTE, "").strip()
    if not clave:
        raise ErrorConfiguracion(
            [
                f"Falta la variable de entorno {NOMBRE_VARIABLE_AGENTE}: la clave de este agente "
                "se la entrega el lanzador. Levantalo con `uv run python -m equipo levantar`."
            ]
        )
    return clave


def tomar_clave_a2a() -> str:
    """La clave de A2A de la levantada, que el lanzador le entregó a este proceso."""
    clave = os.environ.pop(NOMBRE_VARIABLE_A2A, "").strip()
    if not clave:
        raise ErrorConfiguracion(
            [
                f"Falta la variable de entorno {NOMBRE_VARIABLE_A2A}: la clave de A2A de esta "
                "levantada se la entrega el lanzador. Levantalo con "
                "`uv run python -m equipo levantar`."
            ]
        )
    return clave


def consultar_tablero(config: ConfigAgente) -> Mapping[str, Tool]:
    """Lo que necesita red: puerto libre, tablero levantado y herramientas existentes."""
    id = config.identidad.agente
    if not puerto_libre(config.host, config.puerto):
        raise ErrorConfiguracion(
            [
                f"El puerto {config.puerto} de '{id}' ({SISTEMA_YAML}) está ocupado. "
                "¿El agente ya está levantado?"
            ]
        )
    disponibles = asyncio.run(
        listar_herramientas_tablero(config.url_tablero, id, config.clave_tablero)
    )
    problemas = validar_herramientas(config, disponibles)
    if problemas:
        raise ErrorConfiguracion(problemas)
    return disponibles


def armar_app(
    config: ConfigAgente,
    entorno: Entorno,
    proveedor: Proveedor,
    disponibles: Mapping[str, Tool],
    registro: Registro,
    raiz: Path = Path("."),
) -> Starlette:
    herramientas = [
        *herramientas_tablero(config, disponibles, entorno.max_entradas_historial),
        *herramientas_consulta(config, entorno),
    ]
    procesar = crear_agente(config, config.sistema, proveedor, herramientas, entorno, registro)
    if not config.facilita:
        return crear_app(config, rechazar_ceremonias(procesar), registro)
    procesar, apagar = crear_facilitador(config, entorno, proveedor, raiz, procesar, registro)
    return crear_app(config, procesar, registro, al_apagar=apagar)


def servir_agente(
    config: ConfigAgente,
    entorno: Entorno,
    proveedor: Proveedor,
    disponibles: Mapping[str, Tool],
    raiz: Path,
) -> None:
    """Atiende hasta Ctrl+C."""
    identidad = config.identidad
    registro = Registro(
        identidad.agente,
        identidad.nombre,
        identidad.rol,
        raiz,
        secretos=entorno.secretos,
        ancho=max(len(integrante.nombre) for integrante in config.equipo.values()),
    )
    uvicorn.run(
        armar_app(config, entorno, proveedor, disponibles, registro, raiz),
        host=config.host,
        port=config.puerto,
        log_level="warning",
        timeout_graceful_shutdown=5,
    )


def main(
    argv: list[str] | None = None,
    raiz: Path = Path("."),
    servir: Callable[..., None] = servir_agente,
) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="agente", description="Levanta un agente del equipo.")
    parser.add_argument("--agente", required=True, metavar="ID", help="id de config/equipo.yaml")
    id = parser.parse_args(argv).agente
    try:
        config, entorno, proveedor = cargar(raiz, id)
        clave = tomar_clave()
        config = replace(config, clave_tablero=clave)
        entorno = replace(entorno, clave_tablero=clave)
        clave_a2a = tomar_clave_a2a()
        config = replace(config, clave_a2a=clave_a2a)
        entorno = replace(entorno, clave_a2a=clave_a2a)
        disponibles = consultar_tablero(config)
    except ErrorConfiguracion as error:
        print(f"No se pudo levantar el agente '{id}':", file=sys.stderr)
        for problema in error.problemas:
            print(f"  - {problema}", file=sys.stderr)
        return 1
    print(
        f"{config.identidad.nombre} en {config.url} "
        f"(modelo: {proveedor.nombre}, {proveedor.modelo})",
        flush=True,
    )
    servir(config, entorno, proveedor, disponibles, raiz)
    return 0


if __name__ == "__main__":
    sys.exit(main())
