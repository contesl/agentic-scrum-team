"""Servicio: mover stories de estado según el rol (US4, principio II)."""

import threading

import pytest
from conftest import (
    EQUIPO,
    MOMENTO,
    historial,
    sembrar_dor_completo,
    sembrar_feature,
    sembrar_sprint,
    sembrar_story,
)

from tablero import servicio
from tablero.almacen_sqlite import AlmacenSqlite
from tablero.reglas import ESTADOS
from tablero.servicio import Rechazo


@pytest.fixture
def feature(almacen):
    return sembrar_feature(almacen)


def mover(almacen, identidad, story, estado, motivo=None, ceremonia=None):
    return servicio.cambiar_estado(almacen, identidad, ceremonia, story, estado, motivo)


def rechazo(almacen, identidad, story, estado, motivo=None):
    """Pide el cambio, verifica que no cambia nada y que el rechazo queda; devuelve el mensaje."""
    antes = almacen.obtener_story(story)
    cantidad = len(historial(almacen))
    with pytest.raises(Rechazo) as error:
        mover(almacen, identidad, story, estado, motivo)
    assert almacen.obtener_story(story) == antes
    entradas = historial(almacen)
    assert len(entradas) == cantidad + 1
    ultima = entradas[-1]
    assert ultima["accion"] == "cambiar_estado"
    assert ultima["resultado"] == "rechazado"
    assert ultima["motivo_rechazo"] == str(error.value)
    assert ultima["cambios"] == []
    assert ultima["agente"] == identidad.agente
    return str(error.value)


def sembrar_dor(almacen, story, cumplidos, no_cumplidos=()):
    for criterio, cumplido in [(c, True) for c in cumplidos] + [(c, False) for c in no_cumplidos]:
        almacen.guardar_dor(
            {
                "story": story,
                "criterio": criterio,
                "cumplido": cumplido,
                "motivo": "Revisado en la prueba.",
                "agente": "sm",
                "rol": "SM",
                "registrado": MOMENTO,
            }
        )


# --- escenario 1: transiciones permitidas ---


def test_transicion_permitida_cambia_estado_y_deja_historial(almacen, feature, po):
    """US4 escenario 1."""
    story = sembrar_story(almacen, feature, estado="Prioritized")

    resultado = mover(almacen, po, story, "Refining", ceremonia="2026-11-13_10-00-00_review")

    assert resultado["mensaje"] == "Story US-1 movida de Prioritized a Refining."
    assert resultado["story"]["estado"] == "Refining"
    guardada = almacen.obtener_story(story)
    assert guardada["estado"] == "Refining"
    assert guardada["actualizada"] != MOMENTO
    [entrada] = historial(almacen)
    assert entrada["accion"] == "cambiar_estado"
    assert entrada["elemento"] == "US-1"
    assert entrada["resultado"] == "aceptado"
    assert entrada["rol"] == "PO"
    assert entrada["ceremonia"] == "2026-11-13_10-00-00_review"
    assert entrada["cambios"] == [
        {"campo": "estado", "antes": "Prioritized", "despues": "Refining"}
    ]


@pytest.mark.parametrize("agente", ["sm", "ta", "qe", "dev-ana"])
def test_ready_con_dor_completo_y_story_points(almacen, feature, agente):
    story = sembrar_story(almacen, feature, estado="Refining", story_points=5)
    sembrar_dor_completo(almacen, story)

    mover(almacen, EQUIPO[agente], story, "Ready")

    assert almacen.obtener_story(story)["estado"] == "Ready"


def test_committed_con_story_points_y_sprint(almacen, feature, dev_bruno):
    sprint = sembrar_sprint(almacen)
    story = sembrar_story(almacen, feature, estado="Ready", story_points=3, sprint=sprint)

    mover(almacen, dev_bruno, story, "Committed")

    guardada = almacen.obtener_story(story)
    assert guardada["estado"] == "Committed"
    assert guardada["excepcion_dor"] is False


def test_recorrido_hasta_done(almacen, feature, po, dev_ana, qe):
    story = sembrar_story(almacen, feature, estado="Committed", story_points=3, sprint="S-1")
    for identidad, estado in [
        (dev_ana, "Building"),
        (dev_ana, "To Test"),
        (qe, "Testing"),
        (qe, "Building"),
        (dev_ana, "To Test"),
        (qe, "Testing"),
        (qe, "Verified"),
        (po, "Done"),
    ]:
        mover(almacen, identidad, story, estado)

    assert almacen.obtener_story(story)["estado"] == "Done"
    assert len(historial(almacen, story)) == 8


# --- escenarios 2 y 3: transición fuera de la tabla y rol no autorizado ---


def test_transicion_fuera_de_la_tabla(almacen, feature, po):
    """US4 escenario 2 (FR-017): qué se intentó, desde qué estado y por qué."""
    story = sembrar_story(almacen, feature)

    assert rechazo(almacen, po, story, "Ready") == (
        "No se puede mover US-1 de Draft a Ready: esa transición no está "
        "permitida. Desde Draft solo se puede ir a Prioritized (PO) o a Dropped (PO)."
    )


def test_rol_no_autorizado(almacen, feature, dev_ana):
    """US4 escenario 3."""
    story = sembrar_story(almacen, feature)

    assert rechazo(almacen, dev_ana, story, "Prioritized") == (
        "No se puede mover US-1 de Draft a Prioritized: esa transición la hace el PO, "
        "y vos sos Dev."
    )


# --- escenarios 4 a 6: condiciones ---


@pytest.mark.parametrize("agente", ["sm", "dev-ana"])
def test_ready_con_criterios_faltantes(almacen, feature, agente):
    """US4 escenario 4 (FR-018): lista los criterios no registrados o no cumplidos."""
    story = sembrar_story(almacen, feature, estado="Refining", story_points=5)
    sembrar_dor(almacen, story, cumplidos=(1, 2, 3, 4, 6, 9, 10), no_cumplidos=(7,))

    assert rechazo(almacen, EQUIPO[agente], story, "Ready") == (
        "No se puede mover US-1 a Ready: faltan los criterios del DoR 5, 7 y 8."
    )


def test_ready_lista_todas_las_condiciones(almacen, feature, sm):
    """Contrato: un solo mensaje con todo lo que falta."""
    story = sembrar_story(almacen, feature, estado="Refining")
    sembrar_dor(almacen, story, cumplidos=(1, 2, 3, 4, 6, 9, 10))

    assert rechazo(almacen, sm, story, "Ready") == (
        "No se puede mover US-1 a Ready: faltan los criterios del DoR 5, 7 y 8 "
        "y la story no tiene story points."
    )


def test_ready_sin_story_points(almacen, feature, ta):
    """US4 escenario 5: DoR 10/10 pero falta estimarla."""
    story = sembrar_story(almacen, feature, estado="Refining")
    sembrar_dor_completo(almacen, story)

    assert rechazo(almacen, ta, story, "Ready") == (
        "No se puede mover US-1 a Ready: la story no tiene story points."
    )


@pytest.mark.parametrize(
    ("campos", "falta"),
    [
        ({"sprint": "S-1"}, "la story no tiene story points"),
        ({"story_points": 5}, "falta asignarla a un sprint"),
        ({}, "la story no tiene story points y falta asignarla a un sprint"),
    ],
)
def test_committed_sin_story_points_o_sin_sprint(almacen, feature, qe, campos, falta):
    """US4 escenario 6."""
    sembrar_sprint(almacen)
    story = sembrar_story(almacen, feature, estado="Ready", **campos)

    assert rechazo(almacen, qe, story, "Committed") == (
        f"No se puede mover US-1 a Committed: {falta}."
    )


# --- escenarios 7 y 8: estados finales ---


def test_done_no_pasa_a_dropped(almacen, feature, po):
    """US4 escenario 7."""
    story = sembrar_story(almacen, feature, estado="Done")

    assert rechazo(almacen, po, story, "Dropped") == (
        "US-1 está en Done, que es un estado final para los agentes. Ya no se puede cambiar."
    )


@pytest.mark.parametrize("agente", ["po", "dev-ana"])
@pytest.mark.parametrize("destino", ESTADOS)
def test_dropped_es_final_para_los_agentes(almacen, feature, agente, destino):
    """US4 escenario 8 (FR-018b)."""
    story = sembrar_story(almacen, feature, estado="Dropped")

    assert rechazo(almacen, EQUIPO[agente], story, destino) == (
        "US-1 está en Dropped, que es un estado final para los agentes. "
        "Recuperarla requiere una intervención humana."
    )


def test_dropped_con_destino_invalido_da_el_mensaje_de_estado_final(almacen, feature, po):
    """El estado final se valida antes que los valores."""
    story = sembrar_story(almacen, feature, estado="Dropped")

    assert "estado final" in rechazo(almacen, po, story, "Archived")


# --- escenarios 9 y 10: excepción DoR ---


def test_excepcion_dor(almacen, feature, dev_ana):
    """US4 escenario 9 (FR-018a): pasa a Committed, marcada y con el motivo."""
    sprint = sembrar_sprint(almacen)
    story = sembrar_story(almacen, feature, estado="Refining", story_points=8, sprint=sprint)

    mover(almacen, dev_ana, story, "Committed", motivo="Confiamos en llegar al DoD.")

    guardada = almacen.obtener_story(story)
    assert guardada["estado"] == "Committed"
    assert guardada["excepcion_dor"] is True
    assert guardada["motivo_excepcion_dor"] == "Confiamos en llegar al DoD."
    [entrada] = historial(almacen, story)
    assert entrada["cambios"] == [
        {"campo": "estado", "antes": "Refining", "despues": "Committed"},
        {"campo": "excepcion_dor", "antes": False, "despues": True},
        {"campo": "motivo_excepcion_dor", "antes": None, "despues": "Confiamos en llegar al DoD."},
    ]


@pytest.mark.parametrize(
    ("motivo", "campos", "falta"),
    [
        (None, {"story_points": 8, "sprint": "S-1"}, "falta el motivo de la excepción DoR"),
        ("   ", {"story_points": 8, "sprint": "S-1"}, "falta el motivo de la excepción DoR"),
        ("Motivo.", {"sprint": "S-1"}, "la story no tiene story points"),
        ("Motivo.", {"story_points": 8}, "falta asignarla a un sprint"),
    ],
)
def test_excepcion_dor_incompleta(almacen, feature, ta, motivo, campos, falta):
    """US4 escenario 10: dice qué falta."""
    sembrar_sprint(almacen)
    story = sembrar_story(almacen, feature, estado="Refining", **campos)

    assert rechazo(almacen, ta, story, "Committed", motivo) == (
        f"No se puede mover US-1 a Committed: {falta}."
    )


@pytest.mark.parametrize("agente", ["po", "sm"])
def test_excepcion_dor_solo_dev_team(almacen, feature, agente):
    """US4 escenario 10: otro rol se rechaza."""
    sprint = sembrar_sprint(almacen)
    story = sembrar_story(almacen, feature, estado="Refining", story_points=8, sprint=sprint)
    identidad = EQUIPO[agente]

    assert rechazo(almacen, identidad, story, "Committed", "Motivo.") == (
        "No se puede mover US-1 de Refining a Committed: esa transición la puede hacer "
        f"el TA, el QE o el Dev, y vos sos {identidad.rol}."
    )


def test_motivo_de_excepcion_se_ignora_en_otras_transiciones(almacen, feature, po):
    story = sembrar_story(almacen, feature, estado="Prioritized")

    mover(almacen, po, story, "Refining", motivo="No corresponde.")

    guardada = almacen.obtener_story(story)
    assert guardada["excepcion_dor"] is False
    assert guardada["motivo_excepcion_dor"] is None


# --- valores y existencia ---


def test_estado_destino_inexistente(almacen, feature, po):
    story = sembrar_story(almacen, feature)

    mensaje = rechazo(almacen, po, story, "Archived")

    assert mensaje == f"Estado inválido: Archived. Valores válidos: {', '.join(ESTADOS)}."


def test_story_inexistente(almacen, po):
    with pytest.raises(Rechazo, match=r"^No existe la story US-99\.$"):
        mover(almacen, po, "US-99", "Prioritized")

    [entrada] = historial(almacen)
    assert entrada["resultado"] == "rechazado"
    assert entrada["elemento"] is None


# --- Polish: concurrencia (edge case, research R6) ---


def test_dos_agentes_cambian_la_misma_story_a_la_vez(tmp_path):
    """Edge case: dos procesos escriben la misma story; ningún cambio se pierde."""
    ruta = tmp_path / "tablero.db"
    inicial = AlmacenSqlite(ruta)
    story = sembrar_story(inicial, sembrar_feature(inicial), estado="Refining")
    errores = []

    def estimar():
        almacen = AlmacenSqlite(ruta)
        for vuelta in range(20):
            servicio.estimar_story(almacen, EQUIPO["ta"], None, story, riesgo=vuelta % 3 + 1)

    def editar():
        almacen = AlmacenSqlite(ruta)
        for vuelta in range(20):
            servicio.editar_story(almacen, EQUIPO["po"], None, story, prioridad=vuelta % 5 + 1)

    def correr(funcion):
        try:
            funcion()
        except Exception as error:  # cualquier error (p. ej. "database is locked") falla el test
            errores.append(error)

    hilos = [threading.Thread(target=correr, args=(f,)) for f in (estimar, editar)]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join(timeout=120)

    assert errores == []
    final = AlmacenSqlite(ruta)
    guardada = final.obtener_story(story)
    assert (guardada["riesgo"], guardada["prioridad"]) == (2, 5)
    entradas = final.listar_historial(story=story)
    assert len(entradas) == 40
    assert {e["resultado"] for e in entradas} == {"aceptado"}
