"""Motor de ceremonias: lo que suma la spec 004 (documento, pull, compuerta, máximos, cortes)."""

from datetime import date, timedelta

import pytest
from conftest import (
    feature_simulada,
    sprint_simulado,
    story_simulada,
    tablero_simulado,
)
from test_motor import agenda, cierre, correr, paso, textos, turnos

from agente.cliente_a2a import ErrorConsulta
from ceremonia.agenda import CriterioEntrada, SegundaVuelta
from ceremonia.compuerta import Parametros
from ceremonia.contexto import DatosContexto, crear_lector

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


def documento(numero="1", responsable="ta", archivo="fundamentos.md"):
    return paso(numero, "Documento", "documento", responsable, archivo=archivo)


# --- paso documento (T016, research R5) ---


class Documentos:
    def __init__(self):
        self.guardados = []

    def __call__(self, archivo, texto):
        self.guardados.append((archivo, texto))


async def correr_documento(respuesta_ta, **opciones):
    guardados = Documentos()
    corrida, hablar = await correr(
        agenda(documento(), cierre("2"), features=True, contexto=("features", "requerimientos")),
        {"ta": [respuesta_ta], "sm": ["Decisiones: ninguna."]},
        tablero=tablero_simulado(features=[feature_simulada()]),
        al_documento=guardados,
        datos_contexto=opciones.pop("datos_contexto", None),
        **opciones,
    )
    return corrida, hablar, guardados


async def test_el_documento_se_guarda_y_queda_en_la_corrida():
    texto = "# Fundamentos\n\n## Principios técnicos\n- Simple."

    async def datos():
        return DatosContexto(features=[feature_simulada()], requerimientos="Python y SQLite.")

    corrida, hablar, guardados = await correr_documento(texto, datos_contexto=datos)
    assert guardados.guardados == [("fundamentos.md", texto)]
    assert corrida.documento == "fundamentos.md"
    assert turnos(corrida, "1") == [("ta", "hablo")]
    assert corrida.como_termino == "completa"
    [turno_ta] = textos(hablar, "ta")
    assert "## Features" in turno_ta
    assert "## Requerimientos técnicos dados\nPython y SQLite." in turno_ta


@pytest.mark.parametrize(
    "respuesta",
    ["", "   ", "Paso.", ErrorConsulta("error", "se cayó el modelo"), ErrorConsulta("tiempo", "x")],
)
async def test_sin_documento_la_ceremonia_sigue_hasta_el_cierre(respuesta):
    corrida, _, guardados = await correr_documento(respuesta)
    assert guardados.guardados == []
    assert corrida.documento is None
    assert [p.nombre for p in corrida.pasos] == ["Documento", "Cierre"]
    assert corrida.como_termino == "completa"
    assert corrida.cierre.disponible


async def test_sin_al_documento_no_se_guarda_nada():
    corrida, _ = await correr(
        agenda(documento(), cierre("2")),
        {"ta": ["# Documento"], "sm": ["Listo."]},
    )
    assert corrida.documento is None


# --- criterio de entrada por Features (T019, research R3) ---


async def test_sin_features_la_ceremonia_termina_sin_candidatas():
    corrida, hablar = await correr(
        agenda(documento(), cierre("2"), features=True),
        {"ta": ["Doc."], "sm": ["Listo."]},
        tablero=tablero_simulado(),
    )
    assert corrida.como_termino == "sin_candidatas"
    assert hablar.recibidos == []


async def test_con_features_corre_aunque_no_haya_stories():
    corrida, _ = await correr(
        agenda(documento(), cierre("2"), features=True),
        {"ta": ["Doc."], "sm": ["Listo."]},
        tablero=tablero_simulado(features=[feature_simulada()]),
    )
    assert corrida.como_termino == "completa"
    assert corrida.candidatas == []


# --- máximo de stories nuevas, vuelta 2 y resultados sin por_story (T023, research R7, R17) ---


def entrada(accion, elemento, agente="po", resultado="aceptado"):
    return {
        "momento": "2026-12-07T10:00:00-03:00",
        "agente": agente,
        "accion": accion,
        "elemento": elemento,
        "cambios": [],
        "pedido": {},
        "resultado": resultado,
        "motivo_rechazo": None if resultado == "aceptado" else "No.",
    }


def crea(tablero, *ids):
    """Respuesta del PO que, al hablar, deja `crear_story` aceptadas en el historial."""

    async def responder(texto):
        for id in ids:
            tablero.historial.append(entrada("crear_story", id))
        return f"Creé {', '.join(ids)}."

    return responder


async def test_el_maximo_de_stories_nuevas_baja_con_cada_story_creada():
    tablero = tablero_simulado(
        features=[feature_simulada()],
        historial=[
            entrada("crear_story", "US-1"),
            entrada("crear_story", "US-2", resultado="rechazado"),
            entrada("editar_story", "US-1"),
            entrada("crear_story", "US-9", agente="sm"),
        ],
    )
    corrida, hablar = await correr(
        agenda(
            paso("1", "Escritura", "discusion", "po", ("po", "qe"), max_vueltas=3),
            cierre("2"),
            features=True,
            max_stories_nuevas=True,
        ),
        {
            "po": [crea(tablero, "US-3", "US-4"), crea(tablero, "US-5"), "Paso."],
            "qe": ["Opino.", "Opino.", "Opino."],
            "sm": ["Listo."],
        },
        tablero=tablero,
        parametros=Parametros(max_stories_nuevas=5),
        puede_crear=("po",),
    )
    por_agente = {
        a: [m for quien, m in hablar.max_stories if quien == a] for a in ("po", "qe", "sm")
    }
    # quedan 5 − 2 (US-1 y US-9; la rechazada y la de otra acción no cuentan) = 3, y baja a medida
    assert por_agente["po"] == [3, 1, 0]
    assert por_agente["qe"] == [None, None, None]
    assert por_agente["sm"] == [None]


async def test_sin_la_marca_de_la_agenda_no_hay_maximo():
    _, hablar = await correr(
        agenda(paso("1", "Escritura", "exposicion", "po"), cierre("2"), features=True),
        {"po": ["Creé."], "sm": ["Listo."]},
        tablero=tablero_simulado(features=[feature_simulada()]),
        parametros=Parametros(),
        puede_crear=("po",),
    )
    assert [m for _, m in hablar.max_stories] == [None, None]


async def test_el_maximo_nunca_es_negativo():
    tablero = tablero_simulado(
        features=[feature_simulada()],
        historial=[entrada("crear_story", f"US-{n}") for n in range(1, 5)],
    )
    _, hablar = await correr(
        agenda(
            paso("1", "Escritura", "exposicion", "po"),
            cierre("2"),
            features=True,
            max_stories_nuevas=True,
        ),
        {"po": ["Creé."], "sm": ["Listo."]},
        tablero=tablero,
        parametros=Parametros(max_stories_nuevas=2),
        puede_crear=("po",),
    )
    assert hablar.max_stories[0] == ("po", 0)


SEGUNDA = SegundaVuelta(
    criterio_entrada=CriterioEntrada(("Refining",)), contexto=("backlog", "dor_faltante")
)


def agenda_story_writing(**extra):
    return agenda(
        paso("1", "Escritura", "exposicion", "po"),
        cierre("2"),
        estados=("Draft",),
        features=True,
        contexto=("features", "backlog"),
        segunda_vuelta=SEGUNDA,
        **extra,
    )


async def test_vuelta_2_toma_las_refining_y_cuenta_lo_que_les_falta():
    dor = [{"criterio": 5, "cumplido": False, "motivo": "No se puede probar."}]
    tablero = tablero_simulado(
        stories=[
            story_simulada("US-1", "Refining", dor=dor, story_points=3),
            story_simulada("US-2", "Ready"),
        ],
        features=[feature_simulada()],
    )
    lector = crear_lector(
        ("features", "backlog", "dor_faltante"), tablero, pendientes={"US-1": "Falta estimar."}
    )
    corrida, hablar = await correr(
        agenda_story_writing(),
        {"po": ["Corregí."], "sm": ["Listo."]},
        tablero=tablero,
        datos_contexto=lector,
        campos={"vuelta": 2, "cadena": "c"},
    )
    assert corrida.candidatas == ["US-1"]
    [texto_po] = textos(hablar, "po")
    assert "Vuelta: 2 de la cadena c" in texto_po
    assert "## Lo que les falta (DoR)" in texto_po
    assert "criterio 5 (no cumplido: No se puede probar.)" in texto_po
    assert "criterio 1 (sin registrar)" in texto_po
    assert "Pendiente del Refinement: Falta estimar." in texto_po
    assert "## Features" not in texto_po  # la vuelta 2 declara otro contexto


async def test_vuelta_2_sin_stories_en_refining_termina_sin_candidatas():
    corrida, hablar = await correr(
        agenda_story_writing(),
        {"po": ["Corregí."], "sm": ["Listo."]},
        tablero=tablero_simulado(
            stories=[story_simulada("US-2", "Ready")], features=[feature_simulada()]
        ),
        campos={"vuelta": 2},
    )
    assert corrida.como_termino == "sin_candidatas"
    assert hablar.recibidos == []


async def test_resultados_sin_por_story_son_las_tocadas_mas_las_candidatas():
    tablero = tablero_simulado(
        stories=[
            story_simulada("US-1", "Draft", prioridad=2),
            story_simulada("US-2", "Prioritized", prioridad=1),
            story_simulada("US-3", "Draft"),
        ],
        historial=[
            entrada("editar_story", "US-2"),
            entrada("cambiar_estado", "US-3", "po", "rechazado"),
        ],
    )
    corrida, _ = await correr(
        agenda(
            paso("1", "Decisión", "exposicion", "po"),
            cierre("2"),
            estados=("Draft",),
        ),
        {"po": ["Decidí."], "sm": ["Listo."]},
        tablero=tablero,
    )
    # candidatas: US-1 y US-3 (en Draft); tocada: US-2 (editar_story aceptado)
    assert [r.story for r in corrida.resultados] == ["US-1", "US-2", "US-3"]
    assert [r.prioridad for r in corrida.resultados] == [2, 1, 3]
    assert [r.estado_final for r in corrida.resultados] == ["Draft", "Prioritized", "Draft"]
    assert all(r.pendiente is None for r in corrida.resultados)
    assert corrida.cambios_tablero == tablero.historial


# --- motivo de Dropped (T028, research R14) ---


async def correr_decision(respuesta_po, tablero=None, rol_po_en_turno="po"):
    tablero = tablero or tablero_simulado(
        stories=[
            story_simulada("US-1", "Prioritized", prioridad=1),
            story_simulada("US-2", "Dropped", prioridad=3),
            story_simulada("US-3", "Draft"),
        ]
    )
    corrida, _ = await correr(
        agenda(
            paso("1", "Decisión", "exposicion", "po"),
            cierre("2"),
            estados=("Draft", "Prioritized", "Dropped"),
        ),
        {"po": [respuesta_po], "sm": ["Listo."]},
        tablero=tablero,
    )
    return {r.story: r for r in corrida.resultados}


@pytest.mark.parametrize(
    "linea",
    [
        "US-2: Dropped — Está fuera del alcance.",
        "US-2: dropped – Está fuera del alcance.",
        "  US-2 : DROPPED - Está fuera del alcance.",
    ],
)
async def test_el_motivo_de_dropped_sale_de_la_linea_del_po(linea):
    respuesta = f"Decidí lo siguiente.\nUS-1: Prioritized, prioridad 1\n{linea}\n"
    resultados = await correr_decision(respuesta)
    assert resultados["US-2"].motivo_dropped == "Está fuera del alcance."
    assert resultados["US-2"].estado_final == "Dropped"
    assert resultados["US-1"].motivo_dropped is None


async def test_sin_linea_de_dropped_no_hay_motivo():
    resultados = await correr_decision("US-1: Prioritized, prioridad 1")
    assert resultados["US-2"].motivo_dropped is None


async def test_el_estado_y_la_prioridad_salen_del_tablero_no_de_la_linea():
    resultados = await correr_decision(
        "US-1: Dropped — Dicen que sí, pero el tablero dice otra cosa.\n"
        "US-3: Prioritized, prioridad 1"
    )
    assert resultados["US-1"].estado_final == "Prioritized"
    assert resultados["US-1"].prioridad == 1
    assert resultados["US-3"].estado_final == "Draft"  # figura como pendiente: no se movió


async def test_solo_valen_las_lineas_del_po():
    tablero = tablero_simulado(stories=[story_simulada("US-2", "Dropped")])
    corrida, _ = await correr(
        agenda(
            paso("1", "Opiniones", "discusion", "po", ("po", "qe"), max_vueltas=1),
            cierre("2"),
            estados=("Dropped",),
        ),
        {
            "po": ["Paso."],
            "qe": ["US-2: Dropped — Lo dice el QE, no el PO."],
            "sm": ["Listo."],
        },
        tablero=tablero,
    )
    assert corrida.resultados[0].motivo_dropped is None


# --- paso pull y Sprint Planning (T033, T034, research R6, R12, R13) ---

HOY = date.today()
REGISTRO_1 = "Asigná US-1 al sprint S-1 con asignar_sprint y pasala a Committed con cambiar_estado."


def pull(numero="2", participantes=("dev-ana", "qe"), max_vueltas=3):
    return paso(numero, "Pull", "pull", "sm", participantes, max_vueltas=max_vueltas)


def agenda_planning(**extra):
    return agenda(
        paso("1", "Creación del sprint", "exposicion", "sm"),
        pull(),
        paso("3", "Registro del goal", "exposicion", "sm"),
        cierre("4"),
        features=True,
        contexto=("backlog", "compuerta", "sprint"),
        **extra,
    )


def tablero_planning(capacity=8, con_sprint=True, stories=None):
    tablero = tablero_simulado(
        stories=stories
        or [
            story_simulada("US-1", "Ready", prioridad=1, story_points=5),
            story_simulada("US-2", "Ready", prioridad=2, story_points=5),
            story_simulada("US-3", "Refining", prioridad=3, story_points=3),
            story_simulada("US-4", "Ready", prioridad=3),
            story_simulada("US-5", "Prioritized", prioridad=3, story_points=1),
        ],
        features=[feature_simulada()],
    )
    if con_sprint:
        tablero.sprints["S-1"] = sprint_simulado(capacity=capacity)
        tablero.historial.append(entrada("crear_sprint", "S-1", agente="sm"))
    return tablero


def asigna(tablero, story):
    """Respuesta del agente al turno de registro: deja la story en el sprint y en Committed."""

    async def responder(texto):
        tablero.stories[story].update(sprint="S-1", estado="Committed")
        tablero.historial.append(entrada("asignar_sprint", story, agente="dev-ana"))
        return f"{story} asignada."

    return responder


async def correr_pull(guion, tablero=None, **opciones):
    tablero = tablero or tablero_planning()
    corrida, hablar = await correr(
        agenda_planning(),
        {"sm": ["Sprint listo.", "Goal registrado.", "Cierre."], **guion},
        tablero=tablero,
        datos_contexto=crear_lector(("backlog",), tablero),
        parametros=Parametros(),
        **opciones,
    )
    return corrida, hablar, tablero


def paso_pull(corrida):
    return next(p for p in corrida.pasos if p.tipo == "pull")


async def test_la_toma_valida_pide_el_registro_al_mismo_agente():
    tablero = tablero_planning()
    corrida, hablar, _ = await correr_pull(
        {
            "dev-ana": ["Tomo: US-1", asigna(tablero, "US-1"), "Paso."],
            "qe": ["Paso.", "Paso."],
        },
        tablero,
    )
    registro = paso_pull(corrida)
    assert [(t.agente, t.tipo, t.resultado) for t in registro.turnos] == [
        ("dev-ana", "pull", "hablo"),
        ("dev-ana", "registro", "hablo"),
        ("qe", "pull", "paso"),
        ("dev-ana", "pull", "paso"),
        ("qe", "pull", "paso"),
    ]
    texto_registro = textos(hablar, "dev-ana")[1]
    assert REGISTRO_1 in texto_registro
    assert corrida.sprint.tomas == [
        {"agente": "dev-ana", "story": "US-1", "aceptada": True, "motivo": None}
    ]
    assert corrida.rechazos_motor == []
    assert registro.termino_por == "sin_aportes"  # en la segunda vuelta nadie tomó nada


async def test_el_turno_de_pull_trae_el_sprint_actualizado_y_la_instruccion():
    tablero = tablero_planning()
    _, hablar, _ = await correr_pull(
        {
            "dev-ana": ["Tomo: US-1", asigna(tablero, "US-1"), "Paso."],
            "qe": ["Paso.", "Paso."],
        },
        tablero,
    )
    primero_ana, _, segundo_ana = textos(hablar, "dev-ana")
    assert (
        "A crear: Sprint 1" in primero_ana
        or "S-1 Sprint 1: capacity 8, comprometido 0" in primero_ana
    )
    assert (
        "S-1 Sprint 1: capacity 8, comprometido 5, disponible 3. Stories: US-1 (5)."
        in (textos(hablar, "qe")[0])
    )
    assert "S-1 Sprint 1: capacity 8, comprometido 5" in segundo_ana
    assert 'Respondé con una línea "Tomo: US-n"' in primero_ana
    assert "Si no tomás ninguna, respondé exactamente: Paso." in primero_ana


async def test_la_excepcion_dor_lleva_su_motivo_al_registro():
    tablero = tablero_planning()
    corrida, hablar, _ = await correr_pull(
        {
            "dev-ana": [
                "Tomo: US-3 — excepción DoR: Se aclara durante el sprint.",
                asigna(tablero, "US-3"),
                "Paso.",
            ],
            "qe": ["Paso.", "Paso."],
        },
        tablero,
    )
    registro = textos(hablar, "dev-ana")[1]
    assert (
        "Asigná US-3 al sprint S-1 con asignar_sprint y pasala a Committed con cambiar_estado. "
        'Usá motivo_excepcion_dor: "Se aclara durante el sprint."'
    ) in registro
    assert corrida.sprint.tomas[0]["aceptada"] is True


@pytest.mark.parametrize(
    ("linea", "motivo"),
    [
        ("Tomo: US-99", "no existe"),
        ("Tomo: US-5", "no está en Ready"),
        ("Tomo: US-4", "no tiene story points"),
        ("Tomo: US-3", "falta el motivo de la excepción DoR"),
        ("Tomo: US-1", "ya está en el sprint"),
        ("Tomo: US-2", "no entra en lo que queda de capacity (quedan 3, tiene 5)"),
    ],
)
async def test_las_tomas_invalidas_se_rechazan_con_su_motivo(linea, motivo):
    tablero = tablero_planning()
    tablero.stories["US-1"].update(sprint="S-1", estado="Committed")  # ya comprometidas: 5
    corrida, hablar, _ = await correr_pull(
        {"dev-ana": [linea, "Paso.", "Paso."], "qe": ["Paso.", "Paso."]}, tablero
    )
    story = linea.removeprefix("Tomo: ")
    assert [(r.agente, r.pedido, r.motivo) for r in corrida.rechazos_motor] == [
        ("dev-ana", linea, motivo)
    ]
    assert corrida.rechazos_motor[0].turno == paso_pull(corrida).turnos[0].numero
    assert corrida.sprint.tomas == [
        {"agente": "dev-ana", "story": story, "aceptada": False, "motivo": motivo}
    ]
    # no se pidió el registro y el rechazo vuelve en el siguiente turno del mismo agente
    assert [t.tipo for t in paso_pull(corrida).turnos if t.agente == "dev-ana"] == ["pull", "pull"]
    assert f"No se tomó {story}: {motivo}." in textos(hablar, "dev-ana")[1]


async def test_ninguna_candidata_entra_en_lo_que_queda_y_el_pull_termina():
    tablero = tablero_planning(capacity=5)
    tablero.stories["US-1"].update(sprint="S-1", estado="Committed")  # llena la capacity
    corrida, hablar, _ = await correr_pull({"dev-ana": ["Paso."], "qe": ["Paso."]}, tablero)
    assert paso_pull(corrida).turnos == []
    assert paso_pull(corrida).termino_por == "completo"
    assert hablar.recibidos and not [t for t in textos(hablar, "dev-ana") if "Tomo: US-n" in t]


async def test_el_pull_se_corta_en_max_vueltas():
    tablero = tablero_planning(capacity=100)
    corrida, _ = await correr(
        agenda(
            paso("1", "Pull", "pull", "sm", ("dev-ana", "qe"), max_vueltas=1),
            cierre("2"),
            features=True,
            contexto=("sprint", "compuerta"),
        ),
        {
            "dev-ana": ["Tomo: US-1", asigna(tablero, "US-1")],
            "qe": ["Tomo: US-2", asigna(tablero, "US-2")],
            "sm": ["Listo."],
        },
        tablero=tablero,
        parametros=Parametros(),
    )
    assert paso_pull(corrida).termino_por == "limite_paso"
    assert [t.tipo for t in paso_pull(corrida).turnos] == ["pull", "registro", "pull", "registro"]


async def test_sin_sprint_de_la_corrida_el_pull_no_se_ejecuta():
    tablero = tablero_planning(con_sprint=False)
    corrida, hablar, _ = await correr_pull({"dev-ana": "Paso.", "qe": "Paso."}, tablero)
    assert paso_pull(corrida).termino_por == "no_ejecutado"
    assert paso_pull(corrida).turnos == []
    assert corrida.sprint.id is None
    assert "el pull no se ejecutó porque no se creó el sprint" in corrida.sprint.incumplimientos
    assert "no se creó el sprint" in corrida.sprint.incumplimientos
    assert not [1 for agente, _ in hablar.recibidos if agente in ("dev-ana", "qe")]


async def test_el_sprint_de_otra_ceremonia_no_cuenta():
    tablero = tablero_planning(con_sprint=False)
    tablero.sprints["S-1"] = sprint_simulado()  # existe, pero lo creó otra corrida: sin historial
    corrida, _, _ = await correr_pull({"dev-ana": "Paso.", "qe": "Paso."}, tablero)
    assert paso_pull(corrida).termino_por == "no_ejecutado"


# --- compuerta y sprint de la corrida ---


async def test_la_compuerta_se_calcula_antes_del_primer_turno_y_va_en_el_contexto():
    tablero = tablero_planning()
    corrida, hablar, _ = await correr_pull({"dev-ana": "Paso.", "qe": "Paso."}, tablero)
    c = corrida.compuerta
    assert (c.candidatas, c.listas, c.cumplida) == (5, 3, False)
    assert [f["story"] for f in c.faltan] == ["US-3", "US-5"]
    primero_sm = textos(hablar, "sm")[0]
    assert "3 de 5 candidatas en Ready (60 %): no se cumplió (umbral: más del 90 %)." in primero_sm
    assert "Faltan: US-3 — Story de prueba US-3 (Refining;" in primero_sm
    for agente, texto in hablar.recibidos:
        if agente != "sm":
            assert "## Compuerta" in texto


async def test_el_sprint_del_acta_sale_del_tablero():
    tablero = tablero_planning(capacity=8)
    tablero.sprints["S-1"]["sprint_goal"] = "Goal de prueba."
    corrida, _, _ = await correr_pull(
        {
            "dev-ana": ["Tomo: US-1", asigna(tablero, "US-1"), "Paso."],
            "qe": ["Tomo: US-3 — excepción DoR: Va igual.", asigna(tablero, "US-3"), "Paso."],
        },
        tablero,
    )
    tablero.stories["US-3"].update(excepcion_dor=True, motivo_excepcion_dor="Va igual.")
    sprint = corrida.sprint
    # el tablero de prueba ya tenía S-1: el siguiente se llamaría Sprint 2
    assert sprint.a_crear == {
        "nombre": "Sprint 2",
        "inicio": HOY.isoformat(),
        "fin": (HOY + timedelta(days=13)).isoformat(),
        "capacity": 24,
    }
    assert (sprint.id, sprint.capacity, sprint.comprometido) == ("S-1", 8, 8)
    assert sprint.sprint_goal == "Goal de prueba."
    assert sprint.capacity_superada is False and sprint.incumplimientos == []
    assert [(s["story"], s["story_points"]) for s in sprint.stories] == [("US-1", 5), ("US-3", 3)]


async def test_incumplimientos_sin_goal_y_con_capacity_superada():
    tablero = tablero_planning(capacity=6)
    # alguien asignó por fuera del pull: 5 + 5 = 10 > 6
    tablero.stories["US-1"].update(sprint="S-1", estado="Committed")
    tablero.stories["US-2"].update(sprint="S-1", estado="Committed")
    corrida, _, _ = await correr_pull({"dev-ana": "Paso.", "qe": "Paso."}, tablero)
    assert corrida.sprint.capacity_superada is True
    assert corrida.sprint.comprometido == 10
    assert "el sprint no tiene sprint goal" in corrida.sprint.incumplimientos
    assert (
        "se superó la capacity del sprint: comprometido 10 de 6" in corrida.sprint.incumplimientos
    )


async def test_con_cero_stories_en_ready_el_planning_corre_igual():
    tablero = tablero_planning(stories=[story_simulada("US-1", "Refining", story_points=3)])
    corrida, _, _ = await correr_pull({"dev-ana": "Paso.", "qe": "Paso."}, tablero)
    assert corrida.como_termino == "completa"
    assert (corrida.compuerta.candidatas, corrida.compuerta.listas) == (1, 0)
    assert corrida.sprint.stories == []
    assert corrida.sprint.comprometido == 0


# --- Refinement real con contexto (T044a) ---


async def correr_refinement(tmp_path, **opciones):
    from test_agendas_cadena import RAIZ_REPO

    from ceremonia.agenda import cargar_agenda
    from tablero.configuracion import cargar_equipo

    agenda_real = cargar_agenda(
        RAIZ_REPO, "refinement", cargar_equipo(RAIZ_REPO / "config" / "equipo.yaml")
    )
    tablero = tablero_simulado(
        stories=[story_simulada("US-1", "Prioritized")], features=[feature_simulada()]
    )
    corrida, hablar = await correr(
        agenda_real,
        {a: "Estimación: 3" for a in ("po", "sm", "ta", "qe", "dev-ana", "dev-bruno")},
        tablero=tablero,
        datos_contexto=crear_lector(
            ("features", "requerimientos", "fundamentos"), tablero, **opciones
        ),
    )
    return corrida, hablar


TITULOS_CONTEXTO = (
    "## Features",
    "## Requerimientos técnicos dados",
    "## Fundamentos técnicos",
)


async def test_refinement_suelto_solo_muestra_la_feature(tmp_path):
    _, hablar = await correr_refinement(tmp_path)
    primeros = {}
    for agente, texto in hablar.recibidos:
        primeros.setdefault(agente, texto)
    assert set(primeros) == {"po", "sm", "ta", "qe", "dev-ana", "dev-bruno"}
    for texto in primeros.values():
        assert "## Features" in texto
        assert "## Requerimientos" not in texto and "## Fundamentos" not in texto


async def test_refinement_de_una_cadena_muestra_los_tres_bloques(tmp_path):
    (tmp_path / "requerimientos.md").write_text("Python y SQLite.", encoding="utf-8")
    (tmp_path / "fundamentos.md").write_text("Principio: simple.", encoding="utf-8")
    _, hablar = await correr_refinement(tmp_path, carpeta_cadena=tmp_path, ruta_cadena="actas/c")
    primeros = {}
    for agente, texto in hablar.recibidos:
        primeros.setdefault(agente, texto)
    for texto in primeros.values():
        assert all(titulo in texto for titulo in TITULOS_CONTEXTO)
    # los siguientes turnos del mismo agente ya no los repiten
    po = textos(hablar, "po")
    assert len(po) >= 2 and "## Features" not in po[1]


# --- corte por turnos fallidos seguidos (T042, research R10) ---

SIN_MODELO = "el modelo dejó de responder (posible límite de uso del proveedor)"
SIN = ErrorConsulta("tiempo", "no respondió a tiempo")
FALLA = ErrorConsulta("error", "falló el modelo")


def exposiciones(cantidad):
    return [paso(str(i), f"Paso {i}", "exposicion", "po") for i in range(1, cantidad + 1)]


async def correr_con_fallos(respuestas_po, fallidos, cantidad=6):
    return await correr(
        agenda(*exposiciones(cantidad), cierre(str(cantidad + 1))),
        {"po": respuestas_po, "sm": ["Listo."]},
        fallidos=fallidos,
    )


async def test_tres_turnos_fallidos_seguidos_interrumpen_la_ceremonia():
    corrida, hablar = await correr_con_fallos([SIN, FALLA, SIN, "No debería hablar."], 3)
    assert corrida.como_termino == "interrumpida"
    assert corrida.motivo == SIN_MODELO
    assert corrida.turnos_usados == 3
    assert [t.resultado for p in corrida.pasos for t in p.turnos] == [
        "sin_respuesta",
        "falla",
        "sin_respuesta",
    ]
    assert [p.termino_por for p in corrida.pasos[3:]] == ["no_ejecutado"] * 4  # 3 pasos y el cierre
    assert textos(hablar, "sm") == []  # el cierre tampoco se pide: el proveedor no responde
    assert corrida.cierre.disponible is False


async def test_un_turno_que_habla_o_pasa_reinicia_la_cuenta():
    corrida, _ = await correr_con_fallos([SIN, FALLA, "Hablo.", SIN, FALLA, "Paso."], 3)
    assert corrida.como_termino == "completa"
    assert corrida.turnos_usados == 7
    corrida, _ = await correr_con_fallos([SIN, FALLA, "Hablo.", SIN, FALLA, SIN], 3)
    assert corrida.como_termino == "interrumpida" and corrida.turnos_usados == 6


async def test_sin_el_parametro_la_spec_003_no_cambia():
    corrida, _ = await correr_con_fallos([SIN, FALLA, SIN, SIN, FALLA, SIN], None)
    assert corrida.como_termino == "completa"
    assert corrida.turnos_usados == 7
    assert "max_fallidos_seguidos" not in corrida.limites


async def test_el_corte_tambien_vale_para_las_rondas_y_antes_del_cierre():
    corrida, hablar = await correr(
        agenda(
            paso("1", "Ronda", "ronda_independiente", "sm", ("po", "qe", "ta")),
            paso("2", "Otro", "exposicion", "po"),
            cierre("3"),
        ),
        {"po": [SIN], "qe": [FALLA], "ta": [SIN], "sm": ["Listo."]},
        fallidos=3,
    )
    assert corrida.como_termino == "interrumpida" and corrida.motivo == SIN_MODELO
    assert [p.termino_por for p in corrida.pasos] == ["completo", "no_ejecutado", "no_ejecutado"]
    assert textos(hablar, "sm") == []


async def test_el_corte_en_una_story_deja_su_pendiente():
    corrida, _ = await correr(
        agenda(
            paso(
                "1",
                "Por story",
                "por_story",
                "sm",
                max_turnos=10,
                pasos=(
                    paso("1.1", "Uno", "exposicion", "po"),
                    paso("1.2", "Dos", "exposicion", "po"),
                    paso("1.3", "Tres", "exposicion", "po"),
                    paso("1.4", "Cuatro", "exposicion", "po"),
                ),
            ),
            cierre("2"),
        ),
        {"po": [SIN, FALLA, SIN, "No."], "sm": ["Listo."]},
        stories=[story_simulada("US-1"), story_simulada("US-2")],
        fallidos=3,
    )
    assert corrida.como_termino == "interrumpida" and corrida.motivo == SIN_MODELO
    [resultado] = corrida.resultados
    assert resultado.story == "US-1"
    assert SIN_MODELO in resultado.pendiente and "Cuatro" in resultado.pendiente
    assert corrida.no_tratadas == ["US-2"]


# --- paso documento final reservado y su contexto (spec 005, T027a, T027b) ---


def agenda_con_documento_final(**extra):
    return agenda(
        paso("1", "Opiniones", "discusion", "po", ("po", "qe"), max_vueltas=3),
        paso("2", "Otro", "exposicion", "po"),
        documento("3"),
        cierre("4"),
        **extra,
    )


async def test_el_documento_final_se_reserva_como_el_cierre():
    guardados = Documentos()
    corrida, _ = await correr(
        agenda_con_documento_final(max_turnos=4),
        {"po": "Opino.", "qe": "Opino.", "ta": ["# Doc"], "sm": ["Listo."]},
        al_documento=guardados,
    )
    assert corrida.como_termino == "timebox"
    assert [p.termino_por for p in corrida.pasos] == [
        "limite_ceremonia",
        "no_ejecutado",
        "completo",
        "completo",
    ]
    assert len(corrida.pasos[0].turnos) == 2  # 4, menos el documento y el cierre
    assert guardados.guardados == [("fundamentos.md", "# Doc")]
    assert corrida.cierre.disponible and corrida.turnos_usados == 4


async def test_un_documento_que_no_esta_al_final_no_se_reserva():
    corrida, _ = await correr(
        agenda(
            paso("1", "Opiniones", "discusion", "po", ("po", "qe"), max_vueltas=3),
            documento("2"),
            paso("3", "Otro", "exposicion", "po"),
            cierre("4"),
            max_turnos=3,
        ),
        {"po": "Opino.", "qe": "Opino.", "ta": ["# Doc"], "sm": ["Listo."]},
    )
    assert len(corrida.pasos[0].turnos) == 2
    assert [p.termino_por for p in corrida.pasos[1:3]] == ["no_ejecutado", "no_ejecutado"]


async def test_el_turno_de_documento_trae_siempre_los_fundamentos():
    lecturas = []

    async def datos():
        lecturas.append(1)
        return DatosContexto(features=[feature_simulada()], fundamentos=f"Versión {len(lecturas)}.")

    _, hablar = await correr(
        agenda(
            paso("1", "Opinión", "exposicion", "ta"),
            paso("2", "Otra", "exposicion", "ta"),
            documento("3"),
            cierre("4"),
            contexto=("features", "fundamentos"),
        ),
        {"ta": ["Una.", "Dos.", "# Doc"], "sm": ["Listo."]},
        datos_contexto=datos,
    )
    primero, segundo, del_documento = textos(hablar, "ta")
    assert "## Fundamentos técnicos" in primero and "## Features" in primero
    assert "## Fundamentos técnicos" not in segundo
    assert f"## Fundamentos técnicos\nVersión {len(lecturas) - 1}." in del_documento
    assert "## Features" not in del_documento


async def test_los_turnos_traen_las_stories_ya_cerradas():
    corrida, hablar = await correr(
        agenda(
            paso(
                "1",
                "Por story",
                "por_story",
                "sm",
                max_turnos=5,
                pasos=(paso("1.1", "Uno", "exposicion", "po"),),
            ),
            cierre("2"),
            contexto=("cerradas",),
        ),
        {"po": ["Una.", "Dos."], "sm": ["Listo."]},
        stories=[story_simulada("US-1", story_points=5), story_simulada("US-2")],
    )
    primero, segundo = textos(hablar, "po")
    assert "## Stories ya cerradas" not in primero
    assert "## Stories ya cerradas en esta ceremonia\n- US-1 — " in segundo
    assert "faltan los criterios del DoR" in segundo


# --- el cierre ve el documento de fundamentos (spec 005, T051a, D7) ---


@pytest.mark.parametrize(
    ("respuesta_ta", "esperado"),
    [
        ("Pregunta abierta nueva.", "Pregunta abierta nueva."),
        (ErrorConsulta("error", "x"), "Copia vieja."),
    ],
)
async def test_el_cierre_trae_los_fundamentos_mas_recientes(tmp_path, respuesta_ta, esperado):
    (tmp_path / "fundamentos.md").write_text("Copia vieja.", encoding="utf-8")
    tablero = tablero_simulado(features=[feature_simulada()])
    _, hablar = await correr(
        agenda(documento(), cierre("2"), features=True, contexto=("features",)),
        {"ta": [respuesta_ta], "sm": ["Antes.", "Listo."]},
        tablero=tablero,
        al_documento=Documentos(),
        datos_contexto=crear_lector(("features",), tablero, tmp_path),
    )
    assert f"## Fundamentos técnicos\n{esperado}" in textos(hablar, "sm")[-1]


async def test_el_cierre_sin_paso_documento_no_cambia():
    async def datos():
        return DatosContexto(features=[feature_simulada()], fundamentos="Copia.")

    _, hablar = await correr(
        agenda(paso("1", "Opinión", "exposicion", "ta"), cierre("2"), contexto=("features",)),
        {"ta": ["Una."], "sm": ["Listo."]},
        datos_contexto=datos,
    )
    assert "Fundamentos técnicos\n" not in textos(hablar, "sm")[-1]
