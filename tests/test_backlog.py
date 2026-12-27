"""El backlog de una cadena se reconstruye desde sus actas (spec 011, historia 1)."""

import ast
from pathlib import Path

import actas_sinteticas as s

from ceremonia.backlog import reconstruir_backlog

RAIZ_REPO = Path(__file__).resolve().parent.parent


def reconstruir(tmp_path, *eslabones):
    s.escribir_cadena(tmp_path, list(eslabones))
    return reconstruir_backlog(tmp_path / "actas" / s.ID)


def escritura(numero, ceremonia="story-writing"):
    """El id de la corrida del eslabón `numero`, para que las entradas digan dónde se hicieron."""
    return s.id_de_corrida(numero, ceremonia)


def crear(id, story, titulo, ceremonia):
    campos = {
        "feature": (None, "F-1"),
        "titulo": (None, titulo),
        "descripcion": (None, f"Como usuario, quiero {titulo.lower()}."),
        "estado": (None, "Draft"),
    }
    return s.cambio("crear_story", story, "po", campos, id=id, ceremonia=ceremonia)


def titulo(id, story, antes, despues, ceremonia):
    campos = {"titulo": (antes, despues)}
    return s.cambio("editar_story", story, "po", campos, id=id, ceremonia=ceremonia)


def estado(id, story, antes, despues, ceremonia, resultado="aceptado"):
    campos = {"estado": (antes, despues)}
    return s.cambio(
        "cambiar_estado", story, "po", campos, id=id, ceremonia=ceremonia, resultado=resultado
    )


# --- orden: por id del historial, entre todas las corridas (FR-001) ---


def entradas_de_una_cadena(ceremonia):
    return [
        crear(1, "US-1", "Crear tarea", ceremonia),
        titulo(2, "US-1", "Crear tarea", "Crear tarea con vencimiento", ceremonia),
        titulo(3, "US-1", "Crear tarea con vencimiento", "Crear tarea con fecha", ceremonia),
        estado(4, "US-1", "Draft", "Prioritized", ceremonia),
    ]


def test_una_cadena_cortada_y_continuada_da_lo_mismo_que_una_sin_cortes(tmp_path):
    corrida = escritura(1)
    sin_cortes = reconstruir(
        tmp_path / "a",
        s.eslabon("fundamentos"),
        s.eslabon("story-writing", cambios=entradas_de_una_cadena(corrida)),
    )
    todas = entradas_de_una_cadena(corrida)
    cortada = reconstruir(
        tmp_path / "b",
        s.eslabon("fundamentos"),
        s.eslabon("story-writing", previas=[{"cambios": todas[:2]}], cambios=todas[2:]),
    )
    assert cortada.stories == sin_cortes.stories
    assert cortada.stories["US-1"].titulo == "Crear tarea con fecha"
    assert cortada.stories["US-1"].estado == "Prioritized"


def test_se_aplica_por_id_aunque_el_acta_las_traiga_en_otro_orden(tmp_path):
    corrida = escritura(0)
    entradas = [
        titulo(3, "US-1", "B", "C", corrida),
        crear(1, "US-1", "A", corrida),
        titulo(2, "US-1", "A", "B", corrida),
    ]
    backlog = reconstruir(tmp_path, s.eslabon("story-writing", cambios=entradas))
    assert backlog.stories["US-1"].titulo == "C"


def test_una_entrada_repetida_con_el_mismo_id_vale_una_vez(tmp_path):
    corrida = escritura(0)
    crear_ = crear(1, "US-1", "A", corrida)
    registro = s.cambio(
        "crear_registro",
        "US-1",
        "ta",
        {
            "registro R-1": (
                None,
                {"tipo": "riesgo", "descripcion": "x", "responsable": "ta", "estado": "abierto"},
            )
        },
        id=2,
        ceremonia=corrida,
    )
    backlog = reconstruir(
        tmp_path,
        s.eslabon(
            "story-writing", previas=[{"cambios": [crear_, registro]}], cambios=[crear_, registro]
        ),
    )
    assert backlog.aceptados == 2
    assert list(backlog.stories["US-1"].registros) == ["R-1"]


# --- qué se aplica (FR-001) ---


def historia_completa(corrida_sw, corrida_ref, corrida_pl):
    dor = {"cumplido": True, "motivo": "Está claro.", "agente": "qe", "rol": "QE"}
    registro = {
        "tipo": "dependencia",
        "descripcion": "Depende de US-2.",
        "responsable": "ta",
        "estado": "abierto",
    }
    sprint = {
        "nombre": (None, "Sprint 1"),
        "inicio": (None, "2026-12-06"),
        "fin": (None, "2026-12-19"),
        "capacity": (None, 24),
    }
    return [
        crear(1, "US-1", "Crear tarea", corrida_sw),
        s.cambio(
            "editar_story",
            "US-1",
            "po",
            {
                "criterios_aceptacion": (None, "Dado A\nCuando B\nEntonces C"),
                "tipo": (None, "Business"),
                "informacion_sensible": (0, 1),
                "prioridad": (None, 2),
            },
            id=2,
            ceremonia=corrida_ref,
        ),
        s.cambio(
            "estimar_story",
            "US-1",
            "dev-ana",
            {"story_points": (None, 5), "riesgo": (None, 3)},
            id=3,
            ceremonia=corrida_ref,
        ),
        s.cambio(
            "registrar_dor",
            "US-1",
            "qe",
            {"dor criterio 5": (None, dor)},
            id=4,
            ceremonia=corrida_ref,
        ),
        s.cambio(
            "crear_registro",
            "US-1",
            "ta",
            {"registro R-1": (None, registro)},
            id=5,
            ceremonia=corrida_ref,
        ),
        estado(6, "US-1", "Draft", "Ready", corrida_ref),
        s.cambio("crear_sprint", "S-1", "sm", sprint, id=7, ceremonia=corrida_pl),
        s.cambio(
            "editar_sprint",
            "S-1",
            "sm",
            {"sprint_goal": (None, "Entregar la lista")},
            id=8,
            ceremonia=corrida_pl,
        ),
        s.cambio(
            "asignar_sprint",
            "US-1",
            "dev-ana",
            {"sprint": (None, "S-1")},
            id=9,
            ceremonia=corrida_pl,
        ),
        estado(10, "US-1", "Ready", "Committed", corrida_pl),
        s.cambio(
            "editar_story",
            "US-1",
            "po",
            {"excepcion_dor": (0, 1), "motivo_excepcion_dor": (None, "Se aclara en el sprint.")},
            id=11,
            ceremonia=corrida_pl,
        ),
    ]


def armar_historia(tmp_path):
    entradas = historia_completa(escritura(0), escritura(1, "refinement"), escritura(2, "planning"))
    return reconstruir(
        tmp_path,
        s.eslabon("story-writing", cambios=entradas[:1]),
        s.eslabon("refinement", cambios=entradas[1:6]),
        s.eslabon("planning", cambios=entradas[6:]),
    )


def test_se_aplican_los_cambios_de_la_story(tmp_path):
    story = armar_historia(tmp_path).stories["US-1"]
    assert (story.titulo, story.feature) == ("Crear tarea", "F-1")
    assert story.criterios_aceptacion == "Dado A\nCuando B\nEntonces C"
    assert (story.tipo, story.prioridad, story.story_points, story.riesgo) == ("Business", 2, 5, 3)
    assert (story.estado, story.sprint) == ("Committed", "S-1")
    assert story.informacion_sensible in (1, True)
    assert story.excepcion_dor in (1, True)
    assert story.motivo_excepcion_dor == "Se aclara en el sprint."


def test_se_guardan_el_dor_y_los_registros(tmp_path):
    story = armar_historia(tmp_path).stories["US-1"]
    assert story.dor[5] == {"cumplido": True, "motivo": "Está claro.", "agente": "qe", "rol": "QE"}
    assert story.registros["R-1"]["tipo"] == "dependencia"
    assert story.registros["R-1"]["descripcion"] == "Depende de US-2."


def test_se_reemplaza_un_registro_y_el_ultimo_dor_de_un_criterio(tmp_path):
    corrida = escritura(0)
    primero = {"tipo": "riesgo", "descripcion": "x", "responsable": "ta", "estado": "abierto"}
    cerrado = {**primero, "estado": "cerrado"}
    no = {"cumplido": False, "motivo": "Falta.", "agente": "qe", "rol": "QE"}
    si = {"cumplido": True, "motivo": "Ya está.", "agente": "qe", "rol": "QE"}
    entradas = [
        crear(1, "US-1", "A", corrida),
        s.cambio(
            "crear_registro",
            "US-1",
            "ta",
            {"registro R-1": (None, primero)},
            id=2,
            ceremonia=corrida,
        ),
        s.cambio(
            "crear_registro",
            "US-1",
            "ta",
            {"registro R-1": (primero, cerrado)},
            id=3,
            ceremonia=corrida,
        ),
        s.cambio(
            "registrar_dor", "US-1", "qe", {"dor criterio 3": (None, no)}, id=4, ceremonia=corrida
        ),
        s.cambio(
            "registrar_dor", "US-1", "qe", {"dor criterio 3": (no, si)}, id=5, ceremonia=corrida
        ),
    ]
    story = reconstruir(tmp_path, s.eslabon("story-writing", cambios=entradas)).stories["US-1"]
    assert story.registros["R-1"]["estado"] == "cerrado"
    assert story.dor[3]["cumplido"] is True


def test_se_arma_el_sprint(tmp_path):
    backlog = armar_historia(tmp_path)
    sprint = backlog.sprints["S-1"]
    assert (sprint.nombre, sprint.inicio, sprint.fin, sprint.capacity) == (
        "Sprint 1",
        "2026-12-06",
        "2026-12-19",
        24,
    )
    assert sprint.sprint_goal == "Entregar la lista"
    assert backlog.comprometido("S-1") == 5


# --- rechazos y lo que no se reconoce (FR-003) ---


def test_un_rechazo_no_cambia_nada_y_se_cuenta_por_story(tmp_path):
    corrida = escritura(0)
    entradas = [
        crear(1, "US-1", "A", corrida),
        estado(2, "US-1", "Draft", "Done", corrida, resultado="rechazado"),
        estado(3, "US-1", "Draft", "Done", corrida, resultado="rechazado"),
        s.cambio(
            "crear_sprint",
            "S-1",
            "sm",
            {"nombre": (None, "x")},
            id=4,
            ceremonia=corrida,
            resultado="rechazado",
        ),
    ]
    backlog = reconstruir(tmp_path, s.eslabon("story-writing", cambios=entradas))
    assert backlog.stories["US-1"].estado == "Draft"
    assert backlog.stories["US-1"].rechazos == 2
    assert backlog.rechazos_sin_story == 1
    assert backlog.sprints == {}
    assert backlog.rechazados == 3


def test_un_campo_desconocido_no_se_aplica_y_se_cuenta(tmp_path):
    corrida = escritura(0)
    entradas = [
        crear(1, "US-1", "A", corrida),
        s.cambio(
            "editar_story",
            "US-1",
            "po",
            {"campo_nuevo": (None, "x"), "titulo": ("A", "B")},
            id=2,
            ceremonia=corrida,
        ),
    ]
    backlog = reconstruir(tmp_path, s.eslabon("story-writing", cambios=entradas))
    assert backlog.stories["US-1"].titulo == "B"
    assert backlog.no_mostrados == 1


# --- de dónde viene cada story (FR-005) ---


def test_creada_en_y_lista_en_dicen_el_eslabon(tmp_path):
    cortas = [
        s.eslabon("story-writing", cambios=[crear(1, "US-1", "A", escritura(0))]),
        s.eslabon(
            "refinement",
            cambios=[
                estado(2, "US-1", "Draft", "Ready", escritura(1, "refinement")),
                estado(3, "US-1", "Ready", "Refining", escritura(1, "refinement")),
                estado(4, "US-1", "Refining", "Ready", escritura(1, "refinement")),
            ],
        ),
        s.eslabon("story-writing", vuelta=2),
    ]
    story = reconstruir(tmp_path, *cortas).stories["US-1"]
    assert story.creada_en == "Story Writing #1"
    assert story.lista_en == "Backlog Refinement"


def test_una_story_sin_su_creacion_va_a_sin_creacion(tmp_path):
    corrida = escritura(0)
    entradas = [titulo(1, "US-7", "A", "B", corrida)]
    backlog = reconstruir(tmp_path, s.eslabon("story-writing", cambios=entradas))
    assert backlog.sin_creacion == ["US-7"]
    assert backlog.stories["US-7"].titulo == "B"
    assert backlog.stories["US-7"].descripcion is None
    assert backlog.stories["US-7"].creada_en is None


# --- lo que falta (FR-004) ---


def test_un_acta_ilegible_o_ausente_se_informa_y_el_resto_se_reconstruye(tmp_path):
    for danada in ("ilegible", "ausente"):
        raiz = tmp_path / danada
        backlog = reconstruir(
            raiz,
            s.eslabon("story-writing", cambios=[crear(1, "US-1", "A", escritura(0))]),
            s.eslabon(
                "refinement",
                danada=danada,
                cambios=[estado(2, "US-1", "Draft", "Ready", escritura(1, "refinement"))],
            ),
        )
        assert [numero for numero, _, _ in backlog.faltan] == [1]
        assert backlog.faltan[0][2] == escritura(1, "refinement")
        assert (
            backlog.stories["US-1"].estado == "Draft"
        )  # lo que no está en las actas no se inventa


def test_una_cadena_sin_stories_ni_sprint_da_un_backlog_vacio(tmp_path):
    backlog = reconstruir(tmp_path, s.eslabon("fundamentos"), s.eslabon("story-writing"))
    assert backlog.stories == {} and backlog.sprints == {}
    assert backlog.faltan == [] and backlog.sin_creacion == []
    assert backlog.estado == "terminada"


# --- sin tablero y sin modelo (FR-002) ---


def test_el_modulo_no_importa_el_tablero_ni_el_modelo():
    arbol = ast.parse((RAIZ_REPO / "ceremonia" / "backlog.py").read_text(encoding="utf-8"))
    importados = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            importados |= {a.name for a in nodo.names}
        elif isinstance(nodo, ast.ImportFrom) and nodo.module:
            importados.add(nodo.module)
    prohibidos = ("tablero", "agente", "httpx", "mcp", "a2a", "sqlite3", "socket")
    assert not [m for m in importados if m.split(".")[0] in prohibidos], importados
