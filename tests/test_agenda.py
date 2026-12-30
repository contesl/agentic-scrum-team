"""Agenda de una ceremonia: carga y validación (US2, FR-006 a FR-009, contracts/agenda.md)."""

import ast
import copy
from pathlib import Path

import pytest
from conftest import escribir_agenda

from agente.entorno import ErrorConfiguracion
from ceremonia.agenda import cargar_agenda, listar_ceremonias, para_vuelta
from tablero.configuracion import cargar_equipo
from tablero.reglas import DUENOS_DOR

RAIZ_REPO = Path(__file__).resolve().parent.parent

AGENDA = {
    "nombre": "prueba",
    "objetivo": "Objetivo de prueba.",
    "facilitador": "sm",
    "participantes": ["po", "sm", "qe", "dev-ana"],
    "criterio_entrada": {"estados": ["Prioritized", "Refining"]},
    "criterio_salida": "Salida de prueba.",
    "max_turnos": 20,
    "max_stories": 2,
    "pasos": [
        {
            "nombre": "Presentación",
            "tipo": "exposicion",
            "responsable": "po",
            "se_espera": "Presentar.",
        },
        {
            "nombre": "Ajuste",
            "tipo": "discusion",
            "responsable": "po",
            "participantes": ["po", "qe", "dev-ana"],
            "se_espera": "Ajustar.",
            "max_vueltas": 2,
        },
        {
            "nombre": "Por story",
            "tipo": "por_story",
            "responsable": "sm",
            "max_turnos": 8,
            "pasos": [
                {
                    "nombre": "Estimación",
                    "tipo": "ronda_independiente",
                    "responsable": "sm",
                    "participantes": ["dev-ana", "qe"],
                    "se_espera": "Estimar.",
                    "estimacion": True,
                },
                {
                    "nombre": "Ready",
                    "tipo": "exposicion",
                    "responsable": "sm",
                    "se_espera": "Pasarla a Ready.",
                },
            ],
        },
        {"nombre": "Cierre", "tipo": "cierre", "responsable": "sm", "se_espera": "Resumir."},
    ],
}


def cargar(raiz, datos=None, nombre="prueba"):
    if datos is not None:
        escribir_agenda(raiz, nombre, datos)
    return cargar_agenda(raiz, nombre, cargar_equipo(raiz / "config" / "equipo.yaml"))


def problemas(raiz, datos, nombre="prueba"):
    with pytest.raises(ErrorConfiguracion) as error:
        cargar(raiz, datos, nombre)
    return error.value.problemas


def con(cambio):
    datos = copy.deepcopy(AGENDA)
    cambio(datos)
    return datos


# --- agenda válida (T009) ---


def test_agenda_valida_con_los_cinco_tipos(proyecto):
    agenda = cargar(proyecto, AGENDA)
    assert agenda.nombre == "prueba"
    assert agenda.objetivo == "Objetivo de prueba."
    assert agenda.facilitador == "sm"
    assert agenda.participantes == ("po", "sm", "qe", "dev-ana")
    assert agenda.criterio_entrada.estados == ("Prioritized", "Refining")
    assert agenda.criterio_salida == "Salida de prueba."
    assert (agenda.max_turnos, agenda.max_stories) == (20, 2)
    assert [p.tipo for p in agenda.pasos] == ["exposicion", "discusion", "por_story", "cierre"]
    presentacion, ajuste, por_story, cierre = agenda.pasos
    assert presentacion.participantes == ("po",)
    assert cierre.participantes == ("sm",)
    assert ajuste.participantes == ("po", "qe", "dev-ana")
    assert ajuste.max_vueltas == 2
    assert por_story.max_turnos == 8
    estimacion, ready = por_story.pasos
    assert estimacion.estimacion is True
    assert ready.estimacion is False
    assert [p.numero for p in agenda.pasos] == ["1", "2", "3", "4"]
    assert [p.numero for p in por_story.pasos] == ["3.1", "3.2"]


def test_cambiar_el_texto_no_requiere_codigo(proyecto):
    cargar(proyecto, AGENDA)
    datos = con(lambda d: d["pasos"][0].update(se_espera="Texto nuevo."))
    assert cargar(proyecto, datos).pasos[0].se_espera == "Texto nuevo."


def test_listar_ceremonias(proyecto):
    escribir_agenda(proyecto, "zeta", AGENDA)
    escribir_agenda(proyecto, "alfa", AGENDA)
    (proyecto / "ceremonias" / ".gitkeep").write_text("", encoding="utf-8")
    ceremonias = listar_ceremonias(proyecto)
    assert ceremonias == sorted(ceremonias)
    assert {"alfa", "prueba", "zeta"} <= set(ceremonias)


def test_sin_carpeta_de_ceremonias(tmp_path):
    assert listar_ceremonias(tmp_path) == []


# --- errores (T010) ---


def test_ceremonia_inexistente_lista_las_disponibles(proyecto):
    disponibles = ", ".join(listar_ceremonias(proyecto))
    assert "prueba" in disponibles
    assert problemas(proyecto, None, "retro") == [
        f"La ceremonia 'retro' no existe. Ceremonias disponibles: {disponibles}."
    ]


def test_yaml_mal_formado(proyecto):
    (proyecto / "ceremonias" / "prueba.yaml").write_text("pasos: [\n", encoding="utf-8")
    [problema] = problemas(proyecto, None)
    assert problema.startswith("El archivo ceremonias/prueba.yaml está mal formado:")


def test_agenda_vacia(proyecto):
    (proyecto / "ceremonias" / "prueba.yaml").write_text("", encoding="utf-8")
    [problema] = problemas(proyecto, None)
    assert "ceremonias/prueba.yaml" in problema


R = "ceremonias/prueba.yaml"


@pytest.mark.parametrize(
    "cambio, esperado",
    [
        (lambda d: d.pop("objetivo"), f"{R}: falta 'objetivo'."),
        (lambda d: d.pop("participantes"), f"{R}: falta 'participantes'."),
        (lambda d: d.pop("facilitador"), f"{R}: falta 'facilitador'."),
        (lambda d: d.pop("criterio_entrada"), f"{R}: falta 'criterio_entrada'."),
        (lambda d: d.pop("criterio_salida"), f"{R}: falta 'criterio_salida'."),
        (lambda d: d.pop("max_turnos"), f"{R}: falta 'max_turnos'."),
        (lambda d: d.pop("pasos"), f"{R}: falta 'pasos'."),
        (lambda d: d.update(nombre="otra"), f"{R}: 'nombre' tiene que ser 'prueba'."),
        (lambda d: d.update(nombre="Prueba"), f"{R}: 'nombre' tiene que ser 'prueba'."),
        (
            lambda d: d["participantes"].append("pm"),
            f"{R}: 'pm' no es un agente de config/equipo.yaml.",
        ),
        (
            lambda d: d["participantes"].append("po"),
            f"{R}: 'po' está repetido en 'participantes'.",
        ),
        (
            lambda d: d.update(facilitador="ta"),
            f"{R}: el 'facilitador' 'ta' no está en los participantes de la ceremonia.",
        ),
        (
            lambda d: d["pasos"][1].update(tipo="debate"),
            f"{R}, paso 2 (\"Ajuste\"): tipo 'debate' desconocido. Tipos válidos: exposicion, "
            "discusion, ronda_independiente, por_story, cierre, documento, pull, propuestas.",
        ),
        (
            lambda d: d["pasos"][0].update(responsable="pm"),
            f"{R}, paso 1 (\"Presentación\"): 'pm' no es un agente de config/equipo.yaml.",
        ),
        (
            lambda d: d["pasos"][1]["participantes"].append("ta"),
            f"{R}, paso 2 (\"Ajuste\"): 'ta' no está en los participantes de la ceremonia.",
        ),
        (
            lambda d: d["pasos"][1]["participantes"].append("qe"),
            f"{R}, paso 2 (\"Ajuste\"): 'qe' está repetido en 'participantes'.",
        ),
        (
            lambda d: d["pasos"][1].pop("participantes"),
            f"{R}, paso 2 (\"Ajuste\"): falta 'participantes'.",
        ),
        (
            lambda d: d["pasos"][0].update(participantes=["po", "sm"]),
            f"{R}, paso 1 (\"Presentación\"): un paso exposicion no lleva 'participantes' "
            "(participa solo el responsable).",
        ),
        (lambda d: d["pasos"][1].pop("nombre"), f"{R}, paso 2 (sin nombre): falta 'nombre'."),
        (
            lambda d: d["pasos"][1].pop("se_espera"),
            f"{R}, paso 2 (\"Ajuste\"): falta 'se_espera'.",
        ),
        (
            lambda d: d["pasos"][1].update(nombre="Presentación"),
            f'{R}, paso 2 ("Presentación"): el nombre de paso "Presentación" está repetido.',
        ),
        (
            lambda d: d["pasos"][0].update(max_vueltas=1),
            f"{R}, paso 1 (\"Presentación\"): 'max_vueltas' solo va en un paso discusion.",
        ),
        (
            lambda d: d["pasos"][1].update(max_vueltas=0),
            f"{R}, paso 2 (\"Ajuste\"): 'max_vueltas' tiene que ser un número entero, 1 o más.",
        ),
        (
            lambda d: d["pasos"][1].pop("max_vueltas"),
            f"{R}, paso 2 (\"Ajuste\"): falta 'max_vueltas'.",
        ),
        (
            lambda d: d["pasos"][1].update(estimacion=True),
            f"{R}, paso 2 (\"Ajuste\"): 'estimacion' solo va en un paso ronda_independiente.",
        ),
        (
            lambda d: d.update(max_turnos=1),
            f"{R}: 'max_turnos' tiene que ser un número entero, 2 o más.",
        ),
        (
            lambda d: d.update(max_turnos=True),
            f"{R}: 'max_turnos' tiene que ser un número entero, 2 o más.",
        ),
        (
            lambda d: d.pop("max_stories"),
            f"{R}: falta 'max_stories' (la agenda tiene un paso por_story).",
        ),
        (
            lambda d: d.update(max_stories=0),
            f"{R}: 'max_stories' tiene que ser un número entero, 1 o más.",
        ),
        (
            lambda d: d["pasos"][2].update(pasos=[]),
            f'{R}, paso 3 ("Por story"): un paso por_story necesita al menos un paso adentro.',
        ),
        (
            lambda d: d["pasos"][2].pop("max_turnos"),
            f"{R}, paso 3 (\"Por story\"): falta 'max_turnos'.",
        ),
        (
            lambda d: d["pasos"][2]["pasos"].append(copy.deepcopy(d["pasos"][2])),
            f'{R}, paso 3.3 ("Por story"): no puede haber un por_story dentro de otro.',
        ),
        (
            lambda d: d["pasos"][2]["pasos"].append(
                {"nombre": "Fin", "tipo": "cierre", "responsable": "sm", "se_espera": "x"}
            ),
            f'{R}, paso 3.3 ("Fin"): no puede haber un cierre dentro de un por_story.',
        ),
        (
            lambda d: d["pasos"].pop(),
            f"{R}: tiene que haber un único paso cierre y tiene que ser el último.",
        ),
        (
            lambda d: d["pasos"].insert(0, d["pasos"].pop()),
            f"{R}: tiene que haber un único paso cierre y tiene que ser el último.",
        ),
        (
            lambda d: d["pasos"][3].update(responsable="po"),
            f'{R}, paso 4 ("Cierre"): el responsable del cierre tiene que ser el facilitador '
            "('sm').",
        ),
        (
            lambda d: d["criterio_entrada"].update(estados=["Aprobada"]),
            f"{R}: 'criterio_entrada' tiene un estado inválido: Aprobada.",
        ),
        (
            lambda d: d.update(criterio_entrada={"estados": []}),
            f"{R}: falta 'criterio_entrada' con una lista de 'estados'.",
        ),
    ],
)
def test_errores_de_la_agenda(proyecto, cambio, esperado):
    assert esperado in problemas(proyecto, con(cambio))


def test_varios_problemas_juntos(proyecto):
    def cambio(datos):
        datos.pop("objetivo")
        datos["pasos"][1]["tipo"] = "debate"
        datos["pasos"][2]["pasos"][0]["participantes"].append("pm")

    encontrados = problemas(proyecto, con(cambio))
    assert len(encontrados) == 3
    assert f"{R}, paso 3.1 (\"Estimación\"): 'pm' no es un agente de config/equipo.yaml." in (
        encontrados
    )


def test_ceremonia_sin_por_story_no_necesita_max_stories(proyecto):
    def cambio(datos):
        datos.pop("max_stories")
        del datos["pasos"][2]

    assert cargar(proyecto, con(cambio)).max_stories is None


# --- independencia del tablero (T011) ---


def test_ceremonia_no_accede_al_almacen_del_tablero():
    """Principio I: el motor lee el tablero solo por MCP."""
    prohibidos = {"tablero.almacen", "tablero.almacen_sqlite", "tablero.servicio"}
    archivos = list((RAIZ_REPO / "ceremonia").glob("*.py"))
    assert archivos
    for ruta in archivos:
        for nodo in ast.walk(ast.parse(ruta.read_text(encoding="utf-8"))):
            if isinstance(nodo, ast.Import):
                modulos = [alias.name for alias in nodo.names]
            elif isinstance(nodo, ast.ImportFrom) and nodo.module == "tablero":
                modulos = [f"tablero.{alias.name}" for alias in nodo.names]
            elif isinstance(nodo, ast.ImportFrom):
                modulos = [nodo.module or ""]
            else:
                continue
            for modulo in modulos:
                assert modulo not in prohibidos, f"{ruta} importa {modulo}"


def test_el_facilitador_tiene_que_facilitar_la_ceremonia(proyecto):
    def cambio(datos):
        datos["facilitador"] = "po"
        datos["pasos"][-1]["responsable"] = "po"

    assert (
        f"{R}: 'facilitador' es 'po', pero roles/po/agente.yaml no tiene 'facilita: [prueba]'."
        in problemas(proyecto, con(cambio))
    )


# --- agenda real del Refinement (US6, T032) ---

# Tabla de contracts/agenda.md, escrita a mano: (número, nombre, tipo, responsable,
# participantes, límite).
REFINEMENT = [
    ("1", "Preguntas con dueño", "discusion", "sm", ("sm", "po", "ta"), 1),
    ("2", "Registrar respuestas", "documento", "ta", ("ta",), None),
    ("3", "Presentación de candidatas", "exposicion", "po", ("po",), None),
    (
        "4",
        "Ajuste de candidatas",
        "discusion",
        "po",
        ("po", "ta", "qe", "dev-ana", "dev-bruno"),
        2,
    ),
    ("5", "Refinamiento por story", "por_story", "sm", (), 40),
    ("5.1", "Aclaración", "discusion", "po", ("po", "dev-ana", "dev-bruno", "qe", "ta"), 2),
    (
        "5.2",
        "Estimación (planning poker)",
        "ronda_independiente",
        "sm",
        ("dev-ana", "dev-bruno", "qe", "ta"),
        None,
    ),
    (
        "5.3",
        "Dependencias, riesgos y action items",
        "discusion",
        "ta",
        ("ta", "dev-ana", "dev-bruno", "qe", "po"),
        1,
    ),
    ("5.4", "Revisión del DoR", "discusion", "sm", ("dev-ana", "dev-bruno"), 1),
    ("5.5", "Criterio 9 y criterios del PO (DoR)", "discusion", "po", ("po", "dev-ana"), 1),
    (
        "5.6",
        "Registro del DoR",
        "discusion",
        "sm",
        ("qe", "ta", "dev-ana", "dev-bruno", "sm"),
        1,
    ),
    ("5.7", "Ready", "exposicion", "sm", ("sm",), None),
    ("6", "Actualizar fundamentos", "documento", "ta", ("ta",), None),
    ("7", "Cierre", "cierre", "sm", ("sm",), None),
]


def agenda_real():
    return cargar_agenda(RAIZ_REPO, "refinement", cargar_equipo(RAIZ_REPO / "config/equipo.yaml"))


def test_agenda_real_del_refinement():
    agenda = agenda_real()
    assert agenda.participantes == ("po", "sm", "ta", "qe", "dev-ana", "dev-bruno")
    assert agenda.facilitador == "sm"
    assert agenda.criterio_entrada.estados == ("Prioritized", "Refining")
    assert (agenda.max_turnos, agenda.max_stories) == (60, 3)
    pasos = [p for paso in agenda.pasos for p in (paso, *paso.pasos)]
    leidos = [
        (
            p.numero,
            p.nombre,
            p.tipo,
            p.responsable,
            p.participantes,
            p.max_vueltas or p.max_turnos,
        )
        for p in pasos
    ]
    assert leidos == REFINEMENT
    [estimacion] = [p for p in pasos if p.tipo == "ronda_independiente"]
    assert estimacion.estimacion is True


def paso_real(nombre):
    pasos = [p for paso in agenda_real().pasos for p in (paso, *paso.pasos)]
    [paso] = [p for p in pasos if p.nombre == nombre]
    return " ".join(paso.se_espera.split())


def test_el_registro_del_dor_tiene_reparto_fijo():
    """Dueños exclusivos según el tablero; el reparto de los Devs es decisión del proceso."""
    texto = paso_real("Registro del DoR")
    exclusivos = {c: roles for c, roles in DUENOS_DOR.items() if len(roles) == 1}
    assert exclusivos == {5: {"QE"}, 7: {"TA"}, 8: {"QE"}, 10: {"SM"}}
    for fragmento in (
        "el QE los criterios 5 y 8",
        "el TA el 7",
        "Dev Ana el 1, 2, 3 y 9",
        "Dev Bruno el 4 y el 6",
        "el SM el 10",
        "ver_story",
        '"no cumplido"',
        "qué falta",
    ):
        assert fragmento in texto, fragmento


@pytest.mark.parametrize(
    ("nombre", "criterios"),
    [("Revisión del DoR", (4, 6)), ("Criterio 9 y criterios del PO (DoR)", (1, 2, 3, 9))],
)
def test_la_revision_se_habla_nombrando_cada_criterio_y_no_registra(nombre, criterios):
    texto = paso_real(nombre)
    for criterio in criterios:
        assert f"criterio {criterio}" in texto
    assert '"criterio n' in texto
    assert "no uses registrar_dor" in texto
    assert "ver_story" in texto


def test_las_instrucciones_del_dev_admiten_no_cumplido_y_piden_verificar():
    texto = (RAIZ_REPO / "roles" / "dev" / "instrucciones.md").read_text(encoding="utf-8")
    texto = " ".join(texto.split())
    assert '"No cumplido" es un resultado válido' in texto
    assert "qué falta" in texto and "ver_story" in texto


def test_la_agenda_real_no_menciona_el_producto():
    texto = (RAIZ_REPO / "ceremonias" / "refinement.yaml").read_text(encoding="utf-8").lower()
    for palabra in ("psicocms", "psicólog", "psicolog", "paciente"):
        assert palabra not in texto


# --- campos nuevos de la agenda (spec 004, contracts/agenda.md) ---

CONTEXTOS = (
    "features",
    "requerimientos",
    "fundamentos",
    "backlog",
    "dor_faltante",
    "compuerta",
    "sprint",
    "cerradas",
    "resumen",
    "metricas",
    "observaciones",
    "detalle",
    "archivos",
)


def test_criterio_de_entrada_por_features(proyecto):
    agenda = cargar(proyecto, con(lambda d: d.update(criterio_entrada={"features": True})))
    assert agenda.criterio_entrada.estados == ()
    assert agenda.criterio_entrada.features is True
    assert cargar(proyecto, AGENDA).criterio_entrada.features is False


@pytest.mark.parametrize(
    "criterio",
    [
        {"estados": ["Prioritized"], "features": True},
        {},
        {"features": False},
    ],
)
def test_criterio_de_entrada_estados_o_features(proyecto, criterio):
    esperado = f"{R}: 'criterio_entrada' lleva 'estados' o 'features: true', no los dos."
    assert esperado in problemas(proyecto, con(lambda d: d.update(criterio_entrada=criterio)))


def test_contexto_valido_en_orden(proyecto):
    agenda = cargar(proyecto, con(lambda d: d.update(contexto=list(CONTEXTOS[:4]))))
    assert agenda.contexto == CONTEXTOS[:4]
    assert cargar(proyecto, AGENDA).contexto == ()


def test_contexto_desconocido_o_repetido(proyecto):
    desconocido = problemas(proyecto, con(lambda d: d.update(contexto=["historia"])))
    assert (
        f"{R}: contexto desconocido 'historia'. Contextos válidos: {', '.join(CONTEXTOS)}."
        in desconocido
    )
    repetido = problemas(proyecto, con(lambda d: d.update(contexto=["features", "features"])))
    assert f"{R}: el contexto 'features' está repetido." in repetido


def test_titulo_opcional_y_no_vacio(proyecto):
    assert cargar(proyecto, AGENDA).titulo == "prueba"
    assert cargar(proyecto, con(lambda d: d.update(titulo="Una prueba"))).titulo == "Una prueba"
    assert f"{R}: 'titulo' tiene que ser un texto no vacío." in problemas(
        proyecto, con(lambda d: d.update(titulo="  "))
    )


def test_max_stories_nuevas_es_booleano(proyecto):
    assert cargar(proyecto, AGENDA).max_stories_nuevas is False
    assert cargar(proyecto, con(lambda d: d.update(max_stories_nuevas=True))).max_stories_nuevas
    assert f"{R}: 'max_stories_nuevas' tiene que ser true o false." in problemas(
        proyecto, con(lambda d: d.update(max_stories_nuevas="si"))
    )


def test_segunda_vuelta_se_valida_con_las_mismas_reglas(proyecto):
    datos = con(
        lambda d: d.update(
            segunda_vuelta={
                "criterio_entrada": {"estados": ["Refining"]},
                "contexto": ["features", "dor_faltante"],
            }
        )
    )
    agenda = cargar(proyecto, datos)
    assert agenda.segunda_vuelta.criterio_entrada.estados == ("Refining",)
    assert agenda.segunda_vuelta.contexto == ("features", "dor_faltante")
    assert cargar(proyecto, AGENDA).segunda_vuelta is None

    malos = con(
        lambda d: d.update(
            segunda_vuelta={
                "criterio_entrada": {"estados": ["Aprobada"]},
                "contexto": ["historia"],
            }
        )
    )
    encontrados = problemas(proyecto, malos)
    assert f"{R}: 'criterio_entrada' tiene un estado inválido: Aprobada." in encontrados
    assert any("contexto desconocido 'historia'" in p for p in encontrados)
    assert f"{R}: 'segunda_vuelta' lleva 'criterio_entrada' y/o 'contexto'." in problemas(
        proyecto, con(lambda d: d.update(segunda_vuelta={}))
    )


def test_para_vuelta_reemplaza_solo_en_la_vuelta_2(proyecto):
    datos = con(
        lambda d: d.update(
            contexto=["features"],
            segunda_vuelta={
                "criterio_entrada": {"estados": ["Refining"]},
                "contexto": ["features", "dor_faltante"],
            },
        )
    )
    agenda = cargar(proyecto, datos)
    assert para_vuelta(agenda, 1) == agenda
    segunda = para_vuelta(agenda, 2)
    assert segunda.criterio_entrada.estados == ("Refining",)
    assert segunda.contexto == ("features", "dor_faltante")
    assert segunda.pasos == agenda.pasos
    sin_segunda = cargar(proyecto, AGENDA)
    assert para_vuelta(sin_segunda, 2) == sin_segunda


def test_refinement_sigue_cargando_sin_cambios():
    equipo = cargar_equipo(RAIZ_REPO / "config" / "equipo.yaml")
    agenda = cargar_agenda(RAIZ_REPO, "refinement", equipo)
    assert agenda.criterio_entrada.estados == ("Prioritized", "Refining")


# --- tipos de paso documento y pull (spec 004) ---

DOCUMENTO = {
    "nombre": "Documento",
    "tipo": "documento",
    "responsable": "qe",
    "archivo": "fundamentos.md",
    "se_espera": "Escribí el documento.",
}
PULL = {
    "nombre": "Pull",
    "tipo": "pull",
    "responsable": "sm",
    "participantes": ["dev-ana", "qe"],
    "max_vueltas": 3,
    "se_espera": "Tomá stories.",
}


def con_pasos(*pasos, **cambios):
    def cambio(d):
        d["pasos"] = [*pasos, d["pasos"][-1]]
        d["contexto"] = ["compuerta", "sprint"] if any(p["tipo"] == "pull" for p in pasos) else []
        d.update(cambios)

    return con(cambio)


def test_paso_documento_valido(proyecto):
    agenda = cargar(proyecto, con_pasos(DOCUMENTO))
    paso = agenda.pasos[0]
    assert (paso.tipo, paso.archivo, paso.participantes) == ("documento", "fundamentos.md", ("qe",))


@pytest.mark.parametrize(
    ("cambio", "esperado"),
    [
        (lambda p: p.pop("archivo"), "falta 'archivo'."),
        (
            lambda p: p.update(archivo="a/b.md"),
            "'archivo' tiene que ser un nombre .md sin carpetas.",
        ),
        (
            lambda p: p.update(archivo="Notas.md"),
            "'archivo' tiene que ser un nombre .md sin carpetas.",
        ),
        (lambda p: p.update(archivo="notas.txt"), "'archivo' tiene que ser un nombre .md"),
        (lambda p: p.update(participantes=["qe"]), "no lleva 'participantes'"),
        (lambda p: p.update(max_vueltas=1), "'max_vueltas' solo va en un paso discusion."),
    ],
)
def test_errores_del_paso_documento(proyecto, cambio, esperado):
    paso = copy.deepcopy(DOCUMENTO)
    cambio(paso)
    assert any(esperado in p for p in problemas(proyecto, con_pasos(paso)))


def test_paso_pull_valido(proyecto):
    agenda = cargar(proyecto, con_pasos(PULL))
    paso = agenda.pasos[0]
    assert (paso.tipo, paso.participantes, paso.max_vueltas) == ("pull", ("dev-ana", "qe"), 3)
    assert agenda.contexto == ("compuerta", "sprint")


@pytest.mark.parametrize(
    ("cambio", "esperado"),
    [
        (
            lambda p: p.update(participantes=["dev-ana", "po"]),
            "'po' no es del Dev Team; en un paso pull participan TA, QE y Devs.",
        ),
        (lambda p: p.pop("participantes"), "falta 'participantes'."),
        (lambda p: p.pop("max_vueltas"), "falta 'max_vueltas'."),
        (
            lambda p: p.update(max_vueltas=0),
            "'max_vueltas' tiene que ser un número entero, 1 o más.",
        ),
        (lambda p: p.update(archivo="a.md"), "'archivo' solo va en un paso documento."),
    ],
)
def test_errores_del_paso_pull(proyecto, cambio, esperado):
    paso = copy.deepcopy(PULL)
    cambio(paso)
    assert any(esperado in p for p in problemas(proyecto, con_pasos(paso)))


def test_dos_pull_y_tipos_dentro_de_por_story(proyecto):
    otro = {**PULL, "nombre": "Otro pull"}
    assert f"{R}: solo puede haber un paso pull." in problemas(proyecto, con_pasos(PULL, otro))

    def meter(paso):
        def cambio(d):
            d["pasos"][2]["pasos"].append(paso)

        return con(cambio)

    for paso in (DOCUMENTO, PULL):
        encontrados = problemas(proyecto, meter(paso))
        esperado = f"no puede haber un paso {paso['tipo']} dentro de un por_story"
        assert any(esperado in p for p in encontrados)


def test_contexto_sprint_y_compuerta_van_con_pull(proyecto):
    for nombre in ("sprint", "compuerta"):
        encontrados = problemas(proyecto, con(lambda d, n=nombre: d.update(contexto=[n])))
        assert f"{R}: el contexto '{nombre}' necesita un paso pull." in encontrados
    sin_contexto = con_pasos(PULL, contexto=["features"])
    encontrados = problemas(proyecto, sin_contexto)
    assert f"{R}: un paso pull necesita los contextos 'compuerta' y 'sprint'." in encontrados


def test_contexto_cerradas_necesita_un_paso_por_story(proyecto):
    sin_por_story = con_pasos(DOCUMENTO, contexto=["cerradas"])
    assert f"{R}: el contexto 'cerradas' necesita un paso por_story." in problemas(
        proyecto, sin_por_story
    )
    cargar(proyecto, con(lambda d: d.update(contexto=["cerradas"])))  # con por_story, carga


# --- segunda_ronda_desde (spec 005, T026, contracts/agenda.md) ---


def test_segunda_ronda_desde_por_defecto_es_3(proyecto):
    assert cargar(proyecto, AGENDA).segunda_ronda_desde == 3


def test_segunda_ronda_desde_se_lee(proyecto):
    agenda = cargar(proyecto, con(lambda d: d.update(segunda_ronda_desde=1)))
    assert agenda.segunda_ronda_desde == 1


@pytest.mark.parametrize("invalido", [0, "uno", True])
def test_segunda_ronda_desde_tiene_que_ser_entero_1_o_mas(proyecto, invalido):
    encontrados = problemas(proyecto, con(lambda d: d.update(segunda_ronda_desde=invalido)))
    esperado = f"{R}: 'segunda_ronda_desde' tiene que ser un número entero, 1 o más."
    assert esperado in encontrados


def test_segunda_ronda_desde_necesita_un_paso_de_estimacion(proyecto):
    def sin_estimacion(d):
        d["pasos"][2]["pasos"][0]["estimacion"] = False
        d["segunda_ronda_desde"] = 1

    encontrados = problemas(proyecto, con(sin_estimacion))
    assert f"{R}: 'segunda_ronda_desde' necesita un paso de estimación." in encontrados


def test_agendas_reales_cargan_con_segunda_ronda_por_defecto():
    equipo = cargar_equipo(RAIZ_REPO / "config" / "equipo.yaml")
    for nombre in listar_ceremonias(RAIZ_REPO):
        if nombre == "refinement":
            continue
        assert cargar_agenda(RAIZ_REPO, nombre, equipo).segunda_ronda_desde == 3


def test_refinement_real_abre_la_segunda_ronda_desde_1_y_ve_las_cerradas():
    agenda = agenda_real()
    assert agenda.segunda_ronda_desde == 1
    assert "cerradas" in agenda.contexto


# --- spec 010: contextos de la retrospectiva y paso propuestas (T002) ---

ACCIONES = {
    "nombre": "Acciones",
    "tipo": "propuestas",
    "responsable": "sm",
    "se_espera": "Proponé.",
}


def con_acciones(cambio=lambda d: None):
    def aplicar(d):
        d["pasos"].insert(-1, copy.deepcopy(ACCIONES))
        d["max_propuestas"] = 3
        cambio(d)

    return con(aplicar)


def test_acepta_los_contextos_de_la_retrospectiva(proyecto):
    nombres = ["resumen", "metricas", "observaciones", "archivos"]
    agenda = cargar(proyecto, con(lambda d: d.update(contexto=nombres)))
    assert agenda.contexto == tuple(nombres)
    assert agenda.max_propuestas is None


def test_paso_propuestas_participa_solo_el_responsable(proyecto):
    agenda = cargar(proyecto, con_acciones())
    acciones = agenda.pasos[-2]
    assert (acciones.tipo, acciones.participantes) == ("propuestas", ("sm",))
    assert agenda.max_propuestas == 3


@pytest.mark.parametrize(
    ("cambio", "esperado"),
    [
        (
            lambda d: d["pasos"][-2].update(participantes=["po"]),
            "un paso propuestas no lleva 'participantes'",
        ),
        (lambda d: d["pasos"][-2].pop("se_espera"), "falta 'se_espera'"),
        (lambda d: d["pasos"][-2].pop("responsable"), "falta 'responsable'"),
        (
            lambda d: d["pasos"].insert(-1, {**ACCIONES, "nombre": "Más acciones"}),
            "solo puede haber un paso propuestas",
        ),
        (
            lambda d: d["pasos"][2]["pasos"].append(copy.deepcopy(ACCIONES)),
            "no puede haber un paso propuestas dentro de un por_story",
        ),
        (lambda d: d.pop("max_propuestas"), "falta 'max_propuestas'"),
        (
            lambda d: d.update(max_propuestas=0),
            "'max_propuestas' tiene que ser un número entero, 1 o más.",
        ),
        (
            lambda d: d.update(max_propuestas="tres"),
            "'max_propuestas' tiene que ser un número entero, 1 o más.",
        ),
    ],
)
def test_errores_del_paso_propuestas(proyecto, cambio, esperado):
    assert any(esperado in p for p in problemas(proyecto, con_acciones(cambio)))
