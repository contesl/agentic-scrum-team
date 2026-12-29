"""La vitrina del README (spec 011, contracts/vitrina.md): enlaces que existen y no se ignoran."""

import re
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
README = RAIZ / "README.md"
EJEMPLO = "2026-12-29_12-33-11_cadena"
PUBLICADAS = (
    "2026-12-06_11-51-51_cadena",
    "2026-12-07_13-39-09_cadena",
    "2026-12-08_11-21-34_cadena",
    "2026-12-09_18-42-45_cadena",
    "2026-12-10_17-56-35_cadena",
    "2026-12-26_13-46-29_cadena",
    "2026-12-27_11-28-53_cadena",
    EJEMPLO,
)
NO_PUBLICADAS = ("2026-12-06_11-32-30_cadena", "2026-12-27_11-08-42_cadena")
LUGAR_PREVISTO = "<!-- lugar previsto: entregables de la spec 012 -->"  # lo llenó la spec 012
PIE = "**Con una corrida propia**"
ENLACE = re.compile(r"\]\(([^)\s]+)\)")


def _seccion(titulo: str) -> str:
    """El texto de la sección `##` cuyo encabezado contiene `titulo`, sin importar el emoji."""
    texto = README.read_text(encoding="utf-8")
    inicio = next(m.end() for m in re.finditer(rf"^## .*{titulo}.*$", texto, re.MULTILINE))
    fin = re.search(r"^## ", texto[inicio:], re.MULTILINE)
    return texto[inicio : inicio + fin.start()] if fin else texto[inicio:]


def _parrafo_de_gobierno() -> str:
    texto = README.read_text(encoding="utf-8")
    inicio = texto.index("**Gobierno por diseño para agentes de IA.**")
    return texto[inicio : texto.index("\n\n", inicio)]


def _enlaces(texto: str) -> list[str]:
    return ENLACE.findall(texto)


def _relativos(texto: str) -> list[str]:
    return [e for e in _enlaces(texto) if not e.startswith(("http://", "https://", "#"))]


def _ignorado_por_git(ruta: str) -> bool:
    return subprocess.run(["git", "check-ignore", "-q", ruta], cwd=RAIZ).returncode == 0


# --- la vitrina: enlaces (FR-018, FR-019) ---


def test_hay_una_seccion_vitrina_entre_el_indice_y_en_pocas_palabras():
    texto = README.read_text(encoding="utf-8")
    vitrina = re.search(r"^## .*Vitrina.*$", texto, re.MULTILINE)
    pocas = re.search(r"^## .*En pocas palabras.*$", texto, re.MULTILINE)
    assert vitrina and pocas and vitrina.start() < pocas.start()
    assert "[Vitrina](#-vitrina)" in texto[: vitrina.start()]  # y figura en el índice de arriba


@pytest.mark.parametrize("ruta", sorted({e.split("#")[0] for e in _relativos(_seccion("Vitrina"))}))
def test_cada_enlace_relativo_de_la_vitrina_existe_y_git_no_lo_ignora(ruta):
    assert (RAIZ / ruta).exists(), f"{ruta} no existe"
    assert not _ignorado_por_git(ruta), f"{ruta} está ignorado por git: no estaría en el público"


def test_los_enlaces_a_actas_son_solo_de_las_cadenas_publicadas():
    for ruta in _relativos(_seccion("Vitrina")):
        if ruta.startswith("actas/"):
            carpeta = ruta.split("/")[1]
            assert carpeta in PUBLICADAS, f"{ruta}: la cadena no está publicada"
            assert carpeta not in NO_PUBLICADAS


def test_los_enlaces_externos_se_revisan_por_su_forma():
    externos = [e for e in _enlaces(_seccion("Vitrina")) if e.startswith(("http://", "https://"))]
    assert externos, "la vitrina tiene que enlazar al CI"
    for enlace in externos:
        assert enlace.startswith("https://"), enlace
    ci = [e for e in externos if "/actions/" in e]
    assert len(ci) == 1 and ci[0].startswith("https://github.com/")


def test_la_vitrina_enlaza_al_mapeo_a_owasp_en_el_lugar_que_dejo_la_spec_011():
    """La spec 012 llenó el lugar previsto: el enlace está en "Y después", antes del pie."""
    vitrina = _seccion("Vitrina")
    assert LUGAR_PREVISTO not in vitrina  # ya no hay lugar vacío
    recorrido = vitrina.index("Recorrido de cinco minutos")
    despues = vitrina.index("Y después")
    enlace = vitrina.index("(docs/seguridad-owasp.md)")
    assert recorrido < despues < enlace < vitrina.index(PIE)
    assert (RAIZ / "docs" / "seguridad-owasp.md").is_file()


def test_el_parrafo_de_gobierno_menciona_owasp_sin_prometer_cumplimiento():
    parrafo = _parrafo_de_gobierno()
    assert "listas de riesgos de OWASP para LLM y agentes" in parrafo
    assert "docs/seguridad-owasp.md" in parrafo
    assert "no una certificación" in parrafo
    for frase in ("cumple", "certificado"):
        assert frase not in README.read_text(encoding="utf-8").lower()


def test_el_pie_dice_que_abrir_tras_una_corrida_propia_y_como_hacer_el_backlog():
    pie = _seccion("Vitrina").split(PIE)[1]
    for frase in (
        "resumen.md",
        "backlog.md",
        "equipo propuestas ver",
        "uv run python -m equipo backlog <id_de_la_cadena>",
    ):
        assert frase in pie, f"el pie no dice {frase!r}"


def test_las_actas_publicadas_estan_versionadas_con_su_backlog_y_las_otras_no():
    for id in PUBLICADAS:
        assert (RAIZ / "actas" / id / "backlog.md").is_file(), id
        assert not _ignorado_por_git(f"actas/{id}/backlog.md"), id
    assert not _ignorado_por_git("actas/LEEME.md")
    for id in NO_PUBLICADAS:
        assert _ignorado_por_git(f"actas/{id}/cadena.json"), id
    assert _ignorado_por_git("actas/2026-12-05_13-42-02_refinement/acta.md")


# --- gobierno por diseño y recorrido de cinco minutos (FR-021, SC-005) ---

PASOS = (
    ("backlog.md",),
    ("resumen.md", "decisiones.json"),
    ("docs/gobierno-ia.md",),
    ("docs/registro-de-riesgos.md",),
    ("/actions/",),
)


def test_el_parrafo_de_gobierno_esta_debajo_del_titulo_y_antes_de_las_insignias():
    texto = README.read_text(encoding="utf-8")
    titulo = texto.index("# 🤖 Scrum agéntico")
    parrafo = texto.index("**Gobierno por diseño para agentes de IA.**")
    assert titulo < texto.index("Conversan por A2A") < parrafo < texto.index("![Python]")
    assert parrafo < texto.index("[Qué es](#-qué-es)")


def test_el_parrafo_nombra_los_tres_marcos_enlaza_la_matriz_y_no_promete_cumplimiento():
    parrafo = _parrafo_de_gobierno()
    for marco in ("Responsible AI", "NIST AI RMF", "EU AI Act"):
        assert marco in parrafo
    assert "docs/gobierno-ia.md" in _relativos(parrafo)
    for frase in ("cumple con el eu ai act", "certificado", "conforme al eu ai act"):
        assert frase not in parrafo.lower()
    assert "autoevaluación" in parrafo


def test_el_parrafo_nombra_los_controles_que_no_dependen_del_modelo():
    parrafo = _parrafo_de_gobierno().lower()
    for control in ("permisos", "clave", "aprueba", "historial", "maliciosa"):
        assert control in parrafo, f"el párrafo no nombra el control: {control}"


def test_el_parrafo_enlaza_solo_a_archivos_que_existen():
    for ruta in _relativos(_parrafo_de_gobierno()):
        assert (RAIZ / ruta.split("#")[0]).exists(), ruta


def test_el_recorrido_tiene_cinco_pasos_en_orden_y_cada_uno_con_un_enlace():
    vitrina = _seccion("Vitrina")
    recorrido = vitrina[vitrina.index("Recorrido de cinco minutos") : vitrina.index("Y después")]
    filas = [f for f in recorrido.splitlines() if re.match(r"\|\s*[1-5]\s*\|", f)]
    assert [f.split("|")[1].strip() for f in filas] == ["1", "2", "3", "4", "5"]
    for fila, esperados in zip(filas, PASOS, strict=True):
        enlaces = _enlaces(fila)
        assert enlaces, f"el paso {fila.split('|')[1].strip()} no tiene enlace"
        for parte in esperados:
            assert any(parte in e for e in enlaces), f"falta {parte} en: {fila}"


def test_el_nombre_del_proyecto_no_cambia():
    assert "# 🤖 Scrum agéntico" in README.read_text(encoding="utf-8")
