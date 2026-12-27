"""Acta de la cadena: resumen.md y cadena.json (spec 004, acta-cadena.md, FR-035, FR-036)."""

from datetime import datetime

import pytest
from conftest import feature_simulada, sprint_simulado, story_simulada, tablero_simulado

from ceremonia.acta_cadena import a_dict, armar_resumen, desde_dict, escribir_acta_cadena
from ceremonia.cadena import (
    ConfigCadena,
    Eslabon,
    completar_resumen,
    crear_estado,
    nuevo_tramo,
)
from ceremonia.compuerta import Parametros

pytestmark = pytest.mark.anyio

ID = "2026-12-07_10-00-00_cadena"
TITULOS = {
    "fundamentos": "Fundamentos técnicos",
    "story-writing": "Story Writing",
    "prioritization": "Prioritization",
    "refinement": "Backlog Refinement",
    "planning": "Sprint Planning",
}
SECRETO = "CLAVE-SECRETA-123"


@pytest.fixture
def anyio_backend():
    return "asyncio"


def config():
    eslabones = [
        ("fundamentos", 1, None, None),
        ("story-writing", 1, None, None),
        ("refinement", 1, 140, 4),
        ("refinement", 2, 140, 4),
        ("planning", 1, None, None),
    ]
    return ConfigCadena(
        objetivo="Objetivo.",
        parametros=Parametros(),
        eslabones=tuple(Eslabon(i, c, v, t, s) for i, (c, v, t, s) in enumerate(eslabones)),
        titulos=TITULOS,
    )


def estado_de_prueba(**cambios):
    estado = crear_estado(
        ID,
        config(),
        "requerimientos-tecnicos.md",
        [{"id": "F-1", "titulo": "Una feature", "prioridad": 2}],
        "compatible",
        "gemini-3.5-flash-lite",
    )
    for campo, valor in cambios.items():
        setattr(estado, campo, valor)
    return estado


def terminar(estado, hasta, conteos=None):
    for eslabon in estado.eslabones[:hasta]:
        eslabon.estado, eslabon.como_termino = "terminado", "completa"
        eslabon.corridas = [f"2026-12-07_10-0{eslabon.numero}-00_{eslabon.ceremonia}"]
        if conteos:
            eslabon.conteo = conteos[eslabon.numero]
    return estado


CONTEO_1 = {"Draft": 6, "Prioritized": 0, "Refining": 0, "Ready": 0}
CONTEO_2 = {"Draft": 0, "Prioritized": 4, "Refining": 2, "Ready": 0, "Dropped": 0}


def resumen(estado):
    return armar_resumen(a_dict(estado))


def seccion(texto, titulo):
    """Las líneas de la sección `## titulo`."""
    lineas = texto.splitlines()
    inicio = lineas.index(f"## {titulo}") + 1
    fin = next((i for i in range(inicio, len(lineas)) if lineas[i].startswith("## ")), len(lineas))
    return [linea for linea in lineas[inicio:fin] if linea.strip()]


# --- las secciones (T049) ---


def test_las_secciones_del_contrato():
    texto = resumen(terminar(estado_de_prueba(), 2, {0: CONTEO_1, 1: CONTEO_2}))
    assert f"\n# Cadena: {ID}\n" in texto and texto.splitlines()[2] == f"# Cadena: {ID}"
    titulos = [linea for linea in texto.splitlines() if linea.startswith("## ")]
    assert titulos == [
        "## Datos",
        "## Eslabones",
        "## Evolución del backlog",
        "## Compuerta",
        "## Sprint",
        "## Pendiente",
        "## Tramos",
    ]


def test_datos():
    texto = resumen(estado_de_prueba())
    datos = "\n".join(seccion(texto, "Datos"))
    assert "- **Estado**: en curso" in datos
    assert "- **Features**: F-1 — Una feature (prioridad 2-High)" in datos
    assert (
        "- **Requerimientos técnicos**: requerimientos-tecnicos.md (copia en requerimientos.md)"
        in datos
    )
    assert "- **Proveedor y modelo**: compatible, gemini-3.5-flash-lite" in datos
    assert "⚠" not in datos
    assert (
        "- **Parámetros**: 6 stories nuevas; 4 por Refinement; capacity 24 (4 × 8, reserva 25 %); "
        "umbral 90 %" in datos
    )


@pytest.mark.parametrize(
    ("estado", "esperado"),
    [
        ("terminada", "terminada"),
        ("descartada", "descartada"),
        ("en_curso", "en curso"),
    ],
)
def test_el_estado_de_la_cadena(estado, esperado):
    texto = resumen(estado_de_prueba(estado=estado))
    assert f"- **Estado**: {esperado}" in seccion(texto, "Datos")


def test_una_cadena_cortada_dice_donde_y_por_que():
    estado = terminar(estado_de_prueba(estado="cortada"), 2)
    corte = estado.eslabones[2]
    corte.estado, corte.como_termino = "interrumpido", "interrumpida"
    corte.motivo = "el modelo dejó de responder (posible límite de uso del proveedor)"
    corte.corridas = ["2026-12-07_10-02-00_refinement"]
    texto = resumen(estado)
    esperado = (
        "- **Estado**: cortada en el eslabón 2 (el modelo dejó de responder "
        "(posible límite de uso del proveedor))"
    )
    assert esperado in seccion(texto, "Datos")


def test_eslabones_con_la_ruta_al_acta_y_la_continuacion():
    estado = terminar(estado_de_prueba(), 3)
    refinement = estado.eslabones[2]
    refinement.corridas = ["2026-12-07_10-02-00_refinement", "2026-12-08_09-00-00_refinement"]
    estado.eslabones[3].estado = "en_curso"
    estado.eslabones[3].corridas = ["2026-12-08_09-30-00_refinement"]
    texto = resumen(estado)
    filas = seccion(texto, "Eslabones")
    assert filas[0] == "| # | Ceremonia | Cómo terminó | Acta |"
    assert (
        "| 0 | Fundamentos técnicos | completa | 2026-12-07_10-00-00_fundamentos/acta.md |" in filas
    )
    assert (
        "| 2 | Backlog Refinement #1 | interrumpida → completa al continuar | "
        "2026-12-08_09-00-00_refinement/acta.md |" in filas
    )
    assert (
        "| 3 | Backlog Refinement #2 | en curso | 2026-12-08_09-30-00_refinement/acta.md |" in filas
    )
    assert "| 4 | Sprint Planning | pendiente | — |" in filas


def test_evolucion_del_backlog_con_los_estados_que_tuvieron_stories():
    estado = terminar(estado_de_prueba(), 2, {0: CONTEO_1, 1: CONTEO_2})
    tabla = seccion(resumen(estado), "Evolución del backlog")
    assert tabla == [
        "| Después de | Draft | Prioritized | Refining | Total |",
        "|---|---|---|---|---|",
        "| Fundamentos técnicos | 6 | 0 | 0 | 6 |",
        "| Story Writing | 0 | 4 | 2 | 6 |",
    ]


def test_sin_eslabones_terminados_no_hay_evolucion():
    assert seccion(resumen(estado_de_prueba()), "Evolución del backlog") == [
        "Todavía no terminó ningún eslabón."
    ]


def test_proveedor_o_modelo_distinto_entre_tramos_avisa():
    from ceremonia.cadena import nuevo_tramo

    estado = estado_de_prueba(estado="cortada")
    nuevo_tramo(estado, "compatible", "otro-modelo")
    texto = resumen(estado)
    datos = "\n".join(seccion(texto, "Datos"))
    assert (
        "⚠ distinto entre tramos: compatible, gemini-3.5-flash-lite → compatible, otro-modelo"
        in datos
    )
    tramos = seccion(texto, "Tramos")
    assert tramos[0] == "| # | Inicio | Fin | Motivo | Proveedor y modelo | Eslabones |"
    assert any("compatible, otro-modelo" in fila for fila in tramos)


def test_tramos_con_su_motivo_y_sus_eslabones():
    estado = estado_de_prueba(estado="cortada")
    tramo = estado.tramos[0]
    tramo.inicio = datetime.fromisoformat("2026-12-07T10:00:00-03:00")
    tramo.fin = datetime.fromisoformat("2026-12-07T13:40:00-03:00")
    tramo.motivo_fin = "el modelo dejó de responder (posible límite de uso del proveedor)"
    tramo.eslabones = [0, 1, 2, 3]
    fila = seccion(resumen(estado), "Tramos")[-1]
    assert fila == (
        "| 1 | 2026-12-07 10:00 | 2026-12-07 13:40 | el modelo dejó de responder (posible "
        "límite de uso del proveedor) | compatible, gemini-3.5-flash-lite | 0–3 |"
    )


def test_compuerta_sprint_y_pendiente_del_estado():
    estado = estado_de_prueba(
        estado="terminada",
        compuerta={
            "candidatas": 5,
            "listas": 4,
            "porcentaje": 80.0,
            "umbral": 90,
            "cumplida": False,
            "faltan": [
                {
                    "story": "US-5",
                    "titulo": "Otra",
                    "estado": "Refining",
                    "criterios_faltantes": [5, 8],
                }
            ],
        },
        sprint={
            "id": "S-1",
            "a_crear": {"nombre": "Sprint 1", "inicio": "2026-12-07", "fin": "2026-12-20"},
            "capacity": 24,
            "comprometido": 21,
            "sprint_goal": "Goal de prueba.",
            "stories": [
                {
                    "story": "US-1",
                    "titulo": "Una",
                    "story_points": 8,
                    "excepcion_dor": True,
                    "motivo_excepcion_dor": "Se aclara en el sprint.",
                },
            ],
            "incumplimientos": ["se superó la capacity del sprint: comprometido 30 de 24"],
        },
        pendiente=[
            {
                "story": "US-5",
                "titulo": "Otra",
                "estado": "Refining",
                "criterios_faltantes": [5, 8],
            }
        ],
    )
    texto = resumen(estado)
    compuerta = "\n".join(seccion(texto, "Compuerta"))
    assert "4 de 5 candidatas en Ready (80 %): no se cumplió" in compuerta
    assert "Faltaba: US-5 — Otra (Refining; criterios 5, 8)." in compuerta
    sprint = seccion(texto, "Sprint")
    assert sprint[0] == (
        'S-1 "Sprint 1", 2026-12-07 a 2026-12-20. Goal: Goal de prueba. '
        "Capacity 24, comprometido 21."
    )
    assert "| US-1 | Una | 8 | sí: Se aclara en el sprint. |" in sprint
    assert "Incumplimientos: se superó la capacity del sprint: comprometido 30 de 24" in sprint[-1]
    assert seccion(texto, "Pendiente") == [
        "- US-5 — Otra: Refining; faltan los criterios del DoR 5 y 8."
    ]


def test_sin_planning_las_secciones_lo_dicen():
    texto = resumen(estado_de_prueba())
    assert seccion(texto, "Compuerta") == ["No se evaluó: el Planning todavía no corrió."]
    assert seccion(texto, "Sprint") == ["No se creó ningún sprint."]
    assert seccion(texto, "Pendiente") == ["Se completa al terminar o cortarse la cadena."]


# --- escritura ---


def test_escribe_cadena_json_y_resumen_sin_secretos(tmp_path):
    estado = estado_de_prueba()
    estado.features[0]["titulo"] = f"Feature con {SECRETO}"
    estado.eslabones[0].motivo = f"falló con {SECRETO}"
    ocultar = lambda texto: texto.replace(SECRETO, "***")  # noqa: E731
    escribir_acta_cadena(tmp_path / ID, estado, ocultar)
    for nombre in ("cadena.json", "resumen.md"):
        texto = (tmp_path / ID / nombre).read_text(encoding="utf-8")
        assert SECRETO not in texto and "***" in texto
    assert not list((tmp_path / ID).glob("*.tmp"))


def test_el_estado_se_guarda_y_se_lee_sin_perder_nada(tmp_path):
    estado = terminar(estado_de_prueba(), 2, {0: CONTEO_1, 1: CONTEO_2})
    estado.tramos[0].motivo_fin = "terminada"
    leido = desde_dict(a_dict(estado))
    assert a_dict(leido) == a_dict(estado)
    assert leido.tramos[0].inicio == estado.tramos[0].inicio


# --- lo que sale del tablero (FR-036) ---


async def test_pendiente_y_sprint_salen_del_tablero_no_del_acta_del_planning(tmp_path):
    from ceremonia.acta import Corrida, SprintPlanning, ahora, escribir_acta

    estado = terminar(estado_de_prueba(), 5)
    planning = estado.eslabones[4]
    id_planning = planning.corridas[0]
    corrida = Corrida(
        id=id_planning,
        ceremonia="planning",
        objetivo="x",
        inicio=ahora(),
        proveedor="falso",
        modelo="guion",
        limites={"max_turnos": 50},
        como_termino="completa",
    )
    corrida.sprint = SprintPlanning(
        a_crear={"nombre": "Sprint 1", "inicio": "2026-12-07", "fin": "2026-12-20", "capacity": 24},
        id="S-1",
        capacity=99,
        comprometido=99,
        sprint_goal="Lo que dice el acta.",
    )
    escribir_acta(tmp_path / id_planning, corrida, lambda texto: texto)

    tablero = tablero_simulado(
        stories=[
            story_simulada("US-1", "Committed", story_points=5, sprint="S-1"),
            story_simulada("US-2", "Ready", story_points=3, dor=_dor_completo()),
            story_simulada("US-3", "Refining", story_points=3),
            story_simulada("US-4", "Dropped"),
        ],
        features=[feature_simulada()],
        sprints=[sprint_simulado(capacity=24, sprint_goal="Lo que dice el tablero.")],
    )
    await completar_resumen(estado, tmp_path, tablero)
    assert estado.sprint["id"] == "S-1"
    assert (estado.sprint["capacity"], estado.sprint["comprometido"]) == (24, 5)
    assert estado.sprint["sprint_goal"] == "Lo que dice el tablero."
    assert [s["story"] for s in estado.sprint["stories"]] == ["US-1"]
    # US-2 está lista y US-4 removida: lo que falta es US-3 (sin ningún criterio registrado)
    assert [p["story"] for p in estado.pendiente] == ["US-3"]
    assert estado.pendiente[0]["criterios_faltantes"] == list(range(1, 11))
    assert estado.pendiente[0]["estado"] == "Refining"


def _dor_completo():
    return [{"criterio": c, "cumplido": True, "motivo": "ok"} for c in range(1, 11)]


# --- spec 009: estados y campos nuevos, todos opcionales ---


def test_una_cadena_anterior_sin_los_campos_nuevos_se_lee_igual():
    datos = a_dict(estado_de_prueba())
    for campo in ("observaciones", "huellas", "historial", "aprobacion_pendiente"):
        del datos[campo]
    for eslabon in datos["eslabones"]:
        del eslabon["aprobacion"]
    leido = desde_dict(datos)
    assert (leido.observaciones, leido.huellas, leido.historial) == ([], None, None)
    assert leido.aprobacion_pendiente is None
    assert all(e.aprobacion is None for e in leido.eslabones)


def test_los_campos_nuevos_se_guardan_y_se_leen_sin_perder_nada():
    estado = estado_de_prueba(
        estado="esperando_aprobacion",
        observaciones=["el sprint S-2 no lo creó esta cadena"],
        huellas={"fundamentos.md": "a" * 64},
        historial={"entradas": 3, "ultima_entrada": 3, "ultimo_hash": "b" * 64, "origen": "c" * 64},
        aprobacion_pendiente={"eslabon": 4, "espera": 1, "candidatas": [], "compuerta": {}},
    )
    estado.eslabones[4].aprobacion = {
        "estado": "pendiente",
        "espera": 1,
        "momento": None,
        "motivo": None,
    }
    leido = desde_dict(a_dict(estado))
    assert a_dict(leido) == a_dict(estado)
    assert leido.eslabones[4].aprobacion["estado"] == "pendiente"


@pytest.mark.parametrize(
    ("estado", "esperado"),
    [
        ("terminada_con_observaciones", "terminada con observaciones"),
        ("esperando_aprobacion", "esperando aprobación antes del eslabón 0"),
    ],
)
def test_el_texto_de_los_estados_nuevos(estado, esperado):
    texto = resumen(estado_de_prueba(estado=estado))
    assert f"- **Estado**: {esperado}" in texto


def test_el_estado_esperando_aprobacion_dice_en_que_eslabon():
    estado = terminar(estado_de_prueba(estado="esperando_aprobacion"), 4)
    assert "- **Estado**: esperando aprobación antes del eslabón 4" in resumen(estado)


# --- spec 009: marca de contenido generado por IA ---


def test_el_resumen_empieza_con_la_marca_con_proveedor_y_modelo():
    primera = resumen(estado_de_prueba()).splitlines()[0]
    assert primera == (
        "> Contenido generado por IA (proveedor: compatible, modelo: gemini-3.5-flash-lite). "
        "Revisalo antes de usarlo."
    )


def test_la_marca_nombra_cada_proveedor_si_cambio_entre_tramos():
    estado = estado_de_prueba()
    otro = nuevo_tramo(estado, "ollama", "otro-modelo")
    assert otro.numero == 2
    primera = resumen(estado).splitlines()[0]
    assert (
        "(proveedores y modelos: compatible, gemini-3.5-flash-lite → ollama, otro-modelo)"
        in primera
    )


def test_cadena_json_no_lleva_la_marca(tmp_path):
    estado = estado_de_prueba()
    escribir_acta_cadena(tmp_path / ID, estado, lambda t: t)
    assert "Contenido generado" not in (tmp_path / ID / "cadena.json").read_text(encoding="utf-8")
    assert (tmp_path / ID / "resumen.md").read_text(encoding="utf-8").startswith("> Contenido")


# --- avisos (spec 011) ---


def test_un_aviso_del_cierre_sale_en_el_resumen():
    estado = estado_de_prueba(avisos=["no se pudo escribir backlog.md: disco lleno"])
    assert seccion(resumen(estado), "Avisos") == ["- no se pudo escribir backlog.md: disco lleno."]


def test_sin_avisos_no_hay_seccion():
    assert "## Avisos" not in resumen(estado_de_prueba())


def test_el_aviso_del_proveedor_distinto_no_se_repite_porque_ya_sale_en_datos():
    estado = estado_de_prueba(avisos=["proveedor o modelo distinto entre tramos: a → b"])
    assert "## Avisos" not in resumen(estado)
