"""La versión en inglés no se desfasa de la original (spec 014, contracts/sincronia.md).

Cada documento y su traducción tienen los mismos niveles de título en el mismo orden, la misma
cantidad de filas en cada tabla y los mismos enlaces a archivos del repo (sin contar el sufijo
`.en`). Los títulos respetan el glosario de `docs/glosario-en.md`. Los números de pruebas y de la
batería de los dos README salen de los scripts de conteo. Las pruebas de falla alteran una copia
en memoria y comprueban que la comparación avisa.
"""

import importlib.util
import re
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
GLOSARIO = RAIZ / "docs" / "glosario-en.md"

# (original, traducción)
PARES_MD = [
    ("README.md", "README.en.md"),
    ("docs/ficha-del-sistema.md", "docs/ficha-del-sistema.en.md"),
    ("docs/gobierno-ia.md", "docs/gobierno-ia.en.md"),
    ("docs/seguridad-owasp.md", "docs/seguridad-owasp.en.md"),
    ("docs/registro-de-riesgos.md", "docs/registro-de-riesgos.en.md"),
    ("docs/datos-y-retiro.md", "docs/datos-y-retiro.en.md"),
]
PAR_HTML = ("docs/guia-paso-a-paso.html", "docs/guia-paso-a-paso.en.html")
TRADUCCIONES = [en for _, en in PARES_MD] + [PAR_HTML[1]]
# Los lectores de GitHub ven un solo SECURITY.md: las dos mitades son el par.
SECURITY = "SECURITY.md"

ENLACE = re.compile(r"\]\(([^)\s]+)\)")
HREF = re.compile(r'href="([^"]+)"')
PROHIBIDAS_EN = ("complies", "compliant", "certified", "is certification")


def leer(ruta: str) -> str:
    return (RAIZ / ruta).read_text(encoding="utf-8")


def sin_en(ruta: str) -> str:
    """La ruta sin ancla ni sufijo `.en`: el mismo archivo en los dos idiomas."""
    return re.sub(r"\.en(\.\w+)$", r"\1", ruta.split("#")[0])


# --- Markdown ---


def _sin_codigo(texto: str) -> list[str]:
    """Las líneas del texto fuera de los bloques de código."""
    lineas, dentro = [], False
    for linea in texto.splitlines():
        if linea.lstrip().startswith("```"):
            dentro = not dentro
            continue
        if not dentro:
            lineas.append(linea)
    return lineas


def titulos(texto: str) -> list[tuple[int, str]]:
    return [
        (len(m.group(1)), m.group(2).strip())
        for linea in _sin_codigo(texto)
        if (m := re.match(r"^(#{1,6}) (.*)$", linea))
    ]


def tablas(texto: str) -> list[int]:
    """Las filas de cada tabla, en orden de aparición."""
    cuentas, actual = [], 0
    for linea in _sin_codigo(texto):
        if linea.startswith("|"):
            actual += 1
        elif actual:
            cuentas.append(actual)
            actual = 0
    if actual:
        cuentas.append(actual)
    return cuentas


def enlaces(texto: str) -> set[str]:
    relativos = (
        e for e in ENLACE.findall("\n".join(_sin_codigo(texto)))
        if not e.startswith(("http://", "https://", "#", "mailto:"))
    )
    return {sin_en(e) for e in relativos}


def diferencias(nombre: str, original: str, traduccion: str) -> list[str]:
    """Lo que no coincide entre un documento y su traducción (vacío si están sincronizados)."""
    problemas = []
    to, tt = titulos(original), titulos(traduccion)
    niveles_o, niveles_t = [n for n, _ in to], [n for n, _ in tt]
    if niveles_o != niveles_t:
        for i, (a, b) in enumerate(zip(niveles_o, niveles_t, strict=False)):
            if a != b:
                problemas.append(
                    f"«{nombre}»: el título {i + 1} es de nivel {a} en el original "
                    f"({to[i][1]!r}) y de nivel {b} en la traducción ({tt[i][1]!r})"
                )
                break
        else:
            problemas.append(
                f"«{nombre}»: el original tiene {len(to)} títulos y la traducción {len(tt)}"
            )
    if tablas(original) != tablas(traduccion):
        problemas.append(
            f"«{nombre}»: filas por tabla {tablas(original)} en el original y "
            f"{tablas(traduccion)} en la traducción"
        )
    en_o, en_t = enlaces(original), enlaces(traduccion)
    solo_o, solo_t = en_o - en_t, en_t - en_o
    if solo_o or solo_t:
        problemas.append(
            f"«{nombre}»: enlaces solo en el original {sorted(solo_o)}, "
            f"solo en la traducción {sorted(solo_t)}"
        )
    return problemas


# --- glosario ---


def glosario() -> list[tuple[str, str]]:
    """(español, inglés) de los términos con «en títulos = yes»."""
    terminos = []
    for linea in leer("docs/glosario-en.md").splitlines():
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) == 3 and celdas[2] == "yes":
            terminos.append((celdas[0].lower(), celdas[1].lower()))
    return terminos


def _contiene(texto: str, termino: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(termino)}(?!\w)", texto.lower()) is not None


def fallas_de_glosario(nombre: str, titulos_o: list[str], titulos_t: list[str]) -> list[str]:
    fallas = []
    for original, traducido in zip(titulos_o, titulos_t, strict=False):
        for es, en in glosario():
            if _contiene(original, es) and not _contiene(traducido, en):
                fallas.append(
                    f"«{nombre}»: el título {original!r} usa «{es}» y la traducción "
                    f"{traducido!r} no usa «{en}»"
                )
    return fallas


# --- pares de Markdown ---


@pytest.mark.parametrize(("original", "traduccion"), PARES_MD)
def test_cada_documento_y_su_traduccion_estan_sincronizados(original, traduccion):
    assert (RAIZ / traduccion).exists(), f"falta {traduccion}"
    assert diferencias(original, leer(original), leer(traduccion)) == []


@pytest.mark.parametrize(("original", "traduccion"), PARES_MD)
def test_los_titulos_respetan_el_glosario(original, traduccion):
    titulos_o = [t for _, t in titulos(leer(original))]
    titulos_t = [t for _, t in titulos(leer(traduccion))]
    assert fallas_de_glosario(original, titulos_o, titulos_t) == []


def test_el_glosario_tiene_terminos_que_controlar():
    assert ("acta", "minutes") in glosario()
    assert ("tablero", "board") in glosario()
    assert ("cadena", "chain") in glosario()
    assert ("compuerta", "gate") in glosario()
    assert ("sala limpia", "clean room") in glosario()


def test_security_bilingue_tiene_las_dos_mitades_sincronizadas():
    texto = leer(SECURITY)
    assert "\n## English\n" in texto and "\n## Español\n" in texto
    i_en, i_es = texto.index("\n## English\n"), texto.index("\n## Español\n")
    mitad_en = texto[i_en:] if i_en > i_es else texto[i_en:i_es]
    mitad_es = texto[i_es:i_en] if i_en > i_es else texto[i_es:]
    assert i_es < i_en, "el español va primero en SECURITY.md"
    assert diferencias(SECURITY, mitad_es, mitad_en) == []


# --- el HTML de la guía ---


def _titulos_html(texto: str) -> list[int]:
    return [int(n) for n in re.findall(r"<h([1-6])[\s>]", texto)]


def _filas_html(texto: str) -> list[int]:
    return [tabla.count("<tr>") for tabla in re.findall(r"<table>(.*?)</table>", texto, re.DOTALL)]


def _enlaces_html(texto: str) -> set[str]:
    return {
        sin_en(h) for h in HREF.findall(texto) if not h.startswith(("http://", "https://", "#"))
    }


def test_la_guia_y_su_traduccion_estan_sincronizadas():
    original, traduccion = leer(PAR_HTML[0]), leer(PAR_HTML[1])
    assert _titulos_html(original) == _titulos_html(traduccion)
    assert _filas_html(original) == _filas_html(traduccion)
    assert _enlaces_html(original) == _enlaces_html(traduccion)
    assert re.findall(r'<section id="([^"]+)"', original) == re.findall(
        r'<section id="([^"]+)"', traduccion
    )
    assert '<html lang="en">' in traduccion


# --- las pruebas de falla: alterar una copia en memoria y ver que avisa ---


def test_una_seccion_solo_en_el_original_hace_fallar_la_comparacion():
    original = leer("docs/datos-y-retiro.md") + "\n## Una sección nueva\n\nTexto.\n"
    problemas = diferencias("docs/datos-y-retiro.md", original, leer("docs/datos-y-retiro.en.md"))
    assert problemas and "docs/datos-y-retiro.md" in problemas[0]


def test_una_fila_de_tabla_solo_en_el_original_hace_fallar_la_comparacion():
    original = leer("docs/datos-y-retiro.md").replace(
        "| Log de cada agente |", "| Fila nueva | x | y |\n| Log de cada agente |"
    )
    problemas = diferencias("x", original, leer("docs/datos-y-retiro.en.md"))
    assert any("filas por tabla" in p for p in problemas)


def test_un_enlace_solo_en_la_traduccion_hace_fallar_la_comparacion():
    traduccion = leer("docs/datos-y-retiro.en.md") + "\nVer [algo](docs/diseno.md).\n"
    problemas = diferencias("x", leer("docs/datos-y-retiro.md"), traduccion)
    assert any("enlaces solo" in p for p in problemas)


def test_un_titulo_sin_el_termino_del_glosario_hace_fallar_la_prueba():
    fallas = fallas_de_glosario("x", ["La cadena completa"], ["The complete series"])
    assert fallas and "chain" in fallas[0]
    assert fallas_de_glosario("x", ["La cadena completa"], ["The complete chain"]) == []


# --- enlaces, lenguaje y números de las traducciones ---


def _ignorado_por_git(ruta: str) -> bool:
    return subprocess.run(["git", "check-ignore", "-q", ruta], cwd=RAIZ).returncode == 0


@pytest.mark.parametrize("traduccion", TRADUCCIONES)
def test_cada_enlace_relativo_existe_y_git_no_lo_ignora(traduccion):
    base = (RAIZ / traduccion).parent
    texto = leer(traduccion)
    crudos = ENLACE.findall(texto) + HREF.findall(texto)
    for e in crudos:
        if e.startswith(("http://", "https://", "#", "mailto:")):
            continue
        ruta = (base / e.split("#")[0]).resolve()
        assert ruta.exists(), f"{traduccion}: el enlace {e} no existe"
        relativa = ruta.relative_to(RAIZ).as_posix()
        assert not _ignorado_por_git(relativa), f"{traduccion}: {relativa} lo ignora git"


@pytest.mark.parametrize("traduccion", TRADUCCIONES)
def test_los_enlaces_apuntan_al_ingles_cuando_existe(traduccion):
    texto = leer(traduccion)
    for texto_enlace, e in re.findall(r"\[([^\]]*)\]\(([^)\s]+)\)", texto):
        if e.startswith(("http://", "https://", "#", "mailto:")) or texto_enlace == "Español":
            continue
        ruta = e.split("#")[0]
        if ruta.endswith("/") or not re.search(r"\.\w+$", ruta):
            continue  # una carpeta o un archivo sin extensión no tiene versión en inglés
        if ruta in ("README.md", "SECURITY.md"):
            continue  # el README en español se cita como original; SECURITY es un solo archivo
        if not re.search(r"\.en\.\w+$", ruta):
            tentativa = re.sub(r"(\.\w+)$", r".en\1", ruta)
            base = (RAIZ / traduccion).parent
            assert not (base / tentativa).exists(), f"{traduccion}: {e} tiene versión en inglés"


@pytest.mark.parametrize("traduccion", [*TRADUCCIONES, SECURITY])
def test_el_lenguaje_es_de_autoevaluacion_no_de_certificacion(traduccion):
    bajo = leer(traduccion).lower()
    for frase in PROHIBIDAS_EN:
        assert frase not in bajo, f"{traduccion} no debe decir {frase!r}"


@pytest.mark.parametrize(
    "traduccion", ["README.en.md", "docs/gobierno-ia.en.md", "docs/seguridad-owasp.en.md"]
)
def test_se_declara_que_es_una_autoevaluacion_y_que_esta_mapeado(traduccion):
    bajo = leer(traduccion).lower()
    assert "self-assessment" in bajo
    assert "mapped to" in bajo or "mapping" in bajo


@pytest.mark.parametrize(
    "traduccion",
    [
        "docs/ficha-del-sistema.en.md",
        "docs/gobierno-ia.en.md",
        "docs/seguridad-owasp.en.md",
        "docs/registro-de-riesgos.en.md",
        "docs/datos-y-retiro.en.md",
    ],
)
def test_los_archivos_citados_como_evidencia_existen(traduccion):
    for token in re.findall(r"`([^`\s]+)`", leer(traduccion)):
        generado = token.startswith(("actas/", "datos/", "logs/", "ataques/"))
        if "/" in token and not generado and re.fullmatch(
            r"[\w./-]+\.(py|md|yaml|yml|json|html|lock|example|db)", token
        ):
            assert (RAIZ / token).exists(), f"{traduccion} cita {token}, que no existe"


def _cargar(nombre: str):
    especificacion = importlib.util.spec_from_file_location(
        nombre, RAIZ / "scripts" / f"{nombre}.py"
    )
    modulo = importlib.util.module_from_spec(especificacion)
    sys.modules[nombre] = modulo
    especificacion.loader.exec_module(modulo)
    return modulo


def test_los_dos_readme_dicen_los_mismos_numeros_de_pruebas():
    contar = _cargar("contar_pruebas")
    assert contar.numeros_de(leer("README.md")) == contar.numeros_de(leer("README.en.md"))
    assert all(contar.numeros_de(leer("README.en.md")))


def test_los_dos_readme_citan_la_misma_bateria_y_el_ingles_esta_al_dia():
    ataques = _cargar("contar_ataques")
    marca = re.compile(r"<!-- ataques: (\S+) -->")
    assert marca.search(leer("README.md")).group(1) == marca.search(leer("README.en.md")).group(1)
    carpeta = marca.search(leer("README.en.md")).group(1)
    for ruta, nuevo in ataques.en_ingles_al_dia(carpeta):
        assert ruta.read_text(encoding="utf-8") == nuevo, f"{ruta.name} no está al día"


def test_el_readme_en_ingles_explica_la_evidencia_en_español():
    texto = leer("README.en.md")
    for frase in ("evidence produced by the system", "in Spanish", "Draft, Prioritized"):
        assert frase in texto
    assert "[Español](README.md) · [English](README.en.md)" in texto.splitlines()[0]
    assert "[Español](README.md) · [English](README.en.md)" in leer("README.md").splitlines()[0]


def test_claude_md_pide_actualizar_la_version_en_ingles():
    assert "versión en inglés" in leer("CLAUDE.md")


def test_el_readme_en_ingles_tiene_la_vitrina_y_el_parrafo_de_gobierno():
    texto = leer("README.en.md")
    assert re.search(r"^## .*Showcase.*$", texto, re.MULTILINE)
    inicio = texto.index("**Governance by design for AI agents.**")
    parrafo = texto[inicio : texto.index("\n\n", inicio)]
    for esperado in ("docs/gobierno-ia.en.md", "docs/seguridad-owasp.en.md", "self-assessment"):
        assert esperado in parrafo
    assert "<!-- ataques:" in parrafo
