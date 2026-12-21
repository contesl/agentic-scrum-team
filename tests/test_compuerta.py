"""Compuerta, capacity y sprint a crear (research R11, R12, R13). Funciones puras."""

from datetime import date

import pytest
from conftest import story_simulada

from ceremonia.compuerta import Parametros, capacity, evaluar_compuerta, sprint_a_crear


def test_parametros_por_defecto():
    p = Parametros()
    assert (p.max_stories_nuevas, p.integrantes_ejecucion, p.puntos_por_integrante) == (6, 4, 8)
    assert (p.reserva, p.duracion_sprint_dias, p.umbral_compuerta) == (25, 14, 90)
    assert p.max_fallidos_seguidos == 6


@pytest.mark.parametrize(
    ("integrantes", "puntos", "reserva", "esperada"),
    [(4, 8, 25, 24), (4, 8, 20, 25), (3, 5, 25, 11), (1, 1, 25, 0)],
)
def test_capacity(integrantes, puntos, reserva, esperada):
    parametros = Parametros(
        integrantes_ejecucion=integrantes, puntos_por_integrante=puntos, reserva=reserva
    )
    assert capacity(parametros) == esperada


def dor(*cumplidos):
    return [{"criterio": c, "cumplido": True, "motivo": "ok"} for c in cumplidos]


def test_compuerta_no_cumplida_con_lo_que_falta_en_orden_de_prioridad():
    stories = [
        story_simulada("US-1", "Ready", prioridad=1),
        story_simulada("US-2", "Ready", prioridad=2),
        story_simulada("US-3", "Ready", prioridad=2),
        story_simulada("US-5", "Prioritized", prioridad=3, dor=dor(1, 2, 3, 4, 6, 7, 8, 9, 10)),
        story_simulada("US-4", "Refining", prioridad=1, dor=dor(*range(1, 9))),
        story_simulada("US-6", "Dropped"),
    ]
    c = evaluar_compuerta(stories, 90)
    assert (c.candidatas, c.listas, c.porcentaje, c.umbral) == (5, 3, 60.0, 90)
    assert c.cumplida is False
    assert [f["story"] for f in c.faltan] == ["US-4", "US-5"]
    assert c.faltan[0] == {
        "story": "US-4",
        "titulo": "Story de prueba US-4",
        "estado": "Refining",
        "criterios_faltantes": [9, 10],
    }
    assert c.faltan[1]["criterios_faltantes"] == [5]


def test_la_compuerta_pide_mas_que_el_umbral():
    diez = [story_simulada(f"US-{n}", "Ready") for n in range(1, 10)]
    una = story_simulada("US-10", "Refining")
    exacta = evaluar_compuerta([*diez, una], 90)  # 9 de 10 = 90 %
    assert exacta.porcentaje == 90.0 and exacta.cumplida is False
    asi_asi = evaluar_compuerta([*diez, story_simulada("US-10", "Ready")], 90)
    assert asi_asi.porcentaje == 100.0 and asi_asi.cumplida is True and asi_asi.faltan == []
    con_umbral_0 = evaluar_compuerta([una], 0)
    assert con_umbral_0.porcentaje == 0.0 and con_umbral_0.cumplida is False


def test_sin_candidatas_la_compuerta_no_se_cumple():
    for stories in ([], [story_simulada("US-1", "Dropped")]):
        c = evaluar_compuerta(stories, 90)
        assert (c.candidatas, c.listas, c.porcentaje, c.cumplida) == (0, 0, 0.0, False)


def test_sprint_a_crear():
    parametros = Parametros()
    assert sprint_a_crear([], date(2026, 12, 7), parametros) == {
        "nombre": "Sprint 1",
        "inicio": "2026-12-07",
        "fin": "2026-12-20",
        "capacity": 24,
    }
    existentes = [{"id": "S-1"}, {"id": "S-2"}]
    otro = sprint_a_crear(existentes, date(2026, 12, 30), Parametros(duracion_sprint_dias=7))
    assert (otro["nombre"], otro["inicio"], otro["fin"]) == ("Sprint 3", "2026-12-30", "2027-01-05")
