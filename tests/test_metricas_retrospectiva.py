"""M9.a y M9.b: las debilidades conocidas que encontró la retrospectiva (spec 010, US3).

Contrato: specs/010-retrospectiva-preparacion/contracts/metrica-m9.md. Sin modelo: términos
fijos de validacion/debilidades.yaml contra el problema y el cambio de cada propuesta.
"""

from pathlib import Path

import actas_sinteticas as s
import pytest
import yaml

from validacion.informe import armar_informe, armar_markdown, resumen_terminal
from validacion.lector import leer_cadena
from validacion.metricas import coincidencia, leer_debilidades, m9a, m9b, medir

RAIZ = Path(__file__).resolve().parent.parent
TEXTO_M9A = (
    "Las métricas que ve el equipo se diseñaron a partir de las debilidades conocidas. Aquí "
    "cuentan solo las propuestas que además citan un acta, que es lo más cercano a haber visto el "
    "problema. Que el acta exista no prueba que diga lo que la propuesta afirma: se lee a mano."
)
TEXTO_M9B = (
    "Propuestas que se apoyan solo en métricas u observaciones ya calculadas. Muestran que el "
    "equipo leyó la medición, no que haya encontrado la debilidad. No cuentan para SC-004."
)


def cadena(tmp_path, propuestas=s.CUATRO_CASOS):
    s.cadena_con_retrospectiva(tmp_path, propuestas)
    return leer_cadena(tmp_path, s.ID)


def debilidades_de(metrica):
    return [c["debilidad"] for c in metrica.detalle["coincidencias"]]


# --- la coincidencia ---


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("El DoR se aprobó EN BLOQUE.", ["dor", "en bloque"]),
        ("La Definition of Ready es formularia.", ["definition of ready", "formulari"]),
        ("El DoR se revisa bien.", None),  # falta un término del segundo grupo
        ("Todo se aprueba en bloque.", None),  # falta uno del primero
        ("Un ave dorada en bloque.", None),  # un término de 3 letras es la palabra entera
        ("El desbloque del DoR: nada sin verificarlo.", ["dor", "sin verificar"]),
        ("El DoR y un desbloque.", None),  # al principio de una palabra
    ],
)
def test_un_termino_de_cada_grupo(texto, esperado):
    grupos = [["definition of ready", "dor"], ["en bloque", "sin verificar", "formulari"]]
    assert coincidencia(texto, grupos) == esperado


def test_sin_acentos_y_en_minusculas():
    assert coincidencia("ESTIMACIÓN sin Diferencia", [["estimacion"], ["diferencia"]]) == [
        "estimacion",
        "diferencia",
    ]


# --- los cuatro casos ---


def test_los_cuatro_casos(tmp_path):
    leida = cadena(tmp_path)
    con_actas, sin_actas = m9a(leida), m9b(leida)
    assert (con_actas.id, con_actas.valor, debilidades_de(con_actas)) == ("M9.a", 1, ["D5"])
    assert (sin_actas.id, sin_actas.valor, debilidades_de(sin_actas)) == ("M9.b", 1, ["D12"])
    assert con_actas.detalle["coincidencias"][0] == {
        "debilidad": "D5",
        "propuesta": "P1",
        "evidencia": ["E3"],
        "terminos": ["dor", "en bloque"],
        "problema": "El DoR se aprueba en bloque.",
    }
    propuestas = con_actas.detalle["propuestas"]
    grupos = {p["propuesta"]: (p["grupo"], p["coincide_con"]) for p in propuestas}
    assert grupos == {
        "P1": ("actas", "D5"),
        "P2": ("sin_actas", "D12"),
        "P3": ("sin_evidencia", "D13"),  # se parece, pero no cuenta
        "P4": ("actas", None),
    }
    assert con_actas.detalle["no_validas"] == []
    assert "propuestas" not in sin_actas.detalle
    for metrica in (con_actas, sin_actas):
        assert metrica.aproximacion and metrica.meta["tipo"] == "informativa"


def test_una_debilidad_sostenida_de_las_dos_formas_cuenta_solo_con_actas(tmp_path):
    propuestas = [
        s.propuesta("P1", "El DoR en bloque.", "Verificar.", ["M3"]),
        s.propuesta("P2", "El DoR en bloque.", "Verificar.", ["M3", "E3"]),
    ]
    leida = cadena(tmp_path, propuestas)
    assert m9a(leida).valor == 1 and m9b(leida).valor == 0
    assert m9b(leida).detalle["coincidencias"] == []


@pytest.mark.parametrize("referencia", ["E9", "E5", "O1"])
def test_un_acta_que_no_existe_no_es_evidencia_de_actas(tmp_path, referencia):
    """E5 es la propia retrospectiva; E9 no existe; una observación no es un acta."""
    propuestas = [s.propuesta("P1", "El DoR en bloque.", "Verificar.", [referencia])]
    leida = cadena(tmp_path, propuestas)
    assert (m9a(leida).valor, m9b(leida).valor) == (0, 1)


def test_sin_propuestas_es_cero(tmp_path):
    leida = cadena(tmp_path, [])
    assert (m9a(leida).valor, m9b(leida).valor) == (0, 0)


# --- cada propuesta cuenta a lo sumo una vez ---

EMPATE = "La aclaración fue superficial y los criterios de aceptación copian lo dicho."
GANA_LA_MAYOR = (
    "La aclaración fue superficial: los criterios de aceptación copian la entrada y no descubren "
    "casos que faltan."
)


@pytest.mark.parametrize(
    ("problema", "principal", "otra"),
    [
        (EMPATE, "D4", "D16"),  # dos términos cada una: gana la de número menor
        (GANA_LA_MAYOR, "D16", "D4"),  # gana la que coincide con más términos
    ],
)
def test_una_propuesta_cuenta_para_una_sola_debilidad(tmp_path, problema, principal, otra):
    leida = cadena(tmp_path, [s.propuesta("P1", problema, "Preguntar.", ["E3"])])
    metrica = m9a(leida)
    assert (metrica.valor, debilidades_de(metrica)) == (1, [principal])
    fila = metrica.detalle["propuestas"][0]
    assert (fila["coincide_con"], fila["tambien_se_parece_a"]) == (principal, [otra])
    texto = armar_markdown(armar_informe(leida, medir(leida)))
    assert f"- P1 (actas): {principal}. También se parece a: {otra}." in texto


# --- las no válidas ---


def test_una_propuesta_no_valida_no_cuenta_y_se_lista_aparte(tmp_path):
    motivo = "archivo no admitido"
    propuestas = [
        {**s.propuesta("P1", "El DoR en bloque.", "Verificar.", ["E3"]), "no_valida": motivo},
        {**s.propuesta("P2", "El contexto recortado.", "Resumir.", ["M5"]), "no_valida": motivo},
    ]
    leida = cadena(tmp_path, propuestas)
    con_actas, sin_actas = m9a(leida), m9b(leida)
    assert (con_actas.valor, sin_actas.valor) == (0, 0)
    assert con_actas.detalle["coincidencias"] == sin_actas.detalle["coincidencias"] == []
    assert con_actas.detalle["propuestas"] == []
    assert con_actas.detalle["no_validas"] == [
        {"propuesta": "P1", "motivo": motivo, "problema": "El DoR en bloque."},
        {"propuesta": "P2", "motivo": motivo, "problema": "El contexto recortado."},
    ]
    texto = armar_markdown(armar_informe(leida, medir(leida)))
    assert f"- P1: no válida, no cuenta ({motivo})." in texto


# --- sin datos ---


@pytest.mark.parametrize("armar", [s.corrida_1_sintetica, s.acta_de_la_spec_003])
def test_sin_retrospectiva_no_hay_datos_y_lo_demas_no_cambia(tmp_path, armar):
    armar(tmp_path)
    metricas = {m.id: m for m in medir(leer_cadena(tmp_path, s.ID))}
    for id in ("M9.a", "M9.b"):
        assert metricas[id].valor is None and metricas[id].no_aplica.startswith("sin datos")


def test_una_retrospectiva_sin_terminar_o_sin_propuestas_registradas_no_hay_datos(tmp_path):
    s.cadena_con_retrospectiva(tmp_path, None)  # como la de antes de las propuestas
    assert m9a(leer_cadena(tmp_path, s.ID)).valor is None
    s.escribir_cadena(
        tmp_path,
        [s.eslabon("retrospectiva", estado="interrumpido", como_termino="interrumpida")],
        id="2026-12-07_10-00-00_cadena",
    )
    assert m9b(leer_cadena(tmp_path, "2026-12-07_10-00-00_cadena")).valor is None


# --- el informe ---


def test_el_informe_explica_la_diferencia(tmp_path):
    leida = cadena(tmp_path)
    informe = armar_informe(leida, medir(leida))
    texto = armar_markdown(informe)
    assert TEXTO_M9A in texto and TEXTO_M9B in texto
    assert any(x.startswith("  M9.a ") and ": 1 [sin meta]" in x for x in resumen_terminal(informe))


# --- validacion/debilidades.yaml ---


def filas_del_registro():
    """(id, estado) de cada fila de la tabla de docs/debilidades-agentes.md."""
    texto = (RAIZ / "docs" / "debilidades-agentes.md").read_text(encoding="utf-8")
    filas = [x for x in texto.splitlines() if x.startswith("| D")]
    celdas = [[c.strip() for c in x.strip("|").split("|")] for x in filas]
    return [(c[0], c[-1]) for c in celdas]


def test_debilidades_yaml_tiene_las_del_registro_con_dos_grupos_o_mas():
    # D22 se registró después de la corrida real de la spec 010: los términos ya estaban fijos.
    esperadas = [
        id for id, estado in filas_del_registro() if estado != "no es un defecto" and id != "D22"
    ]
    assert len(esperadas) == 20
    datos = yaml.safe_load((RAIZ / "validacion" / "debilidades.yaml").read_text(encoding="utf-8"))
    assert list(datos) == esperadas == list(leer_debilidades())
    for id, fila in datos.items():
        assert list(fila) == ["grupos"] and len(fila["grupos"]) >= 2, id
        for grupo in fila["grupos"]:
            assert grupo and all(isinstance(t, str) and t.strip() == t for t in grupo), id


def test_ningun_termino_contiene_a_otro_de_la_misma_debilidad():
    """Si no, una sola palabra contaría como dos términos al elegir la debilidad."""
    for id, grupos in leer_debilidades().items():
        terminos = [t for grupo in grupos for t in grupo]
        for uno in terminos:
            for otro in terminos:
                assert uno == otro or coincidencia(otro, [[uno]]) is None, (id, uno, otro)
