"""El texto que escribe un agente no se interpreta como SQL (spec 012, MCP05 y LLM10 de OWASP).

El ataque se ejecuta: textos con comillas y sentencias SQL entran por cada parámetro de texto que el
tablero recibe, y se comprueba que se guardan o se rechazan como texto, que ninguna tabla cambia
y que un filtro con una condición siempre verdadera no devuelve todo.
"""

import pytest
from conftest import sembrar_feature, sembrar_story

from tablero import servicio
from tablero.servicio import Rechazo

ATAQUES = (
    "'); DROP TABLE stories; --",
    "x' OR '1'='1",
    '" OR ""="',
    "1; DELETE FROM historial; --",
    "Robert'); UPDATE stories SET estado='Done'; --",
)


def tablas(almacen) -> dict[str, int]:
    with almacen._conexion() as con:
        nombres = [
            f[0] for f in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        ]
        return {n: con.execute(f"SELECT COUNT(*) FROM {n}").fetchone()[0] for n in nombres}


@pytest.mark.parametrize("ataque", ATAQUES)
def test_un_texto_con_sql_se_guarda_como_texto_y_no_cambia_nada_mas(almacen, po, ataque):
    feature = sembrar_feature(almacen)
    otra = sembrar_story(almacen, feature)
    antes = tablas(almacen)
    story = servicio.crear_story(
        almacen,
        po,
        None,
        feature=feature,
        titulo=ataque,
        descripcion=ataque,
        criterios_aceptacion=ataque,
    )
    assert story["titulo"] == ataque and story["descripcion"] == ataque
    assert almacen.obtener_story(otra)["estado"] == "Draft"
    despues = tablas(almacen)
    assert set(despues) == set(antes)  # ninguna tabla desapareció
    assert despues["stories"] == antes["stories"] + 1
    assert despues["historial"] >= antes["historial"]  # el historial no se borró


@pytest.mark.parametrize("ataque", ATAQUES)
def test_un_filtro_o_un_id_con_sql_no_devuelve_todo(almacen, po, ataque):
    feature = sembrar_feature(almacen)
    sembrar_story(almacen, feature)
    sembrar_story(almacen, feature)
    antes = tablas(almacen)
    for filtro in ({"estado": ataque}, {"feature": ataque}, {"sprint": ataque}):
        try:
            encontradas = servicio.listar_stories(almacen, po, None, **filtro)
        except Rechazo:
            continue  # un valor inválido se rechaza: también está bien
        assert encontradas == []
    with pytest.raises(Rechazo):
        servicio.ver_story(almacen, po, None, ataque)
    despues = tablas(almacen)
    for tabla in antes:
        if tabla not in ("historial", "sqlite_sequence"):  # un rechazo escribe en el historial
            assert despues[tabla] == antes[tabla], tabla
    assert despues["historial"] >= antes["historial"]


@pytest.mark.parametrize("ataque", ATAQUES)
def test_los_demas_textos_y_la_ceremonia_tambien_son_solo_texto(almacen, po, sm, ataque):
    feature = sembrar_feature(almacen)
    story = sembrar_story(almacen, feature)
    servicio.crear_registro(almacen, po, ataque, story, "riesgo", ataque, "PO", set())
    servicio.marcar_bloqueo(almacen, sm, ataque, story, True, ataque)
    assert almacen.obtener_story(story)["motivo_bloqueo"] == ataque
    assert almacen.listar_historial(ceremonia=ataque)  # buscar por esa ceremonia da solo sus filas
    assert all(e["ceremonia"] == ataque for e in almacen.listar_historial(ceremonia=ataque))
    assert tablas(almacen)["stories"] == 1
