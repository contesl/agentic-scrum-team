"""El detalle de las señales de la retrospectiva (spec 015, historia 1).

Sin modelo. La cadena es la real del 29/12 (sus actas están versionadas en `actas/`).
"""

import json
import re
from pathlib import Path

import pytest

import ceremonia.retrospectiva as retro
from ceremonia.contexto import RECORTABLES
from ceremonia.retrospectiva import armar_revision, revision_de_cadena
from validacion.metricas import Metrica, coincidencia, leer_debilidades

RAIZ = Path(__file__).resolve().parent.parent
ID = "2026-12-29_12-33-11_cadena"

pytestmark = pytest.mark.skipif(
    not (RAIZ / "actas" / ID).is_dir(), reason="falta la cadena del 29/12 en actas/"
)


@pytest.fixture(scope="module")
def revision():
    return revision_de_cadena(RAIZ, ID, ["la cadena no creó ningún sprint"])


def test_los_pares_de_m4b_traen_registros_eslabon_y_story(revision):
    detalle = revision.detalle
    assert "M4b·par1: R-4 (eslabón 3" in detalle and "y R-6 (eslabón 7" in detalle
    assert "M4b·par2: R-6 (eslabón 7" in detalle and "y R-7 (eslabón 7" in detalle
    assert "US-3" in detalle and "similitud 0.5" in detalle and "similitud 0.67" in detalle
    assert "«Validación estricta de solapamiento con descanso activo" in detalle  # texto de R-6
    assert "turno 17 (dev-bruno)" in detalle  # el turno del acta donde se escribió R-6


def test_un_par_que_cruza_eslabones_se_atribuye_al_del_registro_posterior(revision):
    par1 = revision.ubicaciones["M4b·par1"]
    assert par1.eslabones == (7,) and par1.ceremonias == {"planning"}
    assert (
        "Se atribuye al eslabón 7 (Sprint Planning), el del registro posterior" in revision.detalle
    )
    assert revision.ubicaciones["M4b·par2"].eslabones == (7,)
    assert {"M4b·par1", "M4b·par2"} <= {r for r in revision.referencias}


def test_una_metrica_agregada_dice_que_criterio_en_que_stories_y_turnos(revision):
    detalle = revision.detalle
    assert "M3 — DoR con variedad: 0.93" in detalle  # a dos decimales
    assert "0.9333" not in detalle and "0.9333" not in revision.metricas
    assert "criterio 2: motivo repetido «Tiene prioridad 1 definida en el backlog.»" in detalle
    assert "eslabón 3 (Backlog Refinement #1), US-1, turno 45 (dev-ana)" in detalle
    assert "eslabón 3 (Backlog Refinement #1), US-3, turno 75 (dev-ana)" in detalle
    assert "{" not in detalle  # nada de JSON crudo
    assert revision.ubicaciones["M3"].ceremonias == {"refinement"}
    assert "M1 —" not in revision.detalle  # M1 = 1.0 no pasa el umbral


def test_la_observacion_trae_motivo_y_eslabon(revision):
    assert "O1 — la cadena no creó ningún sprint" in revision.detalle
    assert revision.ubicaciones["O1"].ceremonias == {"planning"}


def test_cada_eslabon_tiene_su_ubicacion(revision):
    assert {f"E{n}" for n in range(9)} <= set(revision.ubicaciones)


def test_el_tope_recorta_por_senal_y_lo_dice(monkeypatch):
    monkeypatch.setattr(retro, "MAXIMO_DETALLE", 700)
    corta = revision_de_cadena(RAIZ, ID, [])
    assert corta.omitidas
    assert "Quedaron afuera por el tope de tamaño: " + ", ".join(corta.omitidas) in corta.detalle
    assert len(corta.detalle) <= 700 + 120
    # nunca a mitad de una señal: las que entran están completas
    assert corta.detalle.count("«") == corta.detalle.count("»")


def test_el_detalle_no_se_recorta_con_el_contexto():
    assert "detalle" not in RECORTABLES


def test_sin_terminos_de_debilidades_conocidas(revision):
    """Lo que escribe el programa (sin citas de las actas ni nombres de métrica) no nombra ninguna
    debilidad: ninguna entrada del registro coincide con ese texto."""
    propio = re.sub(r"«[^»]*»", "", revision.detalle)
    propio = "\n".join(x for x in propio.splitlines() if not re.match(r"(M\d|O\d)", x))
    assert propio.strip()
    for id, grupos in leer_debilidades().items():
        assert coincidencia(propio, grupos) is None, id


def test_el_codigo_del_detalle_no_lee_el_registro_de_debilidades():
    fuente = Path(retro.__file__).read_text(encoding="utf-8")
    assert "debilidades" not in fuente.lower()


def test_el_detalle_es_generico_y_determinista():
    a = revision_de_cadena(RAIZ, ID, [])
    b = revision_de_cadena(RAIZ, ID, [])
    assert a.detalle == b.detalle


def test_un_acta_con_formato_inesperado_no_impide_la_revision(tmp_path):
    cadena = {"eslabones": [{"numero": 0, "ceremonia": "refinement", "corridas": ["c0"]}]}
    actas = {"c0": {"pasos": "no es una lista", "cambios_tablero": 3}}
    metricas = [Metrica("M4b", "Pares", "d", 2, {"pares": [{"registros": ["R-1", "R-2"]}]})]
    revision = armar_revision(tmp_path, cadena, actas, metricas, [])
    assert revision.faltantes and revision.faltantes[0].startswith("detalle de las señales")
    assert revision.detalle == ""


def test_el_ejemplo_se_puede_imprimir(revision):
    json.dumps(revision.detalle)  # solo texto


# --- la agenda (historia 3) y el turno de las propuestas ---


def _agenda():
    from ceremonia.agenda import cargar_agenda
    from tablero.configuracion import cargar_equipo

    return cargar_agenda(RAIZ, "retrospectiva", cargar_equipo(RAIZ / "config" / "equipo.yaml"))


def test_la_agenda_recibe_el_detalle_y_pide_hasta_tres_con_evidencia_principal():
    agenda = _agenda()
    assert "detalle" in agenda.contexto and agenda.max_propuestas == 3
    acciones = next(p for p in agenda.pasos if p.nombre == "Acciones").se_espera
    assert "Detalle de las señales" in acciones and "hasta tres" in acciones
    assert "Evidencia principal" in acciones and "en orden" in acciones


def test_el_formato_de_la_propuesta_pide_la_evidencia_principal():
    from ceremonia.motor import INSTRUCCION_PROPUESTAS

    texto = INSTRUCCION_PROPUESTAS.format(maximo=3)
    assert "Evidencia principal:" in texto and "evidencia no coincide" in texto


# --- toda métrica del detalle trae su ubicación (regla general, no un detector) ---

CADENAS = (
    "2026-12-26_13-46-29_cadena",
    "2026-12-27_11-28-53_cadena",
    "2026-12-29_12-33-11_cadena",
)


def _sobre_el_umbral_de(id):
    from ceremonia.retrospectiva import _sobre_el_umbral
    from validacion.lector import leer_cadena
    from validacion.metricas import medir

    return [m for m in medir(leer_cadena(RAIZ, id)) if _sobre_el_umbral(m)]


@pytest.mark.parametrize("id", CADENAS)
def test_toda_metrica_sobre_el_umbral_trae_su_ubicacion(id):
    """Falla si una métrica del detalle no informa dónde está: eslabón y story, turno o registro."""
    if not (RAIZ / "actas" / id).is_dir():
        pytest.skip("falta la cadena en actas/")
    sobre = _sobre_el_umbral_de(id)
    assert sobre, "la prueba no vería ninguna métrica"
    for metrica in sobre:
        lugares = (metrica.detalle or {}).get("donde") or []
        pares = (metrica.detalle or {}).get("pares") or []
        assert lugares or pares, f"{metrica.id} no trae su ubicación"
        for lugar in lugares:
            assert lugar.get("que") and lugar.get("eslabon") is not None, (metrica.id, lugar)
            assert {"story", "turno", "registro"} & set(lugar), (metrica.id, lugar)
        for par in pares:
            assert len(par["registros"]) == 2 and len(par["ceremonias"]) == 2, (metrica.id, par)
    revision = revision_de_cadena(RAIZ, id, [])
    assert "Sin ubicación" not in revision.detalle
    assert not [f for f in revision.faltantes if f.startswith("ubicación")]


def test_una_metrica_sin_ubicacion_se_ve_y_se_anota(tmp_path):
    cadena = {"eslabones": [{"numero": 0, "ceremonia": "refinement", "corridas": ["c0"]}]}
    metricas = [Metrica("M2", "Casos", "d", 0.5, {"por_story": {"US-1": {}}})]  # sin "donde"
    revision = armar_revision(tmp_path, cadena, {"c0": {}}, metricas, [])
    assert "M2 — Casos: 0.50" in revision.detalle
    assert "Sin ubicación" in revision.detalle
    assert "ubicación de M2" in revision.faltantes
    assert "M2" not in revision.ubicaciones  # y entonces no sostiene ninguna propuesta


def test_todas_las_metricas_calculan_su_ubicacion():
    """Una métrica nueva tiene que decir dónde está: si no, esta prueba falla."""
    import inspect

    import validacion.metricas as m

    for funcion in m.METRICAS:
        if funcion in (m.m9a, m.m9b):
            continue
        fuente = inspect.getsource(funcion)
        usa = '"donde"' in fuente or '"pares"' in fuente or funcion in (m.m4, m.m4b)
        assert usa, f"{funcion.__name__} no calcula su ubicación"
