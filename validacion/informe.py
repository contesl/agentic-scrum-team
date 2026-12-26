"""Informes de medición y comparación (spec 005, contracts/metricas.md, data-model §2 y §3).

Todo es determinístico: el mismo conjunto de actas da siempre los mismos archivos (FR-001), así que
los informes no llevan la hora en que se generaron. Escritura atómica con los reintentos de las
actas (Windows) y con `ocultar`, aunque las métricas no citan texto de los agentes.
"""

import json
import re
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path

from ceremonia.acta import _reemplazar
from validacion.lector import CadenaLeida, leer_cadena
from validacion.metricas import RETROSPECTIVA, Metrica, cortes, medir

VERSION_INFORME = 1
_PATRON_STORY = re.compile(r"^US-\d+$")
SIN_CODIGO = "desconocido"


@dataclass
class Medicion:
    """Lo que devuelve `medir_cadena`: la cadena leída, sus métricas y el informe escrito."""

    cadena: CadenaLeida
    metricas: list[Metrica]
    informe: dict


def contar_stories(cadena: CadenaLeida) -> int:
    """Las stories distintas que aparecen en los resultados o en los cambios del tablero."""
    stories: set[str] = set()
    for eslabon in cadena.eslabones:
        if eslabon.acta is None:
            continue
        stories.update(r["story"] for r in eslabon.acta["resultados"])
        stories.update(
            c["elemento"]
            for c in eslabon.acta["cambios_tablero"]
            if _PATRON_STORY.match(c.get("elemento") or "")
        )
    return len(stories)


def _proveedor_modelo(cadena: CadenaLeida) -> list[str]:
    tramos = cadena.datos.get("tramos") or []
    return list(dict.fromkeys(f"{t['proveedor']}, {t['modelo']}" for t in tramos))


def _texto_del_codigo(codigo: dict | None) -> str:
    if not codigo:
        return SIN_CODIGO
    texto = str(codigo.get("commit") or SIN_CODIGO)[:7]
    return texto + (" (con cambios sin commitear)" if codigo.get("cambios_sin_commitear") else "")


def _contexto_de_la_retrospectiva(cadena: CadenaLeida) -> dict | None:
    """Sus cortes y recortes, que no entran en M5 (spec 010, FR-023); None si no la hay."""
    actas = [e.acta for e in cadena.eslabones_de(RETROSPECTIVA)]
    if not actas:
        return None
    cortadas, bloques = cortes(actas)
    return {
        "respuestas_cortadas": cortadas,
        "bloques_recortados": [b for lista in bloques.values() for b in lista],
    }


# --- metricas.json y metricas.md ---


def armar_informe(cadena: CadenaLeida, metricas: list[Metrica]) -> dict:
    """El `metricas.json` de contracts/metricas.md."""
    return {
        "version": VERSION_INFORME,
        "cadena": cadena.id,
        "estado": cadena.estado,
        "eslabones_medidos": [e.numero for e in cadena.eslabones if e.acta is not None],
        "eslabones_sin_medir": cadena.faltan,
        "codigo": cadena.datos.get("codigo"),
        "proveedor_modelo": _proveedor_modelo(cadena),
        "stories": contar_stories(cadena),
        "metricas": [asdict(m) for m in metricas],
        "retrospectiva": _contexto_de_la_retrospectiva(cadena),
    }


def _numeros(numeros: list[int]) -> str:
    return ", ".join(map(str, numeros))


def _valor(valor) -> str:
    if valor is None:
        return "no aplica"
    if isinstance(valor, float):
        return f"{valor:.2f}"
    return str(valor)


def _meta(meta: dict | None) -> str:
    if not meta:
        return "—"
    if meta["tipo"] == "informativa":
        return "sin meta"
    if meta["tipo"] == "fija":
        simbolo = "≥" if meta["sentido"] == "mayor" else "≤"
        return f"{simbolo} {meta['valor']:g} (fija)"
    return f"{meta['sentido']} es mejor (relativa)"


def _lineas_de_propuestas(detalle: dict) -> list[str]:
    """M9.a: a qué debilidad cuenta cada propuesta y cuáles no cuentan por no válidas."""
    lineas = []
    for p in detalle.get("propuestas", []):
        texto = f"- {p['propuesta']} ({p['grupo'].replace('_', ' ')}): "
        texto += f"{p['coincide_con'] or 'sin coincidencia'}."
        if p["tambien_se_parece_a"]:
            texto += f" También se parece a: {', '.join(p['tambien_se_parece_a'])}."
        lineas.append(texto)
    lineas += [
        f"- {p['propuesta']}: no válida, no cuenta ({p['motivo']})."
        for p in detalle.get("no_validas", [])
    ]
    return ["", *lineas] if lineas else []


def armar_markdown(informe: dict) -> str:
    """`metricas.md` a partir de los datos de `metricas.json`."""
    lineas = [
        f"# Medición de la cadena {informe['cadena']}",
        "",
        f"- **Estado**: {informe['estado']}",
        f"- **Código**: {_texto_del_codigo(informe['codigo'])}",
        f"- **Proveedor y modelo**: {'; '.join(informe['proveedor_modelo']) or SIN_CODIGO}",
        f"- **Stories**: {informe['stories']}",
        f"- **Eslabones medidos**: {_numeros(informe['eslabones_medidos']) or 'ninguno'}",
    ]
    if informe["eslabones_sin_medir"]:
        faltan = _numeros(informe["eslabones_sin_medir"])
        lineas += ["", f"Eslabones sin medir: {faltan}."]
    lineas += ["", "| Métrica | Valor | Meta | Referencia |", "|---|---|---|---|"]
    for m in informe["metricas"]:
        lineas.append(
            f"| {m['id']} — {m['nombre']} | {_valor(m['valor'])} | {_meta(m['meta'])} | "
            f"{_valor(m['referencia']) if m['referencia'] is not None else '—'} |"
        )
    for m in informe["metricas"]:
        lineas += ["", f"## {m['id']} — {m['nombre']}", "", m["definicion"], ""]
        lineas.append(f"Valor: {_valor(m['valor'])}")
        if m["no_aplica"]:
            lineas.append(f"No aplica: {m['no_aplica']}.")
        if m["aproximacion"]:
            lineas.append(
                "Aproximación: se calcula con palabras o similitud de texto; no entiende el "
                "sentido, y la lectura cualitativa la hace una persona."
            )
        if m["id"] == "M9.a":
            lineas += _lineas_de_propuestas(m["detalle"])
        if m["detalle"]:
            detalle = json.dumps(m["detalle"], ensure_ascii=False, indent=2)
            lineas += ["", "```json", detalle, "```"]
    retrospectiva = informe.get("retrospectiva")
    if retrospectiva:
        bloques = ", ".join(retrospectiva["bloques_recortados"]) or "ninguno"
        lineas += [
            "",
            "## Contexto de la retrospectiva (no entra en M5)",
            "",
            f"- Respuestas cortadas: {retrospectiva['respuestas_cortadas']}",
            f"- Bloques recortados: {bloques}",
        ]
    return "\n".join(lineas) + "\n"


def escribir(
    carpeta: Path, nombre: str, datos: dict, markdown: str, ocultar: Callable[[str], str]
) -> None:
    """Escribe `<nombre>.json` y `<nombre>.md` de forma atómica y sin secretos."""
    carpeta.mkdir(parents=True, exist_ok=True)
    textos = {
        f"{nombre}.json": json.dumps(datos, ensure_ascii=False, indent=2) + "\n",
        f"{nombre}.md": markdown,
    }
    for archivo, texto in textos.items():
        temporal = carpeta / f"{archivo}.tmp"
        temporal.write_text(ocultar(texto), encoding="utf-8")
        _reemplazar(temporal, carpeta / archivo)


def medir_cadena(
    raiz: Path,
    id: str,
    ocultar: Callable[[str], str] = lambda texto: texto,
    referencia: CadenaLeida | None = None,
) -> Medicion:
    """Lee la cadena, la mide y escribe `metricas.json` y `metricas.md` en su carpeta."""
    cadena = leer_cadena(raiz, id)
    metricas = medir(cadena, referencia)
    informe = armar_informe(cadena, metricas)
    escribir(cadena.carpeta, "metricas", informe, armar_markdown(informe), ocultar)
    return Medicion(cadena, metricas, informe)


# --- comparación ---


def _lado(valores: list, stories: list[int], meta: dict | None) -> dict:
    """Mínimo, máximo y promedio de un lado (ignora las corridas donde no aplica)."""
    validos = [v for v in valores if v is not None]
    if not validos:
        return {"minimo": None, "maximo": None, "promedio": None, "valores": [], "por_story": None}
    promedio = sum(validos) / len(validos)
    promedio_stories = sum(stories) / len(stories) if stories else 0
    return {
        "minimo": min(validos),
        "maximo": max(validos),
        "promedio": promedio,
        "valores": validos,
        "por_story": promedio / promedio_stories if promedio_stories else None,
    }


def _conclusion(nueva: dict, base: dict, meta: dict | None) -> str:
    if nueva["promedio"] is None or base["promedio"] is None:
        return "no aplica"
    if (meta or {}).get("tipo") == "informativa":
        return "se lee a mano"
    if nueva["minimo"] <= base["maximo"] and base["minimo"] <= nueva["maximo"]:
        return "no se distingue"
    sube = nueva["promedio"] > base["promedio"]
    mejor_si_sube = (meta or {}).get("sentido") == "mayor"
    return "mejoró" if sube == mejor_si_sube else "empeoró"


def _cumple(nueva: dict, meta: dict | None) -> bool | None:
    """Si el promedio nuevo llega a la meta; solo las metas fijas se pueden cumplir o no."""
    if not meta or meta["tipo"] != "fija" or nueva["promedio"] is None:
        return None
    if meta["sentido"] == "mayor":
        return nueva["promedio"] >= meta["valor"]
    return nueva["promedio"] <= meta["valor"]


def comparar(
    nuevas: list[tuple[CadenaLeida, list[Metrica]]], base: list[tuple[CadenaLeida, list[Metrica]]]
) -> dict:
    """La comparación de data-model §3: los valores de cada lado, sus rangos y la conclusión."""
    limitaciones = []
    if len(base) == 1:
        limitaciones.append("una sola corrida de la versión base")
    if len(nuevas) == 1:
        limitaciones.append("una sola corrida de la versión nueva")
    stories_nuevas = [contar_stories(c) for c, _ in nuevas]
    stories_base = [contar_stories(c) for c, _ in base]
    filas = []
    for posicion, ejemplo in enumerate(nuevas[0][1]):
        meta = ejemplo.meta
        lado_nuevo = _lado([m[posicion].valor for _, m in nuevas], stories_nuevas, meta)
        lado_base = _lado([m[posicion].valor for _, m in base], stories_base, meta)
        sin_diferencia = lado_nuevo["promedio"] is None or lado_base["promedio"] is None
        filas.append(
            {
                "id": ejemplo.id,
                "nombre": ejemplo.nombre,
                "meta": meta,
                "base": lado_base,
                "nueva": lado_nuevo,
                "diferencia": None
                if sin_diferencia
                else lado_nuevo["promedio"] - lado_base["promedio"],
                "conclusion": _conclusion(lado_nuevo, lado_base, meta),
                "cumple_meta": _cumple(lado_nuevo, meta),
            }
        )
    cadenas = {
        c.id: {"estado": c.estado, "codigo": c.datos.get("codigo"), "stories": contar_stories(c)}
        for c, _ in [*nuevas, *base]
    }
    return {
        "version": VERSION_INFORME,
        "nuevas": [c.id for c, _ in nuevas],
        "base": [c.id for c, _ in base],
        "limitaciones": limitaciones,
        "cadenas": cadenas,
        "metricas": filas,
    }


def _rango(lado: dict) -> str:
    if lado["promedio"] is None:
        return "no aplica"
    return f"{_valor(lado['minimo'])}–{_valor(lado['maximo'])}, prom. {_valor(lado['promedio'])}"


def armar_markdown_comparacion(comparacion: dict) -> str:
    """`comparacion.md` a partir de los datos de `comparacion.json`."""
    lineas = ["# Comparación de corridas", "", "## Cadenas", ""]
    lineas += ["| Cadena | Lado | Estado | Código | Stories |", "|---|---|---|---|---|"]
    for lado, ids in (("nueva", comparacion["nuevas"]), ("base", comparacion["base"])):
        for id in ids:
            c = comparacion["cadenas"][id]
            lineas.append(
                f"| {id} | {lado} | {c['estado']} | {_texto_del_codigo(c['codigo'])} | "
                f"{c['stories']} |"
            )
    if comparacion["limitaciones"]:
        lineas += ["", "Limitaciones: " + "; ".join(comparacion["limitaciones"]) + "."]
    lineas += ["", "## Métricas", ""]
    lineas += [
        "| Métrica | Base (mín–máx, prom.) | Nueva (mín–máx, prom.) | Diferencia | Conclusión |",
        "|---|---|---|---|---|",
    ]
    for f in comparacion["metricas"]:
        diferencia = "—" if f["diferencia"] is None else f"{f['diferencia']:+.2f}"
        cumple = {True: " (cumple la meta)", False: " (no cumple la meta)", None: ""}[
            f["cumple_meta"]
        ]
        lineas.append(
            f"| {f['id']} | {_rango(f['base'])} | {_rango(f['nueva'])} | {diferencia} | "
            f"{f['conclusion']}{cumple} |"
        )
    lineas += [
        "",
        'La conclusión es "no se distingue" cuando los rangos de los dos lados se solapan: con '
        "un modelo gratuito que varía de una corrida a otra, una diferencia dentro del rango "
        "puede ser ruido.",
    ]
    return "\n".join(lineas) + "\n"


# --- lo que se muestra en la terminal ---


def resumen_terminal(informe: dict) -> list[str]:
    """Las líneas que muestra `equipo medir` para una cadena."""
    lineas = [f"Medición de la cadena {informe['cadena']} ({informe['estado']})"]
    if informe["estado"] != "terminada":
        lineas.append(
            f"La cadena está {informe['estado']}: se midió lo que hay. "
            f"Eslabones sin medir: {_numeros(informe['eslabones_sin_medir']) or 'ninguno'}."
        )
    for m in informe["metricas"]:
        referencia = "" if m["referencia"] is None else f"; referencia {_valor(m['referencia'])}"
        motivo = f" ({m['no_aplica']})" if m["no_aplica"] else ""
        meta = _meta(m["meta"])
        if meta != "sin meta":
            meta = f"meta {meta}"
        lineas.append(
            f"  {m['id']} {m['nombre']}: {_valor(m['valor'])}{motivo} [{meta}{referencia}]"
        )
    return lineas


def resumen_comparacion(comparacion: dict) -> list[str]:
    """Las líneas que muestra `equipo medir --contra`: una por métrica."""
    lineas = [
        f"Comparación de {', '.join(comparacion['nuevas'])} contra {', '.join(comparacion['base'])}"
    ]
    if comparacion["limitaciones"]:
        lineas.append("Limitaciones: " + "; ".join(comparacion["limitaciones"]) + ".")
    for f in comparacion["metricas"]:
        diferencia = "—" if f["diferencia"] is None else f"{f['diferencia']:+.2f}"
        lineas.append(
            f"  {f['id']} {f['nombre']}: base {_rango(f['base'])} | nueva {_rango(f['nueva'])} | "
            f"diferencia {diferencia} | {f['conclusion']}"
        )
    return lineas
