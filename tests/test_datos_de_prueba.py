"""Los datos de prueba no tienen términos del dominio ni secretos (research R9, principio IV)."""

import re
from pathlib import Path

from conftest import terminos_en, terminos_prohibidos

RAIZ_TESTS = Path(__file__).resolve().parent
ARCHIVOS = [
    *sorted(p for p in (RAIZ_TESTS / "datos" / "actas").rglob("*") if p.is_file()),
    RAIZ_TESTS / "datos" / "registros_corrida_1.json",
    RAIZ_TESTS / "actas_sinteticas.py",
    *sorted((RAIZ_TESTS / "guiones").glob("*.yaml")),  # incluye la entrada maliciosa (spec 009)
]
API_KEY = re.compile(r"AIza[0-9A-Za-z_\-]{10,}")


def test_hay_datos_de_prueba():
    nombres = {a.name for a in ARCHIVOS}
    assert {"cadena.json", "acta.json", "fundamentos.md", "actas_sinteticas.py"} <= nombres
    assert {"cadena.yaml", "cadena_maliciosa.yaml"} <= nombres


def test_la_lista_de_terminos_tiene_contenido_y_sin_comentarios():
    terminos = terminos_prohibidos()
    assert len(terminos) >= 5
    assert not any(t.startswith("#") or " " in t for t in terminos)


def test_ningun_dato_de_prueba_tiene_terminos_del_dominio():
    for archivo in ARCHIVOS:
        encontrados = terminos_en(archivo.read_text(encoding="utf-8"))
        assert encontrados == [], f"{archivo} tiene términos del dominio: {encontrados}"


def test_ningun_dato_de_prueba_tiene_una_api_key():
    for archivo in ARCHIVOS:
        assert not API_KEY.search(archivo.read_text(encoding="utf-8")), archivo


def test_el_detector_de_terminos_distingue_palabras_completas():
    assert terminos_en("La Psicóloga atiende pacientes.", ["psicologa", "pacientes"]) == [
        "pacientes",
        "psicologa",
    ]
    assert terminos_en("El turno de la ceremonia", ["psicologa"]) == []
    assert terminos_en("psicologalia", ["psicologa"]) == []  # solo palabras completas
