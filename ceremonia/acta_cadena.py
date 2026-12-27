"""El acta de la cadena: cadena.json (estado) y resumen.md (acta-cadena.md, data-model §4).

Escritura atómica con reintentos (spec 003) y sin secretos. El resumen sale del estado y de lo que
el tablero dice, nunca de lo que dicen los agentes (FR-036). De las propuestas de la retrospectiva
(spec 010) solo lleva dueño, archivo, marcas y evidencia, sin el texto libre.
"""

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from ceremonia.acta import (
    COMO_TERMINO_TEXTO,
    _reemplazar,
    _tabla,
    convertir,
    evidencia_de,
    leer_acta,
    marca_ia,
    marcas_de,
    texto_compuerta,
)
from ceremonia.compuerta import Parametros, capacity
from ceremonia.huellas import RESUMEN, huella_de
from tablero.reglas import ESTADOS, PRIORIDADES

VERSION_CADENA = 1

# CorridaCadena.estado
EN_CURSO = "en_curso"
CORTADA = "cortada"
TERMINADA = "terminada"
DESCARTADA = "descartada"
ESPERANDO_APROBACION = "esperando_aprobacion"  # spec 009
TERMINADA_CON_OBSERVACIONES = "terminada_con_observaciones"  # spec 009
AVISO_PROVEEDOR = "proveedor o modelo distinto entre tramos"

# EslabonCorrido.estado
PENDIENTE = "pendiente"
ESLABON_EN_CURSO = "en_curso"
TERMINADO = "terminado"
INTERRUMPIDO = "interrumpido"

# Tramo.motivo_fin
FIN_TERMINADA = "terminada"
FIN_DETENIDA = "detenida por el usuario"
FIN_SE_CERRO = "el SM se cerró sin terminar"
FIN_ESPERA = "esperando aprobación"  # spec 009

# EslabonCorrido.aprobacion["estado"] (spec 009)
PENDIENTE_APROBACION = "pendiente"
APROBADA = "aprobada"
RECHAZADA = "rechazada"


@dataclass(kw_only=True)
class EslabonCorrido:
    numero: int
    ceremonia: str
    vuelta: int
    titulo: str
    estado: str = PENDIENTE
    corridas: list[str] = field(default_factory=list)  # ids; la última es la vigente
    como_termino: str | None = None
    motivo: str | None = None
    conteo: dict[str, int] | None = None  # del tablero (ver_resumen) al terminar
    # Aprobación humana (spec 009): {estado: pendiente|aprobada|rechazada, espera, momento, motivo}
    aprobacion: dict | None = None


@dataclass(kw_only=True)
class Tramo:
    numero: int
    inicio: datetime
    fin: datetime | None = None
    motivo_fin: str | None = None
    proveedor: str
    modelo: str
    eslabones: list[int] = field(default_factory=list)


@dataclass(kw_only=True)
class CorridaCadena:
    id: str
    estado: str = EN_CURSO
    config: dict = field(default_factory=dict)
    requerimientos: str = ""  # nombre del archivo original
    features: list[dict] = field(default_factory=list)
    eslabones: list[EslabonCorrido] = field(default_factory=list)
    tramos: list[Tramo] = field(default_factory=list)
    compuerta: dict | None = None
    sprint: dict | None = None
    pendiente: list[dict] = field(default_factory=list)
    avisos: list[str] = field(default_factory=list)
    codigo: dict | None = None  # {commit, cambios_sin_commitear} al iniciar
    # Spec 009, todo opcional: las cadenas anteriores se leen igual.
    observaciones: list[str] = field(default_factory=list)  # por qué el resultado no cuadra
    huellas: dict | None = None  # {ruta relativa: sha256} al cerrar la cadena
    historial: dict | None = None  # ancla: {entradas, ultima_entrada, ultimo_hash, origen}
    aprobacion_pendiente: dict | None = None  # {eslabon, espera, candidatas, compuerta}


def a_dict(estado: CorridaCadena) -> dict:
    """El estado como el `cadena.json` del contrato."""
    return {"version": VERSION_CADENA, **convertir(estado)}


def desde_dict(datos: dict) -> CorridaCadena:
    """El estado guardado en `cadena.json`, para continuar una cadena."""
    campos = {k: v for k, v in datos.items() if k != "version"}
    campos["eslabones"] = [EslabonCorrido(**e) for e in campos.get("eslabones", [])]
    campos["tramos"] = [
        Tramo(
            **{
                **t,
                "inicio": datetime.fromisoformat(t["inicio"]),
                "fin": datetime.fromisoformat(t["fin"]) if t.get("fin") else None,
            }
        )
        for t in campos.get("tramos", [])
    ]
    return CorridaCadena(**campos)


# --- resumen.md (contracts/acta-cadena.md) ---


def _lista(numeros: list[int]) -> str:
    """ "5", "5 y 8" o "1, 2 y 3"."""
    textos = [str(n) for n in numeros]
    return textos[0] if len(textos) == 1 else f"{', '.join(textos[:-1])} y {textos[-1]}"


def _momento(iso: str | None) -> str:
    return datetime.fromisoformat(iso).strftime("%Y-%m-%d %H:%M") if iso else "en curso"


def _pares(datos: dict) -> list[str]:
    """Proveedor y modelo de cada tramo, sin repetir y en orden."""
    return list(dict.fromkeys(f"{t['proveedor']}, {t['modelo']}" for t in datos["tramos"]))


def _estado_texto(datos: dict) -> str:
    estado = datos["estado"]
    if estado == ESPERANDO_APROBACION:
        espera = next((e for e in datos["eslabones"] if e["estado"] != TERMINADO), None)
        return "esperando aprobación" + (f" antes del eslabón {espera['numero']}" if espera else "")
    if estado != CORTADA:
        return {
            TERMINADA: "terminada",
            TERMINADA_CON_OBSERVACIONES: "terminada con observaciones",
            DESCARTADA: "descartada",
            EN_CURSO: "en curso",
        }[estado]
    corte = next((e for e in datos["eslabones"] if e["estado"] != TERMINADO), None)
    if corte is None:
        return "cortada"
    motivo = corte.get("motivo") or (
        datos["tramos"][-1].get("motivo_fin") if datos["tramos"] else ""
    )
    return f"cortada en el eslabón {corte['numero']}" + (f" ({motivo})" if motivo else "")


def _parametros_texto(config: dict) -> str:
    p = config["parametros"]
    por_refinement = sorted(
        {e["max_stories"] for e in config["eslabones"] if e.get("max_stories") is not None}
    )
    partes = [f"{p['max_stories_nuevas']} stories nuevas"]
    if por_refinement:
        partes.append(f"{'/'.join(map(str, por_refinement))} por Refinement")
    maximo = capacity(Parametros(**p))
    partes.append(
        f"capacity {maximo} ({p['integrantes_ejecucion']} × {p['puntos_por_integrante']}, "
        f"reserva {p['reserva']} %)"
    )
    partes.append(f"umbral {p['umbral_compuerta']} %")
    return "; ".join(partes)


def _prioridad(valor: int | None) -> str:
    return str(PRIORIDADES.get(valor, valor))


def _datos(datos: dict) -> list[str]:
    features = "; ".join(
        f"{f['id']} — {f['titulo']} (prioridad {_prioridad(f.get('prioridad'))})"
        for f in datos["features"]
    )
    pares = _pares(datos)
    proveedor = pares[0] if pares else "—"
    if len(pares) > 1:
        proveedor += f" (⚠ distinto entre tramos: {' → '.join(pares)})"
    codigo = datos.get("codigo")
    lineas_codigo = []
    if codigo:
        marca = " (con cambios sin commitear)" if codigo["cambios_sin_commitear"] else ""
        lineas_codigo = [f"- **Código**: {codigo['commit'][:7]}{marca}"]
    ancla = datos.get("historial")
    lineas_ancla = []
    if ancla and ancla.get("ultimo_hash"):
        lineas_ancla = [
            f"- **Historial al cerrar**: {ancla['entradas']} entradas, "
            f"última con hash {ancla['ultimo_hash'][:10]}"
        ]
    return [
        "## Datos",
        "",
        f"- **Estado**: {_estado_texto(datos)}",
        f"- **Features**: {features or '—'}",
        f"- **Requerimientos técnicos**: {datos['requerimientos']} (copia en requerimientos.md)",
        f"- **Proveedor y modelo**: {proveedor}",
        f"- **Parámetros**: {_parametros_texto(datos['config'])}",
        *lineas_codigo,
        *lineas_ancla,
    ]


def _como_termino(eslabon: dict) -> str:
    estado = eslabon["estado"]
    if estado == PENDIENTE:
        return "pendiente"
    if estado == ESLABON_EN_CURSO:
        return "en curso"
    como = COMO_TERMINO_TEXTO.get(eslabon["como_termino"], eslabon["como_termino"])
    if estado == INTERRUMPIDO:
        return f"interrumpida ({eslabon['motivo']})" if eslabon.get("motivo") else "interrumpida"
    if len(eslabon["corridas"]) > 1:
        return f"interrumpida → {como} al continuar"
    return como


def _eslabones(datos: dict) -> list[str]:
    filas = [
        [
            e["numero"],
            e["titulo"],
            _como_termino(e),
            f"{e['corridas'][-1]}/acta.md" if e["corridas"] else None,
        ]
        for e in datos["eslabones"]
    ]
    return ["## Eslabones", "", *_tabla(["#", "Ceremonia", "Cómo terminó", "Acta"], filas)]


def _evolucion(datos: dict) -> list[str]:
    con_conteo = [e for e in datos["eslabones"] if e.get("conteo")]
    if not con_conteo:
        return ["## Evolución del backlog", "", "Todavía no terminó ningún eslabón."]
    estados = [s for s in ESTADOS if any(e["conteo"].get(s, 0) for e in con_conteo)]
    filas = [
        [e["titulo"], *(e["conteo"].get(s, 0) for s in estados), sum(e["conteo"].values())]
        for e in con_conteo
    ]
    tabla = _tabla(["Después de", *estados, "Total"], filas)
    return ["## Evolución del backlog", "", *tabla]


def _compuerta(datos: dict) -> list[str]:
    if not datos.get("compuerta"):
        return ["## Compuerta", "", "No se evaluó: el Planning todavía no corrió."]
    lineas = texto_compuerta(datos["compuerta"])
    return ["## Compuerta", "", *(linea.replace("Faltan:", "Faltaba:") for linea in lineas)]


def _sprint(datos: dict) -> list[str]:
    sprint = datos.get("sprint")
    if not sprint or not sprint.get("id"):
        return ["## Sprint", "", "No se creó ningún sprint."]
    a_crear = sprint.get("a_crear") or {}
    goal = (sprint.get("sprint_goal") or "sin sprint goal").rstrip().rstrip(".")
    lineas = [
        "## Sprint",
        "",
        f'{sprint["id"]} "{a_crear.get("nombre", "")}", {a_crear.get("inicio", "?")} a '
        f"{a_crear.get('fin', '?')}. Goal: {goal}. Capacity {sprint['capacity']}, "
        f"comprometido {sprint['comprometido']}.",
    ]
    if sprint.get("stories"):
        filas = [
            [
                s["story"],
                s["titulo"],
                s.get("story_points"),
                f"sí: {s.get('motivo_excepcion_dor')}" if s.get("excepcion_dor") else "no",
            ]
            for s in sprint["stories"]
        ]
        lineas += ["", *_tabla(["Story", "Título", "Story points", "Excepción DoR"], filas)]
    if sprint.get("incumplimientos"):
        lineas += ["", f"Incumplimientos: {'; '.join(sprint['incumplimientos'])}."]
    return lineas


def _pendiente(datos: dict) -> list[str]:
    if not datos.get("pendiente"):
        if datos["estado"] == EN_CURSO:
            return ["## Pendiente", "", "Se completa al terminar o cortarse la cadena."]
        return ["## Pendiente", "", "Nada pendiente."]
    lineas = []
    for p in datos["pendiente"]:
        faltan = p.get("criterios_faltantes") or []
        detalle = p["estado"]
        if len(faltan) == 1:
            detalle += f"; falta el criterio del DoR {faltan[0]}"
        elif faltan:
            detalle += f"; faltan los criterios del DoR {_lista(faltan)}"
        lineas.append(f"- {p['story']} — {p['titulo']}: {detalle}.")
    return ["## Pendiente", "", *lineas]


def _aprobacion(datos: dict) -> list[str]:
    """Lo que hay que aprobar mientras la cadena espera, y las decisiones ya tomadas (spec 009)."""
    pendiente = datos.get("aprobacion_pendiente")
    decididas = [
        e
        for e in datos["eslabones"]
        if e.get("aprobacion") and e["aprobacion"]["estado"] != PENDIENTE_APROBACION
    ]
    if not pendiente and not decididas:
        return []
    lineas = ["## Aprobación"]
    if pendiente:
        eslabon = datos["eslabones"][pendiente["eslabon"]]
        lineas += [
            "",
            f"La cadena espera la aprobación de una persona antes del eslabón {eslabon['numero']}: "
            f"{eslabon['titulo']} (espera {pendiente['espera']}).",
            "",
            "- Para aprobar: `uv run python -m equipo cadena aprobar`.",
            '- Para rechazar: `uv run python -m equipo cadena rechazar "<motivo>"`.',
            "",
            f"Candidatas ({len(pendiente['candidatas'])}):",
            "",
            *(f"- {c['story']} — {c['titulo']} ({c['estado']})" for c in pendiente["candidatas"]),
        ]
        if pendiente.get("compuerta"):
            lineas += ["", *texto_compuerta(pendiente["compuerta"])]
    if decididas:
        lineas.append("")
    for e in decididas:
        a = e["aprobacion"]
        cuando = _momento(a["momento"]) if a.get("momento") else "—"
        if a["estado"] == APROBADA:
            texto = f"aprobada por el usuario el {cuando}"
        else:
            texto = f"rechazada por el usuario el {cuando}: {a.get('motivo') or 'sin motivo'}"
        lineas.append(f"- Eslabón {e['numero']} ({e['titulo']}), espera {a['espera']}: {texto}.")
    return lineas


def _observaciones(datos: dict) -> list[str]:
    """Por qué el resultado no cuadra (spec 009); solo si hay alguna."""
    if not datos.get("observaciones"):
        return []
    return ["## Observaciones", "", *(f"- {texto}." for texto in datos["observaciones"])]


def _avisos(datos: dict) -> list[str]:
    """Lo que no impidió cerrar la cadena pero hay que saber (p. ej. no se pudo escribir
    `backlog.md`). El del proveedor distinto ya sale en «Datos»."""
    avisos = [a for a in datos.get("avisos") or [] if not a.startswith(AVISO_PROVEEDOR)]
    return ["## Avisos", "", *(f"- {texto}." for texto in avisos)] if avisos else []


def _tramos(datos: dict) -> list[str]:
    filas = []
    for t in datos["tramos"]:
        eslabones = t.get("eslabones") or []
        if not eslabones:
            alcance = "—"
        elif min(eslabones) == max(eslabones):
            alcance = str(eslabones[0])
        else:
            alcance = f"{min(eslabones)}–{max(eslabones)}"
        filas.append(
            [
                t["numero"],
                _momento(t["inicio"]),
                _momento(t.get("fin")),
                t.get("motivo_fin"),
                f"{t['proveedor']}, {t['modelo']}",
                alcance,
            ]
        )
    encabezados = ["#", "Inicio", "Fin", "Motivo", "Proveedor y modelo", "Eslabones"]
    return ["## Tramos", "", *_tabla(encabezados, filas)]


def _propuestas(datos: dict, retrospectiva: dict | None) -> list[str]:
    if retrospectiva is None or retrospectiva.get("propuestas") is None:
        return []
    lineas = ["## Propuestas de la retrospectiva", ""]
    if not retrospectiva["propuestas"]:
        return [*lineas, "No quedó ninguna propuesta."]
    lineas += [
        f"El texto completo está en {retrospectiva['id']}/acta.md. Las decide la persona, con "
        f"`uv run python -m equipo propuestas ver {datos['id']}`.",
        "",
    ]
    filas = [
        [
            p["id"],
            p["duenio"],
            p["archivo"],
            "; ".join(evidencia_de(p)),
            "; ".join(marcas_de(p)),
        ]
        for p in retrospectiva["propuestas"]
    ]
    return [*lineas, *_tabla(["Propuesta", "Dueño", "Archivo", "Evidencia", "Marcas"], filas)]


def _acta_retrospectiva(carpeta: Path, datos: dict) -> dict | None:
    """El acta de la última corrida de la retrospectiva, si ese eslabón terminó."""
    for e in datos["eslabones"]:
        if e["ceremonia"] == "retrospectiva" and e["estado"] == TERMINADO and e["corridas"]:
            return leer_acta(carpeta / e["corridas"][-1] / "acta.json")
    return None


def armar_resumen(datos: dict, retrospectiva: dict | None = None) -> str:
    """`resumen.md` a partir de los datos de `cadena.json` y del acta de la retrospectiva."""
    secciones = (
        _datos(datos),
        _eslabones(datos),
        _evolucion(datos),
        _compuerta(datos),
        _sprint(datos),
        _pendiente(datos),
        _aprobacion(datos),
        _observaciones(datos),
        _avisos(datos),
        _propuestas(datos, retrospectiva),
        _tramos(datos),
    )
    pares = [(t["proveedor"], t["modelo"]) for t in datos["tramos"]]
    lineas = [marca_ia(pares), "", f"# Cadena: {datos['id']}"]
    for seccion in secciones:
        if seccion:
            lineas += ["", *seccion]
    return "\n".join(lineas) + "\n"


def escribir_acta_cadena(
    carpeta: Path, estado: CorridaCadena, ocultar: Callable[[str], str]
) -> None:
    """Escribe `resumen.md` y `cadena.json`, cada uno de forma atómica y sin secretos.

    Todo se escribe con `\n` (nunca `\r\n`). Al cerrar la cadena, la huella del resumen es la de
    los bytes que quedaron en disco: por eso se escribe primero el resumen y recién después
    `cadena.json`, que la guarda. La verificación compara archivos y no regenera nada.
    """
    carpeta.mkdir(parents=True, exist_ok=True)
    datos = a_dict(estado)
    resumen = armar_resumen(datos, _acta_retrospectiva(carpeta, datos))
    _escribir(carpeta, "resumen.md", ocultar(resumen))
    if datos.get("huellas") is not None:
        huella = huella_de((carpeta / RESUMEN).read_bytes())
        datos["huellas"] = {**datos["huellas"], RESUMEN: huella}
    _escribir(
        carpeta, "cadena.json", ocultar(json.dumps(datos, ensure_ascii=False, indent=2) + "\n")
    )


def _escribir(carpeta: Path, nombre: str, texto: str) -> None:
    temporal = carpeta / f"{nombre}.tmp"
    # Siempre con \n, sin la traducción de Windows: la huella es la de estos bytes y tiene que dar
    # lo mismo en Windows, en Linux, en git con eol=lf y en un clon.
    temporal.write_text(texto, encoding="utf-8", newline="\n")
    _reemplazar(temporal, carpeta / nombre)
