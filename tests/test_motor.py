"""Motor de ceremonias con participantes y tablero simulados, sin red (US3, US4, US5)."""

import asyncio
import json
from dataclasses import replace
from datetime import datetime

import pytest
from conftest import EQUIPO, participantes_simulados, story_simulada, tablero_simulado

from agente.cliente_a2a import ErrorConsulta
from ceremonia.acta import Corrida, a_dict, escribir_acta
from ceremonia.agenda import Agenda, CriterioEntrada, Paso
from ceremonia.contexto import DatosContexto
from ceremonia.motor import (
    diverge,
    ejecutar,
    es_paso,
    leer_estimacion,
    limites_efectivos,
    valor_final,
)
from ceremonia.retrospectiva import Revision

pytestmark = pytest.mark.anyio

ID = "2026-12-05_10-30-00_prueba"
TODOS = ("po", "sm", "ta", "qe", "dev-ana", "dev-bruno")


@pytest.fixture
def anyio_backend():
    return "asyncio"


def paso(numero, nombre, tipo, responsable="sm", participantes=None, **extra):
    if participantes is None:
        participantes = (responsable,)
    datos = {"se_espera": f"Se espera de {nombre}."} | extra
    return Paso(
        numero=numero,
        nombre=nombre,
        tipo=tipo,
        responsable=responsable,
        participantes=tuple(participantes),
        **datos,
    )


def cierre(numero):
    return paso(numero, "Cierre", "cierre")


def agenda(
    *pasos,
    max_turnos=50,
    max_stories=3,
    estados=("Prioritized", "Refining"),
    features=False,
    **extra,
):
    return Agenda(
        nombre="prueba",
        objetivo="Objetivo de prueba.",
        facilitador="sm",
        participantes=TODOS,
        criterio_entrada=CriterioEntrada(() if features else tuple(estados), features),
        criterio_salida="Salida de prueba.",
        max_turnos=max_turnos,
        max_stories=max_stories,
        pasos=tuple(pasos),
        **extra,
    )


def nueva_corrida(agenda_, stories=None, fallidos=None, **campos):
    return Corrida(
        id=ID,
        ceremonia=agenda_.nombre,
        objetivo=agenda_.objetivo,
        inicio=datetime.now().astimezone(),
        proveedor="falso",
        modelo="guion",
        limites=limites_efectivos(agenda_, stories, fallidos),
        **campos,
    )


async def correr(
    agenda_,
    guion,
    stories=None,
    tablero=None,
    al_cambiar=None,
    stories_max=None,
    puede_estimar=(),
    campos=None,
    fallidos=None,
    **opciones,
):
    hablar = participantes_simulados(guion)
    if tablero is None:
        tablero = tablero_simulado(stories or [story_simulada("US-1")])
    corrida = nueva_corrida(agenda_, stories_max, fallidos, **(campos or {}))
    await ejecutar(
        agenda_,
        corrida,
        hablar,
        tablero,
        EQUIPO,
        al_cambiar=al_cambiar or (lambda _: None),
        puede_estimar=puede_estimar,
        **opciones,
    )
    return corrida, hablar


def turnos(corrida, paso_numero=None):
    return [
        (t.agente, t.resultado)
        for p in corrida.pasos
        if paso_numero is None or p.numero == paso_numero
        for t in p.turnos
    ]


def textos(hablar, agente):
    return [texto for quien, texto in hablar.recibidos if quien == agente]


AJUSTE = ("po", "qe", "dev-ana")


def discusion(vueltas=2, participantes=AJUSTE, numero="2"):
    return paso(numero, "Ajuste", "discusion", "po", participantes, max_vueltas=vueltas)


# --- tipos de paso (T013) ---


async def test_exposicion_da_un_turno_al_responsable():
    corrida, hablar = await correr(
        agenda(paso("1", "Presentación", "exposicion", "po"), cierre("2")),
        {"po": ["Presento las candidatas."], "sm": ["Decisiones: ninguna."]},
    )
    assert turnos(corrida, "1") == [("po", "hablo")]
    assert corrida.pasos[0].termino_por == "completo"
    assert corrida.pasos[0].turnos[0].texto == "Presento las candidatas."


async def test_discusion_en_orden_fijo_termina_cuando_todos_pasan():
    corrida, _ = await correr(
        agenda(discusion(vueltas=3, numero="1"), cierre("2")),
        {
            "po": ["Propongo sacar una.", "Paso."],
            "qe": ["Paso.", "Paso."],
            "dev-ana": ["De acuerdo.", "Paso."],
            "sm": "Resumen.",
        },
    )
    assert turnos(corrida, "1") == [
        ("po", "hablo"),
        ("qe", "paso"),
        ("dev-ana", "hablo"),
        ("po", "paso"),
        ("qe", "paso"),
        ("dev-ana", "paso"),
    ]
    assert corrida.pasos[0].termino_por == "sin_aportes"


async def test_discusion_termina_en_su_limite_de_vueltas():
    corrida, _ = await correr(
        agenda(discusion(vueltas=2, numero="1"), cierre("2")),
        {"po": "Opino.", "qe": "Opino.", "dev-ana": "Opino.", "sm": "Resumen."},
    )
    assert len(turnos(corrida, "1")) == 6
    assert corrida.pasos[0].termino_por == "limite_paso"


async def test_texto_del_turno():
    _, hablar = await correr(
        agenda(paso("1", "Presentación", "exposicion", "po"), discusion(), cierre("3")),
        {
            "po": ["Presento.", "Propongo sacar US-9.", "Paso."],
            "qe": ["Paso.", "Paso."],
            "dev-ana": ["Estoy de acuerdo.", "Paso."],
            "sm": "Resumen.",
        },
    )
    primero_po, segundo_po = textos(hablar, "po")[1:3]
    assert primero_po.startswith(f"[Ceremonia: prueba ({ID})]\nPaso: Ajuste (2 de 3)\n")
    assert "Qué se espera: Se espera de Ajuste." in primero_po
    assert "(Todavía no habló nadie en este paso.)" in primero_po
    assert "Responsable del paso" not in primero_po
    assert primero_po.rstrip().endswith("Si no tenés nada que agregar, respondé exactamente: Paso.")
    assert "Respondé lo que decidas como PO." in primero_po

    # Solo lo dicho desde su último turno, sin lo que dijo él.
    assert "- Quality Engineer: (pasó)" in segundo_po
    assert "- Dev Ana: Estoy de acuerdo." in segundo_po
    assert "Propongo sacar US-9." not in segundo_po
    assert "Presento." not in segundo_po

    [primero_qe, _] = textos(hablar, "qe")
    assert "Responsable del paso: Product Owner" in primero_qe
    assert "- Product Owner: Propongo sacar US-9." in primero_qe
    assert "Todavía no habló nadie" not in primero_qe


@pytest.mark.parametrize("texto", ["Paso.", " paso ", "PASO", "Paso", "paso.\n"])
def test_es_paso(texto):
    assert es_paso(texto)


@pytest.mark.parametrize("texto", ["Paso a explicar el criterio.", "No paso.", "Pasó."])
def test_no_es_paso(texto):
    assert not es_paso(texto)


async def test_vacio_sin_respuesta_y_falla_se_registran_y_sigue():
    corrida, hablar = await correr(
        agenda(
            discusion(vueltas=1, participantes=("po", "qe", "dev-ana", "dev-bruno")), cierre("3")
        ),
        {
            "po": ["   "],
            "qe": [ErrorConsulta("tiempo", "No hubo respuesta en 600 segundos.")],
            "dev-ana": [ErrorConsulta("no_disponible", "No hay un agente disponible.")],
            "dev-bruno": [ErrorConsulta("error", "El modelo falló.")],
            "sm": "Resumen.",
        },
        stories=[story_simulada("US-1")],
    )
    paso_ajuste = corrida.pasos[0]
    assert [(t.agente, t.resultado) for t in paso_ajuste.turnos] == [
        ("po", "paso"),
        ("qe", "sin_respuesta"),
        ("dev-ana", "sin_respuesta"),
        ("dev-bruno", "falla"),
    ]
    assert paso_ajuste.turnos[1].texto == "No hubo respuesta en 600 segundos."
    assert paso_ajuste.turnos[3].texto == "El modelo falló."
    [texto_bruno] = textos(hablar, "dev-bruno")
    assert "- Quality Engineer: (no respondió)" in texto_bruno
    assert "- Product Owner: (pasó)" in texto_bruno


async def test_numeros_de_turno_globales_y_consecutivos():
    corrida, _ = await correr(
        agenda(paso("1", "Presentación", "exposicion", "po"), discusion(vueltas=1), cierre("3")),
        {"po": "Algo.", "qe": "Algo.", "dev-ana": "Algo.", "sm": "Resumen."},
    )
    numeros = [t.numero for p in corrida.pasos for t in p.turnos]
    assert numeros == list(range(1, len(numeros) + 1))
    assert corrida.turnos_usados == len(numeros)


async def test_ronda_independiente_pide_a_todos_a_la_vez():
    async def lento(_):
        await asyncio.sleep(0.05)
        return "Respuesta de Ana."

    corrida, hablar = await correr(
        agenda(
            paso("1", "Ronda", "ronda_independiente", "sm", ("dev-ana", "dev-bruno", "qe")),
            cierre("2"),
        ),
        {
            "dev-ana": [lento],
            "dev-bruno": ["Respuesta de Bruno."],
            "qe": ["Respuesta del QE."],
            "sm": "Resumen.",
        },
    )
    assert hablar.simultaneos == 3
    assert [t.agente for t in corrida.pasos[0].turnos] == ["dev-ana", "dev-bruno", "qe"]
    assert [t.numero for t in corrida.pasos[0].turnos] == [1, 2, 3]
    for agente in ("dev-ana", "dev-bruno", "qe"):
        [texto] = textos(hablar, agente)
        assert "Respuesta de" not in texto
        assert "Lo dicho en este paso" not in texto


async def test_por_story_repite_sus_pasos_para_cada_candidata():
    bloque = paso(
        "1",
        "Por story",
        "por_story",
        max_turnos=10,
        pasos=(paso("1.1", "Aclaración", "exposicion", "po"),),
    )
    corrida, hablar = await correr(
        agenda(bloque, cierre("2")),
        {"po": ["Aclaro US-1.", "Aclaro US-2."], "sm": "Resumen."},
        stories=[
            story_simulada("US-1", titulo="Primera"),
            story_simulada("US-2", titulo="Segunda", estado="Refining"),
        ],
    )
    assert [(p.numero, p.story) for p in corrida.pasos[:2]] == [("1.1", "US-1"), ("1.1", "US-2")]
    primero, segundo = textos(hablar, "po")
    assert "Story en curso: US-1 — Primera" in primero
    assert "Story en curso: US-2 — Segunda" in segundo
    assert [r.story for r in corrida.resultados] == ["US-1", "US-2"]


async def test_cierre_le_habla_al_facilitador():
    corrida, hablar = await correr(
        agenda(paso("1", "Presentación", "exposicion", "po"), cierre("2")),
        {"po": ["Presento."], "sm": ["Decisiones: ninguna. Pendiente: nada."]},
        stories=[story_simulada("US-1", titulo="Primera")],
    )
    [texto] = textos(hablar, "sm")
    assert "Paso: Cierre (2 de 2)" in texto
    assert '"Decisiones" y "Pendiente"' in texto
    assert "No cambies el tablero." in texto
    assert corrida.cierre.disponible is True
    assert corrida.cierre.resumen == "Decisiones: ninguna. Pendiente: nada."
    assert corrida.como_termino == "completa"
    assert corrida.fin is not None


async def test_al_cambiar_despues_de_cada_turno():
    vistos = []
    corrida, _ = await correr(
        agenda(paso("1", "Presentación", "exposicion", "po"), discusion(vueltas=1), cierre("3")),
        {"po": "Algo.", "qe": "Algo.", "dev-ana": "Algo.", "sm": "Resumen."},
        al_cambiar=lambda c: vistos.append(c.turnos_usados),
    )
    for numero in range(1, corrida.turnos_usados + 1):
        assert numero in vistos
    assert vistos == sorted(vistos)


async def test_misma_agenda_y_mismo_guion_dan_la_misma_secuencia():
    def guion():
        return {
            "po": ["Presento.", "Opino.", "Paso."],
            "qe": ["Paso.", "Paso."],
            "dev-ana": [ErrorConsulta("tiempo", "x"), "Paso."],
            "sm": "Resumen.",
        }

    secuencias = []
    for _ in range(2):
        corrida, _ = await correr(
            agenda(paso("1", "Presentación", "exposicion", "po"), discusion(), cierre("3")),
            guion(),
        )
        secuencias.append(
            [(p.numero, p.story, t.agente, t.resultado) for p in corrida.pasos for t in p.turnos]
        )
    assert secuencias[0] == secuencias[1]


async def test_la_corrida_serializa_durante_y_despues():
    corrida, _ = await correr(
        agenda(paso("1", "Presentación", "exposicion", "po"), cierre("2")),
        {"po": ["Presento."], "sm": ["Resumen."]},
    )
    assert a_dict(corrida)["como_termino"] == "completa"


# --- timebox y criterios de entrada y salida (T015) ---

SIEMPRE = {agente: "Tengo algo para decir." for agente in TODOS}


def bloque(*pasos, max_turnos=30):
    return paso("2", "Por story", "por_story", max_turnos=max_turnos, pasos=tuple(pasos))


async def test_limite_de_la_ceremonia_reserva_el_cierre():
    corrida, hablar = await correr(
        agenda(
            discusion(vueltas=5, numero="1"),
            bloque(paso("2.1", "Aclaración", "exposicion", "po")),
            cierre("3"),
            max_turnos=6,
        ),
        SIEMPRE,
        stories=[story_simulada("US-1"), story_simulada("US-2")],
    )
    assert corrida.turnos_usados == 6
    assert corrida.como_termino == "timebox"
    assert "60" not in corrida.motivo and "6 turnos" in corrida.motivo
    ajuste, por_story, final = corrida.pasos
    assert len(ajuste.turnos) == 5
    assert ajuste.termino_por == "limite_ceremonia"
    assert por_story.termino_por == "no_ejecutado"
    assert final.nombre == "Cierre" and [t.agente for t in final.turnos] == ["sm"]
    assert hablar.recibidos[-1][0] == "sm"
    assert corrida.no_tratadas == []  # el por_story no llegó a leer candidatas


async def test_limite_de_la_ceremonia_dentro_de_una_story():
    corrida, _ = await correr(
        agenda(
            bloque(
                paso("2.1", "Aclaración", "discusion", "po", ("po", "qe"), max_vueltas=5),
                paso("2.2", "Ready", "exposicion", "sm"),
            ),
            cierre("3"),
            max_turnos=4,
        ),
        SIEMPRE,
        stories=[story_simulada("US-1"), story_simulada("US-2"), story_simulada("US-3")],
    )
    assert corrida.turnos_usados == 4
    assert corrida.como_termino == "timebox"
    assert [(p.numero, p.story, p.termino_por) for p in corrida.pasos] == [
        ("2.1", "US-1", "limite_ceremonia"),
        ("2.2", "US-1", "no_ejecutado"),
        ("3", None, "completo"),
    ]
    [resultado] = corrida.resultados
    assert resultado.story == "US-1"
    assert "Aclaración, Ready" in resultado.pendiente
    assert corrida.no_tratadas == ["US-2", "US-3"]


async def test_limite_de_la_story_pasa_a_la_siguiente():
    corrida, _ = await correr(
        agenda(
            bloque(
                paso("2.1", "Aclaración", "discusion", "po", ("po", "qe"), max_vueltas=5),
                paso("2.2", "Ready", "exposicion", "sm"),
                max_turnos=3,
            ),
            cierre("3"),
        ),
        SIEMPRE,
        stories=[story_simulada("US-1"), story_simulada("US-2")],
    )
    assert corrida.como_termino == "completa"
    assert [(p.numero, p.story, p.termino_por, len(p.turnos)) for p in corrida.pasos[:4]] == [
        ("2.1", "US-1", "limite_story", 3),
        ("2.2", "US-1", "no_ejecutado", 0),
        ("2.1", "US-2", "limite_story", 3),
        ("2.2", "US-2", "no_ejecutado", 0),
    ]
    assert "máximo de 3 turnos de la story" in corrida.resultados[0].pendiente
    assert "Aclaración, Ready" in corrida.resultados[0].pendiente


async def test_max_stories_por_prioridad_y_numero():
    corrida, _ = await correr(
        agenda(bloque(paso("2.1", "Aclaración", "exposicion", "po")), cierre("3"), max_stories=2),
        SIEMPRE,
        stories=[
            story_simulada("US-1", prioridad=3),
            story_simulada("US-10", prioridad=2, estado="Refining"),
            story_simulada("US-9", prioridad=2),
        ],
    )
    assert corrida.candidatas == ["US-9", "US-10", "US-1"]
    assert [r.story for r in corrida.resultados] == ["US-9", "US-10"]
    assert corrida.no_tratadas == ["US-1"]


@pytest.mark.parametrize("pedidas, efectivas", [(None, 3), (1, 1), (3, 3), (5, 3)])
def test_stories_del_comando_solo_achican(pedidas, efectivas):
    limites = limites_efectivos(
        agenda(discusion(), bloque(paso("2.1", "A", "exposicion")), cierre("3")), pedidas
    )
    assert limites["max_stories"] == efectivas
    assert limites["max_turnos"] == 50
    assert limites["por_story_max_turnos"] == 30
    assert limites["pasos"] == {"Ajuste": {"max_vueltas": 2}}


async def test_la_corrida_guarda_segunda_ronda_desde_en_los_limites():
    base = agenda(discusion(), bloque(paso("2.1", "A", "exposicion")), cierre("3"))
    assert limites_efectivos(base)["segunda_ronda_desde"] == 3
    assert limites_efectivos(replace(base, segunda_ronda_desde=1))["segunda_ronda_desde"] == 1
    corrida, _ = await correr(
        replace(base, segunda_ronda_desde=1),
        SIEMPRE,
        tablero=tablero_simulado([story_simulada("US-1", estado="Draft")]),
    )
    assert corrida.limites["segunda_ronda_desde"] == 1


async def test_sin_candidatas_no_hay_turnos():
    corrida, hablar = await correr(
        agenda(paso("1", "Presentación", "exposicion", "po"), cierre("2")),
        SIEMPRE,
        tablero=tablero_simulado([story_simulada("US-1", estado="Draft")]),
    )
    assert corrida.como_termino == "sin_candidatas"
    assert corrida.turnos_usados == 0
    assert hablar.recibidos == []
    assert corrida.pasos == []
    assert corrida.fin is not None


async def test_las_candidatas_se_releen_antes_del_por_story():
    tablero = tablero_simulado([story_simulada("US-1"), story_simulada("US-2")])

    async def quitar_una(_):
        tablero.stories["US-2"]["estado"] = "Dropped"
        return "Saqué US-2 del conjunto."

    corrida, _ = await correr(
        agenda(
            paso("1", "Presentación", "exposicion", "po"),
            bloque(paso("2.1", "Aclaración", "exposicion", "po")),
            cierre("3"),
        ),
        {"po": [quitar_una, "Aclaro."], "sm": "Resumen."},
        tablero=tablero,
    )
    assert [r.story for r in corrida.resultados] == ["US-1"]
    assert corrida.candidatas == ["US-1"]


async def test_si_el_ajuste_deja_sin_candidatas_va_al_cierre():
    tablero = tablero_simulado([story_simulada("US-1")])

    async def quitar_todas(_):
        tablero.stories["US-1"]["estado"] = "Dropped"
        return "Saqué todas."

    corrida, _ = await correr(
        agenda(
            paso("1", "Presentación", "exposicion", "po"),
            bloque(paso("2.1", "Aclaración", "exposicion", "po")),
            cierre("3"),
        ),
        {"po": [quitar_todas], "sm": "Resumen."},
        tablero=tablero,
    )
    assert [p.numero for p in corrida.pasos] == ["1", "3"]
    assert corrida.resultados == []
    assert corrida.como_termino == "completa"


async def test_el_resultado_sale_del_tablero():
    dor = [
        {"criterio": c, "cumplido": c != 5, "motivo": f"Motivo {c}.", "agente": "qe"}
        for c in range(1, 11)
        if c != 7
    ]
    tablero = tablero_simulado([story_simulada("US-1", estado="Refining", dor=dor)])

    async def cambiar_estado(_):
        tablero.stories["US-1"]["estado"] = "Ready"
        tablero.stories["US-1"]["story_points"] = 5
        return "Ya quedó en Ready, según yo."

    corrida, _ = await correr(
        agenda(bloque(paso("2.1", "Ready", "exposicion", "sm")), cierre("3")),
        {"sm": [cambiar_estado, "Resumen."]},
        tablero=tablero,
    )
    [resultado] = corrida.resultados
    assert resultado.estado_final == "Ready"
    assert resultado.story_points == 5
    assert resultado.criterios_faltantes == [5, 7]
    assert resultado.dor[5] == {"cumplido": False, "motivo": "Motivo 5.", "registrado_por": "qe"}
    assert 7 not in resultado.dor


async def test_el_estado_final_es_el_del_tablero_al_terminar():
    tablero = tablero_simulado([story_simulada("US-1", estado="Refining")])

    async def mover_despues(_):
        tablero.stories["US-1"]["estado"] = "Dropped"
        return "Resumen."

    corrida, _ = await correr(
        agenda(bloque(paso("2.1", "Aclaración", "exposicion", "po")), cierre("3")),
        {"po": ["Aclaro."], "sm": [mover_despues]},
        tablero=tablero,
    )
    assert corrida.resultados[0].estado_final == "Dropped"


async def test_una_ronda_que_no_entra_no_se_pide():
    ronda = paso(
        "2.2", "Estimación", "ronda_independiente", "sm", ("dev-ana", "dev-bruno", "qe", "ta")
    )
    corrida, hablar = await correr(
        agenda(
            bloque(paso("2.1", "Aclaración", "exposicion", "po"), ronda, max_turnos=4), cierre("3")
        ),
        SIEMPRE,
    )
    registro = corrida.pasos[1]
    assert (registro.nombre, registro.termino_por, registro.turnos) == (
        "Estimación",
        "limite_story",
        [],
    )
    assert [agente for agente, _ in hablar.recibidos] == ["po", "sm"]


async def test_una_ronda_que_no_entra_en_la_ceremonia_no_se_pide():
    ronda = paso("2", "Ronda", "ronda_independiente", "sm", ("dev-ana", "dev-bruno", "qe", "ta"))
    corrida, hablar = await correr(
        agenda(paso("1", "Presentación", "exposicion", "po"), ronda, cierre("3"), max_turnos=5),
        SIEMPRE,
    )
    assert corrida.pasos[1].termino_por == "limite_ceremonia"
    assert corrida.pasos[1].turnos == []
    assert corrida.como_termino == "timebox"
    assert corrida.turnos_usados == 2


# --- acta a medida que avanza e interrupción (T018) ---


def ocultar(texto):
    return texto


async def test_el_acta_se_escribe_despues_de_cada_turno(tmp_path):
    turnos_en_acta = []

    def al_cambiar(corrida):
        escribir_acta(tmp_path, corrida, ocultar)
        datos = json.loads((tmp_path / "acta.json").read_text(encoding="utf-8"))
        turnos_en_acta.append(sum(len(p["turnos"]) for p in datos["pasos"]))
        assert turnos_en_acta[-1] == corrida.turnos_usados

    corrida, _ = await correr(
        agenda(paso("1", "Presentación", "exposicion", "po"), discusion(vueltas=1), cierre("3")),
        {"po": "Algo.", "qe": "Algo.", "dev-ana": "Algo.", "sm": "Resumen."},
        al_cambiar=al_cambiar,
    )
    assert set(range(1, corrida.turnos_usados + 1)) <= set(turnos_en_acta)


async def test_cancelada_a_mitad_queda_interrumpida():
    liberar = asyncio.Event()
    llego = asyncio.Event()

    async def esperar(_):
        llego.set()
        await liberar.wait()
        return "Nunca llega."

    tablero = tablero_simulado(
        [story_simulada("US-1")], historial=[{"accion": "crear_registro", "resultado": "aceptado"}]
    )
    hablar = participantes_simulados({"po": ["Presento."], "qe": [esperar], "sm": "Resumen."})
    agenda_ = agenda(
        paso("1", "Presentación", "exposicion", "po"),
        paso("2", "Opinión", "exposicion", "qe"),
        cierre("3"),
    )
    corrida = nueva_corrida(agenda_)
    vistas = []
    tarea = asyncio.create_task(
        ejecutar(agenda_, corrida, hablar, tablero, EQUIPO, al_cambiar=vistas.append)
    )
    await llego.wait()
    tarea.cancel("detenida por el usuario")
    with pytest.raises(asyncio.CancelledError):
        await tarea
    assert corrida.como_termino == "interrumpida"
    assert corrida.motivo == "detenida por el usuario"
    assert corrida.fin is not None
    assert turnos(corrida) == [("po", "hablo")]
    assert corrida.cambios_tablero == [{"accion": "crear_registro", "resultado": "aceptado"}]
    assert vistas[-1] is corrida
    assert "sm" not in [agente for agente, _ in hablar.recibidos]


async def test_un_error_inesperado_queda_interrumpida():
    corrida, _ = await correr(
        agenda(paso("1", "Presentación", "exposicion", "po"), cierre("2")),
        {"po": [RuntimeError("se rompió algo")], "sm": "Resumen."},
    )
    assert corrida.como_termino == "interrumpida"
    assert corrida.motivo == "error inesperado: se rompió algo"
    assert corrida.fin is not None


async def test_si_el_cierre_no_responde_el_acta_se_completa_igual(tmp_path):
    corrida, _ = await correr(
        agenda(bloque(paso("2.1", "Aclaración", "exposicion", "po")), cierre("3")),
        {"po": ["Aclaro."], "sm": [ErrorConsulta("tiempo", "No hubo respuesta.")]},
        al_cambiar=lambda c: escribir_acta(tmp_path, c, ocultar),
    )
    assert corrida.cierre.disponible is False
    assert corrida.como_termino == "completa"
    assert [r.story for r in corrida.resultados] == ["US-1"]
    assert "Resumen no disponible" in (tmp_path / "acta.md").read_text(encoding="utf-8")


async def test_los_cambios_son_el_historial_tal_cual():
    historial = [
        {"accion": "estimar_story", "resultado": "aceptado", "elemento": "US-1"},
        {"accion": "cambiar_estado", "resultado": "rechazado", "motivo_rechazo": "Falta DoR."},
    ]
    corrida, _ = await correr(
        agenda(paso("1", "Presentación", "exposicion", "po"), cierre("2")),
        {"po": ["Presento."], "sm": ["Resumen."]},
        tablero=tablero_simulado([story_simulada("US-1")], historial=historial),
    )
    assert corrida.cambios_tablero == historial


# --- ronda sin consultas (pedido del usuario) ---


async def test_la_ronda_va_sin_consultas():
    corrida, hablar = await correr(
        agenda(
            paso("1", "Ronda", "ronda_independiente", "sm", ("dev-ana", "qe")),
            discusion(vueltas=1, participantes=("po",), numero="2"),
            cierre("3"),
        ),
        {"dev-ana": ["A."], "qe": ["B."], "po": ["Opino."], "sm": "Resumen."},
    )
    assert hablar.sin_consultas == [
        ("dev-ana", True),
        ("qe", True),
        ("po", False),
        ("sm", False),
    ]
    for agente in ("dev-ana", "qe"):
        [texto] = textos(hablar, agente)
        assert "consultar" not in texto
    [texto_po] = textos(hablar, "po")
    assert "consultar a otros" in texto_po


# --- estimación: planning poker (US6, T031, FR-027) ---

ESTIMADORES = ("dev-ana", "dev-bruno", "qe", "ta")


@pytest.mark.parametrize(
    ("texto", "valor"),
    [
        ("Estimación: 5\nEs mediana.", 5),
        ("estimacion:8", 8),
        ("Lo pensé bien.\nESTIMACIÓN : 13", 13),
        ("Estimación: 4", None),
        ("Estimación: 100", None),
        ("No sé cuánto.", None),
    ],
)
def test_leer_estimacion(texto, valor):
    assert leer_estimacion(texto) == valor


@pytest.mark.parametrize(
    ("valores", "esperado"),
    [
        ([2, 8], True),
        ([3, 8], False),
        ([1, 5], True),
        ([5], False),
        ([], False),
        ([2, None, 8], True),
    ],
)
def test_diverge(valores, esperado):
    assert diverge(valores) is esperado


@pytest.mark.parametrize(
    ("valores", "esperado"), [([3, 3, 5], 3), ([3, 5], 5), ([8, 8, 5, 5], 8), ([], None)]
)
def test_valor_final(valores, esperado):
    assert valor_final(valores) == esperado


def agenda_estimacion(max_story=40, despues=()):
    return agenda(
        bloque(
            paso("2.1", "Estimación", "ronda_independiente", "sm", ESTIMADORES, estimacion=True),
            *despues,
            max_turnos=max_story,
        ),
        cierre("3"),
    )


def estimaciones(*valores):
    return {a: [f"Estimación: {v}"] for a, v in zip(ESTIMADORES, valores, strict=True)}


async def estimar(guion, puede_estimar=ESTIMADORES, **opciones):
    guion = {"sm": "Resumen."} | guion
    corrida, hablar = await correr(
        agenda_estimacion(**opciones), guion, puede_estimar=puede_estimar
    )
    return corrida, corrida.pasos[0], hablar


async def test_sin_divergencia_gana_la_mas_votada():
    guion = estimaciones(3, 5, 3, 5)
    guion["dev-ana"].append("Registrado.")
    corrida, registro, hablar = await estimar(guion)
    estimacion = registro.estimacion
    assert estimacion.rondas == [{"dev-ana": 3, "dev-bruno": 5, "qe": 3, "ta": 5}]
    assert (estimacion.divergente, estimacion.final, estimacion.registrado_por) == (
        False,
        5,
        "dev-ana",
    )
    *ronda, registro_turno = registro.turnos
    assert [t.tipo for t in ronda] == ["turno"] * 4
    assert (registro_turno.agente, registro_turno.tipo) == ("dev-ana", "registro")
    texto_registro = textos(hablar, "dev-ana")[-1]
    assert (
        "El equipo acordó 5 story points para US-1. Registralos en el tablero con estimar_story."
        in texto_registro
    )
    [texto_bruno] = textos(hablar, "dev-bruno")
    assert "Estimación: 3" not in texto_bruno
    assert 'Respondé con una línea "Estimación: <n>" (1, 2, 3, 5, 8, 13 o 21)' in texto_bruno
    assert "No registres la estimación en el tablero." in texto_bruno


async def test_divergencia_discusion_y_reestimacion():
    guion = {
        "dev-ana": ["Estimación: 2", "La veo simple.", "Estimación: 8", "Registrado."],
        "dev-bruno": ["Estimación: 8", "Hay riesgos.", "Estimación: 8"],
        "qe": ["Estimación: 5", "Paso.", "Estimación: 8"],
        "ta": ["Estimación: 5", "Paso.", "Estimación: 5"],
    }
    corrida, registro, hablar = await estimar(guion)
    estimacion = registro.estimacion
    assert len(estimacion.rondas) == 2
    assert estimacion.rondas[1] == {"dev-ana": 8, "dev-bruno": 8, "qe": 8, "ta": 5}
    assert (estimacion.divergente, estimacion.final, estimacion.diferencia_anotada) == (
        False,
        8,
        None,
    )
    assert len(registro.turnos) == 13
    assert [c for a, c in hablar.sin_consultas if a == "dev-bruno"] == [True, False, True]
    _, discusion, reestimacion = textos(hablar, "dev-bruno")
    assert "Las estimaciones fueron muy distintas:" in discusion
    assert "- Dev Ana: 2" in discusion
    assert "- Dev Ana: La veo simple." in discusion
    assert "Estimaciones de la ronda anterior:" in reestimacion
    assert "- Dev Bruno: Hay riesgos." in reestimacion
    assert "- Quality Engineer: (pasó)" in reestimacion
    assert "muy distintas" not in reestimacion


async def test_si_sigue_divergente_queda_la_mayor():
    guion = {
        "dev-ana": ["Estimación: 2", "Simple.", "Estimación: 2", "Registrado."],
        "dev-bruno": ["Estimación: 8", "Riesgos.", "Estimación: 13"],
        "qe": ["Estimación: 5", "Paso.", "Estimación: 5"],
        "ta": ["Estimación: 5", "Paso.", "Estimación: 5"],
    }
    corrida, registro, hablar = await estimar(guion)
    estimacion = registro.estimacion
    assert (estimacion.divergente, estimacion.final) == (True, 13)
    assert estimacion.diferencia_anotada == "Dev Ana 2, Dev Bruno 13"
    assert "Quedó anotada la diferencia: Dev Ana 2, Dev Bruno 13." in textos(hablar, "dev-ana")[-1]


async def test_una_sola_estimacion_valida_no_diverge():
    guion = {"dev-ana": ["Estimación: 3", "Registrado."], "dev-bruno": ["No sé."]}
    guion |= {"qe": ["Estimación: 4"], "ta": ["Paso."]}
    corrida, registro, _ = await estimar(guion)
    estimacion = registro.estimacion
    assert estimacion.rondas == [{"dev-ana": 3, "dev-bruno": None, "qe": None, "ta": None}]
    assert (estimacion.divergente, estimacion.final) == (False, 3)


async def test_sin_estimaciones_no_hay_registro():
    corrida, registro, _ = await estimar({a: ["No sé."] for a in ESTIMADORES})
    assert registro.estimacion.final is None
    assert registro.estimacion.registrado_por is None
    assert len(registro.turnos) == 4


async def test_registra_el_primero_que_puede_estimar():
    guion = estimaciones(3, 3, 3, 3)
    guion["qe"].append("Registrado.")
    corrida, registro, _ = await estimar(guion, puede_estimar=("qe", "ta"))
    assert registro.estimacion.registrado_por == "qe"
    assert (registro.turnos[-1].agente, registro.turnos[-1].tipo) == ("qe", "registro")


async def test_si_no_entra_la_reestimacion_queda_la_mayor():
    guion = estimaciones(2, 8, 5, 5)
    guion["dev-ana"].append("Registrado.")
    corrida, registro, _ = await estimar(
        guion, max_story=6, despues=(paso("2.2", "Ready", "exposicion", "sm"),)
    )
    estimacion = registro.estimacion
    assert (estimacion.divergente, estimacion.final) == (True, 8)
    assert estimacion.diferencia_anotada.endswith("no hubo turnos para volver a estimar")
    assert estimacion.registrado_por == "dev-ana"
    assert registro.termino_por == "limite_story"
    assert len(registro.turnos) == 5
    assert corrida.pasos[1].termino_por == "no_ejecutado"


# --- contexto de los turnos (spec 004, T015) ---


def datos_de_prueba(**campos):
    base = {
        "features": [
            {"id": "F-1", "titulo": "Una feature", "prioridad": 2, "descripcion": "Texto."}
        ],
        "requerimientos": "Requerimientos de prueba.",
    }
    return DatosContexto(**(base | campos))


async def test_el_turno_trae_el_contexto_despues_de_que_se_espera():
    llamadas = []

    async def datos_contexto():
        llamadas.append(1)
        return datos_de_prueba()

    corrida, hablar = await correr(
        agenda(
            paso("1", "Presentación", "exposicion", "po"),
            cierre("2"),
            contexto=("features", "requerimientos"),
        ),
        {"po": ["Presento."], "sm": ["Decisiones: ninguna."]},
        datos_contexto=datos_contexto,
    )
    [texto_po] = textos(hablar, "po")
    _, _, despues = texto_po.partition("Qué se espera: Se espera de Presentación.")
    assert despues.lstrip().startswith("Contexto de la ceremonia:")
    assert "## Features\nF-1 — Una feature (prioridad 2-High)\nTexto." in despues
    assert "## Requerimientos técnicos dados\nRequerimientos de prueba." in despues
    # el SM habla por primera vez en el cierre: también recibe los bloques estáticos
    assert "## Features" in textos(hablar, "sm")[0]
    assert corrida.contexto_recortado == []
    assert llamadas


async def test_los_bloques_estaticos_van_solo_en_el_primer_turno_de_cada_agente():
    async def datos_contexto():
        return datos_de_prueba()

    _, hablar = await correr(
        agenda(
            paso("1", "Opiniones", "discusion", "po", ("po", "qe"), max_vueltas=2),
            cierre("2"),
            contexto=("features",),
        ),
        {"po": ["Una.", "Dos."], "qe": ["Uno.", "Dos."], "sm": ["Listo."]},
        datos_contexto=datos_contexto,
    )
    primero_po, segundo_po = textos(hablar, "po")
    assert "## Features" in primero_po
    assert "## Features" not in segundo_po
    assert "Contexto de la ceremonia" not in segundo_po


async def test_vuelta_2_y_recorte_se_registran_en_la_corrida():
    async def datos_contexto():
        return datos_de_prueba(requerimientos="x" * 5000, ruta_cadena="actas/c")

    corrida, hablar = await correr(
        agenda(
            paso("1", "Presentación", "exposicion", "po"),
            cierre("2"),
            contexto=("features", "requerimientos"),
        ),
        {"po": ["Presento."], "sm": ["Listo."]},
        datos_contexto=datos_contexto,
        limite_contexto=300,
        campos={"vuelta": 2, "cadena": "2026-12-05_10-00-00_cadena"},
    )
    [texto_po] = textos(hablar, "po")
    assert "Vuelta: 2 de la cadena 2026-12-05_10-00-00_cadena" in texto_po
    assert "requerimientos" in corrida.contexto_recortado
    assert "(recortado por el límite de contexto)" in texto_po


async def test_sin_contexto_el_texto_es_el_de_la_spec_003():
    llamadas = []

    async def datos_contexto():
        llamadas.append(1)
        return datos_de_prueba()

    _, hablar = await correr(
        agenda(paso("1", "Presentación", "exposicion", "po"), cierre("2")),
        {"po": ["Presento."], "sm": ["Listo."]},
        datos_contexto=datos_contexto,
    )
    assert llamadas == []  # sin bloques declarados no se lee nada
    [texto_po] = textos(hablar, "po")
    assert texto_po == "\n".join(
        [
            f"[Ceremonia: prueba ({ID})]",
            "Paso: Presentación (1 de 2)",
            "Qué se espera: Se espera de Presentación.",
            "",
            "Lo dicho en este paso desde tu último turno:",
            "(Todavía no habló nadie en este paso.)",
            "",
            "Respondé lo que decidas como PO. Podés usar tus herramientas del tablero y "
            "consultar a otros.",
            "Si no tenés nada que agregar, respondé exactamente: Paso.",
        ]
    )


# --- spec 010: el contexto de la retrospectiva y lo dicho antes (T013) ---

REVISION = Revision(
    resumen="E0 Fundamentos: completa",
    metricas="M2 — Casos: 3",
    observaciones="O1 — algo no cuadra",
    archivos="roles/po/instrucciones.md: Rol",
)


def agenda_retro(*extra):
    return agenda(
        paso("1", "Qué salió bien", "ronda_independiente", participantes=("po", "qe")),
        paso("2", "Qué cambiaríamos", "discusion", participantes=("po", "qe"), max_vueltas=2),
        *extra,
        cierre("9"),
        features=True,
        contexto=("resumen", "metricas", "observaciones", "archivos"),
    )


async def correr_retro(agenda_, revision):
    tablero = tablero_simulado(features=[{"id": "F-1", "titulo": "x", "prioridad": 2}])
    guion = {"po": ["Bien po.", "Cambio po.", "Paso."], "qe": ["Bien qe.", "Cambio qe.", "Paso."]}
    hablar = participantes_simulados(guion | {"sm": "Resumen."})
    corrida = nueva_corrida(agenda_)
    await ejecutar(agenda_, corrida, hablar, tablero, EQUIPO, revision=revision)
    hablar.corrida = corrida
    return hablar


async def correr_retro_corrida(agenda_):
    return (await correr_retro(agenda_, REVISION)).corrida


async def test_los_bloques_de_la_revision_llegan_al_primer_turno_de_cada_agente():
    hablar = await correr_retro(agenda_retro(), REVISION)
    primero, segundo = textos(hablar, "po")[:2]
    for esperado in (
        "## Resumen de la cadena\nE0 Fundamentos: completa",
        "## Métricas\nM2 — Casos: 3",
        "## Observaciones del resultado\nO1 — algo no cuadra",
        "## Archivos que se pueden proponer cambiar\nroles/po/instrucciones.md: Rol",
    ):
        assert esperado in primero
        assert esperado not in segundo


async def test_con_un_paso_propuestas_la_discusion_oye_los_pasos_anteriores():
    acciones = paso("3", "Acciones", "propuestas")
    hablar = await correr_retro(agenda_retro(acciones), REVISION)
    _, primera, segunda = textos(hablar, "qe")[:3]
    assert "Lo dicho en los pasos anteriores:\n- " in primera
    assert "Bien po." in primera and "Bien qe." in primera
    assert "Lo dicho en los pasos anteriores:" not in segunda


async def test_sin_paso_propuestas_cada_turno_muestra_solo_su_paso():
    hablar = await correr_retro(agenda_retro(), REVISION)
    assert not any("pasos anteriores" in texto for _, texto in hablar.recibidos)


# --- spec 010: el paso propuestas (T021) ---

PROPUESTA = (
    "Propuesta:\nProblema: Se repite.\nEvidencia: E0\nCambio: Aclararlo.\n"
    "Archivo: roles/po/instrucciones.md\nSección: Rol\nDueño: po"
)
REVISION_PROPUESTAS = Revision(
    resumen="E0 Fundamentos: completa",
    archivos="roles/po/instrucciones.md: Rol",
    referencias={"E0"},
    rutas={"roles/po/instrucciones.md"},
    faltantes=["métricas (no se pudo)"],
)


def agenda_propuestas(max_turnos=50):
    return agenda(
        paso("1", "Qué salió bien", "ronda_independiente", participantes=("po", "qe")),
        paso("2", "Acciones", "propuestas"),
        cierre("3"),
        features=True,
        contexto=("resumen", "metricas", "observaciones", "archivos"),
        max_propuestas=3,
        max_turnos=max_turnos,
    )


async def correr_propuestas(*respuestas_sm, max_turnos=50):
    tablero = tablero_simulado(features=[{"id": "F-1", "titulo": "x", "prioridad": 2}])
    guion = {"po": ["Bien po."], "qe": ["Bien qe."], "sm": [*respuestas_sm, "Resumen."]}
    hablar = participantes_simulados(guion)
    agenda_ = agenda_propuestas(max_turnos)
    corrida = nueva_corrida(agenda_)
    await ejecutar(
        agenda_, corrida, hablar, tablero, EQUIPO, revision=REVISION_PROPUESTAS
    )
    return corrida, hablar


async def test_el_paso_propuestas_es_un_turno_del_responsable():
    corrida, hablar = await correr_propuestas(PROPUESTA)
    acciones = corrida.pasos[1]
    assert acciones.tipo == "propuestas" and [t.agente for t in acciones.turnos] == ["sm"]
    [propuesta] = corrida.propuestas
    assert propuesta.id == "P1" and not propuesta.sin_evidencia and propuesta.no_valida is None
    assert corrida.propuestas_fuera == 0 and corrida.rechazos_motor == []
    assert corrida.faltantes_revision == ["métricas (no se pudo)"]
    pedido, final = textos(hablar, "sm")
    for esperado in (
        "## Resumen de la cadena\nE0 Fundamentos: completa",
        "## Archivos que se pueden proponer cambiar",
        "Lo dicho en los pasos anteriores:\n- ",
        "Bien qe.",
        "Propuesta:\nProblema: <qué se vio>",
        "como máximo 3",
    ):
        assert esperado in pedido
    assert "Propuestas registradas" in final and "- P1 (po): Se repite." in final
    assert "Resultado de la ceremonia" not in final
    assert corrida.como_termino == "completa"


async def test_si_no_quedo_ninguna_se_pide_una_sola_correccion():
    corrida, hablar = await correr_propuestas("Mejoraría todo.", PROPUESTA)
    assert [t.agente for t in corrida.pasos[1].turnos] == ["sm", "sm"]
    assert [p.id for p in corrida.propuestas] == ["P1"]
    assert "No quedó ninguna propuesta" in textos(hablar, "sm")[1]
    [rechazo] = corrida.rechazos_motor
    assert rechazo.agente == "sm" and rechazo.turno == corrida.pasos[1].turnos[0].numero
    assert rechazo.pedido == "Mejoraría todo." and "Propuesta:" in rechazo.motivo


async def test_dos_respuestas_invalidas_no_rompen_la_ceremonia():
    corrida, _ = await correr_propuestas("Mejoraría todo.", "Propuesta:\nProblema: x")
    assert corrida.propuestas == [] and len(corrida.rechazos_motor) == 2
    assert corrida.rechazos_motor[1].motivo == "falta Cambio, Archivo, Sección, Dueño"
    assert len(corrida.pasos[1].turnos) == 2 and corrida.como_termino == "completa"


async def test_paso_no_pide_correccion():
    corrida, hablar = await correr_propuestas("Paso.")
    assert corrida.propuestas == [] and corrida.rechazos_motor == []
    assert "- Ninguna." in textos(hablar, "sm")[1]


async def test_sin_turnos_el_paso_propuestas_no_se_ejecuta():
    corrida, _ = await correr_propuestas(max_turnos=3)
    assert corrida.pasos[1].termino_por == "no_ejecutado" and corrida.pasos[1].turnos == []
    assert corrida.propuestas == [] and corrida.como_termino == "timebox"


async def test_una_ceremonia_sin_paso_propuestas_no_las_tiene():
    corrida = await correr_retro_corrida(agenda_retro())
    assert corrida.propuestas is None
