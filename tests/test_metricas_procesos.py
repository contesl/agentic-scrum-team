"""Métricas M4 a M7: duplicados, contexto, segunda ronda y fundamentos (FR-006 a FR-009)."""

import json
from pathlib import Path

import actas_sinteticas as s
import pytest

from validacion.lector import leer_cadena
from validacion.metricas import m4, m4b, m5, m6, m7, m8, similitud


def cadena_con(tmp_path, *eslabones, fundamentos=None):
    s.escribir_cadena(tmp_path, list(eslabones), fundamentos=fundamentos)
    return leer_cadena(tmp_path, s.ID)


# --- M4: registros duplicados ---


def test_similitud_es_jaccard_sobre_palabras_sin_acentos():
    assert similitud("La lista tarda en cargar", "la LISTA tarda en cargar") == 1.0
    assert similitud("Lista de tareas", "Base de datos") == 0.0
    assert 0.0 < similitud("lista muchas tareas cargar", "lista pocas tareas cargar") < 1.0
    assert similitud("", "") == 0.0


def test_m4_de_la_corrida_1_sintetica_son_4_pares_entre_ceremonias(tmp_path):
    s.corrida_1_sintetica(tmp_path)
    m = m4(leer_cadena(tmp_path, s.ID))
    assert (m.id, m.valor) == ("M4", 4)
    assert m.detalle["entre_ceremonias"] == 4 and m.detalle["dentro_de_la_ceremonia"] == 0
    assert m.aproximacion is True
    assert m.meta == {"tipo": "relativa", "valor": None, "sentido": "menor"}
    par = m.detalle["pares"][0]
    assert {"story", "similitud", "tipo", "ceremonias"} <= set(par)
    assert par["similitud"] == 1.0


def test_m4_dentro_de_una_ceremonia_solo_cuenta_registros_de_la_misma_story(tmp_path):
    texto = "El rendimiento de la lista puede bajar con muchas tareas."
    refinement = s.eslabon(
        "refinement",
        cambios=[
            s.registro(texto, "US-1"),
            s.registro(texto + " Ojo.", "US-1"),  # misma story: cuenta
            s.registro(texto, "US-2"),  # otra story, misma ceremonia: no cuenta
        ],
    )
    m = m4(cadena_con(tmp_path, refinement))
    assert m.valor == 1 and m.detalle["dentro_de_la_ceremonia"] == 1


def test_m4_entre_ceremonias_cuenta_aunque_cambie_la_story(tmp_path):
    texto = "El rendimiento de la lista puede bajar con muchas tareas."
    m = m4(
        cadena_con(
            tmp_path,
            s.eslabon("refinement", cambios=[s.registro(texto, "US-1")]),
            s.eslabon("planning", cambios=[s.registro(texto, "US-2")]),
        )
    )
    assert m.valor == 1 and m.detalle["entre_ceremonias"] == 1


def test_m4_usa_el_umbral_de_0_6_y_no_cuenta_registros_distintos(tmp_path):
    m = m4(
        cadena_con(
            tmp_path,
            s.eslabon(
                "refinement",
                cambios=[
                    s.registro("Con muchas tareas la lista puede tardar en cargar.", "US-1"),
                    s.registro("La lista depende de la base de datos local.", "US-1"),
                ],
            ),
        )
    )
    assert m.valor == 0


def test_m4_ignora_los_registros_rechazados_y_otras_acciones(tmp_path):
    rechazado = s.cambio(
        "crear_registro",
        "US-1",
        "ta",
        pedido={"descripcion": "Lista lenta", "story": "US-1"},
        resultado="rechazado",
    )
    refinement = s.eslabon(
        "refinement",
        cambios=[s.registro("Lista lenta", "US-1"), rechazado, s.cambio("editar_story", "US-1")],
    )
    assert m4(cadena_con(tmp_path, refinement)).valor == 0


def test_m4_sin_registros_es_cero_y_no_no_aplica(tmp_path):
    m = m4(cadena_con(tmp_path, s.eslabon("refinement")))
    assert m.valor == 0 and m.no_aplica is None


# --- M4b: pares candidatos a duplicado ---

EXTRACTO = Path(__file__).resolve().parent / "datos" / "registros_corrida_1.json"
CEREMONIAS_CON_REGISTROS = ("refinement", "planning")


def con_id(id, descripcion, story, tipo="riesgo"):
    """Un `crear_registro` con el id que le da el tablero (R-n)."""
    entrada = s.registro(descripcion, story, tipo)
    entrada["cambios"] = [{"campo": f"registro {id}", "antes": None, "despues": {}}]
    return entrada


def test_m4b_detecta_tres_de_los_cuatro_duplicados_de_la_corrida_1(tmp_path):
    registros = json.loads(EXTRACTO.read_text(encoding="utf-8"))
    eslabones = [
        s.eslabon(
            ceremonia,
            cambios=[
                con_id(r["id"], r["descripcion"], r["story"], r["tipo"])
                for r in registros
                if r["ceremonia"] == ceremonia
            ],
        )
        for ceremonia in CEREMONIAS_CON_REGISTROS
    ]
    m = m4b(cadena_con(tmp_path, *eslabones))
    pares = {tuple(par["registros"]) for par in m.detalle["pares"]}
    assert pares == {
        ("R-2", "R-5"),
        ("R-2", "R-7"),
        ("R-3", "R-5"),
        ("R-3", "R-6"),
        ("R-5", "R-6"),
    }
    assert not any("R-8" in par for par in pares)  # limitacion declarada
    assert m.valor == 5


def test_m4b_sin_duplicados_es_cero(tmp_path):
    refinement = s.eslabon(
        "refinement",
        cambios=[
            con_id("R-1", "Con muchas tareas la lista puede tardar en cargar.", "US-1"),
            con_id("R-2", "La base local puede no estar disponible al arrancar.", "US-1"),
        ],
    )
    planning = s.eslabon(
        "planning",
        cambios=[con_id("R-3", "Falta acordar el orden de las tareas sin fecha.", "US-2")],
    )
    m = m4b(cadena_con(tmp_path, refinement, planning))
    assert m.valor == 0 and m.no_aplica is None


def test_m4b_no_cuenta_otra_story_en_la_misma_ceremonia(tmp_path):
    texto = "El rendimiento de la lista puede bajar con muchas tareas."
    refinement = s.eslabon(
        "refinement", cambios=[con_id("R-1", texto, "US-1"), con_id("R-2", texto, "US-2")]
    )
    assert m4b(cadena_con(tmp_path, refinement)).valor == 0


def test_m4b_se_declara_como_cota_superior_sin_meta(tmp_path):
    m = m4b(cadena_con(tmp_path, s.eslabon("refinement")))
    assert (m.id, m.nombre) == ("M4b", "Pares candidatos a duplicado")
    assert m.aproximacion is True
    assert m.meta == {"tipo": "informativa", "valor": None, "sentido": "menor"}
    assert "cota superior" in m.definicion
    assert "detecta paráfrasis cercanas, no todas" in m.definicion


# --- M5: contexto recortado ---


def test_m5_de_la_corrida_1_sintetica(tmp_path):
    s.corrida_1_sintetica(tmp_path)
    m = m5(leer_cadena(tmp_path, s.ID))
    assert (m.id, m.valor) == ("M5", 4)
    assert m.detalle["respuestas_cortadas"] == 3
    assert m.detalle["ceremonias_con_contexto_recortado"] == 1
    assert list(m.detalle["bloques"].values()) == [["fundamentos"]]
    assert m.meta == {"tipo": "fija", "valor": 0, "sentido": "menor"}


def test_m5_da_cero_sin_cortes_ni_recortes(tmp_path):
    s.cadena_cortada(tmp_path)
    m = m5(leer_cadena(tmp_path, s.ID))
    assert m.valor == 0 and m.no_aplica is None


def test_m5_cuenta_los_turnos_con_respuesta_cortada_de_cualquier_ceremonia(tmp_path):
    turnos = [
        s.turno(1, "po", "Respuesta normal."),
        s.turno(2, "po", "Texto.\n[Respuesta cortada: se alcanzó el máximo de 10 llamadas]"),
    ]
    planning = s.eslabon(
        "planning",
        pasos=[s.paso("1", "Compuerta", turnos=turnos)],
        contexto_recortado=["features", "fundamentos"],
    )
    m = m5(cadena_con(tmp_path, planning))
    assert m.valor == 2  # 1 respuesta cortada + 1 ceremonia con contexto recortado
    assert m.detalle["bloques"] == {"2026-12-06_10-00-00_planning": ["features", "fundamentos"]}


# --- M6: segunda ronda del planning poker ---


def test_m6_de_la_corrida_1_sintetica_son_3_no_unanimes_y_ninguna_con_segunda_ronda(tmp_path):
    s.corrida_1_sintetica(tmp_path)
    m = m6(leer_cadena(tmp_path, s.ID))
    assert (m.id, m.valor) == ("M6", 0.0)
    assert m.detalle["estimadas"] == 3 and m.detalle["no_unanimes"] == 3
    assert m.detalle["con_segunda_ronda"] == 0
    assert m.detalle["por_story"]["US-1"] == [{"dev-ana": 5, "dev-bruno": 8, "qe": 5, "ta": 5}]
    assert m.meta == {"tipo": "relativa", "valor": None, "sentido": "mayor"}


def test_m6_cuenta_las_que_tuvieron_segunda_ronda(tmp_path):
    def estimada(story, *rondas):
        return s.paso(
            "3.2",
            "Estimación",
            "ronda_independiente",
            story=story,
            con_estimacion=s.estimacion(list(rondas), final=5),
        )

    refinement = s.eslabon(
        "refinement",
        pasos=[
            estimada("US-1", {"a": 5, "b": 8}, {"a": 5, "b": 5}),  # no unánime, con segunda ronda
            estimada("US-2", {"a": 3, "b": 5}),  # no unánime, sin segunda ronda
            estimada("US-3", {"a": 5, "b": 5, "c": None}),  # unánime (los None no cuentan)
        ],
    )
    m = m6(cadena_con(tmp_path, refinement))
    assert m.detalle["estimadas"] == 3 and m.detalle["no_unanimes"] == 2
    assert m.detalle["con_segunda_ronda"] == 1
    assert m.valor == 0.5


def test_m6_no_aplica_sin_estimaciones(tmp_path):
    s.sin_estimaciones(tmp_path)
    m = m6(leer_cadena(tmp_path, s.ID))
    assert m.valor is None and "estimaciones" in m.no_aplica


def test_m6_no_aplica_si_todas_fueron_unanimes(tmp_path):
    refinement = s.eslabon(
        "refinement",
        pasos=[
            s.paso(
                "3.2",
                "Estimación",
                "ronda_independiente",
                story="US-1",
                con_estimacion=s.estimacion([{"a": 5, "b": 5}], final=5),
            )
        ],
    )
    m = m6(cadena_con(tmp_path, refinement))
    assert m.valor is None and m.detalle["no_unanimes"] == 0 and "unánimes" in m.no_aplica


# --- M7: fundamentos sin cerrar ---


def test_m7_de_la_corrida_1_sintetica_son_2_abiertas_con_cierre_ninguna(tmp_path):
    s.corrida_1_sintetica(tmp_path)
    m = m7(leer_cadena(tmp_path, s.ID))
    assert (m.id, m.valor) == ("M7", 2)
    assert m.detalle["cierre_dice_ninguna"] is True
    assert m.detalle["preguntas"] == [
        "¿Cómo se ordenan las tareas sin fecha?",
        "¿Qué pasa si la base no está disponible al arrancar?",
    ]
    assert m.meta == {"tipo": "relativa", "valor": None, "sentido": "menor"}


def test_m7_sin_preguntas_abiertas_da_cero(tmp_path):
    fundamentos = s.eslabon("fundamentos", cierre="Decisiones: base simple.\nPendiente: ninguna.")
    m = m7(cadena_con(tmp_path, fundamentos, fundamentos=s.FUNDAMENTOS_SIN_PREGUNTAS))
    assert m.valor == 0 and m.detalle["cierre_dice_ninguna"] is False  # "ninguna" sin abiertas


def test_m7_el_cierre_sin_la_palabra_ninguna_no_es_una_contradiccion(tmp_path):
    fundamentos = s.eslabon(
        "fundamentos", cierre="Decisiones: base simple.\nPendiente: dos preguntas."
    )
    m = m7(cadena_con(tmp_path, fundamentos, fundamentos=s.FUNDAMENTOS_CON_PREGUNTAS))
    assert m.valor == 2 and m.detalle["cierre_dice_ninguna"] is False


def test_m7_no_aplica_sin_fundamentos(tmp_path):
    m = m7(cadena_con(tmp_path, s.eslabon("fundamentos")))
    assert m.valor is None and "fundamentos" in m.no_aplica


@pytest.mark.parametrize("texto", ["ninguna", "Ninguna.", "NINGUNA pregunta abierta"])
def test_m7_reconoce_ninguna_sin_importar_mayusculas(tmp_path, texto):
    fundamentos = s.eslabon("fundamentos", cierre=f"Decisiones: x.\nPendiente: {texto}")
    m = m7(cadena_con(tmp_path, fundamentos, fundamentos=s.FUNDAMENTOS_CON_PREGUNTAS))
    assert m.detalle["cierre_dice_ninguna"] is True


@pytest.mark.parametrize(
    "vineta",
    ["(Ninguna pregunta abierta)", "Ninguna.", "(Ninguna por el momento)", "No hay preguntas"],
)
def test_m7_la_vineta_que_dice_que_no_hay_preguntas_no_es_una_pregunta(tmp_path, vineta):
    fundamentos = s.eslabon(
        "fundamentos", cierre="Decisiones: ninguna decisión cerrada.\nPendiente: P1."
    )
    texto = s.FUNDAMENTOS_SIN_PREGUNTAS + f"- {vineta}\n"
    m = m7(cadena_con(tmp_path, fundamentos, fundamentos=texto))
    assert m.valor == 0 and m.detalle["preguntas"] == []
    assert m.detalle["cierre_dice_ninguna"] is False


def test_m7_una_pregunta_que_empieza_con_ninguna_sigue_contando(tmp_path):
    fundamentos = s.eslabon("fundamentos", cierre="Decisiones: x.\nPendiente: una pregunta.")
    texto = s.FUNDAMENTOS_SIN_PREGUNTAS + "- ¿Ninguna de las dos bases sirve?\n"
    m = m7(cadena_con(tmp_path, fundamentos, fundamentos=texto))
    assert m.valor == 1


def test_m7_ninguna_decision_cerrada_no_es_un_cierre_que_dice_ninguna(tmp_path):
    cierre = "Decisiones:\n- Ninguna decisión cerrada en esta sesión.\nPendiente: dos preguntas."
    fundamentos = s.eslabon("fundamentos", cierre=cierre)
    m = m7(cadena_con(tmp_path, fundamentos, fundamentos=s.FUNDAMENTOS_CON_PREGUNTAS))
    assert m.valor == 2 and m.detalle["cierre_dice_ninguna"] is False


def test_m7_ninguna_decision_y_ninguna_pregunta_en_el_mismo_cierre_si_contradice(tmp_path):
    cierre = "Decisiones: ninguna decisión cerrada.\nPendiente: ninguna."
    fundamentos = s.eslabon("fundamentos", cierre=cierre)
    m = m7(cadena_con(tmp_path, fundamentos, fundamentos=s.FUNDAMENTOS_CON_PREGUNTAS))
    assert m.detalle["cierre_dice_ninguna"] is True


# --- M8: preguntas con dueño PO sin decidir ---


def documento(abiertas=(), decisiones=()):
    return "\n".join(
        [
            "# Fundamentos técnicos",
            "## Decisiones",
            *(f"- {d}" for d in decisiones),
            "## Preguntas abiertas y riesgos",
            *(f"- {a}" for a in abiertas),
            "",
        ]
    )


ORDEN = "P1: ¿Cómo se ordenan las tareas sin fecha? (Dueño: PO)"
ARCHIVO = "P2: ¿Cuándo se archivan las tareas terminadas? (Dueño: PO)"


def medir_m8(tmp_path, final, anterior=None, turnos=()):
    carpeta = s.escribir_cadena(
        tmp_path,
        [
            s.eslabon("fundamentos", pasos=[s.paso("1", "Propuesta técnica", turnos=turnos)]),
            s.eslabon("refinement"),
        ],
        fundamentos=final,
    )
    if anterior is not None:
        version = carpeta / "2026-12-06_10-00-00_fundamentos" / "fundamentos.md"
        version.write_text(anterior, encoding="utf-8")
    return m8(leer_cadena(tmp_path, s.ID))


def situaciones(metrica):
    return [p["situacion"] for p in metrica.detalle["preguntas"]]


def test_m8_cuenta_las_preguntas_abiertas_del_po_en_los_dos_formatos(tmp_path):
    m = medir_m8(
        tmp_path,
        documento(
            [
                ORDEN,
                "Pregunta abierta al PO: ¿Qué pasa si se borra una lista?",
                "¿Qué base se usa? (Dueño: TA)",
                "Riesgo: la lista puede tardar.",
            ]
        ),
    )
    assert (m.id, m.valor) == ("M8", 2)
    assert situaciones(m) == ["sin decidir", "sin decidir"]
    assert m.aproximacion is True
    assert m.meta == {"tipo": "relativa", "valor": None, "sentido": "menor"}


@pytest.mark.parametrize(
    "decision",
    ["P1: van al final de la lista.", "Las tareas sin fecha se ordenan al final."],
)
def test_m8_decidida_si_sale_de_las_abiertas_y_figura_en_decisiones(tmp_path, decision):
    m = medir_m8(tmp_path, documento(decisiones=[decision]), anterior=documento([ORDEN]))
    assert m.valor == 0 and situaciones(m) == ["decidida"]


def test_m8_citarla_en_decisiones_no_alcanza_si_sigue_abierta(tmp_path):
    m = medir_m8(tmp_path, documento([ORDEN], ["P1: se verá."]))
    assert m.valor == 1


def test_m8_la_pospuesta_con_razon_y_plazo_cuenta_y_se_distingue(tmp_path):
    pospuesta = ORDEN + "\n  Se decide en la Sprint Planning porque falta ver el uso real."
    m = medir_m8(tmp_path, documento([pospuesta, ARCHIVO]))
    assert m.valor == 2 and situaciones(m) == ["pospuesta", "sin decidir"]


def test_m8_la_que_desaparece_sin_decision_cuenta(tmp_path):
    m = medir_m8(tmp_path, documento([ARCHIVO]), anterior=documento([ORDEN, ARCHIVO]))
    assert m.valor == 2


@pytest.mark.parametrize("resultado", ["falla", "sin_respuesta"])
def test_m8_no_aplica_si_fundamentos_tuvo_turnos_fallidos(tmp_path, resultado):
    turnos = [s.turno(1, "ta", "no respondió", resultado)]
    m = medir_m8(tmp_path, documento(), turnos=turnos)
    assert m.valor is None
    assert "puede haber perdido preguntas" in m.no_aplica


def test_m8_sin_documento_no_aplica(tmp_path):
    m = m8(cadena_con(tmp_path, s.eslabon("refinement")))
    assert m.valor is None and m.no_aplica


# --- spec 010: M5 no cuenta la retrospectiva (FR-023) ---


def test_m5_no_cuenta_la_retrospectiva(tmp_path):
    corte = s.turno(1, "sm", "Texto.\n[Respuesta cortada: contexto]")
    s.cadena_con_retrospectiva(
        tmp_path,
        pasos=[s.paso("1", "Qué salió bien", turnos=[corte])],
        contexto_recortado=["archivos"],
    )
    metrica = m5(leer_cadena(tmp_path, s.ID))
    # quedan las 3 respuestas cortadas del Refinement sintético, sin la de la retrospectiva
    assert metrica.valor == 3 and metrica.detalle["bloques"] == {}
    assert "No cuenta la retrospectiva." in metrica.definicion
