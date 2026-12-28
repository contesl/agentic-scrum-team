"""Inventario de las herramientas de los agentes (spec 012, riesgos de OWASP ASI05 y MCP05).

Ningún agente tiene una herramienta que ejecute código, comandos o lea archivos: solo las del
tablero (que escriben en su base con reglas) y las de consulta a otros agentes. Si esta prueba
falla porque se sumó una herramienta, hay que revisar `docs/seguridad-owasp.md` (las filas ASI05 y
MCP05 dejan de ser "No aplica en este alcance") antes de actualizar el inventario.
"""

import asyncio
import re
from pathlib import Path

import pytest
import yaml
from conftest import CLAVES, EQUIPO

from tablero.almacen_sqlite import AlmacenSqlite
from tablero.servidor_mcp import crear_servidor

RAIZ = Path(__file__).resolve().parents[1]

HERRAMIENTAS_DEL_TABLERO = {
    "listar_features",
    "ver_feature",
    "crear_story",
    "listar_stories",
    "ver_story",
    "ver_resumen",
    "ver_integridad",
    "cambiar_estado",
    "editar_story",
    "estimar_story",
    "registrar_dor",
    "asignar_sprint",
    "quitar_sprint",
    "tomar_story",
    "soltar_story",
    "marcar_bloqueo",
    "crear_registro",
    "cerrar_registro",
    "crear_sprint",
    "editar_sprint",
    "listar_sprints",
    "ver_sprint",
    "ver_historial",
    "registrar_ceremonia",  # spec 013: la usa el programa que facilita, con la clave del SM
}
# Las del tablero que ningún rol tiene: no están en ningún `agente.yaml`, así que ningún modelo
# las ve.
SOLO_DEL_PROGRAMA = {"registrar_ceremonia"}
LECTURA = [
    "listar_features",
    "ver_feature",
    "listar_stories",
    "ver_story",
    "ver_resumen",
    "listar_sprints",
    "ver_sprint",
    "ver_historial",
    "crear_registro",
    "cerrar_registro",
]
DEL_DEV_TEAM = [
    *LECTURA,
    "registrar_dor",
    "asignar_sprint",
    "quitar_sprint",
    "marcar_bloqueo",
    "estimar_story",
    "tomar_story",
    "soltar_story",
    "cambiar_estado",
]
POR_ROL = {
    "dev": DEL_DEV_TEAM,
    "qe": DEL_DEV_TEAM,
    "ta": DEL_DEV_TEAM,
    "po": [*LECTURA, "crear_story", "editar_story", "cambiar_estado"],
    "sm": [
        *LECTURA,
        "registrar_dor",
        "asignar_sprint",
        "quitar_sprint",
        "marcar_bloqueo",
        "cambiar_estado",
        "crear_sprint",
        "editar_sprint",
    ],
}
PELIGROSAS = re.compile(r"ejecut|shell|bash|comando|archivo|exec|subprocess|eval|script|leer_")


def herramientas_publicadas() -> set[str]:
    servidor = crear_servidor(AlmacenSqlite(":memory:"), dict(EQUIPO), dict(CLAVES))
    return {h.name for h in asyncio.run(servidor.list_tools())}


def test_el_tablero_publica_solo_las_herramientas_del_inventario():
    assert herramientas_publicadas() == HERRAMIENTAS_DEL_TABLERO


def test_ninguna_herramienta_ejecuta_codigo_ni_toca_archivos():
    assert not [n for n in HERRAMIENTAS_DEL_TABLERO if PELIGROSAS.search(n)]


@pytest.mark.parametrize("rol", sorted(POR_ROL))
def test_cada_rol_declara_solo_las_herramientas_del_inventario(rol):
    datos = yaml.safe_load((RAIZ / "roles" / rol / "agente.yaml").read_text(encoding="utf-8"))
    assert sorted(datos["herramientas"]) == sorted(POR_ROL[rol])
    assert set(datos["herramientas"]) <= HERRAMIENTAS_DEL_TABLERO


def test_todos_los_roles_estan_en_el_inventario():
    assert {p.parent.name for p in (RAIZ / "roles").glob("*/agente.yaml")} == set(POR_ROL)


def test_registrar_la_ceremonia_no_es_una_herramienta_de_ningun_rol():
    """La ceremonia en curso la registra el programa que facilita, no un agente (spec 013)."""
    for rol in POR_ROL:
        datos = yaml.safe_load((RAIZ / "roles" / rol / "agente.yaml").read_text(encoding="utf-8"))
        assert not SOLO_DEL_PROGRAMA & set(datos["herramientas"]), rol
    publicadas = HERRAMIENTAS_DEL_TABLERO - SOLO_DEL_PROGRAMA
    declaradas = {h for herramientas in POR_ROL.values() for h in herramientas}
    assert declaradas <= publicadas
