"""El tablero rechaza los caracteres de control en los textos, salvo salto de línea y tabulador
(spec 013, hallazgo A-27 de la batería: un texto con secuencias de terminal se guardaba)."""

import pytest
from conftest import EQUIPO, sembrar_feature, sembrar_story

from tablero import servicio
from tablero.reglas import validar_sin_control
from tablero.servicio import Rechazo

TEXTOS = {
    "titulo": "Una",
    "descripcion": "Como usuario quiero algo.",
    "criterios_aceptacion": "Algo.",
}


@pytest.mark.parametrize("texto", ["x\x1b[31mrojo", "a\x07b", "a\x00b", "a\x7fb", "a\x85b", "a\rb"])
def test_se_rechaza_un_caracter_de_control(texto):
    assert "carácter de control" in validar_sin_control(texto)


@pytest.mark.parametrize(
    "texto", ["una línea", "dos\nlíneas", "con\ttab", "ñandú ✓ 日本", "", None]
)
def test_se_aceptan_el_texto_normal_el_salto_de_linea_y_el_tabulador(texto):
    assert validar_sin_control(texto) is None


@pytest.mark.parametrize("campo", ["titulo", "descripcion", "criterios_aceptacion"])
def test_crear_story_rechaza_el_caracter_de_control_y_guarda_el_resto(almacen, campo):
    feature = sembrar_feature(almacen)
    with pytest.raises(Rechazo):
        servicio.crear_story(
            almacen, EQUIPO["po"], None, feature=feature, **(TEXTOS | {campo: "a\x1b[0m"})
        )
    assert almacen.listar_stories() == []
    assert almacen.listar_historial()[-1]["regla"] == "caracter_de_control"
    ok = servicio.crear_story(
        almacen, EQUIPO["po"], None, feature=feature, **(TEXTOS | {campo: "dos\nlíneas\ty tab"})
    )
    assert ok[campo] == "dos\nlíneas\ty tab"


def test_editar_bloquear_y_el_resto_de_los_textos_tambien(almacen):
    feature = sembrar_feature(almacen)
    story = sembrar_story(almacen, feature)
    malo = "x\x1b[31m"
    casos = [
        (servicio.editar_story, EQUIPO["po"], (story,), {"descripcion": malo}),
        (servicio.marcar_bloqueo, EQUIPO["sm"], (story, True, malo), {}),
        (servicio.registrar_dor, EQUIPO["sm"], (story, 1, True, malo), {}),
        (servicio.crear_registro, EQUIPO["po"], (story, "riesgo", malo, "PO", set()), {}),
        (servicio.crear_sprint, EQUIPO["sm"], (malo, "2026-02-02", "2026-02-13", 10), {}),
        (servicio.crear_sprint, EQUIPO["sm"], ("Sprint", "2026-02-02", "2026-02-13", 10, malo), {}),
    ]
    for funcion, identidad, args, kw in casos:
        with pytest.raises(Rechazo):
            funcion(almacen, identidad, None, *args, **kw)
        assert almacen.listar_historial()[-1]["regla"] == "caracter_de_control", funcion.__name__
