"""Servicio: riesgos, dependencias y action items (US7) y sprints (US8)."""

import pytest
from conftest import EQUIPO, historial, sembrar_feature, sembrar_sprint, sembrar_story

from tablero import servicio
from tablero.servicio import Rechazo

IDS_AGENTES = set(EQUIPO)
TIPOS = ("riesgo", "dependencia", "action item")


@pytest.fixture
def story(almacen):
    return sembrar_story(almacen, sembrar_feature(almacen), estado="Refining")


def crear_registro(almacen, identidad, story, tipo="riesgo", descripcion=None, responsable="QE"):
    descripcion = (
        "Puede faltar el acceso al entorno de pruebas." if descripcion is None else descripcion
    )
    return servicio.crear_registro(
        almacen, identidad, None, story, tipo, descripcion, responsable, IDS_AGENTES
    )


# --- US7: registros ---


def test_cada_rol_crea_cada_tipo_de_registro(almacen, story):
    """US7 escenario 1 (FR-024): queda abierto, vinculado y visible en la story."""
    ids = []
    for agente in ("po", "sm", "ta", "qe", "dev-ana"):
        for tipo in TIPOS:
            responsable = "QE" if tipo == "riesgo" else "dev-ana"
            resultado = crear_registro(
                almacen, EQUIPO[agente], story, tipo, responsable=responsable
            )
            registro = resultado["registro"]
            assert resultado["mensaje"] == f"Registro {registro['id']} ({tipo}) creado en US-1."
            assert registro["story"] == story
            assert registro["tipo"] == tipo
            assert registro["responsable"] == responsable
            assert registro["estado"] == "abierto"
            assert registro["cerrado"] is None
            ids.append(registro["id"])

    assert ids == [f"R-{n}" for n in range(1, 16)]
    detalle = servicio.ver_story(almacen, EQUIPO["sm"], None, story)
    assert [r["id"] for r in detalle["registros"]] == ids


@pytest.mark.parametrize("agente", ["po", "sm", "ta", "qe", "dev-bruno"])
def test_cualquier_rol_cierra_un_registro(almacen, story, agente):
    """US7 escenario 2 (FR-024): queda cerrado y el cierre está en el historial."""
    crear_registro(almacen, EQUIPO["sm"], story)

    resultado = servicio.cerrar_registro(almacen, EQUIPO[agente], None, "R-1")

    assert resultado["mensaje"] == "Registro R-1 cerrado."
    registro = almacen.obtener_registro("R-1")
    assert registro["estado"] == "cerrado"
    assert registro["cerrado"] is not None
    entrada = historial(almacen, story)[-1]
    assert entrada["accion"] == "cerrar_registro"
    assert entrada["agente"] == agente
    assert entrada["cambios"] == [
        {"campo": "registro R-1", "antes": "abierto", "despues": "cerrado"}
    ]


@pytest.mark.parametrize(
    ("campos", "mensaje"),
    [
        (
            {"tipo": ""},
            "Falta el tipo del registro. Valores válidos: riesgo, dependencia, action item.",
        ),
        (
            {"tipo": "bug"},
            "Tipo de registro inválido: bug. Valores válidos: riesgo, dependencia, action item.",
        ),
        ({"descripcion": "  "}, "Falta la descripción del registro."),
        (
            {"responsable": ""},
            "Falta el responsable del registro: un rol (PO, SM, TA, QE, Dev) o un agente del "
            "equipo.",
        ),
    ],
)
def test_registro_incompleto_o_invalido(almacen, story, dev_ana, campos, mensaje):
    """US7 escenario 3: dice qué falta o qué es inválido."""
    with pytest.raises(Rechazo) as error:
        crear_registro(almacen, dev_ana, story, **campos)

    assert str(error.value) == mensaje
    assert almacen.listar_registros(story) == []
    assert historial(almacen)[-1]["resultado"] == "rechazado"


def test_responsable_desconocido(almacen, story, sm):
    with pytest.raises(Rechazo) as error:
        crear_registro(almacen, sm, story, responsable="juan")

    assert str(error.value) == (
        "Responsable desconocido: juan. Tiene que ser un rol (PO, SM, TA, QE, Dev) o un agente "
        "del equipo (dev-ana, dev-bruno, po, qe, sm, ta)."
    )


def test_cerrar_registro_cerrado_o_inexistente(almacen, story, qe):
    crear_registro(almacen, qe, story)
    servicio.cerrar_registro(almacen, qe, None, "R-1")

    with pytest.raises(Rechazo, match=r"^El registro R-1 ya está cerrado\.$"):
        servicio.cerrar_registro(almacen, qe, None, "R-1")
    with pytest.raises(Rechazo, match=r"^No existe el registro R-9\.$"):
        servicio.cerrar_registro(almacen, qe, None, "R-9")

    assert [e["resultado"] for e in historial(almacen)[-2:]] == ["rechazado", "rechazado"]


def test_registro_en_story_inexistente(almacen, po):
    with pytest.raises(Rechazo, match=r"^No existe la story US-99\.$"):
        crear_registro(almacen, po, "US-99")


def test_historial_de_la_story_muestra_el_ciclo_del_registro(almacen, story, ta, dev_ana):
    """FR-027: creación y cierre quedan con R-n en los cambios."""
    crear_registro(almacen, ta, story, "dependencia", "Depende de la API de pagos.", "TA")
    servicio.cerrar_registro(almacen, dev_ana, None, "R-1")

    creacion, cierre = servicio.ver_historial(almacen, ta, None, story=story)

    assert creacion["accion"] == "crear_registro"
    assert creacion["elemento"] == "US-1"
    assert creacion["cambios"] == [
        {
            "campo": "registro R-1",
            "antes": None,
            "despues": {
                "tipo": "dependencia",
                "descripcion": "Depende de la API de pagos.",
                "responsable": "TA",
                "estado": "abierto",
            },
        }
    ]
    assert cierre["accion"] == "cerrar_registro"
    assert cierre["elemento"] == "US-1"


@pytest.mark.parametrize("estado", ["Done", "Dropped"])
def test_registros_en_stories_finales(almacen, sm, estado):
    """Un registro no es un campo de la story: se crea y se cierra en Done y Dropped."""
    story = sembrar_story(almacen, sembrar_feature(almacen), estado=estado)

    crear_registro(almacen, sm, story, "action item", "Revisar la lección aprendida.", "sm")
    servicio.cerrar_registro(almacen, sm, None, "R-1")

    assert almacen.obtener_registro("R-1")["estado"] == "cerrado"


# --- US8: sprints ---

SPRINT = {"nombre": "Sprint 1", "inicio": "2026-11-16", "fin": "2026-11-27", "capacity": 32}


def crear_sprint(almacen, identidad, **campos):
    return servicio.crear_sprint(almacen, identidad, None, **(SPRINT | campos))


def test_sm_crea_un_sprint(almacen, sm):
    """US8 escenario 1 (FR-025)."""
    sprint = crear_sprint(almacen, sm, sprint_goal="Reservar salas desde la web.")
    sin_goal = crear_sprint(almacen, sm, nombre="Sprint 2")

    assert sprint == {
        "id": "S-1",
        "nombre": "Sprint 1",
        "inicio": "2026-11-16",
        "fin": "2026-11-27",
        "capacity": 32,
        "sprint_goal": "Reservar salas desde la web.",
    }
    assert sin_goal["id"] == "S-2"
    assert sin_goal["sprint_goal"] is None
    assert almacen.obtener_sprint("S-1") == sprint
    entrada = historial(almacen)[0]
    assert (entrada["accion"], entrada["elemento"], entrada["rol"]) == ("crear_sprint", "S-1", "SM")
    assert {"campo": "capacity", "antes": None, "despues": 32} in entrada["cambios"]


def test_sm_edita_capacity_y_sprint_goal(almacen, sm):
    """US8 escenario 2 (FR-025)."""
    crear_sprint(almacen, sm)

    editado = servicio.editar_sprint(almacen, sm, None, "S-1", capacity=28, sprint_goal="Nuevo.")

    assert (editado["capacity"], editado["sprint_goal"]) == (28, "Nuevo.")
    entrada = historial(almacen)[-1]
    assert entrada["accion"] == "editar_sprint"
    assert entrada["elemento"] == "S-1"
    assert entrada["cambios"] == [
        {"campo": "capacity", "antes": 32, "despues": 28},
        {"campo": "sprint_goal", "antes": None, "despues": "Nuevo."},
    ]


@pytest.mark.parametrize("agente", ["po", "ta", "qe", "dev-ana"])
def test_solo_el_sm_crea_y_edita_sprints(almacen, sm, agente):
    """US8 escenario 2 (FR-025)."""
    identidad = EQUIPO[agente]
    crear_sprint(almacen, sm)

    with pytest.raises(Rechazo) as creacion:
        crear_sprint(almacen, identidad)
    with pytest.raises(Rechazo) as edicion:
        servicio.editar_sprint(almacen, identidad, None, "S-1", capacity=10)

    assert str(creacion.value) == f"Solo el SM puede crear sprints, y vos sos {identidad.rol}."
    assert str(edicion.value) == f"Solo el SM puede editar sprints, y vos sos {identidad.rol}."
    assert len(almacen.listar_sprints()) == 1
    assert almacen.obtener_sprint("S-1")["capacity"] == 32


def test_ver_sprint_compara_lo_comprometido_con_la_capacity(almacen, qe):
    """US8 escenario 3 (FR-026): las stories sin estimar suman 0."""
    feature = sembrar_feature(almacen)
    sprint = sembrar_sprint(almacen, capacity=20)
    sembrar_story(almacen, feature, estado="Committed", story_points=5, sprint=sprint)
    sembrar_story(almacen, feature, estado="Ready", story_points=8, sprint=sprint)
    sembrar_story(almacen, feature, estado="Refining", sprint=sprint)
    sembrar_story(almacen, feature, estado="Ready", story_points=13)

    vista = servicio.ver_sprint(almacen, qe, None, sprint)

    assert vista["id"] == "S-1"
    assert [s["id"] for s in vista["stories"]] == ["US-1", "US-2", "US-3"]
    assert (vista["comprometido"], vista["capacity"], vista["disponible"]) == (13, 20, 7)


def test_las_dropped_no_suman_a_lo_comprometido(almacen, qe):
    feature = sembrar_feature(almacen)
    sprint = sembrar_sprint(almacen, capacity=20)
    sembrar_story(almacen, feature, estado="Committed", story_points=5, sprint=sprint)
    sembrar_story(almacen, feature, estado="Dropped", story_points=8, sprint=sprint)

    vista = servicio.ver_sprint(almacen, qe, None, sprint)

    assert len(vista["stories"]) == 2
    assert vista["comprometido"] == 5


def test_superar_la_capacity_se_permite(almacen, dev_ana):
    """US8 escenario 4 (FR-026): disponible queda negativo."""
    feature = sembrar_feature(almacen)
    sprint = sembrar_sprint(almacen, capacity=10)
    sembrar_story(almacen, feature, estado="Committed", story_points=8, sprint=sprint)
    otra = sembrar_story(almacen, feature, estado="Refining", story_points=5)

    servicio.asignar_sprint(almacen, dev_ana, None, otra, sprint)

    vista = servicio.ver_sprint(almacen, dev_ana, None, sprint)
    assert (vista["comprometido"], vista["disponible"]) == (13, -3)


@pytest.mark.parametrize(
    ("campos", "mensaje"),
    [
        (
            {"inicio": "2026-11-27", "fin": "2026-11-16"},
            "La fecha de fin (2026-11-16) es anterior a la de inicio (2026-11-27).",
        ),
        (
            {"capacity": 0},
            "La capacity tiene que ser un número entero de story points mayor que 0, y vino 0.",
        ),
        (
            {"capacity": -5},
            "La capacity tiene que ser un número entero de story points mayor que 0, y vino -5.",
        ),
        (
            {"inicio": "16/11/2026"},
            "Fecha de inicio inválida: 16/11/2026. Usá el formato AAAA-MM-DD.",
        ),
        ({"fin": "2026-02-30"}, "Fecha de fin inválida: 2026-02-30. Usá el formato AAAA-MM-DD."),
        ({"nombre": "  "}, "Falta el nombre del sprint."),
    ],
)
def test_sprint_invalido(almacen, sm, campos, mensaje):
    """US8 escenario 5."""
    with pytest.raises(Rechazo) as error:
        crear_sprint(almacen, sm, **campos)

    assert str(error.value) == mensaje
    assert almacen.listar_sprints() == []
    assert historial(almacen)[-1]["resultado"] == "rechazado"


@pytest.mark.parametrize(
    ("campos", "inicio"),
    [
        ({}, "No se indicó qué cambiar del sprint"),
        ({"capacity": 0}, "La capacity tiene que ser"),
        ({"capacity": -1}, "La capacity tiene que ser"),
    ],
)
def test_editar_sprint_invalido(almacen, sm, campos, inicio):
    crear_sprint(almacen, sm)

    with pytest.raises(Rechazo) as error:
        servicio.editar_sprint(almacen, sm, None, "S-1", **campos)

    assert str(error.value).startswith(inicio)
    assert almacen.obtener_sprint("S-1")["capacity"] == 32


def test_sprint_inexistente(almacen, sm):
    with pytest.raises(Rechazo, match=r"^No existe el sprint S-99\.$"):
        servicio.ver_sprint(almacen, sm, None, "S-99")
    with pytest.raises(Rechazo, match=r"^No existe el sprint S-99\.$"):
        servicio.editar_sprint(almacen, sm, None, "S-99", capacity=10)

    assert [e["accion"] for e in historial(almacen)] == ["ver_sprint", "editar_sprint"]


def test_listar_sprints(almacen, sm, dev_bruno):
    crear_sprint(almacen, sm)
    crear_sprint(almacen, sm, nombre="Sprint 2")

    assert [s["id"] for s in servicio.listar_sprints(almacen, dev_bruno, None)] == ["S-1", "S-2"]
