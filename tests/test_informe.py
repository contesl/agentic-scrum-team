"""Informe de medición y comparación (spec 005, contracts/metricas.md, FR-001, FR-002, FR-010)."""

import json

import actas_sinteticas as s
import pytest

from validacion.informe import (
    armar_informe,
    armar_markdown,
    armar_markdown_comparacion,
    comparar,
    escribir,
    medir_cadena,
    resumen_terminal,
)
from validacion.lector import leer_cadena
from validacion.metricas import medir

BASE = "2026-12-06_10-00-00_cadena"
NUEVA = "2026-12-07_10-00-00_cadena"
IDS = [*(f"M{n}" for n in range(1, 8)), "M3b.a", "M3b.b", "M3b.c", "M4b", "M8", "M9.a", "M9.b"]
CLAVES_METRICA = {
    "id", "nombre", "definicion", "valor", "aproximacion", "meta", "referencia", "no_aplica",
    "detalle",
}  # fmt: skip


def informe_de(tmp_path, id=s.ID, referencia=None):
    cadena = leer_cadena(tmp_path, id)
    return armar_informe(cadena, medir(cadena, referencia))


# --- metricas.json ---


def test_metricas_json_tiene_los_campos_del_contrato(tmp_path):
    s.corrida_1_sintetica(tmp_path)
    informe = informe_de(tmp_path)
    assert informe["version"] == 1
    assert informe["cadena"] == s.ID and informe["estado"] == "terminada"
    assert informe["eslabones_medidos"] == list(range(8))
    assert informe["codigo"] == {"commit": "ec80634", "cambios_sin_commitear": False}
    assert informe["proveedor_modelo"] == ["compatible, modelo-de-prueba"]
    assert informe["stories"] == 3
    assert [m["id"] for m in informe["metricas"]] == IDS
    for metrica in informe["metricas"]:
        assert set(metrica) == CLAVES_METRICA
        assert metrica["nombre"] and metrica["definicion"]
    json.dumps(informe, ensure_ascii=False)  # serializable


def test_codigo_es_null_en_las_cadenas_viejas(tmp_path):
    s.acta_de_la_spec_003(tmp_path)
    assert informe_de(tmp_path)["codigo"] is None


def test_una_cadena_cortada_informa_lo_medido_y_lo_que_falta(tmp_path):
    s.cadena_cortada(tmp_path)
    informe = informe_de(tmp_path)
    assert informe["estado"] == "cortada"
    assert informe["eslabones_medidos"] == [0, 1, 2, 3]
    assert informe["eslabones_sin_medir"] == [4, 5, 6, 7]
    assert len(informe["metricas"]) == 14


def test_la_referencia_solo_aparece_si_se_mide_con_una_cadena_base(tmp_path):
    s.corrida_1_sintetica(tmp_path, id=BASE)
    s.corrida_1_sintetica(tmp_path, id=NUEVA)
    sin = informe_de(tmp_path, NUEVA)
    assert all(m["referencia"] is None for m in sin["metricas"])
    con = informe_de(tmp_path, NUEVA, referencia=leer_cadena(tmp_path, BASE))
    por_id = {m["id"]: m for m in con["metricas"]}
    assert por_id["M5"]["referencia"] == 4 and por_id["M1"]["referencia"] == 0.0


# --- metricas.md ---


def test_metricas_md_sale_del_json_en_espanol(tmp_path):
    s.corrida_1_sintetica(tmp_path)
    informe = informe_de(tmp_path)
    texto = armar_markdown(informe)
    assert texto.startswith(f"# Medición de la cadena {s.ID}")
    assert "| Métrica | Valor | Meta | Referencia |" in texto
    for id in IDS:
        assert f"## {id}" in texto
    assert "aproximación" in texto.lower()
    assert texto.count("Aproximación:") == 8  # M2, M4, M3b.b, M3b.c, M4b, M8, M9.a y M9.b
    assert "ec80634" in texto  # el commit del código


def test_metricas_md_dice_que_una_metrica_no_aplica_y_por_que(tmp_path):
    s.sin_refinement(tmp_path)
    texto = armar_markdown(informe_de(tmp_path))
    assert "no aplica" in texto.lower() and "Refinement" in texto


def test_metricas_md_de_una_cadena_cortada_lista_los_eslabones_que_faltan(tmp_path):
    s.cadena_cortada(tmp_path)
    assert "Eslabones sin medir: 4, 5, 6, 7" in armar_markdown(informe_de(tmp_path))


# --- repetibilidad, escritura atómica y sin secretos ---


def test_medir_dos_veces_da_archivos_identicos(tmp_path):
    s.corrida_1_sintetica(tmp_path)
    medir_cadena(tmp_path, s.ID)
    primero = {
        n: (tmp_path / "actas" / s.ID / n).read_bytes() for n in ("metricas.json", "metricas.md")
    }
    medir_cadena(tmp_path, s.ID)
    for nombre, contenido in primero.items():
        assert (tmp_path / "actas" / s.ID / nombre).read_bytes() == contenido


def test_la_escritura_es_atomica_y_no_deja_temporales(tmp_path):
    s.corrida_1_sintetica(tmp_path)
    medir_cadena(tmp_path, s.ID)
    carpeta = tmp_path / "actas" / s.ID
    assert not list(carpeta.glob("*.tmp"))
    assert (carpeta / "metricas.json").is_file() and (carpeta / "metricas.md").is_file()


def test_escribir_pasa_por_ocultar(tmp_path):
    clave = "AIza-clave-de-prueba-que-no-se-muestra"
    escribir(
        tmp_path, "metricas", {"dato": clave}, f"# {clave}\n", lambda t: t.replace(clave, "***")
    )
    for nombre in ("metricas.json", "metricas.md"):
        texto = (tmp_path / nombre).read_text(encoding="utf-8")
        assert clave not in texto and "***" in texto


def test_medir_cadena_no_cita_texto_de_los_agentes_pero_aplica_ocultar(tmp_path):
    s.corrida_1_sintetica(tmp_path)
    ocultadas = []
    medir_cadena(tmp_path, s.ID, ocultar=lambda t: ocultadas.append(1) or t)
    assert len(ocultadas) == 2  # el JSON y el Markdown


# --- comparación ---


def metricas_con_valor(tmp_path, id, cortadas, ediciones=0):
    """Una cadena con M5 = `cortadas` (turnos con respuesta cortada) y M1 = 1.0 si `ediciones`."""
    corte = "Texto.\n[Respuesta cortada: contexto]"
    turnos = [s.turno(n, "sm", corte) for n in range(cortadas)]
    refinement = s.eslabon(
        "refinement",
        pasos=[s.paso("3.5", "Ready", "exposicion", turnos=turnos)],
        resultados=[s.resultado("US-1")],
        cambios=[s.cambio("editar_story", "US-1", "po", {"descripcion": ("a", "b")})]
        if ediciones
        else [],
    )
    s.escribir_cadena(tmp_path, [refinement], id=id)
    cadena = leer_cadena(tmp_path, id)
    return cadena, medir(cadena)


def por_id(comparacion, id):
    return next(f for f in comparacion["metricas"] if f["id"] == id)


def test_comparar_con_una_cadena_por_lado(tmp_path):
    s.corrida_1_sintetica(tmp_path, id=BASE)
    s.cadena_cortada(tmp_path, id=NUEVA)
    base = [(leer_cadena(tmp_path, BASE), None)]
    nuevas = [(leer_cadena(tmp_path, NUEVA), None)]
    comparacion = comparar([(c, medir(c)) for c, _ in nuevas], [(c, medir(c)) for c, _ in base])
    assert comparacion["version"] == 1
    assert comparacion["nuevas"] == [NUEVA] and comparacion["base"] == [BASE]
    assert [f["id"] for f in comparacion["metricas"]] == IDS
    m5 = por_id(comparacion, "M5")
    claves = ("minimo", "maximo", "promedio", "valores")
    assert {k: m5["base"][k] for k in claves} == {
        "minimo": 4, "maximo": 4, "promedio": 4, "valores": [4]
    }  # fmt: skip
    assert m5["nueva"]["promedio"] == 0
    assert m5["diferencia"] == -4
    assert m5["conclusion"] == "mejoró" and m5["cumple_meta"] is True
    assert "una sola corrida de la versión base" in comparacion["limitaciones"]


def test_con_varias_cadenas_por_lado_calcula_minimo_maximo_y_promedio(tmp_path):
    base = [metricas_con_valor(tmp_path, f"2026-12-06_10-0{n}-00_cadena", 4) for n in (1, 2)]
    nuevas = [
        metricas_con_valor(tmp_path, f"2026-12-07_10-0{n}-00_cadena", v)
        for n, v in ((1, 0), (2, 2))
    ]
    comparacion = comparar(nuevas, base)
    m5 = por_id(comparacion, "M5")
    claves = ("minimo", "maximo", "promedio", "valores")
    assert {k: m5["nueva"][k] for k in claves} == {
        "minimo": 0, "maximo": 2, "promedio": 1.0, "valores": [0, 2]
    }  # fmt: skip
    assert m5["base"]["valores"] == [4, 4]
    assert m5["diferencia"] == -3.0
    assert m5["conclusion"] == "mejoró"  # los rangos [0, 2] y [4, 4] no se solapan
    assert comparacion["limitaciones"] == []


def test_si_los_rangos_se_solapan_no_se_distingue(tmp_path):
    base = [
        metricas_con_valor(tmp_path, f"2026-12-06_10-0{n}-00_cadena", v)
        for n, v in ((1, 1), (2, 3))
    ]
    nuevas = [
        metricas_con_valor(tmp_path, f"2026-12-07_10-0{n}-00_cadena", v)
        for n, v in ((1, 2), (2, 4))
    ]
    m5 = por_id(comparar(nuevas, base), "M5")
    assert m5["conclusion"] == "no se distingue"
    assert m5["cumple_meta"] is False  # la meta fija de M5 es 0


def test_el_sentido_de_la_meta_decide_mejoro_o_empeoro(tmp_path):
    base = [metricas_con_valor(tmp_path, "2026-12-06_10-01-00_cadena", 0, ediciones=0)]
    nuevas = [metricas_con_valor(tmp_path, "2026-12-07_10-01-00_cadena", 0, ediciones=1)]
    comparacion = comparar(nuevas, base)
    assert por_id(comparacion, "M1")["conclusion"] == "mejoró"  # M1: mayor es mejor
    peor = comparar(base, nuevas)
    assert por_id(peor, "M1")["conclusion"] == "empeoró"
    assert por_id(comparacion, "M1")["cumple_meta"] is True


def test_una_metrica_que_no_aplica_en_un_lado_no_se_compara(tmp_path):
    s.corrida_1_sintetica(tmp_path, id=BASE)
    s.sin_refinement(tmp_path, id=NUEVA)
    c_base, c_nueva = leer_cadena(tmp_path, BASE), leer_cadena(tmp_path, NUEVA)
    m1 = por_id(comparar([(c_nueva, medir(c_nueva))], [(c_base, medir(c_base))]), "M1")
    assert m1["conclusion"] == "no aplica" and m1["diferencia"] is None


def test_con_distinta_cantidad_de_stories_muestra_el_valor_normalizado_por_story(tmp_path):
    s.corrida_1_sintetica(tmp_path, id=BASE)  # 3 stories
    s.sin_estimaciones(tmp_path, id=NUEVA)
    c_base, c_nueva = leer_cadena(tmp_path, BASE), leer_cadena(tmp_path, NUEVA)
    comparacion = comparar([(c_nueva, medir(c_nueva))], [(c_base, medir(c_base))])
    m5 = por_id(comparacion, "M5")
    assert m5["base"]["por_story"] == pytest.approx(4 / 3)
    assert m5["nueva"]["por_story"] is not None


def test_una_meta_informativa_se_muestra_sin_meta_y_se_lee_a_mano(tmp_path):
    s.corrida_1_sintetica(tmp_path, id=BASE)
    s.cadena_cortada(tmp_path, id=NUEVA)
    c_base, c_nueva = leer_cadena(tmp_path, BASE), leer_cadena(tmp_path, NUEVA)
    informe = armar_informe(c_base, medir(c_base))
    fila = next(x for x in armar_markdown(informe).splitlines() if x.startswith("| M4b"))
    assert "sin meta" in fila
    assert any("M4b" in x and "[sin meta" in x for x in resumen_terminal(informe))
    comparacion = comparar([(c_nueva, medir(c_nueva))], [(c_base, medir(c_base))])
    assert por_id(comparacion, "M4b")["conclusion"] == "se lee a mano"


def test_comparacion_md_y_archivos(tmp_path):
    s.corrida_1_sintetica(tmp_path, id=BASE)
    s.cadena_cortada(tmp_path, id=NUEVA)
    c_base, c_nueva = leer_cadena(tmp_path, BASE), leer_cadena(tmp_path, NUEVA)
    comparacion = comparar([(c_nueva, medir(c_nueva))], [(c_base, medir(c_base))])
    texto = armar_markdown_comparacion(comparacion)
    assert texto.startswith("# Comparación")
    assert "| M5 |" in texto and "mejoró" in texto
    assert BASE in texto and NUEVA in texto
    assert "ec80634" in texto  # el commit de la cadena base
    assert "desconocido" in texto  # la nueva no tiene bloque `codigo`


# --- spec 010: el contexto de la retrospectiva va aparte de M5 (FR-023) ---


def test_el_recorte_de_la_retrospectiva_se_informa_aparte(tmp_path):
    corte = s.turno(1, "sm", "Texto.\n[Respuesta cortada: contexto]")
    s.cadena_con_retrospectiva(
        tmp_path,
        pasos=[s.paso("1", "Qué salió bien", turnos=[corte])],
        contexto_recortado=["archivos"],
    )
    informe = informe_de(tmp_path)
    assert informe["retrospectiva"] == {
        "respuestas_cortadas": 1,
        "bloques_recortados": ["archivos"],
    }
    texto = armar_markdown(informe)
    assert "## Contexto de la retrospectiva (no entra en M5)" in texto
    assert "- Respuestas cortadas: 1" in texto and "- Bloques recortados: archivos" in texto


def test_sin_retrospectiva_el_informe_no_la_nombra(tmp_path):
    s.corrida_1_sintetica(tmp_path)
    informe = informe_de(tmp_path)
    assert informe["retrospectiva"] is None
    assert "Contexto de la retrospectiva" not in armar_markdown(informe)
