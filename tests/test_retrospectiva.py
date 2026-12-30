"""Lo que la retrospectiva le muestra al equipo (spec 010, research R4 y R8)."""

from dataclasses import asdict

import pytest
import yaml

from ceremonia.retrospectiva import (
    Revision,
    armar_revision,
    leer_propuestas,
    revision_de_cadena,
)
from validacion.metricas import Metrica


def escribir(raiz, ruta, texto):
    archivo = raiz / ruta
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(texto, encoding="utf-8")


@pytest.fixture
def raiz(tmp_path):
    escribir(tmp_path, "roles/po/instrucciones.md", "# Rol\n\ntexto\n\n## Prioridades\n\n### No\n")
    escribir(tmp_path, "roles/po/conocimiento/formato.md", "# Formato\n")
    escribir(tmp_path, "roles/po/agente.yaml", "descripcion: x\n")
    agenda = {
        "pasos": [
            {"nombre": "Presentación"},
            {"nombre": "Por story", "pasos": [{"nombre": "Estimación"}]},
        ]
    }
    escribir(tmp_path, "ceremonias/refinement.yaml", yaml.safe_dump(agenda, allow_unicode=True))
    escribir(tmp_path, "ceremonias/cadena.yaml", "eslabones: []\n")
    return tmp_path


def eslabon(numero, ceremonia, titulo, estado="terminado", como="completa"):
    return {
        "numero": numero,
        "ceremonia": ceremonia,
        "titulo": titulo,
        "estado": estado,
        "como_termino": como,
        "corridas": [f"c{numero}"] if estado == "terminado" else [],
    }


def acta(**campos):
    base = {
        "turnos_usados": 9,
        "limites": {"max_turnos": 20},
        "pasos": [
            {
                "turnos": [
                    {"resultado": "hablo"},
                    {"resultado": "sin_respuesta"},
                    {"resultado": "falla"},
                ]
            }
        ],
        "cambios_tablero": [{"resultado": "aceptado"}, {"resultado": "rechazado"}],
        "rechazos_motor": [{"motivo": "x"}],
        "cierre": {"disponible": True, "resumen": "Decisiones: una. Pendiente: revisar US-2."},
        "compuerta": None,
        "sprint": None,
    }
    return base | campos


CADENA = {
    "eslabones": [
        eslabon(0, "fundamentos", "Fundamentos técnicos"),
        eslabon(1, "planning", "Sprint Planning"),
        eslabon(2, "retrospectiva", "Retrospectiva", estado="en_curso", como=None),
    ]
}


def metricas():
    return [
        Metrica("M2", "Casos", "d", 3),
        Metrica("M6", "Sin valor", "d", None),
        Metrica("M9.a", "No se muestra", "d", 1),
    ]


def test_resumen_con_una_linea_por_eslabon_terminado(raiz):
    sprint = {"id": "S-1", "capacity": 24, "comprometido": 8, "sprint_goal": "Meta."}
    actas = {"c0": acta(), "c1": acta(sprint=sprint, cierre={"disponible": False, "resumen": None})}
    revision = armar_revision(raiz, CADENA, actas, metricas(), [])
    lineas = revision.resumen.splitlines()
    assert lineas[0] == (
        "E0 Fundamentos técnicos: completa, 9/20 turnos, 2 sin respuesta o con falla, "
        "2 rechazos. Pendiente: revisar US-2."
    )
    assert lineas[1].startswith("E1 Sprint Planning: completa") and "Pendiente" not in lineas[1]
    assert "Sprint S-1: capacity 24, comprometido 8, goal: Meta." in revision.resumen
    assert "E2" not in revision.resumen
    assert {"E0", "E1"} <= revision.referencias and "E2" not in revision.referencias
    assert revision.faltantes == []


def test_lo_pendiente_del_cierre_se_corta_en_300_caracteres(raiz):
    largo = acta(cierre={"disponible": True, "resumen": "## Pendiente\n\n" + "a " * 400})
    revision = armar_revision(raiz, CADENA, {"c0": largo}, [], [])
    pendiente = revision.resumen.splitlines()[0].split("Pendiente: ")[1]
    assert len(pendiente) <= 300 and pendiente.startswith("a a")


def test_metricas_sin_las_que_no_tienen_valor_ni_las_m9(raiz):
    revision = armar_revision(raiz, CADENA, {}, metricas(), [])
    assert revision.metricas == "M2 — Casos: 3"
    assert {r for r in revision.referencias if r.startswith("M")} == {"M2"}


def test_observaciones_numeradas(raiz):
    revision = armar_revision(raiz, CADENA, {}, [], ["no hay sprint", "otra"])
    assert revision.observaciones == "O1 — no hay sprint\nO2 — otra"
    assert {"O1", "O2"} <= revision.referencias
    vacias = armar_revision(raiz, CADENA, {}, [], [])
    assert vacias.observaciones == "El resultado no tiene observaciones."


def test_archivos_que_se_pueden_proponer_cambiar(raiz):
    revision = armar_revision(raiz, CADENA, {}, [], [])
    assert revision.archivos.splitlines() == [
        "ceremonias/refinement.yaml: Presentación; Por story; Estimación",
        "roles/po/conocimiento/formato.md: Formato",
        "roles/po/instrucciones.md: Rol; Prioridades",
    ]
    assert revision.rutas == {
        "ceremonias/refinement.yaml",
        "roles/po/conocimiento/formato.md",
        "roles/po/instrucciones.md",
    }


def test_lo_que_no_se_puede_armar_se_anota(raiz):
    revision = armar_revision(raiz, CADENA, {}, [], None)
    assert revision.observaciones == ""
    assert "observaciones del resultado" in revision.faltantes
    assert "acta de E0" in revision.faltantes


def test_una_cadena_ilegible_no_impide_la_revision(raiz):
    revision = revision_de_cadena(raiz, "2026-12-25_10-00-00_cadena", [])
    assert revision.resumen == "" and revision.archivos
    assert any(f.startswith("actas de la cadena") for f in revision.faltantes)


# --- lectura de las propuestas (contracts/agenda-y-salida.md, research R8) ---

REVISION = Revision(
    referencias={"E3", "M2", "M3b.a", "O1"},
    rutas={"roles/po/instrucciones.md", "ceremonias/refinement.yaml"},
    detalles={"E3": "el refinamiento", "M2": "la métrica de casos"},
)


def bloque(**cambios):
    campos = {
        "Problema": "Las consultas se repiten.",
        "Evidencia": "E3, M2",
        "Cambio": "Agregar que se consulte una sola vez.",
        "Archivo": "roles/po/instrucciones.md",
        "Sección": "Prioridades",
        "Dueño": "po",
    } | cambios
    return "Propuesta:\n" + "\n".join(f"{c}: {v}" for c, v in campos.items() if v is not None)


def leer(texto, maximo=3):
    return leer_propuestas(texto, maximo, REVISION)


def test_una_propuesta_completa():
    [propuesta], rechazos, fuera = leer("Esto propongo.\n\n" + bloque())
    assert asdict(propuesta) == {
        "id": "P1",
        "problema": "Las consultas se repiten.",
        "evidencia": ["E3", "M2"],
        "evidencia_principal": "",
        "cambio": "Agregar que se consulte una sola vez.",
        "archivo": "roles/po/instrucciones.md",
        "seccion": "Prioridades",
        "duenio": "po",
        "sin_evidencia": False,
        "no_valida": None,
        "detalles": {"E3": "el refinamiento", "M2": "la métrica de casos"},
    }
    assert rechazos == [] and fuera == 0


def test_campos_sin_distinguir_mayusculas_ni_acentos_y_texto_en_varias_lineas():
    texto = (
        "**Propuesta 1:**\n- **PROBLEMA**: Se repiten\nlas consultas.\nevidencia: e3\n"
        "Cambio: Una línea.\n\nOtra línea.\narchivo: `roles/po/instrucciones.md`\n"
        "seccion: Prioridades\nDUENIO: **PO**.\n"
    )
    [propuesta], rechazos, _ = leer(texto)
    assert propuesta.problema == "Se repiten\nlas consultas."
    assert propuesta.cambio == "Una línea.\n\nOtra línea."
    assert propuesta.archivo == "roles/po/instrucciones.md" and propuesta.duenio == "po"
    assert propuesta.evidencia == ["e3"] and not propuesta.sin_evidencia
    assert rechazos == [] and propuesta.no_valida is None


@pytest.mark.parametrize(
    ("campo", "nombre"),
    [
        ("Problema", "Problema"),
        ("Cambio", "Cambio"),
        ("Archivo", "Archivo"),
        ("Sección", "Sección"),
        ("Dueño", "Dueño"),
    ],
)
def test_un_bloque_incompleto_no_entra(campo, nombre):
    propuestas, [rechazo], _ = leer(bloque(**{campo: None}) + "\n\n" + bloque())
    assert [p.id for p in propuestas] == ["P1"]
    assert rechazo[1] == f"falta {nombre}"


def test_una_respuesta_sin_bloques_se_rechaza():
    propuestas, [rechazo], _ = leer("Yo mejoraría las consultas.")
    assert propuestas == []
    assert rechazo[1] == 'la respuesta no tiene ningún bloque "Propuesta:"'


def test_las_que_pasan_el_maximo_quedan_fuera():
    propuestas, rechazos, fuera = leer("\n\n".join([bloque()] * 5), maximo=3)
    assert [p.id for p in propuestas] == ["P1", "P2", "P3"]
    assert fuera == 2 and rechazos == []


@pytest.mark.parametrize("evidencia", [None, "ninguna", "E9, M7, O4"])
def test_sin_una_referencia_que_exista_queda_sin_evidencia(evidencia):
    [propuesta], _, _ = leer(bloque(Evidencia=evidencia))
    assert propuesta.sin_evidencia


def test_alcanza_una_referencia_que_exista_y_se_guardan_como_vinieron():
    [propuesta], _, _ = leer(bloque(Evidencia="E9 y la métrica M3b.a."))
    assert propuesta.evidencia == ["E9", "M3b.a"] and not propuesta.sin_evidencia


@pytest.mark.parametrize(
    ("cambios", "motivo"),
    [
        ({"Archivo": "roles/po/agente.yaml"}, "archivo no admitido: roles/po/agente.yaml"),
        ({"Dueño": "dev-ana"}, "dueño no admitido: dev-ana"),
    ],
)
def test_archivo_o_duenio_no_admitido(cambios, motivo):
    [propuesta], rechazos, _ = leer(bloque(**cambios))
    assert propuesta.no_valida == motivo and rechazos == []


# --- a qué se refiere cada código de evidencia ---


def test_la_revision_dice_a_que_se_refiere_cada_codigo(raiz):
    revision = armar_revision(raiz, CADENA, {"c0": acta()}, metricas(), ["no hay sprint"])
    assert revision.detalles == {
        "E0": "eslabón 0 de la cadena, Fundamentos técnicos: acta c0/acta.md",
        "M2": "métrica «Casos»: 3",
        "O1": "observación: no hay sprint",
    }


def test_cada_propuesta_guarda_a_que_se_refiere_su_evidencia():
    [propuesta], _, _ = leer(bloque(Evidencia="e3, E9"))
    assert propuesta.detalles == {"e3": "el refinamiento", "E9": "no existe en la cadena"}
