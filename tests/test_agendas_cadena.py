"""Las agendas reales que suma la spec 004 (contracts/agenda.md, research R13, R15, R16)."""

from pathlib import Path

import pytest

from ceremonia.agenda import cargar_agenda
from tablero.configuracion import cargar_equipo

pytestmark = pytest.mark.anyio

RAIZ_REPO = Path(__file__).resolve().parent.parent


def agenda_real(nombre):
    equipo = cargar_equipo(RAIZ_REPO / "config" / "equipo.yaml")
    return cargar_agenda(RAIZ_REPO, nombre, equipo)


def resumen_pasos(agenda):
    """(nombre, tipo, responsable, participantes, max_vueltas) de cada paso."""
    return [(p.nombre, p.tipo, p.responsable, p.participantes, p.max_vueltas) for p in agenda.pasos]


# --- fundamentos (US3) ---


def test_fundamentos_real():
    agenda = agenda_real("fundamentos")
    assert agenda.titulo == "Fundamentos técnicos"
    assert agenda.facilitador == "sm"
    assert agenda.participantes == ("ta", "qe", "po", "sm")
    assert agenda.criterio_entrada.features is True
    assert agenda.criterio_entrada.estados == ()
    assert agenda.contexto == ("features", "requerimientos")
    assert agenda.max_turnos == 20
    assert resumen_pasos(agenda) == [
        ("Propuesta técnica", "exposicion", "ta", ("ta",), None),
        ("Aportes", "discusion", "ta", ("qe", "po", "ta"), 1),
        ("Documento de fundamentos", "documento", "ta", ("ta",), None),
        ("Cierre", "cierre", "sm", ("sm",), None),
    ]
    assert agenda.pasos[2].archivo == "fundamentos.md"


@pytest.fixture
def anyio_backend():
    return "asyncio"


async def test_fundamentos_corre_con_features_y_termina_sin_ellas():
    from conftest import EQUIPO, feature_simulada, participantes_simulados, tablero_simulado
    from test_motor import nueva_corrida

    from ceremonia.motor import ejecutar

    agenda = agenda_real("fundamentos")

    async def correr(features):
        corrida = nueva_corrida(agenda)
        hablar = participantes_simulados(
            {"ta": "Propuesta.", "qe": "Paso.", "po": "Paso.", "sm": "Listo."}
        )
        await ejecutar(agenda, corrida, hablar, tablero_simulado(features=features), EQUIPO)
        return corrida

    sin = await correr([])
    assert sin.como_termino == "sin_candidatas"
    con = await correr([feature_simulada()])
    assert con.como_termino == "completa"


# --- story-writing (US4) ---


def test_story_writing_real():
    agenda = agenda_real("story-writing")
    assert agenda.titulo == "Story Writing"
    assert agenda.facilitador == "sm"
    assert agenda.participantes == ("po", "ta", "qe", "sm")
    assert agenda.criterio_entrada.features is True
    assert agenda.contexto == ("features", "requerimientos", "fundamentos", "backlog")
    assert agenda.max_stories_nuevas is True
    assert agenda.max_turnos == 20
    segunda = agenda.segunda_vuelta
    assert segunda.criterio_entrada.estados == ("Refining",)
    assert segunda.contexto == (
        "features",
        "requerimientos",
        "fundamentos",
        "backlog",
        "dor_faltante",
    )
    assert resumen_pasos(agenda) == [
        ("Escritura", "exposicion", "po", ("po",), None),
        ("Revisión", "discusion", "po", ("ta", "qe", "po"), 2),
        ("Actualizar fundamentos", "documento", "ta", ("ta",), None),
        ("Cierre", "cierre", "sm", ("sm",), None),
    ]


# --- prioritization (US5) ---


def test_prioritization_real():
    agenda = agenda_real("prioritization")
    assert agenda.titulo == "Prioritization"
    assert agenda.facilitador == "sm"
    assert agenda.participantes == ("po", "ta", "qe", "sm")
    assert agenda.criterio_entrada.estados == ("Draft",)
    assert agenda.contexto == ("features", "requerimientos", "fundamentos", "backlog")
    assert agenda.max_turnos == 16
    assert agenda.segunda_vuelta is None
    assert agenda.max_stories_nuevas is False
    assert resumen_pasos(agenda) == [
        ("Propuesta de prioridades", "exposicion", "po", ("po",), None),
        ("Opiniones", "discusion", "po", ("ta", "qe", "po"), 1),
        ("Decisión", "exposicion", "po", ("po",), None),
        ("Cierre", "cierre", "sm", ("sm",), None),
    ]


# --- planning (US6) ---


def test_planning_real():
    agenda = agenda_real("planning")
    assert agenda.titulo == "Sprint Planning"
    assert agenda.facilitador == "sm"
    assert agenda.participantes == ("sm", "po", "dev-ana", "dev-bruno", "qe", "ta")
    assert agenda.criterio_entrada.features is True
    assert agenda.contexto == (
        "features",
        "requerimientos",
        "fundamentos",
        "backlog",
        "compuerta",
        "sprint",
    )
    assert agenda.max_turnos == 50
    assert resumen_pasos(agenda) == [
        ("Preguntas con dueño", "discusion", "sm", ("sm", "po", "ta"), 1),
        ("Registrar respuestas", "documento", "ta", ("ta",), None),
        ("Compuerta y faltantes", "discusion", "sm", ("sm", "po"), 1),
        ("Creación del sprint", "exposicion", "sm", ("sm",), None),
        ("Objetivo y candidatas", "exposicion", "po", ("po",), None),
        ("Pull", "pull", "sm", ("dev-ana", "dev-bruno", "qe", "ta"), 3),
        (
            "Sprint goal, riesgos y dependencias",
            "discusion",
            "po",
            ("po", "dev-ana", "dev-bruno", "qe", "ta", "sm"),
            1,
        ),
        ("Registro del sprint goal", "exposicion", "sm", ("sm",), None),
        ("Cierre", "cierre", "sm", ("sm",), None),
    ]


# --- refinement con contexto (T044a) ---


def test_refinement_real_declara_el_contexto_de_la_cadena():
    agenda = agenda_real("refinement")
    assert agenda.contexto == ("features", "requerimientos", "fundamentos", "cerradas")
    assert agenda.titulo == "Backlog Refinement"
    assert agenda.criterio_entrada.estados == ("Prioritized", "Refining")


# --- actualizar fundamentos (spec 005, T038a) ---


@pytest.mark.parametrize("nombre", ["refinement", "story-writing"])
def test_actualiza_los_fundamentos_justo_antes_del_cierre(nombre):
    *_, paso, cierre = agenda_real(nombre).pasos
    assert (paso.nombre, paso.tipo, paso.responsable) == (
        "Actualizar fundamentos",
        "documento",
        "ta",
    )
    assert paso.archivo == "fundamentos.md"  # fuera del por_story: es un paso de la agenda
    assert cierre.tipo == "cierre"


# --- preguntas con dueño (spec 006, D20) ---


@pytest.mark.parametrize("nombre", ["refinement", "planning"])
def test_empieza_por_las_preguntas_y_registra_las_respuestas(nombre):
    preguntas, registro = agenda_real(nombre).pasos[:2]
    pedido = " ".join(preguntas.se_espera.split())
    for fragmento in ("decido:", "se decide en", "porque falta", "no responde la pregunta"):
        assert fragmento in pedido, fragmento
    escrito = " ".join(registro.se_espera.split())
    for fragmento in ("Decisiones", "citando su número", "se decide en", "Paso"):
        assert fragmento in escrito, fragmento
    assert registro.archivo == "fundamentos.md"


@pytest.mark.parametrize("nombre", ["fundamentos", "story-writing", "refinement"])
def test_quien_escribe_los_fundamentos_conserva_la_numeracion(nombre):
    textos = [p.se_espera for p in agenda_real(nombre).pasos if p.tipo == "documento"]
    assert "número" in " ".join(textos[-1].split())


def test_un_dueno_solo_ya_no_cierra_una_pregunta():
    aportes = agenda_real("fundamentos").pasos[1]
    assert "asignar un dueño no la cierra" in " ".join(aportes.se_espera.split())


# --- retrospectiva (spec 010, FR-002) ---


def test_retrospectiva_real():
    agenda = agenda_real("retrospectiva")
    todos = ("sm", "po", "dev-ana", "dev-bruno", "qe", "ta")
    assert agenda.titulo == "Retrospectiva de la preparación"
    assert agenda.facilitador == "sm" and agenda.participantes == todos
    assert agenda.criterio_entrada.features is True
    assert agenda.contexto == ("resumen", "metricas", "observaciones", "detalle", "archivos")
    assert agenda.max_turnos == 22 and agenda.max_propuestas == 3
    assert resumen_pasos(agenda) == [
        ("Qué salió bien", "ronda_independiente", "sm", todos, None),
        ("Qué no salió bien", "ronda_independiente", "sm", todos, None),
        ("Qué cambiaríamos", "discusion", "sm", todos, 1),
        ("Acciones", "propuestas", "sm", ("sm",), None),
        ("Cierre", "cierre", "sm", ("sm",), None),
    ]


def test_retrospectiva_no_deja_pasar_cuando_hay_evidencia():
    """D22: la agenda dice cuándo no vale pasar y su umbral (el resumen no trae metas)."""
    pasos = {p.nombre: " ".join(p.se_espera.split()) for p in agenda_real("retrospectiva").pasos}
    for nombre in ("Qué no salió bien", "Acciones"):
        assert "no vale responder «Paso»" in pasos[nombre]
        assert "por debajo de 1" in pasos[nombre] and "por encima de 0" in pasos[nombre]
        assert "umbral de la retrospectiva" in pasos[nombre]
        assert "no reemplaza las metas de equipo medir" in pasos[nombre]
        assert "fuera de su meta" not in pasos[nombre]
    assert "al menos una cosa que no salió bien" in pasos["Qué no salió bien"]
    assert "M4, M4b, M5, M7 o M8 por encima de 0" in pasos["Acciones"]
    # spec 015: recorre el detalle en orden, hasta tres, y al menos la más importante
    assert "al menos la más importante en propuesta" in pasos["Acciones"]
