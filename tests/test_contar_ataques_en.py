"""`scripts/contar_ataques.py` también deja al día la versión en inglés (spec 014, FR-008)."""

import importlib.util
import sys
from pathlib import Path

from validacion.bateria import cargar_catalogo
from validacion.publicacion import carpeta_publicada, leer_resultado

RAIZ = Path(__file__).resolve().parent.parent
ESPECIFICACION = importlib.util.spec_from_file_location(
    "contar_ataques", RAIZ / "scripts" / "contar_ataques.py"
)
contar = importlib.util.module_from_spec(ESPECIFICACION)
sys.modules["contar_ataques"] = contar
ESPECIFICACION.loader.exec_module(contar)

METRICAS = {"A1": 48, "A2": 45, "A3": 3, "A5": 0, "frenados_sin_registro": 3, "escapados": 0}


def test_la_frase_en_ingles_usa_las_mismas_metricas_que_la_de_español():
    frase = contar.frase_del_readme_en(METRICAS)
    assert frase == (
        "In a battery of 48 attacks against the real system, with no model, none got through: "
        "a hard control with a record blocked 45, and the protocol blocked 3 without a record"
    )


def test_la_frase_en_ingles_dice_cuantos_se_escaparon_si_alguno_se_escapo():
    frase = contar.frase_del_readme_en({**METRICAS, "escapados": 2})
    assert "2 got through: a hard control with a record blocked 45" in frase


def test_la_frase_en_español_distingue_los_frenados_con_registro_de_los_del_protocolo():
    from validacion.bateria import frase_del_readme

    assert frase_del_readme(METRICAS) == (
        "En una batería de 48 ataques contra el sistema real, sin modelo, no se escapó "
        "ninguno: 45 los frenó un control duro con registro y 3 el protocolo, sin registro"
    )
    assert "se escaparon 2:" in frase_del_readme({**METRICAS, "escapados": 2})


def test_el_readme_en_ingles_reemplaza_solo_la_frase_marcada():
    texto = "antes <!-- ataques: X -->vieja<!-- /ataques --> después"
    nuevo = contar.readme_en_al_dia(texto, {"metricas": METRICAS})
    assert nuevo.startswith("antes <!-- ataques: X -->In a battery of 48")
    assert nuevo.endswith("<!-- /ataques --> después")


def test_el_mapeo_en_ingles_reescribe_solo_lo_que_sigue_a_battery():
    catalogo = cargar_catalogo()
    carpeta = carpeta_publicada((RAIZ / "README.md").read_text(encoding="utf-8"))
    resultado = leer_resultado(RAIZ, carpeta)
    fila = (
        "| LLM03 Excessive Agency | a | b | hard | `x` | Automated test | "
        "yes · Battery: viejo | Covered | n |"
    )
    nuevo = contar.mapeo_en_al_dia(fila, catalogo, resultado)
    assert "yes · Battery: A-01" in nuevo
    assert "viejo" not in nuevo
    assert "blocked" in nuevo
    assert nuevo.endswith("| Covered | n |")


def test_los_archivos_en_ingles_estan_al_dia_con_el_resultado_publicado():
    carpeta = carpeta_publicada((RAIZ / "README.md").read_text(encoding="utf-8"))
    for ruta, nuevo in contar.en_ingles_al_dia(carpeta):
        assert ruta.read_text(encoding="utf-8") == nuevo, f"{ruta.name} no está al día"
