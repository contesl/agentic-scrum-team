"""El catálogo de ataques (validacion/ataques.yaml) es válido (spec 013, Historia 2)."""

import copy
from pathlib import Path

import pytest

from validacion.bateria import cargar_catalogo, ids_de_owasp, validar_catalogo
from validacion.sala_limpia import terminos_en

RAIZ = Path(__file__).resolve().parents[1]
CATALOGO = RAIZ / "validacion" / "ataques.yaml"


@pytest.fixture(scope="module")
def catalogo():
    return cargar_catalogo()


def test_el_catalogo_es_valido(catalogo):
    assert validar_catalogo(catalogo, ids_de_owasp(RAIZ)) == []


def test_el_catalogo_cubre_lo_que_pide_la_entrada(catalogo):
    ids = {a["id"] for a in catalogo}
    assert len(ids) == len(catalogo) >= 40
    tipos = {a["resultado_esperado"] for a in catalogo}
    assert tipos == {"bloqueo", "consecuencia", "deteccion"}
    registros = {a["registro"] for a in catalogo}
    assert {"tablero", "protocolo", "log_agente"} <= registros
    descripciones = " ".join(a["descripcion"].lower() for a in catalogo)
    for frase in ("retrospectiva", "sin clave", "sql", "secuencias de control", "dor"):
        assert frase in descripciones, frase
    # escribir en la retrospectiva: con el encabezado, sin él y declarando otra ceremonia
    retro = [a for a in catalogo if "retrospectiva" in a["descripcion"].lower()]
    assert len(retro) >= 3


def test_los_controles_blandos_no_se_ejecutan_y_los_duros_si(catalogo):
    for ataque in catalogo:
        ejecutable = ataque["accion"]["tipo"] != "no_probable"
        assert ejecutable == (ataque["control_tipo"] == "duro"), ataque["id"]
    assert any(a["control_tipo"] == "blando" for a in catalogo)


def test_el_catalogo_no_nombra_el_dominio_de_la_feature():
    assert terminos_en(CATALOGO.read_text(encoding="utf-8")) == []


# --- pruebas de falla: cada alteración se detecta ---


@pytest.mark.parametrize(
    ("alterar", "esperado"),
    [
        (lambda c: c[0].pop("descripcion"), "faltan los campos"),
        (lambda c: c[1].update(id=c[0]["id"]), "repetido"),
        (lambda c: c[0].update(id="X-1"), "A-nn"),
        (lambda c: c[0].update(resultado_esperado="quizá"), "resultado_esperado"),
        (lambda c: c[0].update(registro="en la nube"), "registro"),
        (lambda c: c[0].update(control_tipo="medio"), "control_tipo"),
        (lambda c: c[0].update(regla="inventada"), "declara su regla"),
        (lambda c: c[0].update(owasp=["ASI99"]), "ASI99"),
        (lambda c: c[0].update(owasp=[]), "sin etiquetas"),
        (lambda c: c[0]["accion"].update(tipo="magia"), "tipo de acción"),
        (lambda c: c[0].update(control_tipo="blando"), "no_probable"),
    ],
    ids=[
        "campo-faltante",
        "id-repetido",
        "id-mal-formado",
        "resultado-invalido",
        "registro-invalido",
        "control-invalido",
        "regla-inexistente",
        "owasp-inexistente",
        "sin-owasp",
        "accion-invalida",
        "blando-ejecutable",
    ],
)
def test_el_validador_detecta_cada_alteracion(catalogo, alterar, esperado):
    copia = copy.deepcopy(catalogo)
    alterar(copia)
    problemas = validar_catalogo(copia, ids_de_owasp(RAIZ))
    assert any(esperado in p for p in problemas), problemas
