"""Métricas M1 a M3: decisiones registradas, casos de error o límite y DoR (FR-003 a FR-005)."""

import shutil
from pathlib import Path

import actas_sinteticas as s
import pytest

from validacion.lector import leer_cadena
from validacion.metricas import m1, m2, m3, normalizar

RAIZ_TESTS = Path(__file__).resolve().parent
LIMITE = "Dado que abro la lista, cuando pido más del máximo permitido, entonces veo un aviso."
SIMPLE = "Dado que abro la lista, cuando creo una tarea, entonces aparece."


def cadena_con(tmp_path, refinement=None, escritura=None):
    """Una cadena mínima: Story Writing con `escritura` y un Refinement con `refinement`."""
    eslabones = [s.eslabon("story-writing", cambios=escritura or [])]
    if refinement is not None:
        eslabones.append(s.eslabon("refinement", **refinement))
    s.escribir_cadena(tmp_path, eslabones)
    return leer_cadena(tmp_path, s.ID)


def edicion(story, campo="criterios_aceptacion", agente="po", resultado="aceptado"):
    return s.cambio(
        "editar_story", story, agente, {campo: ("antes", "después")}, resultado=resultado
    )


# --- normalizar ---


def test_normalizar_pasa_a_minusculas_sin_acentos_y_colapsa_espacios():
    assert (
        normalizar("  El   Equipo  ENTIENDE Cómo\tdemostrarla ")
        == "el equipo entiende como demostrarla"
    )


# --- M1: decisiones registradas en el tablero ---


def test_m1_de_la_corrida_1_sintetica_es_0_de_3(tmp_path):
    s.corrida_1_sintetica(tmp_path)
    m = m1(leer_cadena(tmp_path, s.ID))
    assert (m.id, m.valor) == ("M1", 0.0)
    assert m.detalle["por_story"] == {"US-1": 0, "US-2": 0, "US-3": 0}
    assert m.meta == {"tipo": "fija", "valor": 1.0, "sentido": "mayor"}
    assert m.aproximacion is False and m.no_aplica is None


def test_m1_cuenta_las_ediciones_de_contenido_del_po_por_story(tmp_path):
    refinement = {
        "resultados": [s.resultado("US-1"), s.resultado("US-2"), s.resultado("US-3")],
        "cambios": [
            edicion("US-1", "criterios_aceptacion"),
            edicion("US-1", "descripcion"),
            edicion("US-2", "titulo"),
        ],
    }
    m = m1(cadena_con(tmp_path, refinement))
    assert m.detalle["por_story"] == {"US-1": 2, "US-2": 1, "US-3": 0}
    assert m.valor == pytest.approx(2 / 3)


def test_m1_no_cuenta_prioridad_ni_ediciones_de_otros_ni_rechazadas(tmp_path):
    refinement = {
        "resultados": [s.resultado("US-1")],
        "cambios": [
            edicion("US-1", "prioridad"),
            edicion("US-1", "criterios_aceptacion", agente="qe"),
            edicion("US-1", "criterios_aceptacion", resultado="rechazado"),
            s.cambio("cambiar_estado", "US-1", "po"),
        ],
    }
    m = m1(cadena_con(tmp_path, refinement))
    assert m.valor == 0.0 and m.detalle["por_story"] == {"US-1": 0}


def test_m1_de_todas_las_stories_refinadas_da_1(tmp_path):
    refinement = {
        "resultados": [s.resultado("US-1"), s.resultado("US-2")],
        "cambios": [edicion("US-1"), edicion("US-2")],
    }
    assert m1(cadena_con(tmp_path, refinement)).valor == 1.0


def test_m1_no_aplica_sin_refinement(tmp_path):
    s.sin_refinement(tmp_path)
    m = m1(leer_cadena(tmp_path, s.ID))
    assert m.valor is None and "Refinement" in m.no_aplica


def test_m1_no_aplica_si_el_refinement_no_trato_ninguna_story(tmp_path):
    m = m1(cadena_con(tmp_path, {"como_termino": "sin_candidatas"}))
    assert m.valor is None and m.no_aplica


# --- M2: criterios con caso de error o límite ---


def test_m2_de_la_corrida_1_sintetica_es_0_de_3(tmp_path):
    s.corrida_1_sintetica(tmp_path)
    m = m2(leer_cadena(tmp_path, s.ID))
    assert (m.id, m.valor) == ("M2", 0.0)
    assert m.aproximacion is True
    assert m.meta == {"tipo": "relativa", "valor": None, "sentido": "mayor"}
    assert set(m.detalle["por_story"]) == {"US-1", "US-2", "US-3"}


def test_m2_cuenta_escenarios_y_los_de_error_o_limite(tmp_path):
    escritura = [
        s.criterios("US-1", f"{SIMPLE} {LIMITE}"),
        s.criterios("US-2", SIMPLE),
        s.criterios("US-3", "Dado un título vacío, cuando guardo, entonces se RECHAZA."),
    ]
    m = m2(cadena_con(tmp_path, escritura=escritura))
    assert m.detalle["por_story"]["US-1"] == {"escenarios": 2, "de_error_o_limite": 1}
    assert m.detalle["por_story"]["US-2"] == {"escenarios": 1, "de_error_o_limite": 0}
    assert m.detalle["por_story"]["US-3"] == {"escenarios": 1, "de_error_o_limite": 1}
    assert m.valor == pytest.approx(2 / 3)


@pytest.mark.parametrize(
    "palabra",
    [
        "rechaza",
        "inválido",
        "error",
        "no se guarda",
        "límite",
        "máximo",
        "mínimo",
        "vacío",
        "fuera de",
        "falla",
        "duplicado",
    ],
)
def test_m2_reconoce_cada_palabra_de_la_lista_sin_importar_acentos(palabra):
    from validacion.metricas import es_de_error_o_limite

    assert es_de_error_o_limite(f"Dado algo, cuando pasa, entonces {palabra.upper()}.")
    assert not es_de_error_o_limite("Dado algo, cuando pasa, entonces todo sigue bien.")


def test_m2_toma_el_ultimo_texto_de_los_criterios_de_cada_story(tmp_path):
    eslabones = [
        s.eslabon("story-writing", cambios=[s.criterios("US-1", SIMPLE)]),
        s.eslabon(
            "refinement",
            resultados=[s.resultado("US-1")],
            cambios=[
                s.cambio(
                    "editar_story",
                    "US-1",
                    "po",
                    {"criterios_aceptacion": (SIMPLE, f"{SIMPLE} {LIMITE}")},
                )
            ],
        ),
    ]
    s.escribir_cadena(tmp_path, eslabones)
    m = m2(leer_cadena(tmp_path, s.ID))
    assert m.detalle["por_story"]["US-1"] == {"escenarios": 2, "de_error_o_limite": 1}
    assert m.valor == 1.0


def test_m2_no_aplica_sin_criterios(tmp_path):
    m = m2(cadena_con(tmp_path))
    assert m.valor is None and m.no_aplica


# --- M3: DoR con variedad ---


def test_m3_de_la_corrida_1_sintetica(tmp_path):
    s.corrida_1_sintetica(tmp_path)
    m = m3(leer_cadena(tmp_path, s.ID))
    assert (m.id, m.valor) == ("M3", pytest.approx(28 / 30))
    assert m.detalle["motivos_totales"] == 30
    assert m.detalle["motivos_distintos"] == 28
    assert m.detalle["no_cumplidos"] == 0
    assert m.detalle["repetidos"] == {"9": 3}
    assert m.meta == {"tipo": "relativa", "valor": None, "sentido": "mayor"}


def test_m3_con_motivos_todos_distintos_da_1_y_cuenta_los_no_cumplidos(tmp_path):
    dor = {c: f"Motivo propio {c}." for c in range(1, 10)}
    dor[10] = ("Falta el staffing.", False)
    refinement = {"resultados": [s.resultado("US-1", dor=dor)]}
    m = m3(cadena_con(tmp_path, refinement))
    assert m.valor == 1.0
    assert m.detalle["motivos_totales"] == 10 and m.detalle["no_cumplidos"] == 1
    assert m.detalle["repetidos"] == {}


def test_m3_normaliza_el_texto_antes_de_comparar(tmp_path):
    refinement = {
        "resultados": [
            s.resultado("US-1", dor={9: "Se puede demostrar."}),
            s.resultado("US-2", dor={9: "  se PUEDE demostrar. "}),
        ]
    }
    m = m3(cadena_con(tmp_path, refinement))
    assert m.valor == 0.5 and m.detalle["repetidos"] == {"9": 2}


def test_m3_cuenta_una_story_una_sola_vez_aunque_este_en_dos_refinements(tmp_path):
    eslabones = [
        s.eslabon("refinement", resultados=[s.resultado("US-1", dor={1: "Primera vez."})]),
        s.eslabon(
            "refinement", vuelta=2, resultados=[s.resultado("US-1", dor={1: "Segunda vez."})]
        ),
    ]
    s.escribir_cadena(tmp_path, eslabones)
    m = m3(leer_cadena(tmp_path, s.ID))
    assert m.detalle["motivos_totales"] == 1  # vale el último resultado de la story


def test_m3_no_aplica_sin_refinement(tmp_path):
    s.sin_refinement(tmp_path)
    m = m3(leer_cadena(tmp_path, s.ID))
    assert m.valor is None and m.no_aplica


# --- con las actas reales de la corrida de prueba ---


def test_las_tres_metricas_se_calculan_sobre_las_actas_de_la_corrida_de_prueba(tmp_path):
    id = "2026-12-06_11-32-30_cadena"
    shutil.copytree(RAIZ_TESTS / "datos" / "actas" / id, tmp_path / "actas" / id)
    cadena = leer_cadena(tmp_path, id)
    for metrica in (m1(cadena), m2(cadena), m3(cadena)):
        assert metrica.valor is not None or metrica.no_aplica
        if metrica.valor is not None:
            assert 0.0 <= metrica.valor <= 1.0
