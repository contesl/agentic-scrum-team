"""La retrospectiva: lo que se le muestra al equipo y lo que propone (spec 010).

El equipo no puede abrir archivos y las actas completas no entran en el contexto de un turno: el
código arma cuatro textos con un resumen de la cadena, las métricas, las observaciones y los
archivos que se pueden proponer cambiar. `armar_revision` no hace red ni usa ningún modelo, y
`leer_propuestas` tampoco: valida los bloques de texto con los que responde quien propone. Al final
están la lectura de las propuestas de una cadena y el archivo de decisiones de la persona.
"""

import json
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from ceremonia.acta import (
    FALLA,
    SIN_RESPUESTA,
    Propuesta,
    escribir_documento,
    leer_acta,
    texto_compuerta,
)
from ceremonia.huellas import CADENA_JSON, DECISIONES
from validacion.lector import ErrorMedicion, leer_cadena, validar_id
from validacion.metricas import medir

PATRONES_DE_ARCHIVOS = (
    "roles/*/instrucciones.md",
    "roles/*/conocimiento/*.md",
    "ceremonias/*.yaml",
)
EXCLUIDOS = ("ceremonias/cadena.yaml",)
MAXIMO_PENDIENTE = 300
SIN_OBSERVACIONES = "El resultado no tiene observaciones."
# La sección "Pendiente" del cierre: al empezar una línea o después de un punto.
_PENDIENTE = re.compile(r"(?:^|\.[ \t]+)[#*\- \t]*Pendiente\b\**[ \t]*:?\**(.*)", re.M | re.S)
_OTRA_SECCION = re.compile(r"\n[#*\s]*(?:#|Decisiones\b)")
_TITULO = re.compile(r"^#{1,2}[ \t]+(.+?)[ \t]*$", re.M)


@dataclass
class Revision:
    """Los textos que ve el equipo y lo que sus propuestas pueden citar."""

    resumen: str = ""
    metricas: str = ""
    observaciones: str = ""
    archivos: str = ""
    referencias: set[str] = field(default_factory=set)  # E<n>, ids de métrica y O<n>
    rutas: set[str] = field(default_factory=set)  # archivos que se pueden proponer cambiar
    faltantes: list[str] = field(default_factory=list)  # lo que no se pudo armar
    # Cada referencia → a qué se refiere, para la persona que decide.
    detalles: dict[str, str] = field(default_factory=dict)


def _pendiente(acta: dict) -> str:
    """Lo que dice la sección "Pendiente" del cierre, en una línea y con un máximo."""
    encontrado = _PENDIENTE.search((acta.get("cierre") or {}).get("resumen") or "")
    if encontrado is None:
        return ""
    seccion = _OTRA_SECCION.split(encontrado.group(1))[0]
    return " ".join(seccion.split())[:MAXIMO_PENDIENTE].rstrip()


def _linea_de_eslabon(eslabon: dict, acta: dict) -> str:
    turnos = [t for paso in acta.get("pasos") or [] for t in paso.get("turnos") or []]
    fallidos = sum(1 for t in turnos if t.get("resultado") in (SIN_RESPUESTA, FALLA))
    rechazos = sum(
        1 for c in acta.get("cambios_tablero") or [] if c.get("resultado") == "rechazado"
    ) + len(acta.get("rechazos_motor") or [])
    maximo = (acta.get("limites") or {}).get("max_turnos")
    linea = (
        f"E{eslabon['numero']} {eslabon.get('titulo') or eslabon['ceremonia']}: "
        f"{eslabon.get('como_termino')}, {acta.get('turnos_usados', 0)}/{maximo} turnos, "
        f"{fallidos} sin respuesta o con falla, {rechazos} rechazos."
    )
    pendiente = _pendiente(acta)
    return f"{linea} Pendiente: {pendiente}" if pendiente else linea


def _resumen(cadena_json: dict, actas: dict, revision: Revision) -> None:
    lineas: list[str] = []
    planning: dict = {}
    for eslabon in cadena_json.get("eslabones") or []:
        if eslabon.get("estado") != "terminado" or not eslabon.get("corridas"):
            continue
        acta = actas.get(eslabon["corridas"][-1])
        if acta is None:
            revision.faltantes.append(f"acta de E{eslabon['numero']}")
            continue
        lineas.append(_linea_de_eslabon(eslabon, acta))
        revision.referencias.add(f"E{eslabon['numero']}")
        titulo = eslabon.get("titulo") or eslabon["ceremonia"]
        revision.detalles[f"E{eslabon['numero']}"] = (
            f"eslabón {eslabon['numero']} de la cadena, {titulo}: "
            f"acta {eslabon['corridas'][-1]}/acta.md"
        )
        if eslabon["ceremonia"] == "planning":
            planning = acta
    if planning.get("compuerta"):
        lineas += ["Compuerta:", *texto_compuerta(planning["compuerta"])]
    sprint = planning.get("sprint") or {}
    if sprint.get("id"):
        lineas.append(
            f"Sprint {sprint['id']}: capacity {sprint.get('capacity')}, comprometido "
            f"{sprint.get('comprometido')}, goal: {sprint.get('sprint_goal') or 'sin sprint goal'}"
        )
    revision.resumen = "\n".join(lineas)


def _secciones(ruta: Path) -> list[str]:
    """Los títulos `#` y `##` de un Markdown, o los nombres de los pasos de una agenda."""
    texto = ruta.read_text(encoding="utf-8-sig")
    if ruta.suffix == ".md":
        return _TITULO.findall(texto)
    pasos = (yaml.safe_load(texto) or {}).get("pasos") or []
    return [str(p["nombre"]) for paso in pasos for p in (paso, *(paso.get("pasos") or []))]


def _archivos(raiz: Path, revision: Revision) -> None:
    lineas = []
    rutas = sorted(
        (ruta.relative_to(raiz).as_posix(), ruta)
        for patron in PATRONES_DE_ARCHIVOS
        for ruta in raiz.glob(patron)
    )
    for relativa, ruta in rutas:
        if relativa in EXCLUIDOS:
            continue
        try:
            secciones = _secciones(ruta)
        except (OSError, UnicodeDecodeError, yaml.YAMLError, KeyError, TypeError, AttributeError):
            revision.faltantes.append(f"secciones de {relativa}")
            secciones = []
        revision.rutas.add(relativa)
        lineas.append(f"{relativa}: {'; '.join(secciones)}" if secciones else relativa)
    revision.archivos = "\n".join(lineas)


def armar_revision(
    raiz: Path,
    cadena_json: dict,
    actas: dict,
    metricas: list,
    observaciones: list[str] | None,
) -> Revision:
    """Los cuatro textos. `actas`: id de corrida → su `acta.json`; `metricas`: las de `medir`.

    Las métricas sin valor no se muestran, y las M9 tampoco: miden la propia retrospectiva.
    """
    revision = Revision()
    _resumen(cadena_json, actas, revision)
    con_valor = [m for m in metricas if m.valor is not None and not m.id.startswith("M9")]
    revision.metricas = "\n".join(f"{m.id} — {m.nombre}: {m.valor}" for m in con_valor)
    revision.referencias |= {m.id for m in con_valor}
    revision.detalles |= {m.id: f"métrica «{m.nombre}»: {m.valor}" for m in con_valor}
    if observaciones is None:
        revision.faltantes.append("observaciones del resultado")
    else:
        numeradas = [f"O{n} — {texto}" for n, texto in enumerate(observaciones, start=1)]
        revision.observaciones = "\n".join(numeradas) or SIN_OBSERVACIONES
        revision.referencias |= {f"O{n}" for n in range(1, len(numeradas) + 1)}
        revision.detalles |= {
            f"O{n}": f"observación: {texto}" for n, texto in enumerate(observaciones, start=1)
        }
    _archivos(raiz, revision)
    return revision


def revision_de_cadena(raiz: Path, id_cadena: str, observaciones: list[str] | None) -> Revision:
    """Lee y mide la cadena en curso (sin escribir nada) y arma la revisión.

    Nunca levanta: lo que no se puede leer o medir queda en `faltantes` y la ceremonia corre igual.
    """
    cadena_json: dict = {}
    actas: dict = {}
    metricas: list = []
    faltantes: list[str] = []
    try:
        cadena = leer_cadena(raiz, id_cadena)
    except (ErrorMedicion, OSError, ValueError) as error:
        faltantes.append(f"actas de la cadena ({error})")
    else:
        cadena_json = cadena.datos
        actas = {e.corridas[-1]: e.acta for e in cadena.eslabones if e.acta is not None}
        try:
            metricas = medir(cadena)
        except Exception as error:  # una métrica que falla no impide la retrospectiva
            faltantes.append(f"métricas ({error})")
    try:
        revision = armar_revision(raiz, cadena_json, actas, metricas, observaciones)
    except Exception as error:  # un acta con un formato inesperado
        return Revision(faltantes=[*faltantes, f"revisión ({error})"])
    revision.faltantes[:0] = faltantes
    return revision


# --- la respuesta del paso `propuestas` (contracts/agenda-y-salida.md) ---

DUENIOS = ("sm", "po", "ta", "qe", "dev")
SIN_BLOQUES = 'la respuesta no tiene ningún bloque "Propuesta:"'
# Nombre del campo sin acentos → cómo se lo nombra. Los obligatorios, en el orden del contrato.
_CAMPOS = {
    "problema": "Problema",
    "evidencia": "Evidencia",
    "cambio": "Cambio",
    "archivo": "Archivo",
    "seccion": "Sección",
    "dueno": "Dueño",
    "duenio": "Dueño",
}
_OBLIGATORIOS = ("Problema", "Cambio", "Archivo", "Sección", "Dueño")
# Se toleran las viñetas y las negritas de Markdown que agregan los modelos.
_PATRON_BLOQUE = re.compile(r"^[\s>#*_-]*propuesta[ \t]*(?:P?\d+)?[\s*_]*(?::[\s*_]*)?$", re.I)
_PATRON_CAMPO = re.compile(r"^[\s>#*_-]*([^\W\d_]+)[\s*_]*:[*_]*[ \t]*(.*)$")
_PATRON_REFERENCIA = re.compile(r"\b(?:E\d+|O\d+|M\d+b?(?:\.[a-z](?![a-z]))?)\b", re.I)


def _sin_acentos(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in descompuesto if not unicodedata.combining(c)).lower()


def _bloques(texto: str) -> list[dict[str, list[str]]]:
    """Cada bloque como {campo: líneas}. Un campo sigue hasta el campo o el bloque siguiente."""
    bloques: list[dict[str, list[str]]] = []
    actual: dict[str, list[str]] | None = None
    campo = None
    for linea in texto.splitlines():
        if _PATRON_BLOQUE.match(linea):
            actual, campo = {}, None
            bloques.append(actual)
            continue
        encontrado = _PATRON_CAMPO.match(linea)
        nombre = _CAMPOS.get(_sin_acentos(encontrado.group(1))) if encontrado else None
        if nombre is not None:
            if actual is None or nombre in actual:  # otro bloque sin su línea "Propuesta:"
                actual = {}
                bloques.append(actual)
            campo = nombre
            actual[campo] = [encontrado.group(2)]
        elif actual is not None and campo is not None:
            actual[campo].append(linea)
    return bloques


def _primera_linea(lineas: list[str]) -> str:
    return next((linea.strip() for linea in lineas if linea.strip()), "")


def _palabra(lineas: list[str]) -> str:
    """La primera palabra de un campo de un solo dato (archivo, dueño), sin adornos."""
    partes = _primera_linea(lineas).split()
    return partes[0].strip("`*_\"'<>()[],;:.") if partes else ""


def normalizar_referencia(referencia: str) -> str:
    return referencia[:1].upper() + referencia[1:].lower()


def leer_propuestas(
    texto: str, maximo: int, revision: Revision
) -> tuple[list[Propuesta], list[tuple[str, str]], int]:
    """Las propuestas de una respuesta, los bloques que no entraron y cuántas quedaron fuera.

    Los rechazos son pares (lo que se escribió, el motivo). Lo que no cumple el formato no entra;
    lo que cumple el formato pero no se sostiene entra marcado, para que la persona lo vea.
    """
    bloques = _bloques(texto)
    if not bloques:
        return [], [(texto.strip(), SIN_BLOQUES)], 0
    propuestas: list[Propuesta] = []
    rechazos: list[tuple[str, str]] = []
    fuera = 0
    for bloque in bloques:
        textos = {campo: "\n".join(lineas).strip() for campo, lineas in bloque.items()}
        valores = {
            "Problema": textos.get("Problema", ""),
            "Cambio": textos.get("Cambio", ""),
            "Archivo": _palabra(bloque.get("Archivo", [])),
            "Sección": _primera_linea(bloque.get("Sección", [])),
            "Dueño": _palabra(bloque.get("Dueño", [])).lower(),
        }
        faltan = [campo for campo in _OBLIGATORIOS if not valores[campo]]
        if faltan:
            escrito = "\n".join(f"{campo}: {valor}" for campo, valor in textos.items())
            rechazos.append((escrito or "Propuesta:", f"falta {', '.join(faltan)}"))
            continue
        if len(propuestas) >= maximo:
            fuera += 1
            continue
        escrita = _primera_linea(bloque.get("Evidencia", []))
        evidencia = _PATRON_REFERENCIA.findall(escrita) or ([escrita] if escrita else [])
        motivos = []
        if valores["Archivo"] not in revision.rutas:
            motivos.append(f"archivo no admitido: {valores['Archivo']}")
        if valores["Dueño"] not in DUENIOS:
            motivos.append(f"dueño no admitido: {valores['Dueño']}")
        detalles = {
            r: revision.detalles.get(normalizar_referencia(r), "no existe en la cadena")
            for r in evidencia
            if _PATRON_REFERENCIA.fullmatch(r)
        }
        propuestas.append(
            Propuesta(
                id=f"P{len(propuestas) + 1}",
                problema=valores["Problema"],
                evidencia=evidencia,
                cambio=valores["Cambio"],
                archivo=valores["Archivo"],
                seccion=valores["Sección"],
                duenio=valores["Dueño"],
                sin_evidencia=not any(
                    normalizar_referencia(r) in revision.referencias for r in evidencia
                ),
                no_valida="; ".join(motivos) or None,
                detalles=detalles,
            )
        )
    return propuestas, rechazos, fuera


# --- las propuestas de una cadena y las decisiones de la persona (research R1) ---


class ErrorPropuestas(Exception):
    """Lo que impide leer o decidir las propuestas de una cadena."""


@dataclass
class PropuestasDeCadena:
    """Lo que dejó la última corrida de la retrospectiva de una cadena."""

    corrida: str
    propuestas: list[dict]
    fuera: int = 0
    faltantes: list[str] = field(default_factory=list)


def propuestas_de_cadena(carpeta_actas: Path, id_cadena: str) -> PropuestasDeCadena:
    """Solo lee. Valen las propuestas de la última corrida de un eslabón terminado."""
    try:
        validar_id(id_cadena)
    except ErrorMedicion as error:
        raise ErrorPropuestas(str(error)) from None
    carpeta = carpeta_actas / id_cadena
    cadena = leer_acta(carpeta / CADENA_JSON)
    if cadena is None:
        raise ErrorPropuestas(f"No existe la cadena {id_cadena}.")
    eslabon = next(
        (e for e in cadena.get("eslabones") or [] if e.get("ceremonia") == "retrospectiva"), None
    )
    if eslabon is None:
        raise ErrorPropuestas(f"La cadena {id_cadena} no tiene retrospectiva.")
    if eslabon.get("estado") != "terminado" or not eslabon.get("corridas"):
        raise ErrorPropuestas(f"La retrospectiva de la cadena {id_cadena} no terminó.")
    corrida = eslabon["corridas"][-1]
    acta = leer_acta(carpeta / corrida / "acta.json")
    if acta is None:
        raise ErrorPropuestas(f"No se pudo leer el acta de la retrospectiva {corrida}.")
    return PropuestasDeCadena(
        corrida,
        acta.get("propuestas") or [],
        acta.get("propuestas_fuera") or 0,
        acta.get("faltantes_revision") or [],
    )


def leer_decisiones(carpeta_cadena: Path) -> list[dict]:
    """Las de `decisiones.json`. Si el archivo está pero no se entiende, no se sigue: se pisaría."""
    ruta = carpeta_cadena / DECISIONES
    if not ruta.is_file():
        return []
    datos = leer_acta(ruta)
    if datos is None or not isinstance(datos.get("decisiones"), list):
        raise ErrorPropuestas(f"No se puede leer {ruta}: revisalo antes de seguir.")
    return datos["decisiones"]


def buscar_decision(decisiones: list[dict], corrida: str, propuesta: str) -> dict | None:
    return next(
        (d for d in decisiones if (d["corrida"], d["propuesta"]) == (corrida, propuesta)), None
    )


def escribir_decision(carpeta_cadena: Path, decision: dict) -> None:
    """Agrega una decisión al archivo, de forma atómica."""
    datos = {"version": 1, "decisiones": [*leer_decisiones(carpeta_cadena), decision]}
    texto = json.dumps(datos, ensure_ascii=False, indent=2) + "\n"
    escribir_documento(carpeta_cadena, DECISIONES, texto, lambda t: t)
