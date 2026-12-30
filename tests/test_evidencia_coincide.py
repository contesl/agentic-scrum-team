"""La evidencia tiene que respaldar el cambio (spec 015, historia 2). Sin modelo.

El caso es el real del 29/12: la P1 quiso cambiar `ceremonias/refinement.yaml` por M4b = 2 y los
dos pares tenían registros del Sprint Planning.
"""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from ceremonia.acta import _propuestas, marcas_de
from ceremonia.retrospectiva import leer_propuestas, normalizar_referencia, revision_de_cadena
from validacion.metricas import _propuestas_clasificadas

RAIZ = Path(__file__).resolve().parent.parent
ID = "2026-12-29_12-33-11_cadena"
CARPETA = RAIZ / "actas" / ID

pytestmark = pytest.mark.skipif(not CARPETA.is_dir(), reason="falta la cadena del 29/12 en actas/")


@pytest.fixture(scope="module")
def revision():
    return revision_de_cadena(RAIZ, ID, [])


@pytest.fixture(scope="module")
def texto_real():
    """Lo que respondió el SM en el paso de propuestas de la retrospectiva real."""
    acta = json.loads(next(CARPETA.glob("*_retrospectiva/acta.json")).read_text(encoding="utf-8"))
    return next(
        turno["texto"]
        for paso in acta["pasos"]
        if paso["tipo"] == "propuestas"
        for turno in paso["turnos"]
        if "Propuesta:" in (turno.get("texto") or "")
    )


def con(texto, **campos):
    """El mismo bloque con campos cambiados o agregados."""
    lineas = [linea for linea in texto.splitlines() if not linea.startswith(tuple(campos))]
    extra = [f"{campo}: {valor}" for campo, valor in campos.items()]
    # "Evidencia principal" va antes de "Evidencia"
    return "\n".join([lineas[0], *extra, *lineas[1:]])


def propuesta(revision, texto):
    [p], rechazos, _ = leer_propuestas(texto, 3, revision)
    assert rechazos == []
    return p


def test_la_p1_real_del_29_12_queda_marcada(revision, texto_real):
    p = propuesta(revision, texto_real)
    assert p.archivo == "ceremonias/refinement.yaml"
    assert p.evidencia == ["E3", "M3", "M4b"]  # cita E3, un eslabón de Refinement
    assert p.no_valida == "evidencia no coincide: sin evidencia principal"
    assert "no válida (evidencia no coincide" in marcas_de(p.__dict__)[0]


@pytest.mark.parametrize("principal", ["M4b·par1", "M4b·par2", "M4b"])
def test_aunque_cite_e3_la_senal_principal_es_del_planning(revision, texto_real, principal):
    """Decisión 2: el par que cruza eslabones se atribuye al del registro posterior (el 7)."""
    p = propuesta(revision, con(texto_real, **{"Evidencia principal": principal}))
    assert "E3" in p.evidencia  # el apoyo no alcanza
    assert p.no_valida == (
        f"evidencia no coincide: {principal} es de planning y el archivo es de refinement"
    )


def test_la_misma_senal_sobre_la_agenda_del_planning_coincide(revision, texto_real):
    texto = con(
        texto_real, **{"Evidencia principal": "M4b·par2", "Archivo": "ceremonias/planning.yaml"}
    )
    assert propuesta(revision, texto).no_valida is None


def test_una_senal_de_refinement_sobre_su_agenda_coincide(revision, texto_real):
    texto = con(texto_real, **{"Evidencia principal": "M3"})
    p = propuesta(revision, texto)
    assert p.no_valida is None and p.evidencia_principal == "M3"


def test_el_eslabon_citado_manda_si_es_la_principal(revision, texto_real):
    assert propuesta(revision, con(texto_real, **{"Evidencia principal": "E3"})).no_valida is None
    otra = propuesta(revision, con(texto_real, **{"Evidencia principal": "E7"}))
    assert (
        otra.no_valida == "evidencia no coincide: E7 es de planning y el archivo es de refinement"
    )


@pytest.mark.parametrize(
    ("archivo", "principal", "coincide"),
    [
        ("roles/qe/instrucciones.md", "M4b·par1", True),  # R-4 y R-7 los escribió el QE
        ("roles/ta/instrucciones.md", "M4b·par2", False),  # R-6 y R-7: Dev Bruno y QE
        ("roles/dev/instrucciones.md", "M4b·par2", True),  # `dev` vale para dev-bruno
        ("roles/po/instrucciones.md", "M4b·par2", False),
    ],
)
def test_un_archivo_de_rol_exige_turnos_o_registros_de_ese_rol(
    revision, texto_real, archivo, principal, coincide
):
    texto = con(texto_real, **{"Evidencia principal": principal, "Archivo": archivo})
    esperado = (
        None
        if coincide
        else (
            f"evidencia no coincide: {principal} no tiene turnos ni registros de "
            f"{archivo.split('/')[1]}"
        )
    )
    assert propuesta(revision, texto).no_valida == esperado


def test_una_referencia_que_no_existe_no_coincide(revision, texto_real):
    p = propuesta(revision, con(texto_real, **{"Evidencia principal": "M4b·par9"}))
    assert p.no_valida == "evidencia no coincide: M4b·par9 no existe en la cadena"


def test_la_principal_se_lee_con_cualquier_formato(revision, texto_real):
    for escrito in ("m4b.par2", "M4b-par2", "`M4b·par2`", "**M4b·par2**"):
        p = propuesta(revision, con(texto_real, **{"Evidencia principal": escrito}))
        assert p.evidencia_principal == "M4b·par2", escrito
    assert normalizar_referencia("M4b par2") == "M4b·par2"


def test_un_archivo_que_no_es_de_ceremonia_ni_de_rol_no_se_controla(revision, texto_real):
    # el archivo no admitido ya se rechaza por otro motivo; no se suma el de la evidencia
    p = propuesta(revision, con(texto_real, Archivo="docs/diseno.md"))
    assert p.no_valida == "archivo no admitido: docs/diseno.md"


def test_no_cuenta_para_m9_y_no_se_puede_aprobar(revision, texto_real):
    p = propuesta(revision, texto_real)
    datos = {**p.__dict__, "grupo": None}
    retro = SimpleNamespace(
        numero=8,
        ceremonia="retrospectiva",
        estado="terminado",
        acta={"propuestas": [datos]},
    )
    cadena = SimpleNamespace(eslabones=[retro])
    [clasificada] = _propuestas_clasificadas(cadena)
    assert clasificada["grupo"] == "no_valida"  # igual que las inválidas: fuera de M9


def test_el_acta_muestra_la_evidencia_principal_y_las_viejas_se_leen(revision, texto_real):
    p = propuesta(revision, con(texto_real, **{"Evidencia principal": "M3"}))
    lineas = _propuestas({"propuestas": [p.__dict__]})
    assert "- **Evidencia principal**: M3" in lineas
    vieja = {k: v for k, v in p.__dict__.items() if k != "evidencia_principal"}
    assert not any("Evidencia principal" in x for x in _propuestas({"propuestas": [vieja]}))
    assert marcas_de(vieja) == []
