"""Los recorridos leen la base del tablero en solo lectura, sin ser un agente (spec 008, U2).

El tablero pide la clave de un agente a quien le habla. Los scripts de recorrido que solo leen
(stories aprobadas, historial de una ceremonia) abren la base directamente, como `tablero.admin`.
"""

import importlib
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from conftest import sembrar_feature, sembrar_story

from tablero.almacen_sqlite import AlmacenSqlite

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
CEREMONIA = "2026-11-13_10-00-00_refinement"


@pytest.fixture
def recorridos(proyecto, monkeypatch):
    """Los módulos de los recorridos, con el proyecto de prueba como directorio de trabajo."""
    monkeypatch.syspath_prepend(str(SCRIPTS))
    monkeypatch.chdir(proyecto)
    equipo = importlib.import_module("recorrido_equipo")
    ceremonia = importlib.import_module("recorrido_ceremonia")
    yield equipo, ceremonia
    for nombre in ("recorrido_equipo", "recorrido_ceremonia"):
        sys.modules.pop(nombre, None)


@pytest.fixture
def tablero_abierto(proyecto):
    """Un tablero con la base abierta y escribiendo, como cuando el equipo está levantado."""
    almacen = AlmacenSqlite(proyecto / "tablero.db")  # `base_datos` del proyecto de prueba
    feature = sembrar_feature(almacen)
    sembrar_story(almacen, feature, estado="Prioritized")
    sembrar_story(almacen, feature, estado="Draft")
    almacen.agregar_historial(
        {
            "momento": "2026-11-13T10:00:00-03:00",
            "agente": "po",
            "rol": "PO",
            "ceremonia": CEREMONIA,
            "elemento": "US-1",
            "accion": "cambiar_estado",
            "cambios": [],
            "pedido": {},
            "resultado": "aceptado",
            "motivo_rechazo": None,
            "intervencion_humana": False,
        }
    )
    return almacen


def test_las_stories_aprobadas_se_leen_con_el_tablero_abierto(recorridos, tablero_abierto):
    _, ceremonia = recorridos
    assert ceremonia.stories_aprobadas() == ["US-1"]
    sembrar_story(tablero_abierto, "F-1", estado="Prioritized")  # sigue pudiendo escribir
    assert ceremonia.stories_aprobadas() == ["US-1", "US-3"]


def test_el_historial_de_una_ceremonia_se_lee_con_el_tablero_abierto(recorridos, tablero_abierto):
    equipo, _ = recorridos
    [entrada] = equipo.leer_historial(CEREMONIA)
    assert (entrada["agente"], entrada["accion"], entrada["resultado"]) == (
        "po",
        "cambiar_estado",
        "aceptado",
    )
    assert equipo.leer_historial("2026-01-01_00-00-00_otra") == []


def test_la_conexion_es_de_solo_lectura(recorridos, tablero_abierto):
    equipo, _ = recorridos
    with pytest.raises(sqlite3.OperationalError, match="readonly"):
        equipo.leer_base("DELETE FROM stories")
    assert len(tablero_abierto.listar_stories()) == 2  # no se borró nada


# --- spec 010: el recorrido de la cadena conoce la retrospectiva ---


@pytest.fixture
def recorrido_cadena(recorridos):
    yield importlib.import_module("recorrido_cadena")
    sys.modules.pop("recorrido_cadena", None)


@pytest.mark.parametrize("con_retrospectiva", [True, False])
def test_valida_las_agendas_que_la_cadena_incluye(recorrido_cadena, con_retrospectiva):
    nombres = ["fundamentos", "refinement", "refinement"]
    nombres += ["retrospectiva"] if con_retrospectiva else []
    config = SimpleNamespace(eslabones=[SimpleNamespace(ceremonia=n) for n in nombres])
    esperadas = ["fundamentos", "refinement"] + nombres[3:]
    assert recorrido_cadena.agendas_de(config) == esperadas


@pytest.mark.parametrize(("acta", "ok"), [("## Propuestas\n", True), ("# Acta\n", False)])
def test_comprueba_la_seccion_de_propuestas(recorrido_cadena, tmp_path, acta, ok):
    (tmp_path / "corrida").mkdir()
    (tmp_path / "corrida" / "acta.md").write_text(acta, encoding="utf-8")
    estado = {"eslabones": [{"ceremonia": "retrospectiva", "corridas": ["corrida"]}]}
    resultado = recorrido_cadena.comprobar_retrospectiva(estado, tmp_path)
    assert resultado == {"La retrospectiva dejó su sección de propuestas": ok}


def test_sin_retrospectiva_no_hay_nada_que_comprobar(recorrido_cadena, tmp_path):
    estado = {"eslabones": [{"ceremonia": "planning", "corridas": ["x"]}]}
    assert recorrido_cadena.comprobar_retrospectiva(estado, tmp_path) == {}
