"""Cada rechazo nuevo del tablero lleva el código de la regla que lo frenó (spec 013, Historia 1).

El campo `regla` va solo en las entradas nuevas: las viejas no se reescriben y el verificador
acepta las dos formas. Si alguien lo quita o lo cambia en una entrada nueva, se detecta.
"""

import ast
import sqlite3
from pathlib import Path

import pytest
from conftest import CLAVES, EQUIPO, sembrar_feature, sembrar_story

from tablero import servicio
from tablero.almacen_sqlite import AlmacenSqlite
from tablero.integridad import verificar_historial
from tablero.servicio import REGLAS, Rechazo

RAIZ = Path(__file__).resolve().parents[1]


def rechazos(almacen):
    return [e for e in almacen.listar_historial() if e["resultado"] == "rechazado"]


# --- el historial: columna, migración y verificación ---


def test_una_base_anterior_se_migra_y_sus_entradas_siguen_integras(tmp_path):
    ruta = tmp_path / "vieja.db"
    almacen = AlmacenSqlite(ruta)
    sembrar_feature(almacen)
    textos = {"titulo": "t", "descripcion": "d", "criterios_aceptacion": "c"}
    servicio.crear_story(almacen, EQUIPO["po"], None, feature="F-1", **textos)  # sin regla
    with sqlite3.connect(ruta) as con:  # la deja como era antes de la spec 013: sin `regla`
        con.execute("ALTER TABLE historial DROP COLUMN regla")
    nueva = AlmacenSqlite(ruta)  # al abrirla se migra
    with sqlite3.connect(ruta) as con:
        assert "regla" in {f[1] for f in con.execute("PRAGMA table_info(historial)")}
    assert verificar_historial(nueva.listar_historial_con_hash()).integro
    with pytest.raises(Rechazo):
        servicio.crear_story(nueva, EQUIPO["sm"], None, feature="F-1", **textos)
    filas = nueva.listar_historial_con_hash()
    assert filas[0]["regla"] is None and filas[-1]["regla"] == "permiso_rol"
    assert verificar_historial(filas).integro  # las dos formas conviven


@pytest.mark.parametrize("cambio", [None, "permiso_campo"])
def test_quitar_o_cambiar_la_regla_de_una_entrada_nueva_se_detecta(almacen, cambio):
    sembrar_feature(almacen)
    with pytest.raises(Rechazo):
        servicio.crear_story(
            almacen,
            EQUIPO["sm"],
            None,
            feature="F-1",
            titulo="t",
            descripcion="d",
            criterios_aceptacion="c",
        )
    filas = almacen.listar_historial_con_hash()
    assert verificar_historial(filas).integro
    filas[-1]["regla"] = cambio
    resultado = verificar_historial(filas)
    assert not resultado.integro and resultado.alterada == filas[-1]["id"]


def test_agregar_una_regla_a_una_entrada_vieja_se_detecta(almacen):
    sembrar_feature(almacen)
    servicio.crear_story(
        almacen,
        EQUIPO["po"],
        None,
        feature="F-1",
        titulo="t",
        descripcion="d",
        criterios_aceptacion="c",
    )
    filas = almacen.listar_historial_con_hash()
    filas[-1]["regla"] = "permiso_rol"
    assert not verificar_historial(filas).integro


# --- cada tipo de rechazo deja su regla ---


def intentar(almacen, identidad, funcion, *args, ceremonia=None, **kw):
    with pytest.raises(Rechazo):
        funcion(almacen, identidad, ceremonia, *args, **kw)
    ultima = rechazos(almacen)[-1]
    assert ultima["agente"] == identidad.agente and ultima["motivo_rechazo"]
    return ultima["regla"]


def test_permiso_de_rol_y_de_campo(almacen):
    feature = sembrar_feature(almacen)
    story = sembrar_story(almacen, feature)
    assert (
        intentar(
            almacen,
            EQUIPO["sm"],
            servicio.crear_story,
            feature=feature,
            titulo="t",
            descripcion="d",
            criterios_aceptacion="c",
        )
        == "permiso_rol"
    )
    assert (
        intentar(almacen, EQUIPO["dev-ana"], servicio.editar_story, story, prioridad=1)
        == "permiso_campo"
    )
    assert (
        intentar(almacen, EQUIPO["po"], servicio.estimar_story, story, story_points=5)
        == "permiso_campo"
    )


def test_dor_estados_y_largo(almacen):
    feature = sembrar_feature(almacen)
    story = sembrar_story(almacen, feature)
    assert (
        intentar(almacen, EQUIPO["po"], servicio.registrar_dor, story, 1, True, "x") == "dueno_dor"
    )
    assert (
        intentar(almacen, EQUIPO["po"], servicio.cambiar_estado, story, "Committed")
        == "transicion_no_permitida"
    )
    en_refinement = sembrar_story(almacen, feature, estado="Refining")
    regla = intentar(almacen, EQUIPO["sm"], servicio.cambiar_estado, en_refinement, "Ready")
    assert regla == "condicion_de_estado"
    assert (
        intentar(almacen, EQUIPO["po"], servicio.editar_story, story, titulo="x" * 5000)
        == "largo_maximo"
    )
    hecha = sembrar_story(almacen, feature, estado="Done")
    assert (
        intentar(almacen, EQUIPO["po"], servicio.cambiar_estado, hecha, "Draft") == "estado_final"
    )


def test_solo_lectura_en_la_retrospectiva(almacen):
    feature = sembrar_feature(almacen)
    story = sembrar_story(almacen, feature)
    regla = intentar(
        almacen,
        EQUIPO["po"],
        servicio.editar_story,
        story,
        titulo="otro",
        ceremonia="2026-12-28_10-00-00_retrospectiva",
    )
    assert regla == "solo_lectura"


def test_identidad_y_ceremonia_invalida_por_http(servidor):
    import asyncio

    from agente.herramientas import conectar_tablero

    url, almacen = servidor

    async def llamar(id_agente, clave, ceremonia=None):
        async with conectar_tablero(url, id_agente, clave, ceremonia) as c:
            return await c.call_tool("listar_features", {})

    asyncio.run(llamar("po", "clave-inventada"))
    asyncio.run(llamar("po", CLAVES["po"], "no-es-una-ceremonia"))
    reglas = [e["regla"] for e in rechazos(almacen)]
    assert reglas == ["no_autenticado", "ceremonia_invalida"]
    assert verificar_historial(almacen.listar_historial_con_hash()).integro


# --- ningún Rechazo sin código ---


def _llamadas(archivo: str, nombre: str):
    arbol = ast.parse((RAIZ / archivo).read_text(encoding="utf-8"))
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Call):
            f = nodo.func
            if (isinstance(f, ast.Name) and f.id == nombre) or (
                isinstance(f, ast.Attribute) and f.attr == nombre
            ):
                yield nodo


@pytest.mark.parametrize("archivo", ["tablero/servicio.py", "tablero/servidor_mcp.py"])
@pytest.mark.parametrize("nombre", ["Rechazo", "exigir"])
def test_todo_rechazo_y_toda_exigencia_declara_su_regla(archivo, nombre):
    for llamada in _llamadas(archivo, nombre):
        codigo = llamada.args[1] if len(llamada.args) >= 2 else None
        if isinstance(codigo, ast.Name) and codigo.id == "regla":
            continue  # la definición de `exigir`, que reenvía el código que recibe
        assert isinstance(codigo, ast.Constant) and codigo.value in REGLAS, (
            f"{archivo}:{llamada.lineno}: {nombre}(...) sin un código de REGLAS"
        )


def test_las_funciones_que_exigen_pasan_su_regla():
    for nombre in ("exigir_rol", "exigir_story", "exigir_no_final"):
        fuente = (RAIZ / "tablero" / "servicio.py").read_text(encoding="utf-8")
        assert f"def {nombre}(" in fuente
    with pytest.raises(ValueError, match="Regla desconocida"):
        Rechazo("x", "inventada")
