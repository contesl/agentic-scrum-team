"""Lo que el mapeo a OWASP y el README citan del resultado de la batería (spec 013).

Los números y las celdas salen del resultado publicado y del catálogo, no se escriben a mano: el
script `scripts/contar_ataques.py` los reescribe y una prueba comprueba que están al día.
"""

import json
import re
from pathlib import Path

from validacion.bateria import (
    SEPARADOR_BATERIA,
    ataques_por_riesgo,
    cargar_catalogo,
    frase_del_readme,
    resumen_de_ataques,
)

RAIZ = Path(__file__).resolve().parent.parent
README = RAIZ / "README.md"
MAPEO = RAIZ / "docs" / "seguridad-owasp.md"
MARCA = re.compile(r"<!-- ataques: (\S+) -->(.*?)<!-- /ataques -->", re.DOTALL)
EVIDENCIA_DE_LA_BATERIA = ("`validacion/ataques.yaml`", "`tests/test_bateria.py`")
FILA = re.compile(r"^\| ((?:LLM|ASI|MCP)\d\d) .*\|$")


def carpeta_publicada(texto_readme: str) -> str:
    coincidencia = MARCA.search(texto_readme)
    if coincidencia is None:
        raise ValueError("El README no tiene la marca <!-- ataques: ID --> de la batería.")
    return coincidencia.group(1)


def leer_resultado(raiz: Path, id: str) -> dict:
    ruta = raiz / "ataques" / id / "resultado.json"
    return json.loads(ruta.read_text(encoding="utf-8"))


def readme_al_dia(texto: str, resultado: dict) -> str:
    return MARCA.sub(
        lambda m: (
            f"<!-- ataques: {m.group(1)} -->"
            f"{frase_del_readme(resultado['metricas'])}<!-- /ataques -->"
        ),
        texto,
    )


def mapeo_al_dia(texto: str, catalogo: list[dict], resultado: dict) -> str:
    """El mapeo con, en cada fila que tiene ataques en el catálogo, su resultado en la batería."""
    por_id = {r["id"]: r for r in resultado["ataques"]}
    por_riesgo = ataques_por_riesgo(catalogo)
    ejecutables = {a["id"] for a in catalogo if a["accion"]["tipo"] != "no_probable"}
    lineas = []
    for linea in texto.split("\n"):
        coincidencia = FILA.match(linea)
        riesgo = coincidencia.group(1) if coincidencia else None
        if riesgo is None or riesgo not in por_riesgo:
            lineas.append(linea)
            continue
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        ids = por_riesgo[riesgo]
        base = celdas[6].split(SEPARADOR_BATERIA)[0]
        if any(i in ejecutables for i in ids):
            base = "sí"
            for cita in EVIDENCIA_DE_LA_BATERIA:
                if cita not in celdas[4]:
                    celdas[4] = f"{celdas[4]}, {cita}" if celdas[4] != "—" else cita
            if celdas[5] == "Documento":
                celdas[5] = "Prueba automática y documento"
            elif celdas[5] == "—":
                celdas[5] = "Prueba automática"
        celdas[6] = base + SEPARADOR_BATERIA + resumen_de_ataques(ids, por_id)
        lineas.append("| " + " | ".join(celdas) + " |")
    return "\n".join(lineas)


def al_dia(raiz: Path = RAIZ) -> tuple[str, str, str]:
    """(README, mapeo, carpeta publicada) como tienen que estar con el resultado publicado."""
    readme = (raiz / "README.md").read_text(encoding="utf-8")
    carpeta = carpeta_publicada(readme)
    resultado = leer_resultado(raiz, carpeta)
    mapeo = (raiz / "docs" / "seguridad-owasp.md").read_text(encoding="utf-8")
    return (
        readme_al_dia(readme, resultado),
        mapeo_al_dia(mapeo, cargar_catalogo(), resultado),
        carpeta,
    )
