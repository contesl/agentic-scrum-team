"""Acta de una corrida: el estado que completa el motor y su escritura (data-model.md, R7)."""

import json
import os
import time
from collections.abc import Callable
from dataclasses import dataclass, field, fields, is_dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

VERSION_ACTA = 1

# Corrida.como_termino
EN_CURSO = "en_curso"
COMPLETA = "completa"
TIMEBOX = "timebox"
SIN_CANDIDATAS = "sin_candidatas"
INTERRUMPIDA = "interrumpida"
COMO_TERMINO = (EN_CURSO, COMPLETA, TIMEBOX, SIN_CANDIDATAS, INTERRUMPIDA)

# Turno.resultado
HABLO = "hablo"
PASO = "paso"
SIN_RESPUESTA = "sin_respuesta"
FALLA = "falla"
RESULTADOS_TURNO = (HABLO, PASO, SIN_RESPUESTA, FALLA)

# Turno.tipo
TURNO = "turno"
REGISTRO = "registro"
PULL = "pull"

# RegistroPaso.termino_por
COMPLETO = "completo"
SIN_APORTES = "sin_aportes"
LIMITE_PASO = "limite_paso"
LIMITE_STORY = "limite_story"
LIMITE_CEREMONIA = "limite_ceremonia"
NO_EJECUTADO = "no_ejecutado"
TERMINOS_PASO = (
    COMPLETO,
    SIN_APORTES,
    LIMITE_PASO,
    LIMITE_STORY,
    LIMITE_CEREMONIA,
    NO_EJECUTADO,
)


def ahora() -> datetime:
    return datetime.now().astimezone().replace(microsecond=0)


@dataclass(kw_only=True)
class Turno:
    numero: int
    agente: str
    tipo: str = TURNO
    resultado: str
    texto: str
    momento: datetime = field(default_factory=ahora)


@dataclass(kw_only=True)
class Estimacion:
    rondas: list[dict[str, int | None]] = field(default_factory=list)
    divergente: bool = False
    final: int | None = None
    diferencia_anotada: str | None = None
    registrado_por: str | None = None


@dataclass(kw_only=True)
class RegistroPaso:
    numero: str  # posición en la agenda: "2", "3.1"…
    nombre: str
    tipo: str
    story: str | None = None
    termino_por: str = COMPLETO
    turnos: list[Turno] = field(default_factory=list)
    estimacion: Estimacion | None = None


@dataclass(kw_only=True)
class ResultadoStory:
    story: str
    titulo: str
    estado_final: str
    story_points: int | None
    dor: dict[int, dict] = field(default_factory=dict)
    criterios_faltantes: list[int] = field(default_factory=list)
    pendiente: str | None = None
    prioridad: int | None = None
    motivo_dropped: str | None = None


@dataclass(kw_only=True)
class Cierre:
    disponible: bool = False
    resumen: str | None = None


@dataclass(kw_only=True)
class Compuerta:
    """Resultado de la compuerta antes del Planning (research R12). Lo calcula el motor."""

    candidatas: int
    listas: int
    porcentaje: float
    umbral: int
    cumplida: bool
    faltan: list[dict] = field(default_factory=list)  # {story, titulo, estado, criterios_faltantes}


@dataclass(kw_only=True)
class SprintPlanning:
    """El sprint de un Sprint Planning, leído del tablero al terminar (research R6, R13)."""

    a_crear: dict = field(default_factory=dict)  # {nombre, inicio, fin, capacity}
    id: str | None = None
    capacity: int | None = None
    comprometido: int = 0
    sprint_goal: str | None = None
    stories: list[dict] = field(default_factory=list)
    tomas: list[dict] = field(default_factory=list)  # {agente, story, aceptada, motivo}
    capacity_superada: bool = False
    incumplimientos: list[str] = field(default_factory=list)


@dataclass(kw_only=True)
class RechazoMotor:
    """Una decisión estructurada que el motor no aceptó (paso pull)."""

    turno: int
    agente: str
    pedido: str
    motivo: str


@dataclass(kw_only=True)
class Propuesta:
    """Una mejora que propone la retrospectiva (spec 010, data-model.md).

    El acta no guarda el estado: toda propuesta nace pendiente y la decisión va aparte.
    """

    id: str  # P1, P2…
    problema: str
    evidencia: list[str] = field(default_factory=list)  # referencias tal como vinieron
    evidencia_principal: str = ""  # spec 015: la que sostiene el problema; vacía si no la declaró
    cambio: str
    archivo: str
    seccion: str
    duenio: str
    sin_evidencia: bool = False
    no_valida: str | None = None  # motivo: archivo o dueño no admitido
    detalles: dict[str, str] = field(default_factory=dict)  # referencia → a qué se refiere


@dataclass(kw_only=True)
class Corrida:
    id: str
    ceremonia: str
    objetivo: str
    participantes: dict[str, str] = field(default_factory=dict)  # id → nombre
    inicio: datetime
    fin: datetime | None = None
    proveedor: str
    modelo: str
    limites: dict[str, Any]
    como_termino: str = EN_CURSO
    motivo: str | None = None
    turnos_usados: int = 0
    candidatas: list[str] = field(default_factory=list)
    no_tratadas: list[str] = field(default_factory=list)
    pasos: list[RegistroPaso] = field(default_factory=list)
    resultados: list[ResultadoStory] = field(default_factory=list)
    cierre: Cierre = field(default_factory=Cierre)
    cambios_tablero: list[dict] = field(default_factory=list)
    cadena: str | None = None  # id de la cadena, si la corrida es un eslabón
    vuelta: int = 1
    contexto_recortado: list[str] = field(default_factory=list)
    documento: str | None = None
    compuerta: Compuerta | None = None
    sprint: SprintPlanning | None = None
    rechazos_motor: list[RechazoMotor] = field(default_factory=list)
    propuestas: list[Propuesta] | None = None  # solo la retrospectiva (spec 010)
    propuestas_fuera: int = 0  # las que no entraron por el máximo
    faltantes_revision: list[str] = field(default_factory=list)  # lo que no se pudo armar


def convertir(valor: Any) -> Any:
    if isinstance(valor, datetime):
        return valor.isoformat(timespec="seconds")
    if is_dataclass(valor):
        return {campo.name: convertir(getattr(valor, campo.name)) for campo in fields(valor)}
    if isinstance(valor, dict):
        return {str(clave): convertir(dato) for clave, dato in valor.items()}
    if isinstance(valor, list | tuple):
        return [convertir(dato) for dato in valor]
    return valor


def a_dict(corrida: Corrida) -> dict:
    """La corrida como el `acta.json` de contracts/acta.md."""
    return {"version": VERSION_ACTA, **convertir(corrida)}


# --- escritura (R7, contracts/acta.md) ---

# Esperas entre intentos de reemplazar el acta (en total, unos 4 segundos).
ESPERAS_REEMPLAZO = (0.05, 0.1, 0.2, 0.4, 0.8, 1.0, 1.5)
MOTIVO_SE_CERRO = "el SM se cerró sin terminar"
SIN_RESUMEN = (
    "Resumen no disponible: el Scrum Master no respondió. El resultado de arriba sale del tablero."
)
SIN_MOTIVO_DROPPED = "motivo no indicado"
SIN_CANDIDATAS_TEXTO = "No hubo stories en Prioritized ni Refining: no se discutió ninguna."
COMO_TERMINO_TEXTO = {
    EN_CURSO: "en curso",
    COMPLETA: "completa",
    TIMEBOX: "por timebox",
    SIN_CANDIDATAS: "sin candidatas",
    INTERRUMPIDA: "interrumpida",
}
TERMINO_PASO_TEXTO = {
    COMPLETO: "completo",
    SIN_APORTES: "terminó porque en una vuelta nadie agregó nada",
    LIMITE_PASO: "terminó por su límite de vueltas",
    LIMITE_STORY: "cortado por el límite de turnos de la story",
    LIMITE_CEREMONIA: "cortado por el límite de turnos de la ceremonia",
    NO_EJECUTADO: "no se ejecutó",
}


def _celda(valor: Any) -> str:
    texto = "—" if valor is None or valor == "" else str(valor)
    return " ".join(texto.replace("|", "\\|").split())


def _fila(*valores: Any) -> str:
    return "| " + " | ".join(_celda(v) for v in valores) + " |"


def _tabla(encabezados: list[str], filas: list[list[Any]]) -> list[str]:
    return [_fila(*encabezados), "|" + "---|" * len(encabezados), *(_fila(*f) for f in filas)]


def _datos_corrida(datos: dict) -> list[str]:
    limites = datos["limites"]
    partes = [f"{limites['max_turnos']} turnos por ceremonia"]
    if limites.get("max_stories") is not None:
        partes.append(f"máximo de stories: {limites['max_stories']}")
    if limites.get("por_story_max_turnos") is not None:
        partes.append(f"{limites['por_story_max_turnos']} turnos por story")
    vueltas = [f"{nombre}: {v['max_vueltas']}" for nombre, v in limites.get("pasos", {}).items()]
    if vueltas:
        partes.append(f"vueltas por discusión ({', '.join(vueltas)})")
    como = COMO_TERMINO_TEXTO.get(datos["como_termino"], datos["como_termino"])
    if datos["motivo"]:
        como += f" ({datos['motivo']})"
    extra = []
    if datos.get("cadena"):
        extra.append(f"- **Cadena**: {datos['cadena']} (vuelta {datos.get('vuelta', 1)})")
    if datos.get("contexto_recortado"):
        extra.append(
            "- **Contexto recortado por el límite**: " + ", ".join(datos["contexto_recortado"])
        )
    return [
        "## Datos de la corrida",
        "",
        f"- **Ceremonia**: {datos['ceremonia']}",
        f"- **Objetivo**: {datos['objetivo']}",
        f"- **Inicio**: {datos['inicio']}",
        f"- **Fin**: {datos['fin'] or 'en curso'}",
        f"- **Proveedor y modelo**: {datos['proveedor']}, {datos['modelo']}",
        f"- **Límites**: {'; '.join(partes)}",
        f"- **Turnos usados**: {datos['turnos_usados']} de {limites['max_turnos']}",
        f"- **Cómo terminó**: {como}",
        *extra,
    ]


def _resultado(datos: dict) -> list[str]:
    lineas = ["## Resultado por story", ""]
    if datos["resultados"]:
        con_prioridad = any(r.get("prioridad") is not None for r in datos["resultados"])
        filas = [
            [
                r["story"],
                r["titulo"],
                r["estado_final"],
                *([r.get("prioridad")] if con_prioridad else []),
                r["story_points"],
                ", ".join(map(str, r["criterios_faltantes"])) or "ninguno",
            ]
            for r in datos["resultados"]
        ]
        encabezados = [
            "Story",
            "Título",
            "Estado final",
            *(["Prioridad"] if con_prioridad else []),
            "Story points",
            "DoR: criterios faltantes",
        ]
        lineas += _tabla(encabezados, filas)
        pendientes = [
            f"- {r['story']}: {r['pendiente']}" for r in datos["resultados"] if r["pendiente"]
        ]
        if pendientes:
            lineas += ["", "Pendiente por story:", "", *pendientes]
        removidas = [
            f"- {r['story']}: {r.get('motivo_dropped') or SIN_MOTIVO_DROPPED}"
            for r in datos["resultados"]
            if r["estado_final"] == "Dropped"
        ]
        if removidas:
            lineas += ["", "Stories en Dropped y su motivo:", "", *removidas]
    else:
        lineas.append("No se trató ninguna story.")
    if datos["no_tratadas"]:
        lineas += [
            "",
            "Stories no tratadas (por el máximo de stories por ceremonia o por el timebox): "
            f"{', '.join(datos['no_tratadas'])}.",
        ]
    return lineas


def _porcentaje(valor: float) -> str:
    return f"{round(valor, 1):g}"


def texto_compuerta(compuerta: dict) -> list[str]:
    """La compuerta en texto (contracts/a2a-cadena.md §2). Sirve al acta y al resumen."""
    cumple = "se cumplió" if compuerta["cumplida"] else "no se cumplió"
    lineas = [
        f"{compuerta['listas']} de {compuerta['candidatas']} candidatas en Ready "
        f"({_porcentaje(compuerta['porcentaje'])} %): {cumple} "
        f"(umbral: más del {compuerta['umbral']} %)."
    ]
    faltan = []
    for f in compuerta.get("faltan") or []:
        detalle = f["estado"]
        if f.get("criterios_faltantes"):
            detalle += "; criterios " + ", ".join(map(str, f["criterios_faltantes"]))
        faltan.append(f"{f['story']} — {f['titulo']} ({detalle})")
    if faltan:
        lineas.append("Faltan: " + "; ".join(faltan) + ".")
    return lineas


def _compuerta(datos: dict) -> list[str]:
    if not datos.get("compuerta"):
        return []
    return ["## Compuerta", "", *texto_compuerta(datos["compuerta"])]


def _sprint(datos: dict, nombres: dict) -> list[str]:
    sprint = datos.get("sprint")
    if not sprint:
        return []
    a_crear = sprint.get("a_crear") or {}
    lineas = ["## Sprint", ""]
    if a_crear:
        lineas.append(
            f"- **A crear**: {a_crear.get('nombre')}, del {a_crear.get('inicio')} al "
            f"{a_crear.get('fin')}, capacity {a_crear.get('capacity')}"
        )
    lineas += [
        f"- **Sprint**: {sprint.get('id') or 'no se creó'}",
        f"- **Capacity**: {_celda(sprint.get('capacity'))}",
        f"- **Comprometido**: {sprint.get('comprometido', 0)}",
        f"- **Sprint goal**: {_celda(sprint.get('sprint_goal'))}",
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
        lineas += [
            "",
            *_tabla(["Story", "Título", "Story points", "Excepción DoR"], filas),
        ]
    else:
        lineas += ["", "El sprint quedó sin stories."]
    if sprint.get("tomas"):
        filas = [
            [
                nombres.get(t["agente"], t["agente"]),
                t["story"],
                "aceptada" if t["aceptada"] else "rechazada",
                t.get("motivo"),
            ]
            for t in sprint["tomas"]
        ]
        lineas += [
            "",
            "Tomas del pull:",
            "",
            *_tabla(["Agente", "Story", "Resultado", "Motivo"], filas),
        ]
    if sprint.get("capacity_superada"):
        lineas += ["", "La capacity del sprint quedó superada."]
    if sprint.get("incumplimientos"):
        lineas += ["", "Incumplimientos:", "", *(f"- {i}" for i in sprint["incumplimientos"])]
    return lineas


def _documento(datos: dict) -> list[str]:
    if not any(p.get("tipo") == "documento" for p in datos.get("pasos") or []):
        return []
    if datos.get("documento"):
        return ["## Documento", "", f"[{datos['documento']}]({datos['documento']})"]
    return ["## Documento", "", "No se produjo el documento."]


def _linea(texto: str) -> str:
    return " ".join(texto.split()) or "—"


def marcas_de(propuesta: dict) -> list[str]:
    """Lo que hay que mirar antes de decidir una propuesta (acta y `equipo propuestas ver`)."""
    marcas = ["sin evidencia"] if propuesta.get("sin_evidencia") else []
    if propuesta.get("no_valida"):
        marcas.append(f"no válida ({propuesta['no_valida']})")
    return marcas


def evidencia_de(propuesta: dict) -> list[str]:
    """Cada referencia citada con lo que significa, para quien decide."""
    detalles = propuesta.get("detalles") or {}
    citadas = propuesta.get("evidencia") or []
    return [f"{r} ({detalles[r]})" if r in detalles else r for r in citadas]


def _sin_propuestas(datos: dict) -> str:
    """Por qué no quedó ninguna, cuando no hubo bloques rechazados."""
    respondio = any(
        turno["resultado"] in (HABLO, PASO)
        for paso in datos.get("pasos") or []
        if paso["tipo"] == "propuestas"
        for turno in paso["turnos"]
    )
    if respondio:
        return "El equipo no propuso cambios."
    return "No se llegaron a registrar propuestas."


def _propuestas(datos: dict) -> list[str]:
    propuestas = datos.get("propuestas")
    if propuestas is None:
        return []
    lineas = ["## Propuestas"]
    if propuestas:
        lineas += [
            "",
            "Las decide la persona, con `uv run python -m equipo propuestas ver <id_cadena>`: "
            "nada se cambia solo.",
        ]
    for p in propuestas:
        lineas += [
            "",
            f"### {p['id']} — pendiente",
            "",
            f"- **Problema**: {_linea(p['problema'])}",
            *(
                [f"- **Evidencia principal**: {_linea(p['evidencia_principal'])}"]
                if p.get("evidencia_principal")
                else []
            ),
            f"- **Evidencia**: {_linea('; '.join(evidencia_de(p)))}",
            f"- **Cambio**: {_linea(p['cambio'])}",
            f"- **Archivo**: {p['archivo']}, sección «{_linea(p['seccion'])}»",
            f"- **Dueño**: {p['duenio']}",
        ]
        if marcas_de(p):
            lineas.append(f"- **Marcas**: {'; '.join(marcas_de(p))}")
    rechazos = datos.get("rechazos_motor") or []
    if rechazos:
        lineas += ["", "No entraron, por no cumplir el formato:", ""]
        lineas += [f"- Turno #{r['turno']}: {r['motivo']}" for r in rechazos]
    elif not propuestas:
        lineas += ["", _sin_propuestas(datos)]
    if datos.get("propuestas_fuera"):
        lineas += ["", f"Quedaron fuera por el máximo: {datos['propuestas_fuera']}."]
    if datos.get("faltantes_revision"):
        lineas += ["", f"Faltó al armar la revisión: {'; '.join(datos['faltantes_revision'])}."]
    return lineas


def _decisiones(datos: dict) -> list[str]:
    if datos["como_termino"] == EN_CURSO:
        texto = "(La ceremonia sigue en curso.)"
    elif datos["cierre"]["disponible"]:
        texto = datos["cierre"]["resumen"]
    else:
        texto = SIN_RESUMEN
    return ["## Decisiones y pendiente", "", texto]


def _turno(turno: dict, nombres: dict) -> str:
    quien = f"**#{turno['numero']} {nombres.get(turno['agente'], turno['agente'])}**"
    if turno["tipo"] == REGISTRO:
        quien += " (registro)"
    if turno["resultado"] == PASO:
        return f"{quien}: _(pasó)_"
    if turno["resultado"] == SIN_RESPUESTA:
        return f"{quien}: _(no respondió: {turno['texto']})_"
    if turno["resultado"] == FALLA:
        return f"{quien}: _(falla: {turno['texto']})_"
    return f"{quien}: {turno['texto']}"


def _estimacion(estimacion: dict, nombres: dict) -> list[str]:
    rondas = estimacion["rondas"]
    agentes = list(dict.fromkeys(a for ronda in rondas for a in ronda))
    filas = [[nombres.get(a, a), *(ronda.get(a) for ronda in rondas)] for a in agentes]
    lineas = [
        "",
        *_tabla(["Agente", *(f"Ronda {n}" for n in range(1, len(rondas) + 1))], filas),
        "",
    ]
    if estimacion["final"] is None:
        lineas.append("Sin valor final: no hubo estimaciones válidas.")
    else:
        final = f"Valor final: {estimacion['final']} story points"
        if estimacion["registrado_por"]:
            quien = nombres.get(estimacion["registrado_por"], estimacion["registrado_por"])
            final += f" (registrado por {quien})"
        lineas.append(final + ".")
    if estimacion["diferencia_anotada"]:
        lineas.append(f"Diferencia anotada: {estimacion['diferencia_anotada']}.")
    return lineas


def _conversacion(datos: dict, nombres: dict) -> list[str]:
    lineas = ["## Conversación"]
    for paso in datos["pasos"]:
        titulo = f"### Paso {paso['numero']} — {paso['nombre']}"
        if paso["story"]:
            titulo += f" — {paso['story']}"
        lineas += ["", titulo, "", f"_{TERMINO_PASO_TEXTO.get(paso['termino_por'], '')}_"]
        for turno in paso["turnos"]:
            lineas += ["", _turno(turno, nombres)]
        if paso["estimacion"]:
            lineas += _estimacion(paso["estimacion"], nombres)
    return lineas


def _dor(datos: dict, nombres: dict) -> list[str]:
    lineas = ["## DoR por story"]
    for resultado in datos["resultados"]:
        lineas += ["", f"### {resultado['story']} — {resultado['titulo']}", ""]
        filas = [
            [
                criterio,
                "sí" if r["cumplido"] else "no",
                r["motivo"],
                nombres.get(r["registrado_por"], r["registrado_por"]),
            ]
            for criterio, r in sorted(resultado["dor"].items(), key=lambda par: int(par[0]))
        ]
        if filas:
            lineas += _tabla(["Criterio", "Cumplido", "Motivo", "Registrado por"], filas)
        else:
            lineas.append("Sin criterios registrados.")
    if not datos["resultados"]:
        lineas += ["", "No se trató ninguna story."]
    return lineas


def _detalle_cambio(entrada: dict) -> str:
    if entrada.get("resultado") == "rechazado" or not entrada.get("cambios"):
        return json.dumps(entrada.get("pedido") or {}, ensure_ascii=False)
    return "; ".join(
        f"{c.get('campo')}: {_valor(c.get('antes'))} → {_valor(c.get('despues'))}"
        for c in entrada["cambios"]
    )


def _valor(valor: Any) -> str:
    if valor is None:
        return "—"
    if isinstance(valor, dict | list):
        return json.dumps(valor, ensure_ascii=False)
    return str(valor)


def _cambios(datos: dict, nombres: dict) -> list[str]:
    lineas = ["## Cambios en el tablero", ""]
    if not datos["cambios_tablero"]:
        return [*lineas, "No hubo cambios en el tablero."]
    filas = [
        [
            entrada.get("momento"),
            nombres.get(entrada.get("agente"), entrada.get("agente")),
            entrada.get("accion"),
            entrada.get("elemento"),
            _detalle_cambio(entrada),
            "aceptado"
            if entrada.get("resultado") == "aceptado"
            else f"rechazado: {entrada.get('motivo_rechazo')}",
        ]
        for entrada in datos["cambios_tablero"]
    ]
    return lineas + _tabla(["Momento", "Agente", "Acción", "Story", "Detalle", "Resultado"], filas)


def marca_ia(pares: list[tuple[str, str]]) -> str:
    """La marca de contenido generado por IA, con el proveedor y el modelo (spec 009, Art. 50).

    Va como primera línea de cada `acta.md` y de cada `resumen.md`. Con más de un proveedor o
    modelo (una cadena que cambió entre tramos) los nombra a todos, en orden.
    """
    pares = list(dict.fromkeys(pares)) or [("desconocido", "desconocido")]
    if len(pares) == 1:
        quien = f"proveedor: {pares[0][0]}, modelo: {pares[0][1]}"
    else:
        quien = "proveedores y modelos: " + " → ".join(f"{p}, {m}" for p, m in pares)
    return f"> Contenido generado por IA ({quien}). Revisalo antes de usarlo."


def armar_markdown(datos: dict) -> str:
    """`acta.md` a partir de los datos de `acta.json`."""
    nombres = datos.get("participantes") or {}
    marca = marca_ia([(datos.get("proveedor", ""), datos.get("modelo", ""))])
    lineas = [
        marca,
        "",
        f"# Acta: {datos['ceremonia']} — {datos['id']}",
        "",
        *_datos_corrida(datos),
    ]
    if datos["como_termino"] == SIN_CANDIDATAS:
        lineas += ["", SIN_CANDIDATAS_TEXTO]
    else:
        for seccion in (
            _resultado(datos),
            _compuerta(datos),
            _sprint(datos, nombres),
            _documento(datos),
            _propuestas(datos),
            _decisiones(datos),
            _conversacion(datos, nombres),
            _dor(datos, nombres),
            _cambios(datos, nombres),
        ):
            if seccion:
                lineas += ["", *seccion]
    return "\n".join(lineas) + "\n"


def _reemplazar(origen: Path, destino: Path) -> None:
    """os.replace con reintentos y espera creciente.

    En Windows falla (WinError 5 o 32, PermissionError) mientras otro proceso tiene el archivo
    abierto, por ejemplo el comando que muestra el avance leyendo el acta.
    """
    for espera in ESPERAS_REEMPLAZO:
        try:
            os.replace(origen, destino)
            return
        except PermissionError:
            time.sleep(espera)
    os.replace(origen, destino)  # último intento: si falla, el error llega a quien escribe


def leer_acta(ruta: Path) -> dict | None:
    """Los datos de `acta.json`, o None si ahora no se puede leer.

    Lee los bytes de una sola vez y cierra el archivo antes de interpretarlos, para tenerlo
    abierto lo menos posible: en Windows, mientras está abierto, quien escribe no lo puede
    reemplazar. Si no existe, está bloqueado, a medio escribir o no es un acta, devuelve None y
    quien lee vuelve a intentar.
    """
    try:
        contenido = ruta.read_bytes()
    except OSError:
        return None
    try:
        datos = json.loads(contenido.decode("utf-8"))
    except ValueError:  # incluye UnicodeDecodeError y JSON incompleto
        return None
    return datos if isinstance(datos, dict) else None


def escribir_datos(carpeta: Path, datos: dict, ocultar: Callable[[str], str]) -> None:
    """Escribe `acta.json` y `acta.md` de forma atómica, sin secretos."""
    carpeta.mkdir(parents=True, exist_ok=True)
    textos = {
        "acta.json": json.dumps(datos, ensure_ascii=False, indent=2) + "\n",
        "acta.md": armar_markdown(datos),
    }
    for nombre, texto in textos.items():
        temporal = carpeta / f"{nombre}.tmp"
        temporal.write_text(ocultar(texto), encoding="utf-8", newline="\n")
        _reemplazar(temporal, carpeta / nombre)


def escribir_documento(
    carpeta: Path, archivo: str, texto: str, ocultar: Callable[[str], str]
) -> None:
    """Escribe un documento de la ceremonia (p. ej. fundamentos.md) de forma atómica."""
    carpeta.mkdir(parents=True, exist_ok=True)
    temporal = carpeta / f"{archivo}.tmp"
    temporal.write_text(ocultar(texto), encoding="utf-8", newline="\n")
    _reemplazar(temporal, carpeta / archivo)


def escribir_acta(carpeta: Path, corrida: Corrida, ocultar: Callable[[str], str]) -> None:
    escribir_datos(carpeta, a_dict(corrida), ocultar)


def cerrar_actas_en_curso(carpeta_actas: Path, ocultar: Callable[[str], str]) -> list[str]:
    """Marca como interrumpidas las actas que quedaron en curso (el SM se cerró de golpe, R4).

    Se llama al arrancar el SM: todavía no hay ninguna corrida propia, así que cualquier acta en
    curso es de una corrida que murió. Devuelve los ids que marcó.
    """
    marcadas = []
    for archivo in sorted(carpeta_actas.glob("**/acta.json")):
        try:
            datos = json.loads(archivo.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(datos, dict) or datos.get("como_termino") != EN_CURSO:
            continue
        momentos = [t["momento"] for p in datos.get("pasos", []) for t in p.get("turnos", [])]
        datos["fin"] = momentos[-1] if momentos else datos.get("inicio")
        datos["como_termino"] = INTERRUMPIDA
        datos["motivo"] = MOTIVO_SE_CERRO
        escribir_datos(archivo.parent, datos, ocultar)
        marcadas.append(datos.get("id", archivo.parent.name))
    return marcadas
