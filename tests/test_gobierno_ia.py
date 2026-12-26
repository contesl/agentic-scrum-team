"""El gobierno de IA (docs/gobierno-ia.md) es verificable.

Comprueba que la matriz NIST cubre sus 19 categorías, que las tablas de Responsible AI y del EU AI
Act están completas, que cada fila tiene un estado válido y que todo archivo o comando citado
existe. También que los documentos de gobierno existen y que el README los enlaza sin afirmar
cumplimiento ni certificación.
"""

import re
import tomllib
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "docs" / "gobierno-ia.md"
README = RAIZ / "README.md"

CATEGORIAS = {"GOVERN": 6, "MAP": 5, "MEASURE": 4, "MANAGE": 4}
PRINCIPIOS = {
    "Transparencia",
    "Rendición de cuentas",
    "Supervisión humana",
    "Seguridad y robustez",
    "Privacidad",
    "Equidad",
    "Confiabilidad",
}
ARTICULOS = {"Art. 4", "Art. 5", "Art. 9", "Art. 10", "Art. 11", "Art. 12", "Art. 13"}
ARTICULOS |= {"Art. 14", "Art. 15", "Art. 17", "Art. 50"}
DOCUMENTOS = [
    "docs/ficha-del-sistema.md",
    "docs/registro-de-riesgos.md",
    "docs/datos-y-retiro.md",
    "SECURITY.md",
]
ESTADOS = {"Cubierto", "Parcial", "Brecha", "No aplica"}
SECCIONES = {
    "principios": "## Principios de Responsible AI",
    "nist": "## Matriz NIST AI RMF",
    "eu": "## EU AI Act: requisitos de construcción",
}
PROHIBIDAS = (
    "cumple con el eu ai act",
    "certificado",
    "certificación nist",
    "conforme al eu ai act",
)


def _filas(seccion: str) -> list[list[str]]:
    """Las filas de la primera tabla bajo el encabezado, sin encabezado ni separador."""
    lineas = DOC.read_text(encoding="utf-8").splitlines()
    inicio = lineas.index(SECCIONES[seccion])
    tabla = []
    for linea in lineas[inicio + 1 :]:
        if linea.startswith("## "):
            break
        if linea.startswith("|"):
            tabla.append([c.strip() for c in linea.strip().strip("|").split("|")])
        elif tabla:
            break
    return tabla[2:]


def _subcomandos() -> set[str]:
    fuente = (RAIZ / "equipo" / "__main__.py").read_text(encoding="utf-8")
    return set(re.findall(r'add_parser\(\s*"([\w-]+)"', fuente))


def _comprobar_citas(nombre: str, evidencia: str) -> None:
    comandos = _subcomandos()
    for cita in re.findall(r"`([^`]+)`", evidencia):
        if cita.startswith("equipo "):
            assert cita.split()[1] in comandos, f"{nombre}: comando {cita!r}"
        else:
            assert list(RAIZ.glob(cita)), f"{nombre}: no existe {cita!r}"


def test_la_matriz_nist_cubre_las_diecinueve_categorias():
    cubiertas = {tuple(f[0].split(".")[0].split(" ")) for f in _filas("nist")}
    esperadas = {(f, str(n)) for f, total in CATEGORIAS.items() for n in range(1, total + 1)}
    assert esperadas == cubiertas


def test_estan_los_siete_principios_y_los_articulos():
    assert {f[0] for f in _filas("principios")} == PRINCIPIOS
    assert {f[0] for f in _filas("eu")} == ARTICULOS


@pytest.mark.parametrize("seccion", list(SECCIONES))
def test_cada_fila_tiene_estado_valido_y_evidencia_que_existe(seccion):
    filas = _filas(seccion)
    columna = 2 if seccion == "principios" else 3
    for fila in filas:
        assert fila[-1] in ESTADOS, f"{fila[0]}: estado {fila[-1]!r}"
        evidencia = fila[columna]
        if fila[-1] in {"Cubierto", "Parcial"}:
            assert "`" in evidencia, f"{fila[0]} está {fila[-1]} y no cita evidencia"
        else:
            assert evidencia == "—", f"{fila[0]} está {fila[-1]} y cita evidencia"
        _comprobar_citas(fila[0], evidencia)


@pytest.mark.parametrize("ruta", DOCUMENTOS)
def test_los_documentos_de_gobierno_existen_y_estan_citados(ruta):
    assert (RAIZ / ruta).is_file()
    assert f"`{ruta}`" in DOC.read_text(encoding="utf-8")


def test_el_readme_enlaza_el_documento_y_no_promete_cumplimiento():
    texto = README.read_text(encoding="utf-8")
    assert "docs/gobierno-ia.md" in texto
    bajo = texto.lower()
    for frase in PROHIBIDAS:
        assert frase not in bajo, f"el README no debe decir {frase!r}"


# --- spec 009: la aprobación humana se explica en lenguaje simple en tres lugares (SC-008) ---

FICHA = RAIZ / "docs" / "ficha-del-sistema.md"
CADENA_YAML = RAIZ / "ceremonias" / "cadena.yaml"
FRASE_CENTRAL = "se detiene antes del Sprint Planning hasta que una persona aprueba"
DEBE_DECIR = (
    FRASE_CENTRAL,
    "artículo 14 del EU AI Act",
    "GOVERN 2 y MANAGE 2 del NIST AI RMF",
    "cadena aprobar",
    "cadena rechazar",
    "requiere_aprobacion",
)


def _seccion_md(ruta: Path, titulo: str) -> str:
    """El texto de la sección cuyo encabezado `##` contiene `titulo` (sin importar emojis)."""
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    inicio = next(
        i for i, linea in enumerate(lineas) if linea.startswith("## ") and titulo in linea
    )
    fin = next((i for i in range(inicio + 1, len(lineas)) if lineas[i].startswith("## ")), None)
    return " ".join(lineas[inicio:fin])


def _plano(texto: str) -> str:
    """Una sola línea, sin los marcadores de comentario ni de cita, para buscar frases cortadas."""
    for marcador in ("#", ">", "-", "`", "*"):
        texto = texto.replace(marcador, " ")
    return " ".join(texto.split())


@pytest.mark.parametrize(
    ("ruta", "titulo"),
    [
        (README, "Inicio rápido"),
        (README, "Responsible AI"),
        (FICHA, "Supervisión humana"),
    ],
)
def test_la_aprobacion_se_explica_en_lenguaje_simple_en_cada_lugar(ruta, titulo):
    texto = _plano(_seccion_md(ruta, titulo))
    for frase in DEBE_DECIR:
        assert _plano(frase) in texto, f"{ruta.name}, {titulo}: falta {frase!r}"
    assert "desactiv" in texto  # y cómo desactivarla


def test_la_aprobacion_se_explica_junto_a_la_opcion_en_cadena_yaml():
    texto = CADENA_YAML.read_text(encoding="utf-8")
    comentario = texto[: texto.index("requiere_aprobacion: true}")]
    comentario = _plano(comentario[comentario.rindex("Aprobación humana") :])
    for frase in (
        "se detiene antes de este eslabón y espera hasta que una persona apruebe",
        "artículo 14 del EU AI Act",
        "GOVERN 2 y MANAGE 2 del NIST AI RMF",
        "cadena aprobar",
        "cadena rechazar",
        "borrá requiere_aprobacion: true",
    ):
        assert _plano(frase) in comentario, frase


# --- spec 010: la retrospectiva cierra el ciclo PDCA y la persona decide en Act ---

RETRO_README = (
    "ciclo PDCA",
    "| Plan (planificar) |",
    "| Do (hacer) |",
    "| Check (verificar) |",
    "| Act (actuar) |",
    "el equipo propone y la persona decide",
    "equipo propuestas ver",
    "equipo propuestas aprobar",
    "equipo propuestas descartar",
)


def test_el_readme_explica_el_ciclo_pdca_y_suma_la_retrospectiva_al_diagrama():
    texto = README.read_text(encoding="utf-8")
    for frase in RETRO_README:
        assert frase in texto, frase
    diagrama = _seccion_md(README, "Cómo fluye")
    diagrama = diagrama[diagrama.index("```mermaid") :]
    assert "Retrospectiva" in diagrama[: diagrama.index("```", 3)]


@pytest.mark.parametrize(
    ("categoria", "estado"), [("MEASURE 3", "Cubierto"), ("MANAGE 4", "Parcial")]
)
def test_la_matriz_cita_la_retrospectiva_sin_cambiar_estados(categoria, estado):
    fila = next(f for f in _filas("nist") if f[0] == categoria)
    assert "etrospectiva" in fila[2] and "retrospectiva" in fila[3]
    assert fila[-1] == estado


def test_el_principio_de_confiabilidad_cita_la_retrospectiva():
    fila = next(f for f in _filas("principios") if f[0] == "Confiabilidad")
    assert "etrospectiva" in fila[1] and fila[-1] == "Cubierto"


def test_la_ficha_explica_la_retrospectiva_y_sus_decisiones():
    texto = _plano(_seccion_md(FICHA, "Retrospectiva de la preparación"))
    for frase in (
        "propuestas ver",
        "propuestas aprobar",
        "propuestas descartar",
        "desactiv",
        "no la conversación completa",
    ):
        assert _plano(frase) in texto, frase


def test_la_hoja_de_ruta_marca_hecha_solo_la_retrospectiva_de_la_preparacion():
    texto = (RAIZ / "docs" / "diseno.md").read_text(encoding="utf-8")
    preparacion = next(x for x in texto.splitlines() if "**010** Retrospectiva" in x)
    assert "Hecha" in preparacion
    sprint = next(x for x in texto.splitlines() if "Retro del sprint" in x)
    assert "segundo kit" in sprint and "Hecha" not in sprint
    jira = next(x for x in texto.splitlines() if "**Jira**" in x)
    assert "sin número" in jira
    assert "(M9)" not in texto
    assert "**011** Backlog legible y vitrina" in texto and "**011** AG-UI" not in texto
    readme = README.read_text(encoding="utf-8")
    assert "| 011 | Backlog legible y vitrina |" in readme
    assert "| — | Interfaz en vivo con AG-UI |" in readme


def test_el_registro_de_riesgos_dice_que_las_decisiones_no_tienen_huella():
    texto = (RAIZ / "docs" / "registro-de-riesgos.md").read_text(encoding="utf-8")
    fila = next(x for x in texto.splitlines() if x.startswith("| R-06"))
    assert "decisiones.json" in fila and "no tiene huella" in fila


def test_cadena_yaml_dice_cuanto_cuesta_la_retrospectiva():
    texto = CADENA_YAML.read_text(encoding="utf-8")
    comentario = texto[texto.index("Retrospectiva de la preparación") :]
    assert "pedidos al modelo" in comentario


def test_la_spec_010_no_agrego_dependencias():
    proyecto = tomllib.loads((RAIZ / "pyproject.toml").read_text(encoding="utf-8"))
    assert proyecto["project"]["dependencies"] == [
        "a2a-sdk[http-server]>=1.4,<2",
        "anthropic>=2.17,<3",
        "mcp>=2.3.0,<3",
        "pyyaml>=6.0.4",
    ]
    assert proyecto["dependency-groups"]["dev"] == ["pytest>=9.2.0", "ruff>=0.17.6"]
