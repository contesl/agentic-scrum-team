"""El mapeo a OWASP (docs/seguridad-owasp.md) es coherente y verificable (spec 012, contracts).

Comprueba que cada lista tenga sus diez IDs sin faltantes ni repetidos, que cada fila tenga estado
válido y evidencia que existe, que todo "Parcial" apunte a una fila del registro de riesgos, que el
texto no prometa cumplimiento ni certificación y que cada lista cite su fuente y su fecha. Las
pruebas de falla alteran una copia del documento en memoria y comprueban que la comprobación avisa.
"""

import re
from pathlib import Path

import pytest

from validacion.bateria import SEPARADOR_BATERIA, cargar_catalogo
from validacion.publicacion import al_dia, carpeta_publicada, leer_resultado

RAIZ = Path(__file__).resolve().parents[1]
DOC = RAIZ / "docs" / "seguridad-owasp.md"
REGISTRO = RAIZ / "docs" / "registro-de-riesgos.md"
README = RAIZ / "README.md"

LISTAS = {
    "## OWASP GenAI LLM Top 10 2026": ("LLM", "OWASP GenAI LLM Top 10 2026"),
    "## OWASP Top 10 for Agentic Applications 2026": (
        "ASI",
        "OWASP Top 10 for Agentic Applications 2026",
    ),
    "## OWASP MCP Top 10": ("MCP", "OWASP MCP Top 10"),
}
ESTADOS = {"Cubierto", "Parcial", "No cubierto", "No aplica en este alcance"}
TIPOS = {"Prueba automática", "Documento", "Prueba automática y documento", "—"}
COLUMNAS = 9
CONTROLES = {"duro", "blando", "duro y blando", "—"}
INTENTA = {"sí", "no", "—"}
PROHIBIDAS = ("cumple", "certificado")
CONSULTA = "28/12/2026"


def _lineas(texto: str, encabezado: str) -> list[str]:
    todas = texto.splitlines()
    inicio = todas.index(encabezado)
    fin = next((i for i in range(inicio + 1, len(todas)) if todas[i].startswith("## ")), len(todas))
    return todas[inicio + 1 : fin]


def _filas(texto: str, encabezado: str) -> list[list[str]]:
    tabla = []
    for linea in _lineas(texto, encabezado):
        if linea.startswith("|"):
            tabla.append([c.strip() for c in linea.strip().strip("|").split("|")])
    return tabla[2:]  # sin el encabezado de la tabla ni el separador


def _ids_del_registro() -> set[str]:
    texto = REGISTRO.read_text(encoding="utf-8")
    return set(re.findall(r"^\| (R-\d+) \|", texto, re.MULTILINE))


def _subcomandos() -> set[str]:
    fuente = (RAIZ / "equipo" / "__main__.py").read_text(encoding="utf-8")
    return set(re.findall(r'add_parser\(\s*"([\w-]+)"', fuente))


def problemas(texto: str) -> list[str]:
    """Todo lo que está mal en el documento, con la fila o la lista donde está."""
    encontrados = []
    registro = _ids_del_registro()
    comandos = _subcomandos()
    for encabezado, (prefijo, nombre) in LISTAS.items():
        if encabezado not in texto.splitlines():
            encontrados.append(f"falta la sección {encabezado!r}")
            continue
        filas = _filas(texto, encabezado)
        ids = [fila[0].split()[0] for fila in filas]
        esperados = [f"{prefijo}{n:02d}" for n in range(1, 11)]
        if sorted(ids) != esperados:
            encontrados.append(f"{nombre}: los IDs no son {esperados[0]} a {esperados[-1]}: {ids}")
        for fila in filas:
            id = fila[0].split()[0]
            if len(fila) != COLUMNAS:
                encontrados.append(f"{id}: tiene {len(fila)} columnas y tienen que ser {COLUMNAS}")
                continue
            _, _, _, control, evidencia, tipo, intenta, estado, residual = fila
            intenta = intenta.split(SEPARADOR_BATERIA)[
                0
            ]  # lo que sigue es el resultado de la batería
            tiene_evidencia = "`" in evidencia
            if estado not in ESTADOS:
                encontrados.append(f"{id}: estado inválido {estado!r}")
            if estado in {"Cubierto", "Parcial"} and not tiene_evidencia:
                encontrados.append(f"{id}: está {estado} y no cita evidencia")
            if estado == "No cubierto" and tiene_evidencia:
                encontrados.append(f"{id}: está No cubierto y cita evidencia")
            if tiene_evidencia and tipo not in TIPOS - {"—"}:
                encontrados.append(f"{id}: tipo de evidencia inválido {tipo!r}")
            if not tiene_evidencia and tipo != "—":
                encontrados.append(f"{id}: no cita evidencia y tiene tipo {tipo!r}")
            if control not in CONTROLES:
                encontrados.append(f"{id}: control inválido {control!r}")
            if estado in {"Cubierto", "Parcial"} and control == "—":
                encontrados.append(f"{id}: está {estado} y no dice si el control es duro o blando")
            if estado == "No cubierto" and control != "—":
                encontrados.append(f"{id}: está No cubierto y dice que tiene control {control!r}")
            if estado == "Cubierto" and control == "blando":
                encontrados.append(f"{id}: un control solo blando no alcanza para Cubierto")
            if intenta not in INTENTA:
                encontrados.append(f"{id}: ¿intenta el ataque? inválido {intenta!r}")
            if not tiene_evidencia and intenta != "—":
                encontrados.append(
                    f"{id}: no cita evidencia y dice que la prueba intenta {intenta!r}"
                )
            if tiene_evidencia and intenta == "—":
                encontrados.append(f"{id}: cita evidencia y no dice si la prueba intenta el ataque")
            if intenta == "sí" and not tipo.startswith("Prueba automática"):
                encontrados.append(f"{id}: dice que la prueba intenta el ataque y no es una prueba")
            citas = re.findall(r"`([^`]+)`", evidencia)
            if tipo.startswith("Prueba automática") and not any(
                c.startswith("tests/") for c in citas
            ):
                encontrados.append(
                    f"{id}: dice prueba automática y no cita ningún archivo de tests/"
                )
            for cita in citas:
                if cita.startswith("equipo "):
                    if cita.split()[1] not in comandos:
                        encontrados.append(f"{id}: el comando {cita!r} no existe")
                elif not list(RAIZ.glob(cita)):
                    encontrados.append(f"{id}: no existe el archivo {cita!r}")
            if estado in {"Parcial", "No cubierto"}:
                citados = re.findall(r"\bR-\d+\b", residual)
                if not citados:
                    encontrados.append(
                        f"{id}: está {estado} y no cita una fila del registro de riesgos"
                    )
                for cita in citados:
                    if cita not in registro:
                        encontrados.append(f"{id}: {cita} no está en el registro de riesgos")
            if estado == "No aplica en este alcance" and "reactivar" not in residual.lower():
                encontrados.append(f"{id}: no dice qué lo reactivaría")
    bajo = texto.lower()
    for frase in PROHIBIDAS:
        if frase in bajo:
            encontrados.append(f"el documento no debe decir {frase!r}")
    encabezado_fuentes = f"## Fuentes (consultadas el {CONSULTA})"
    if encabezado_fuentes not in texto.splitlines():
        encontrados.append("falta la sección de fuentes consultadas el " + CONSULTA)
        fuentes = []
    else:
        fuentes = _lineas(texto, encabezado_fuentes)
    for _, (_, nombre) in LISTAS.items():
        fila = next((linea for linea in fuentes if linea.startswith(f"| {nombre} |")), None)
        if fila is None and not fuentes:
            continue
        if fila is None:
            encontrados.append(f"{nombre}: no está en la tabla de fuentes")
            continue
        if "](https://" not in fila:
            encontrados.append(f"{nombre}: la fuente no tiene enlace")
        if not re.search(r"\d{1,2} de \w+ de \d{4}|Sin fecha declarada", fila):
            encontrados.append(f"{nombre}: no cita la fecha de publicación")
        if "ersión" not in fila and "ersion" not in fila and "v1.0" not in fila:
            encontrados.append(f"{nombre}: no dice qué pasa con la versión")
    if CONSULTA not in texto:
        encontrados.append(f"no dice que se consultó el {CONSULTA}")
    for enlace in ("docs/gobierno-ia.md", "docs/registro-de-riesgos.md"):
        if f"`{enlace}`" not in texto:
            encontrados.append(f"no enlaza a {enlace}")
    return encontrados


@pytest.fixture(scope="module")
def texto() -> str:
    return DOC.read_text(encoding="utf-8")


def test_el_documento_de_mapeo_es_coherente(texto):
    assert problemas(texto) == []


@pytest.mark.parametrize("encabezado", list(LISTAS))
def test_cada_lista_tiene_sus_diez_riesgos(texto, encabezado):
    prefijo = LISTAS[encabezado][0]
    ids = [fila[0].split()[0] for fila in _filas(texto, encabezado)]
    assert ids == [f"{prefijo}{n:02d}" for n in range(1, 11)]


def test_el_hallazgo_de_la_comunicacion_entre_agentes_esta_documentado(texto):
    assert "encontrado, demostrado y cerrado" in texto.lower().replace("*", "")
    assert "datos/clave-a2a" in texto and "R-12" in texto
    registro = REGISTRO.read_text(encoding="utf-8")
    fila = next(linea for linea in registro.splitlines() if linea.startswith("| R-12 |"))
    assert "autodeclarado" in fila and "datos/clave-a2a" in fila


def test_el_techo_de_turnos_citado_es_el_de_la_prueba_de_topes(texto):
    from test_topes_de_corrida import TECHO_DE_TURNOS

    assert f"{TECHO_DE_TURNOS} turnos" in texto


def test_la_nota_de_llm08_no_afirma_que_sea_un_renombre(texto):
    assert "System Prompt Leakage" in texto
    assert "dicen si" in " ".join(texto.split())


# --- la comprobación falla ante cada alteración (SC-004) ---


def _celda(texto: str, id: str, columna: int, valor: str) -> str:
    """El texto con la celda `columna` de la fila `id` cambiada por `valor`."""
    lineas = texto.splitlines()
    i = next(n for n, linea in enumerate(lineas) if linea.startswith(f"| {id} "))
    celdas = [c.strip() for c in lineas[i].strip().strip("|").split("|")]
    celdas[columna] = valor
    lineas[i] = "| " + " | ".join(celdas) + " |"
    return "\n".join(lineas)


def _sin_la_fila(texto: str, id: str) -> str:
    return "\n".join(linea for linea in texto.splitlines() if not linea.startswith(f"| {id} "))


@pytest.mark.parametrize(
    ("alterar", "esperado"),
    [
        (lambda t: _sin_la_fila(t, "LLM03"), "los IDs no son"),
        (lambda t: _sin_la_fila(t, "MCP10"), "los IDs no son"),
        (lambda t: t.replace("| Cubierto |", "| Casi cubierto |", 1), "estado inválido"),
        (lambda t: _celda(t, "ASI03", 4, "`tests/no_existe.py`"), "no existe"),
        (lambda t: t + "\nEl sistema cumple con todo.\n", "cumple"),
        (lambda t: t + "\nEstá certificado.\n", "certificado"),
        (lambda t: t.replace("3 de agosto de 2026", "agosto", 1), "fecha de publicación"),
        (
            lambda t: t.replace("](https://owasp.org/projects/mcp-top-10)", "](owasp.org/mcp)", 1),
            "enlace",
        ),
        (lambda t: t.replace("Ver R-04", "Ver R-99", 1), "no está en el registro"),
        (lambda t: t.replace(CONSULTA, "1/1/2000"), "se consultó"),
        (lambda t: _celda(t, "LLM03", 3, "medio"), "control inválido"),
        (lambda t: _celda(t, "LLM03", 3, "blando"), "solo blando"),
        (lambda t: _celda(t, "LLM03", 6, "quizá"), "intenta el ataque"),
        (lambda t: _celda(t, "LLM04", 6, "sí"), "no es una prueba"),
        (lambda t: _celda(t, "LLM05", 3, "duro"), "tiene control"),
        (lambda t: _celda(t, "LLM01", 6, "—"), "no dice si la prueba intenta"),
    ],
    ids=[
        "id-faltante",
        "id-faltante-mcp",
        "estado-invalido",
        "archivo-inexistente",
        "cumple",
        "certificado",
        "sin-fecha",
        "sin-enlace",
        "riesgo-inexistente",
        "sin-fecha-de-consulta",
        "control-invalido",
        "cubierto-con-control-blando",
        "intenta-invalido",
        "intenta-sin-prueba",
        "no-cubierto-con-control",
        "evidencia-sin-dato-de-ataque",
    ],
)
def test_la_comprobacion_falla_ante_una_alteracion(texto, alterar, esperado):
    alterado = alterar(texto)
    assert alterado != texto
    assert any(esperado in p for p in problemas(alterado)), problemas(alterado)


def test_un_id_repetido_se_detecta(texto):
    fila = next(linea for linea in texto.splitlines() if linea.startswith("| LLM03 "))
    repetido = texto.replace(fila, fila + "\n" + fila, 1)
    assert any("los IDs no son" in p for p in problemas(repetido))


# --- la batería de ataques (spec 013): el mapeo y el README citan el resultado publicado ---


def test_el_mapeo_y_el_readme_estan_al_dia_con_el_resultado_publicado():
    readme, mapeo, _ = al_dia()
    assert mapeo == DOC.read_text(encoding="utf-8"), (
        "corré: uv run python scripts/contar_ataques.py --escribir"
    )
    assert readme == README.read_text(encoding="utf-8"), (
        "corré: uv run python scripts/contar_ataques.py --escribir"
    )


def test_cada_fila_con_ataques_en_el_catalogo_los_cita_con_su_resultado(texto):
    resultado = leer_resultado(RAIZ, carpeta_publicada(README.read_text(encoding="utf-8")))
    por_id = {r["id"]: r["estado"] for r in resultado["ataques"]}
    por_riesgo = {}
    for ataque in cargar_catalogo():
        for riesgo in ataque["owasp"]:
            por_riesgo.setdefault(riesgo, []).append(ataque["id"])
    citadas = {}
    for encabezado in LISTAS:
        for fila in _filas(texto, encabezado):
            citadas[fila[0].split()[0]] = fila[6]
    for riesgo, ids in por_riesgo.items():
        assert SEPARADOR_BATERIA in citadas[riesgo], riesgo
        for id in ids:
            assert id in citadas[riesgo], (riesgo, id)
    sin_ataques = [r for r, c in citadas.items() if r not in por_riesgo]
    assert all(SEPARADOR_BATERIA not in citadas[r] for r in sin_ataques)
    assert set(por_id) == {a["id"] for a in cargar_catalogo()}  # el resultado es de este catálogo


def test_el_resultado_publicado_es_publico_y_la_sala_limpia_esta_intacta():
    import subprocess

    carpeta = carpeta_publicada(README.read_text(encoding="utf-8"))
    for archivo in ("resultado.json", "resultado.md"):
        ruta = f"ataques/{carpeta}/{archivo}"
        ignorado = subprocess.run(["git", "check-ignore", "-q", ruta], cwd=RAIZ).returncode == 0
        assert not ignorado, f"{ruta} está en el .gitignore: no se publicaría"
    assert leer_resultado(RAIZ, carpeta)["metricas"]["A5"] == 0
