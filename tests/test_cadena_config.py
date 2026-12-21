"""Configuración de la cadena: ceremonias/cadena.yaml (contracts/cadena-yaml.md, data-model §1)."""

import copy
from pathlib import Path

import pytest
import yaml
from conftest import editar_yaml

from agente.entorno import ErrorConfiguracion
from ceremonia.agenda import listar_ceremonias
from ceremonia.cadena import (
    Eslabon,
    aplicar_stories,
    cargar_cadena,
    titulo_eslabon,
)
from ceremonia.compuerta import Parametros, capacity
from tablero.configuracion import cargar_equipo

RAIZ_REPO = Path(__file__).resolve().parent.parent
C = "ceremonias/cadena.yaml"
TODAS = ["refinement", "fundamentos", "story-writing", "prioritization", "planning"]

CADENA = {
    "nombre": "cadena",
    "objetivo": "Objetivo de prueba.",
    "parametros": {
        "max_stories_nuevas": 6,
        "integrantes_ejecucion": 4,
        "puntos_por_integrante": 8,
        "reserva": 25,
        "duracion_sprint_dias": 14,
        "umbral_compuerta": 90,
        "max_fallidos_seguidos": 6,
    },
    "eslabones": [
        {"ceremonia": "fundamentos", "vuelta": 1},
        {"ceremonia": "story-writing", "vuelta": 1},
        {"ceremonia": "prioritization", "vuelta": 1},
        {"ceremonia": "refinement", "vuelta": 1, "max_turnos": 160, "max_stories": 4},
        {"ceremonia": "story-writing", "vuelta": 2},
        {"ceremonia": "prioritization", "vuelta": 2},
        {"ceremonia": "refinement", "vuelta": 2, "max_turnos": 160, "max_stories": 4},
        {"ceremonia": "planning", "vuelta": 1},
    ],
}


@pytest.fixture
def raiz(proyecto):
    """El proyecto de prueba con todas las ceremonias que facilita el SM."""
    editar_yaml(
        proyecto / "roles" / "sm" / "agente.yaml",
        lambda d: d.update(facilita=["prueba", *TODAS]),
    )
    return proyecto


def escribir(raiz, datos):
    (raiz / "ceremonias" / "cadena.yaml").write_text(
        yaml.safe_dump(datos, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )


def cargar(raiz, datos=None):
    if datos is not None:
        escribir(raiz, datos)
    return cargar_cadena(raiz, cargar_equipo(raiz / "config" / "equipo.yaml"))


def problemas(raiz, datos):
    with pytest.raises(ErrorConfiguracion) as error:
        cargar(raiz, datos)
    return error.value.problemas


def con(cambio):
    datos = copy.deepcopy(CADENA)
    cambio(datos)
    return datos


# --- la configuración real ---


def test_la_cadena_real_carga():
    equipo = cargar_equipo(RAIZ_REPO / "config" / "equipo.yaml")
    config = cargar_cadena(RAIZ_REPO, equipo)
    assert config.parametros == Parametros()
    assert capacity(config.parametros) == 24
    assert [(e.numero, e.ceremonia, e.vuelta) for e in config.eslabones] == [
        (0, "fundamentos", 1),
        (1, "story-writing", 1),
        (2, "prioritization", 1),
        (3, "refinement", 1),
        (4, "story-writing", 2),
        (5, "prioritization", 2),
        (6, "refinement", 2),
        (7, "planning", 1),
    ]
    refinements = [e for e in config.eslabones if e.ceremonia == "refinement"]
    assert all((e.max_turnos, e.max_stories) == (170, 4) for e in refinements)
    assert [e.max_turnos for e in config.eslabones if e.ceremonia != "refinement"] == [None] * 6


def test_titulos_con_numero_solo_en_las_repetidas():
    equipo = cargar_equipo(RAIZ_REPO / "config" / "equipo.yaml")
    config = cargar_cadena(RAIZ_REPO, equipo)
    assert [titulo_eslabon(config, e) for e in config.eslabones] == [
        "Fundamentos técnicos",
        "Story Writing #1",
        "Prioritization #1",
        "Backlog Refinement #1",
        "Story Writing #2",
        "Prioritization #2",
        "Backlog Refinement #2",
        "Sprint Planning",
    ]


def test_cadena_no_es_una_ceremonia():
    assert "cadena" not in listar_ceremonias(RAIZ_REPO)
    assert (RAIZ_REPO / "ceremonias" / "cadena.yaml").is_file()


def test_una_configuracion_valida_carga(raiz):
    config = cargar(raiz, CADENA)
    assert len(config.eslabones) == 8
    assert config.eslabones[0] == Eslabon(numero=0, ceremonia="fundamentos", vuelta=1)


# --- errores, todos juntos ---


@pytest.mark.parametrize(
    ("cambio", "esperado"),
    [
        (
            lambda d: d["parametros"].pop("reserva"),
            f"{C}, parametros: falta 'reserva'.",
        ),
        (
            lambda d: d["parametros"].update(puntos_por_integrante=0),
            f"{C}, parametros: 'puntos_por_integrante' tiene que ser un número entero, 1 o más.",
        ),
        (
            lambda d: d["parametros"].update(max_stories_nuevas="seis"),
            f"{C}, parametros: 'max_stories_nuevas' tiene que ser un número entero, 1 o más.",
        ),
        (
            lambda d: d["parametros"].update(reserva=19),
            f"{C}, parametros: 'reserva' tiene que estar entre 20 y 25.",
        ),
        (
            lambda d: d["parametros"].update(reserva=26),
            f"{C}, parametros: 'reserva' tiene que estar entre 20 y 25.",
        ),
        (
            lambda d: d["parametros"].update(umbral_compuerta=101),
            f"{C}, parametros: 'umbral_compuerta' tiene que estar entre 0 y 100.",
        ),
        (
            lambda d: d["parametros"].update(integrantes_ejecucion=1, puntos_por_integrante=1),
            f"{C}, parametros: la capacity da 0; revisá integrantes, puntos y reserva.",
        ),
        (lambda d: d.pop("parametros"), f"{C}: falta 'parametros'."),
        (lambda d: d.pop("eslabones"), f"{C}: falta 'eslabones'."),
        (
            lambda d: d["eslabones"][3].update(ceremonia="refinamiento"),
            f"{C}, eslabón 3: la ceremonia 'refinamiento' no existe. Ceremonias disponibles: ",
        ),
        (
            lambda d: d["eslabones"][4].update(vuelta=3),
            f"{C}, eslabón 4: 'vuelta' tiene que ser 1 o 2.",
        ),
        (
            lambda d: d["eslabones"][3].update(max_turnos=1),
            f"{C}, eslabón 3: 'max_turnos' tiene que ser un número entero, 2 o más.",
        ),
        (
            lambda d: d["eslabones"][3].update(max_stories=0),
            f"{C}, eslabón 3: 'max_stories' tiene que ser un número entero, 1 o más.",
        ),
        (
            lambda d: d["eslabones"][1].update(max_stories=2),
            f"{C}, eslabón 1: 'max_stories' solo va en una ceremonia con un paso por_story.",
        ),
        (
            lambda d: d["eslabones"].pop(),
            f"{C}: el último eslabón tiene que ser 'planning'.",
        ),
    ],
)
def test_errores_de_la_cadena(raiz, cambio, esperado):
    assert any(p.startswith(esperado) for p in problemas(raiz, con(cambio)))


def test_la_agenda_inexistente_lista_las_ceremonias_sin_la_cadena(raiz):
    encontrados = problemas(raiz, con(lambda d: d["eslabones"][3].update(ceremonia="otra")))
    [mensaje] = [p for p in encontrados if "'otra'" in p]
    disponibles = mensaje.split("Ceremonias disponibles: ")[1].removesuffix(".").split(", ")
    assert disponibles == listar_ceremonias(raiz) and "cadena" not in disponibles


def test_una_agenda_invalida_se_informa_con_el_eslabon(raiz):
    editar_yaml(raiz / "ceremonias" / "prioritization.yaml", lambda d: d.pop("criterio_salida"))
    encontrados = problemas(raiz, CADENA)
    esperado = "ceremonias/prioritization.yaml: falta 'criterio_salida'."
    assert f"{C}, eslabón 2: {esperado}" in encontrados
    assert f"{C}, eslabón 5: {esperado}" in encontrados


def test_el_sm_tiene_que_facilitar_cada_ceremonia(raiz):
    editar_yaml(
        raiz / "roles" / "sm" / "agente.yaml",
        lambda d: d.update(facilita=["prueba", "fundamentos", "planning", "refinement"]),
    )
    encontrados = problemas(raiz, CADENA)
    assert (
        f"{C}, eslabón 1: roles/sm/agente.yaml no tiene 'facilita: [story-writing]'." in encontrados
    )
    assert (
        f"{C}, eslabón 2: roles/sm/agente.yaml no tiene 'facilita: [prioritization]'."
        in encontrados
    )


def test_los_problemas_se_juntan(raiz):
    def varios(d):
        d["parametros"]["reserva"] = 50
        d["parametros"]["umbral_compuerta"] = -1
        d["eslabones"][4]["vuelta"] = 5
        d["eslabones"].pop()

    encontrados = problemas(raiz, con(varios))
    assert len(encontrados) >= 4


def test_sin_archivo_o_mal_formado(raiz):
    (raiz / "ceremonias" / "cadena.yaml").unlink()
    with pytest.raises(ErrorConfiguracion) as error:
        cargar(raiz)
    assert error.value.problemas == [f"No existe {C}."]
    (raiz / "ceremonias" / "cadena.yaml").write_text("eslabones: [", encoding="utf-8")
    with pytest.raises(ErrorConfiguracion) as error:
        cargar(raiz)
    assert error.value.problemas[0].startswith(f"El archivo {C} está mal formado: ")


# --- --stories ---


def test_stories_solo_achica(raiz):
    config = cargar(raiz, CADENA)
    chica = aplicar_stories(config, 2)
    assert chica.parametros.max_stories_nuevas == 2
    assert [e.max_stories for e in chica.eslabones if e.ceremonia == "refinement"] == [2, 2]
    assert [e.max_stories for e in chica.eslabones if e.ceremonia != "refinement"] == [None] * 6
    grande = aplicar_stories(config, 50)
    assert grande.parametros.max_stories_nuevas == 6
    assert [e.max_stories for e in grande.eslabones if e.ceremonia == "refinement"] == [4, 4]
    assert config.parametros.max_stories_nuevas == 6  # la original no cambia
