"""Lector de actas para medir (spec 005, contracts/comando-medir.md, data-model §2)."""

import json
import shutil
from pathlib import Path

import actas_sinteticas as sinteticas
import pytest

from validacion.lector import ErrorMedicion, leer_cadena, listar_cadenas, validar_id

RAIZ_TESTS = Path(__file__).resolve().parent
ID = sinteticas.ID


# --- el id ---


@pytest.mark.parametrize("id", ["2026-12-06_10-00-00_cadena", "2027-01-31_23-59-59_cadena"])
def test_ids_validos(id):
    assert validar_id(id) == id


@pytest.mark.parametrize(
    "id",
    ["", "cadena", "2026-12-06_10-00-00_refinement", "2026-12-06_cadena", "../actas/x_cadena"],
)
def test_ids_invalidos(id):
    with pytest.raises(ErrorMedicion) as error:
        validar_id(id)
    assert str(error.value) == (f"'{id}' no es un id de cadena (AAAA-MM-DD_HH-MM-SS_cadena).")


# --- leer una cadena ---


def test_lee_el_estado_los_eslabones_y_la_ultima_acta_de_cada_uno(tmp_path):
    sinteticas.corrida_1_sintetica(tmp_path)
    cadena = leer_cadena(tmp_path, ID)
    assert (cadena.id, cadena.estado) == (ID, "terminada")
    assert cadena.carpeta == tmp_path / "actas" / ID
    assert [e.ceremonia for e in cadena.eslabones] == [
        "fundamentos",
        "story-writing",
        "prioritization",
        "refinement",
        "story-writing",
        "prioritization",
        "refinement",
        "planning",
    ]
    assert [e.vuelta for e in cadena.eslabones] == [1, 1, 1, 1, 2, 2, 2, 1]
    assert all(e.acta is not None for e in cadena.eslabones)
    assert cadena.faltan == []
    assert cadena.eslabones[3].acta["ceremonia"] == "refinement"
    assert cadena.eslabones[3].titulo == "Backlog Refinement #1"
    assert cadena.fundamentos.startswith("# Fundamentos técnicos")
    assert cadena.datos["codigo"] == {"commit": "ec80634", "cambios_sin_commitear": False}


def test_una_cadena_cortada_marca_los_eslabones_que_faltan(tmp_path):
    sinteticas.cadena_cortada(tmp_path)
    cadena = leer_cadena(tmp_path, ID)
    assert cadena.estado == "cortada"
    assert cadena.faltan == [4, 5, 6, 7]
    assert cadena.eslabones[3].estado == "interrumpido"
    assert cadena.eslabones[3].acta is not None  # lo que haya, se lee
    assert cadena.eslabones[4].acta is None


def test_un_acta_que_no_se_puede_leer_se_informa_como_faltante(tmp_path):
    carpeta = sinteticas.corrida_1_sintetica(tmp_path)
    corrida = json.loads((carpeta / "cadena.json").read_text(encoding="utf-8"))["eslabones"][2]
    (carpeta / corrida["corridas"][0] / "acta.json").unlink()
    (carpeta / "cadena.json").touch()
    cadena = leer_cadena(tmp_path, ID)
    assert cadena.faltan == [2]
    assert cadena.eslabones[2].acta is None


def test_un_acta_de_la_spec_003_se_lee_con_valores_por_defecto(tmp_path):
    sinteticas.acta_de_la_spec_003(tmp_path)
    cadena = leer_cadena(tmp_path, ID)
    acta = cadena.eslabones[1].acta
    for campo in sinteticas.CAMPOS_DE_LA_SPEC_004:
        assert campo in acta
    assert (acta["cadena"], acta["vuelta"]) == (None, 1)
    assert acta["contexto_recortado"] == [] and acta["rechazos_motor"] == []
    assert acta["resultados"][0]["prioridad"] is None
    assert acta["resultados"][0]["motivo_dropped"] is None
    assert cadena.datos.get("codigo") is None


def test_sin_fundamentos_el_texto_es_none(tmp_path):
    sinteticas.sin_refinement(tmp_path)
    assert leer_cadena(tmp_path, ID).fundamentos is None


def test_los_datos_de_prueba_reales_se_leen(tmp_path):
    id = "2026-12-06_11-32-30_cadena"
    shutil.copytree(RAIZ_TESTS / "datos" / "actas" / id, tmp_path / "actas" / id)
    cadena = leer_cadena(tmp_path, id)
    assert cadena.estado == "terminada" and len(cadena.eslabones) == 8
    assert cadena.faltan == [] and cadena.fundamentos


# --- errores ---


def test_la_carpeta_no_existe_y_lista_las_disponibles(tmp_path):
    sinteticas.corrida_1_sintetica(tmp_path, id="2026-12-06_09-00-00_cadena")
    sinteticas.cadena_cortada(tmp_path, id="2026-12-06_08-00-00_cadena")
    with pytest.raises(ErrorMedicion) as error:
        leer_cadena(tmp_path, ID)
    assert str(error.value) == (
        f"No existe actas/{ID}/. Cadenas disponibles: "
        "2026-12-06_08-00-00_cadena, 2026-12-06_09-00-00_cadena."
    )


def test_sin_ninguna_cadena_dice_ninguna(tmp_path):
    with pytest.raises(ErrorMedicion) as error:
        leer_cadena(tmp_path, ID)
    assert str(error.value) == f"No existe actas/{ID}/. Cadenas disponibles: ninguna."


@pytest.mark.parametrize("contenido", [None, "", "{no es json", "[1, 2]"])
def test_sin_cadena_json_legible(tmp_path, contenido):
    carpeta = tmp_path / "actas" / ID
    carpeta.mkdir(parents=True)
    if contenido is not None:
        (carpeta / "cadena.json").write_text(contenido, encoding="utf-8")
    with pytest.raises(ErrorMedicion) as error:
        leer_cadena(tmp_path, ID)
    assert str(error.value) == f"actas/{ID}/ no tiene un cadena.json legible."


def test_una_cadena_json_que_no_es_de_una_cadena_no_es_legible(tmp_path):
    carpeta = tmp_path / "actas" / ID
    carpeta.mkdir(parents=True)
    (carpeta / "cadena.json").write_text(json.dumps({"hola": 1}), encoding="utf-8")
    with pytest.raises(ErrorMedicion):
        leer_cadena(tmp_path, ID)


def test_listar_cadenas_solo_las_que_tienen_formato_de_cadena(tmp_path):
    sinteticas.corrida_1_sintetica(tmp_path, id="2026-12-06_09-00-00_cadena")
    (tmp_path / "actas" / "2026-12-06_09-30-00_refinement").mkdir()
    (tmp_path / "actas" / "otra-cosa").mkdir()
    assert listar_cadenas(tmp_path) == ["2026-12-06_09-00-00_cadena"]
    assert listar_cadenas(tmp_path / "no-existe") == []


def test_lee_los_turnos_de_cada_agente_desde_sus_logs(tmp_path):
    sinteticas.escribir_cadena(tmp_path, [sinteticas.eslabon("refinement")])
    corrida = "2026-12-06_10-00-00_refinement"
    prefijo = f"2026-12-06T10:00:00-03:00 | {corrida} | {corrida}/qe"
    lineas = [
        f"{prefijo} | recibido | Scrum Master: hola",
        "    segunda línea | con barra",
        f'{prefijo} | herramienta | ver_story {{"story": "US-1"}}',
        f"{prefijo} | resultado | aceptado: Story US-1.",
        f"{prefijo} | herramienta | ver_story no-es-json",
        f"{prefijo} | resultado | rechazado: mal pedido",
    ]
    (tmp_path / "logs").mkdir()
    (tmp_path / "logs" / "qe.log").write_text("\n".join(lineas), encoding="utf-8")
    turnos = leer_cadena(tmp_path, sinteticas.ID).turnos_de_log[(corrida, "qe")]
    assert len(turnos) == 1
    assert [(x.herramienta, x.argumentos, x.aceptada) for x in turnos[0]] == [
        ("ver_story", {"story": "US-1"}, True),
        ("ver_story", {}, False),
    ]


def test_sin_carpeta_de_logs_no_hay_turnos(tmp_path):
    sinteticas.escribir_cadena(tmp_path, [sinteticas.eslabon("refinement")])
    assert leer_cadena(tmp_path, sinteticas.ID).turnos_de_log == {}
