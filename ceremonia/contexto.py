"""Contexto de los turnos: lo arma el código, no el modelo (research R4, D1 y D3).

Funciones puras sobre datos ya leídos del tablero y de la carpeta de la cadena. No hacen red.
"""

from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ceremonia.acta import texto_compuerta
from tablero.reglas import CRITERIOS_DOR, PRIORIDADES

ENCABEZADO = "Contexto de la ceremonia:"
# Bloques que van solo en el primer turno de cada agente (R4): su memoria los conserva.
ESTATICOS = (
    "features",
    "requerimientos",
    "fundamentos",
    "dor_faltante",
    "resumen",
    "metricas",
    "observaciones",
    "detalle",
    "archivos",
)
# Orden en que se recortan cuando el contexto pasa el límite.
RECORTABLES = ("features", "requerimientos", "fundamentos", "resumen", "archivos")
TITULOS = {
    "features": "Features",
    "requerimientos": "Requerimientos técnicos dados",
    "fundamentos": "Fundamentos técnicos",
    "backlog": "Backlog",
    "dor_faltante": "Lo que les falta (DoR)",
    "compuerta": "Compuerta",
    "sprint": "Sprint",
    "cerradas": "Stories ya cerradas en esta ceremonia",
    "resumen": "Resumen de la cadena",
    "metricas": "Métricas",
    "observaciones": "Observaciones del resultado",
    "detalle": "Detalle de las señales",
    "archivos": "Archivos que se pueden proponer cambiar",
}


@dataclass
class DatosContexto:
    """Lo leído para armar el contexto de un turno."""

    features: list[dict] = field(default_factory=list)  # id, titulo, prioridad, descripcion
    requerimientos: str | None = None
    fundamentos: str | None = None
    ruta_cadena: str | None = None  # actas/<id_cadena>, para el aviso de recorte
    stories: list[dict] = field(default_factory=list)  # backlog: stories de las Features
    # [{story, titulo, criterios: [{criterio, estado, motivo}], pendiente}]
    dor_faltante: list[dict] = field(default_factory=list)
    compuerta: dict | None = None  # una `Compuerta` convertida a dict
    sprint: dict | None = None  # {"a_crear": {...}, "actual": <ver_sprint> | None}
    # [{story, titulo, estado, story_points, criterios_faltantes: [int]}]: stories ya cerradas
    cerradas: list[dict] = field(default_factory=list)
    # Spec 010: los bloques de la retrospectiva llegan como textos ya armados.
    resumen: str = ""
    metricas: str = ""
    observaciones: str = ""
    detalle: str = ""  # spec 015: dónde está cada señal
    archivos: str = ""


# --- un texto por bloque (cada función devuelve "" si no hay datos) ---


def _features(datos: DatosContexto) -> str:
    partes = []
    for feature in datos.features:
        prioridad = PRIORIDADES.get(feature.get("prioridad"), feature.get("prioridad"))
        partes.append(f"{feature['id']} — {feature['titulo']} (prioridad {prioridad})")
        if (feature.get("descripcion") or "").strip():
            partes.append(feature["descripcion"].strip())
    return "\n".join(partes)


def _puntos(story: dict) -> str:
    puntos = story.get("story_points")
    return f"{puntos} story points" if puntos is not None else "sin story points"


def _backlog(datos: DatosContexto) -> str:
    return "\n".join(
        f"- {s['id']} — {s['titulo']}: {s['estado']}, prioridad {s.get('prioridad')}, {_puntos(s)}"
        for s in datos.stories
    )


def _dor_faltante(datos: DatosContexto) -> str:
    lineas = []
    for falta in datos.dor_faltante:
        criterios = []
        for c in falta.get("criterios") or []:
            if c.get("estado") == "sin registrar":
                criterios.append(f"criterio {c['criterio']} (sin registrar)")
            else:
                criterios.append(f"criterio {c['criterio']} (no cumplido: {c.get('motivo')})")
        detalle = ", ".join(criterios) or "todos los criterios están registrados como cumplidos"
        linea = f"- {falta['story']} — {falta['titulo']}: {detalle}."
        if falta.get("pendiente"):
            linea += f" Pendiente del Refinement: {falta['pendiente']}"
        lineas.append(linea)
    return "\n".join(lineas)


def _compuerta(datos: DatosContexto) -> str:
    return "\n".join(texto_compuerta(datos.compuerta)) if datos.compuerta else ""


def _puntos_sprint(story: dict) -> str:
    puntos = story.get("story_points")
    return str(puntos) if puntos is not None else "sin puntos"


def _sprint(datos: DatosContexto) -> str:
    if not datos.sprint:
        return ""
    actual = datos.sprint.get("actual")
    if actual:
        stories = [s for s in actual.get("stories") or [] if s.get("estado") != "Dropped"]
        detalle = ", ".join(f"{s['id']} ({_puntos_sprint(s)})" for s in stories)
        return (
            f"{actual['id']} {actual['nombre']}: capacity {actual['capacity']}, comprometido "
            f"{actual['comprometido']}, disponible {actual['disponible']}. "
            f"Stories: {detalle or 'ninguna'}."
        )
    a_crear = datos.sprint.get("a_crear")
    if not a_crear:
        return ""
    return (
        f"A crear: {a_crear['nombre']}, del {a_crear['inicio']} al {a_crear['fin']}, "
        f"capacity {a_crear['capacity']}."
    )


def _cerradas(datos: DatosContexto) -> str:
    lineas = []
    for s in datos.cerradas:
        linea = f"- {s['story']} — {s['titulo']}: {s['estado']}, {_puntos(s)}"
        faltan = [str(c) for c in s.get("criterios_faltantes") or []]
        if faltan:
            lista = faltan[0] if len(faltan) == 1 else f"{', '.join(faltan[:-1])} y {faltan[-1]}"
            linea += f"; faltan los criterios del DoR {lista}"
        lineas.append(linea)
    return "\n".join(lineas)


_BLOQUES = {
    "features": _features,
    "requerimientos": lambda d: (d.requerimientos or "").strip(),
    "fundamentos": lambda d: (d.fundamentos or "").strip(),
    "backlog": _backlog,
    "dor_faltante": _dor_faltante,
    "compuerta": _compuerta,
    "sprint": _sprint,
    "cerradas": _cerradas,
    "resumen": lambda d: d.resumen,
    "metricas": lambda d: d.metricas,
    "observaciones": lambda d: d.observaciones,
    "detalle": lambda d: d.detalle,
    "archivos": lambda d: d.archivos,
}


def _marca(nombre: str) -> str:
    """Aviso que queda en el texto recortado; no manda a archivos que el agente no puede abrir."""
    if nombre == "features":
        return "(recortado por el límite de contexto; leelo con ver_feature)"
    return "(recortado por el límite de contexto)"


def _texto(secciones: list[list[str]]) -> str:
    """El contexto completo; vacío si no hay secciones."""
    if not secciones:
        return ""
    lineas = [ENCABEZADO]
    for _, titulo, cuerpo in secciones:
        lineas += [f"## {titulo}", cuerpo]
    return "\n".join(lineas)


def armar_contexto(
    bloques: tuple[str, ...],
    datos: DatosContexto,
    primer_turno: bool,
    limite: int,
    siempre: tuple[str, ...] = (),
) -> tuple[str, list[str]]:
    """El texto del contexto de un turno y los bloques que hubo que recortar por `limite`.

    Los bloques de `siempre` van aunque sean estáticos y no sea el primer turno.
    Un bloque sin datos no aparece; si ninguno tiene, el texto es "".
    """
    secciones: list[list[str]] = []
    for nombre in bloques:
        if nombre in ESTATICOS and not primer_turno and nombre not in siempre:
            continue
        cuerpo = _BLOQUES[nombre](datos)
        if cuerpo.strip():
            secciones.append([nombre, TITULOS[nombre], cuerpo])
    recortados: list[str] = []
    for nombre in RECORTABLES:
        exceso = len(_texto(secciones)) - limite
        if exceso <= 0:
            break
        seccion = next((s for s in secciones if s[0] == nombre), None)
        if seccion is None:
            continue
        marca = _marca(nombre)
        conservar = max(0, len(seccion[2]) - exceso - len(marca) - 1)
        seccion[2] = (seccion[2][:conservar].rstrip() + "\n" + marca).strip()
        recortados.append(nombre)
    return _texto(secciones), recortados


# --- lectura de los datos (el tablero se lee con las funciones del motor; sin red propia) ---


def criterios_faltantes(story: dict) -> list[dict]:
    """Criterios del DoR de una story (de `ver_story`) que no están cumplidos, en orden."""
    registrados = {int(r["criterio"]): r for r in story.get("dor") or []}
    faltan = []
    for criterio in CRITERIOS_DOR:
        registro = registrados.get(criterio)
        if registro is None:
            faltan.append({"criterio": criterio, "estado": "sin registrar", "motivo": None})
        elif not registro["cumplido"]:
            faltan.append(
                {"criterio": criterio, "estado": "no cumplido", "motivo": registro.get("motivo")}
            )
    return faltan


def _leer_texto(ruta: Path | None) -> str | None:
    if ruta is None:
        return None
    try:
        return ruta.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return None


def crear_lector(
    bloques: tuple[str, ...],
    tablero: Any,
    carpeta_cadena: Path | None = None,
    ruta_cadena: str | None = None,
    pendientes: Mapping[str, str] | None = None,
) -> Callable[[], Awaitable[DatosContexto]]:
    """La función `datos_contexto` del motor: lee solo lo que piden los bloques.

    La excepción es la copia de los fundamentos de la cadena, que se lee siempre: el cierre de una
    ceremonia con paso `documento` la muestra aunque la agenda no declare el bloque.

    `tablero` tiene las lecturas de `ceremonia.motor.Tablero`. Las Features se leen una sola vez;
    el resto, cada vez que se pide (cambian entre turnos). `pendientes` es lo que quedó pendiente
    por story en el Refinement anterior de la cadena (research R2). Los bloques `compuerta` y
    `sprint` los completa el motor, que los calcula.
    """
    features: list[dict] | None = None

    async def leer() -> DatosContexto:
        nonlocal features
        datos = DatosContexto(ruta_cadena=ruta_cadena)
        if "features" in bloques:
            if features is None:
                features = await tablero.listar_features()
            datos.features = features
        if "requerimientos" in bloques and carpeta_cadena is not None:
            datos.requerimientos = _leer_texto(carpeta_cadena / "requerimientos.md")
        if carpeta_cadena is not None:
            datos.fundamentos = _leer_texto(carpeta_cadena / "fundamentos.md")
        if "backlog" in bloques or "sprint" in bloques:
            datos.stories = await tablero.listar_todas()
        if "dor_faltante" in bloques:
            for resumen in await tablero.listar_stories("Refining"):
                story = await tablero.ver_story(resumen["id"])
                faltan = criterios_faltantes(story)
                pendiente = (pendientes or {}).get(story["id"])
                if faltan or pendiente:
                    datos.dor_faltante.append(
                        {
                            "story": story["id"],
                            "titulo": story.get("titulo", ""),
                            "criterios": faltan,
                            "pendiente": pendiente,
                        }
                    )
        return datos

    return leer
