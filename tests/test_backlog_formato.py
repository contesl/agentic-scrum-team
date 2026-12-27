"""El Markdown del backlog: una ficha legible por story (spec 011, historia 2)."""

import re

import actas_sinteticas as s
from test_backlog import armar_historia

from ceremonia.backlog import (
    BacklogDeCadena,
    StoryReconstruida,
    armar_backlog,
    escribir_backlog,
)

MARCA = (
    "> Contenido generado por IA (proveedor: compatible, modelo: modelo-de-prueba). "
    "Revisalo antes de usarlo."
)


def con_story(**campos):
    story = StoryReconstruida("US-1", **{"titulo": "Una story", "estado": "Draft", **campos})
    return BacklogDeCadena(
        cadena=s.ID,
        estado="terminada",
        stories={"US-1": story},
        tramos=[("compatible", "modelo-de-prueba")],
    )


def seccion(documento, titulo):
    """Las líneas de la sección `### titulo`, hasta el próximo título."""
    lineas = documento.splitlines()
    inicio = lineas.index(f"### {titulo}") + 1
    fin = next(
        (i for i in range(inicio, len(lineas)) if lineas[i].startswith(("#", "---"))), len(lineas)
    )
    return [linea for linea in lineas[inicio:fin] if linea.strip()]


def palabras(texto):
    return re.findall(r"\w+", texto.lower())


# --- estructura (historia 2, escenario 1) ---


def test_el_documento_empieza_con_la_marca_y_trae_los_datos_y_el_resumen(tmp_path):
    documento = armar_backlog(armar_historia(tmp_path))
    lineas = documento.splitlines()
    assert lineas[0] == MARCA
    assert f"# Backlog: {s.ID}" in lineas
    assert lineas.index("## Datos") < lineas.index("## Resumen") < lineas.index("## US-1")
    assert f"- **Cadena**: {s.ID} (terminada) · [resumen](resumen.md)" in lineas
    assert "- **Feature**: F-1 — Lista de tareas (prioridad 2)" in lineas
    assert (
        '- **Sprint**: S-1 "Sprint 1", 2026-12-06 a 2026-12-19, capacity 24, comprometido 5'
        in lineas
    )
    assert "- **Goal**: Entregar la lista" in lineas
    assert documento.endswith("\n") and not documento.endswith("\n\n")


def test_la_tabla_resumen_enlaza_a_cada_ficha(tmp_path):
    lineas = armar_backlog(armar_historia(tmp_path)).splitlines()
    assert "| Story | Título | Estado | Story points | Prioridad | Sprint |" in lineas
    assert "| [US-1](#us-1) | Crear tarea | Committed | 5 | 2 | S-1 |" in lineas
    assert "## US-1" in lineas  # el ancla de GitHub es el título de la ficha: #us-1


# --- la ficha (escenario 2) ---


def test_la_ficha_trae_todo_lo_de_la_story(tmp_path):
    documento = armar_backlog(armar_historia(tmp_path))
    lineas = documento.splitlines()
    assert "**Crear tarea**" in lineas
    assert (
        "- **Estado**: Committed · **Story points**: 5 · **Prioridad**: 2 · **Sprint**: S-1"
        in lineas
    )
    assert "- **Creada en**: Story Writing · **Lista en**: Backlog Refinement" in lineas
    assert "- **Datos sensibles**: sí · **Riesgo**: 3 · **Tipo**: Business" in lineas
    assert seccion(documento, "Historia de usuario") == ["> Como usuario, quiero crear tarea."]
    assert seccion(documento, "Criterios de aceptación") == [
        "- **Dado** A",
        "- **Cuando** B",
        "- **Entonces** C",
    ]
    assert "| Criterio | Cumplido | Motivo | Quién |" in lineas
    assert "| 5 | sí | Está claro. | qe |" in lineas
    assert "Excepción del DoR: sí — Se aclara en el sprint." in lineas
    assert seccion(documento, "Riesgos, dependencias y action items") == [
        "- **R-1** · dependencia · abierto · responsable: ta — Depende de US-2."
    ]


def test_una_story_sin_dor_ni_registros_lo_dice(tmp_path):
    documento = armar_backlog(con_story())
    assert seccion(documento, "Definition of Ready") == [
        "Sin registros del DoR en las actas.",
        "Excepciones: ninguna.",
    ]
    assert seccion(documento, "Riesgos, dependencias y action items") == [
        "Sin riesgos, dependencias ni action items registrados."
    ]
    assert "### Cambios rechazados" not in documento


def test_los_rechazos_se_cuentan_solo_si_hay(tmp_path):
    uno = armar_backlog(con_story(rechazos=1))
    varios = armar_backlog(con_story(rechazos=3))
    assert seccion(uno, "Cambios rechazados") == ["1 cambio rechazado."]
    assert seccion(varios, "Cambios rechazados") == ["3 cambios rechazados."]


def test_una_story_bloqueada_lo_dice():
    documento = armar_backlog(con_story(bloqueada=1, motivo_bloqueo="Espera una decisión."))
    assert "- **Bloqueada**: sí — Espera una decisión." in documento.splitlines()


# --- criterios: Dado, Cuando y Entonces (escenario 3) ---


def criterios(texto):
    return seccion(armar_backlog(con_story(criterios_aceptacion=texto)), "Criterios de aceptación")


def test_las_lineas_con_dado_cuando_y_entonces_llevan_la_palabra_en_negrita():
    assert criterios("Dado que A,\nCuando B,\nEntonces C") == [
        "- **Dado** que A,",
        "- **Cuando** B,",
        "- **Entonces** C",
    ]


def test_un_escenario_en_una_sola_linea_se_parte_en_tres():
    texto = "Dado que abro la lista, cuando creo una tarea, entonces aparece."
    assert criterios(texto) == [
        "- **Dado** que abro la lista,",
        "- **cuando** creo una tarea,",
        "- **entonces** aparece.",
    ]


def test_una_linea_con_las_palabras_en_otro_orden_no_se_parte():
    assert criterios("Cuando B entonces C dado A") == ["- **Cuando** B entonces C dado A"]


def test_escenario_titulos_de_lista_y_vinetas_propias():
    texto = (
        "Escenario: Crear tarea\nDado X\nY otra cosa\nPero no más\n"
        "Casos límite y validaciones:\n- Falla con error.\n* Otra falla."
    )
    assert criterios(texto) == [
        "**Escenario: Crear tarea**",
        "- **Dado** X",
        "- **Y** otra cosa",
        "- **Pero** no más",
        "**Casos límite y validaciones:**",
        "- Falla con error.",
        "- Otra falla.",
    ]


def test_si_nada_se_reconoce_se_muestra_tal_cual():
    assert criterios("Texto sin escenario\notra línea") == [
        "- Texto sin escenario",
        "- otra línea",
    ]


def test_no_se_pierde_ni_se_inventa_ninguna_palabra():
    textos = [
        "Dado que A,\nCuando B,\nEntonces C",
        "Dado que abro la lista, cuando creo una tarea, entonces aparece.",
        "Escenario: X\nDado Y\nCasos límite:\n- Z falla.",
        "Texto libre sin marcas",
    ]
    for texto in textos:
        assert palabras(" ".join(criterios(texto))) == palabras(texto), texto


# --- que no rompa el Markdown (escenarios 4 y 5) ---


def test_un_titulo_con_barra_y_saltos_de_linea_no_rompe_la_tabla():
    documento = armar_backlog(con_story(titulo="Uno | dos\ntres"))
    fila = next(linea for linea in documento.splitlines() if linea.startswith("| [US-1]"))
    assert fila == r"| [US-1](#us-1) | Uno \| dos tres | Draft | — | — | — |"
    assert "**Uno \\| dos tres**" in documento or "**Uno | dos tres**" in documento


def test_un_motivo_del_dor_con_barra_no_rompe_la_tabla_del_dor():
    dor = {3: {"cumplido": False, "motivo": "Falta a | b\nsegunda línea", "agente": "qe"}}
    documento = armar_backlog(con_story(dor=dor))
    assert r"| 3 | no | Falta a \| b segunda línea | qe |" in documento.splitlines()


def test_una_linea_de_texto_libre_no_cambia_la_estructura():
    peligrosas = ["# Titulo", "> cita", "- vineta", "+ otra", "| tabla |", "1. lista"]
    documento = armar_backlog(con_story(descripcion="\n".join(peligrosas)))
    assert seccion(documento, "Historia de usuario") == [
        "> \\# Titulo",
        "> \\> cita",
        "> \\- vineta",
        "> \\+ otra",
        "> \\| tabla |",
        "> 1\\. lista",
    ]
    assert "\n# Titulo" not in documento and "\n## Titulo" not in documento


def test_no_hay_html_ni_retornos_de_carro():
    documento = armar_backlog(
        con_story(titulo="<b>Negrita</b>", descripcion="<script>x</script>", motivo_bloqueo="<i>")
    )
    assert not re.search(r"(?<!\\)<[A-Za-z/!]", documento)  # `\<` se ve como texto
    assert "\r" not in documento


# --- cadena sin stories o sin sprint, y lo que no se pudo reconstruir (FR-004) ---


def test_una_cadena_sin_stories_ni_sprint_lo_dice():
    vacio = BacklogDeCadena(cadena=s.ID, estado="descartada", tramos=[("compatible", "m")])
    lineas = armar_backlog(vacio).splitlines()
    assert "No hay stories en las actas de esta cadena." in lineas
    assert "- **Sprint**: No se creó ningún sprint." in lineas
    assert "## Lo que no se pudo reconstruir" not in lineas


def test_lo_que_no_se_pudo_reconstruir_aparece_solo_si_hay():
    normal = armar_backlog(con_story())
    assert "## Lo que no se pudo reconstruir" not in normal
    backlog = con_story()
    backlog.faltan = [(3, "Backlog Refinement #1", "2026-12-06_10-03-00_refinement")]
    backlog.sin_creacion = ["US-1"]
    documento = armar_backlog(backlog)
    lineas = documento.splitlines()
    assert "## Lo que no se pudo reconstruir" in lineas
    assert (
        "- No se pudo leer el acta del eslabón 3 (Backlog Refinement #1): "
        "2026-12-06_10-03-00_refinement."
    ) in lineas
    assert (
        "- US-1: las actas no registran su creación; se muestra solo lo que se sabe de ella."
        in lineas
    )


def test_el_pie_dice_de_donde_sale_y_cuantos_campos_no_se_muestran(tmp_path):
    backlog = armar_historia(tmp_path)
    pie = armar_backlog(backlog).splitlines()[-1]
    assert pie.startswith(
        "Reconstruido desde las actas de la cadena (11 cambios aceptados, 0 rechazados)."
    )
    assert "No incluye lo que se haya hecho en el tablero fuera de las ceremonias." in pie
    assert "no se muestran" not in pie
    backlog.desconocidos = {"campo_nuevo": 2}
    assert (
        "2 cambios aceptados no se muestran (campo no reconocido: campo_nuevo)."
        in (armar_backlog(backlog).splitlines()[-1])
    )


# --- escribir ---


def test_escribir_deja_backlog_md_sin_retornos_ni_temporales(tmp_path):
    s.escribir_cadena(
        tmp_path,
        [
            s.eslabon(
                "story-writing",
                cambios=[
                    s.cambio(
                        "crear_story",
                        "US-1",
                        "po",
                        {"titulo": (None, "Clave SECRETO"), "estado": (None, "Draft")},
                        id=1,
                        ceremonia=s.id_de_corrida(0, "story-writing"),
                    )
                ],
            )
        ],
    )
    carpeta = tmp_path / "actas" / s.ID
    assert escribir_backlog(carpeta, lambda texto: texto.replace("SECRETO", "***")) == 1
    crudo = (carpeta / "backlog.md").read_bytes()
    assert b"\r" not in crudo and b"SECRETO" not in crudo and b"***" in crudo
    assert crudo.decode("utf-8").startswith(MARCA)
    assert not list(carpeta.glob("*.tmp"))
