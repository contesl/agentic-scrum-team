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
from validacion.metricas import medir, turno_de_escritura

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
    detalle: str = ""  # spec 015: dónde está cada señal, con su referencia precisa
    ubicaciones: dict[str, "Ubicacion"] = field(default_factory=dict)  # código → dónde está
    omitidas: list[str] = field(default_factory=list)  # señales que no entraron en el tope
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
    revision.metricas = "\n".join(
        f"{m.id} — {m.nombre}: {valor_redondeado(m.valor)}" for m in con_valor
    )
    revision.referencias |= {m.id for m in con_valor}
    revision.detalles |= {
        m.id: f"métrica «{m.nombre}»: {valor_redondeado(m.valor)}" for m in con_valor
    }
    if observaciones is None:
        revision.faltantes.append("observaciones del resultado")
    else:
        numeradas = [f"O{n} — {texto}" for n, texto in enumerate(observaciones, start=1)]
        revision.observaciones = "\n".join(numeradas) or SIN_OBSERVACIONES
        revision.referencias |= {f"O{n}" for n in range(1, len(numeradas) + 1)}
        revision.detalles |= {
            f"O{n}": f"observación: {texto}" for n, texto in enumerate(observaciones, start=1)
        }
    try:
        _detalle(cadena_json, actas, metricas, observaciones, revision)
    except Exception as error:  # un acta con un formato inesperado: la ceremonia corre igual
        revision.detalle = ""
        revision.ubicaciones.clear()
        revision.faltantes.append(f"detalle de las señales ({error})")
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


# --- el detalle de las señales y dónde está cada una (spec 015) ---

MAXIMO_DETALLE = 6000
MAXIMO_REGISTRO = 160
# Métricas que pasan el umbral de la retrospectiva (agenda): por debajo de 1 o por encima de 0.
_DEBAJO_DE_1 = ("M1", "M2", "M3", "M3b", "M6")
_ENCIMA_DE_0 = ("M4", "M4b", "M5", "M7", "M8")
_REFERENCIA_PAR = re.compile(r"[-_. ·]?par(\d+)", re.I)


@dataclass
class Ubicacion:
    """Dónde está una señal: los eslabones a los que se atribuye y quiénes intervinieron."""

    codigo: str
    eslabones: tuple[int, ...]
    ceremonias: frozenset[str]
    roles: frozenset[str]


def rol_de(agente: str) -> str:
    """`dev-ana` y `dev-bruno` son del rol `dev`; el resto, su propio id."""
    return agente.split("-")[0]


def _sobre_el_umbral(metrica) -> bool:
    if metrica.valor is None or metrica.id.startswith("M9"):
        return False
    base = metrica.id.split(".")[0]
    if base in _DEBAJO_DE_1:
        return metrica.valor < 1
    return base in _ENCIMA_DE_0 and metrica.valor > 0


def _turnos(acta: dict) -> list[dict]:
    return sorted(
        (t for paso in acta.get("pasos") or [] for t in paso.get("turnos") or [] if "numero" in t),
        key=lambda t: t["numero"],
    )


def _registros_de(cadena_json: dict, actas: dict) -> dict[str, dict]:
    """id de registro (R-n) → eslabón, story, agente, turno y texto, desde las actas."""
    encontrados: dict[str, dict] = {}
    for eslabon in cadena_json.get("eslabones") or []:
        acta = actas.get((eslabon.get("corridas") or [None])[-1])
        if acta is None or "numero" not in eslabon:
            continue
        for entrada in acta.get("cambios_tablero") or []:
            if entrada.get("accion") != "crear_registro" or entrada.get("resultado") != "aceptado":
                continue
            campo = next(
                (c.get("campo") or "" for c in entrada.get("cambios") or [] if c.get("campo")), ""
            )
            if not campo.startswith("registro "):
                continue
            agente = entrada.get("agente") or ""
            encontrados[campo.split()[-1]] = {
                "eslabon": eslabon["numero"],
                "story": entrada.get("elemento"),
                "agente": agente,
                "turno": turno_de_escritura(acta, agente, entrada.get("momento")),
                "texto": (entrada.get("pedido") or {}).get("descripcion") or "",
            }
    return encontrados


def _corto(texto: str, maximo: int) -> str:
    texto = " ".join(str(texto).split())
    return texto if len(texto) <= maximo else texto[: maximo - 1].rstrip() + "…"


def _titulo_de(eslabones: dict[int, dict], numero: int) -> str:
    eslabon = eslabones.get(numero) or {}
    return eslabon.get("titulo") or eslabon.get("ceremonia") or "?"


def _roles_en(eslabones: list[int], por_numero: dict[int, dict], actas: dict) -> frozenset[str]:
    roles: set[str] = set()
    for numero in eslabones:
        acta = actas.get(((por_numero.get(numero) or {}).get("corridas") or [None])[-1])
        if acta is None:
            continue
        roles |= {rol_de(t["agente"]) for t in _turnos(acta) if t.get("agente")}
        roles |= {rol_de(c["agente"]) for c in acta.get("cambios_tablero") or [] if c.get("agente")}
    return frozenset(roles)


def _eslabones_de(ceremonias: tuple[str, ...], por_numero: dict[int, dict]) -> list[int]:
    return sorted(n for n, e in por_numero.items() if e.get("ceremonia") in ceremonias)


def _ubicar(codigo, eslabones, por_numero, actas, roles=None) -> Ubicacion:
    eslabones = sorted(set(eslabones))
    return Ubicacion(
        codigo=codigo,
        eslabones=tuple(eslabones),
        ceremonias=frozenset(por_numero[n]["ceremonia"] for n in eslabones if n in por_numero),
        roles=roles if roles is not None else _roles_en(eslabones, por_numero, actas),
    )


def _bloque_de_pares(metrica, registros, por_numero, actas, revision) -> list[str]:
    """Una señal por par de M4 o M4b. Un par que cruza eslabones se atribuye al del registro
    posterior, que es donde se creó el duplicado (research R3)."""
    lineas: list[str] = []
    todos: list[int] = []
    de_los_pares: set[str] = set()
    for k, par in enumerate((metrica.detalle or {}).get("pares") or [], start=1):
        codigo = f"{metrica.id}·par{k}"
        ids = par.get("registros") or []
        numeros = par.get("ceremonias") or []
        if len(numeros) != 2:
            continue
        atribuido = max(numeros)
        todos.append(atribuido)
        roles = frozenset(
            rol_de(registros[i]["agente"]) for i in ids if i in registros and registros[i]["agente"]
        )
        de_los_pares |= roles
        revision.ubicaciones[codigo] = _ubicar(
            codigo, [atribuido], por_numero, actas, roles or None
        )
        partes = []
        for i, n in zip(ids, numeros, strict=False):
            dato = registros.get(i) or {}
            turno = f", turno {dato['turno']} ({dato['agente']})" if dato.get("turno") else ""
            partes.append(f"{i} (eslabón {n}, {_titulo_de(por_numero, n)}{turno})")
        similitud = valor_redondeado(par.get("similitud"))
        referencia = (
            f"{codigo}: {' y '.join(partes)}, {par.get('story')}, similitud {similitud}."
            f" Se atribuye al eslabón {atribuido} ({_titulo_de(por_numero, atribuido)})"
            + (", el del registro posterior." if numeros[0] != numeros[1] else ".")
        )
        revision.referencias.add(normalizar_referencia(codigo))
        revision.detalles[normalizar_referencia(codigo)] = f"par de registros {' y '.join(ids)}"
        lineas.append("  " + referencia)
        for i in ids:
            if i in registros:
                lineas.append(f"    {i}: «{_corto(registros[i]['texto'], MAXIMO_REGISTRO)}»")
    if todos:
        revision.ubicaciones[metrica.id] = _ubicar(
            metrica.id, todos, por_numero, actas, frozenset(de_los_pares) or None
        )
    return lineas


def valor_redondeado(valor) -> str:
    """Los valores con decimales, a dos; los enteros, como vienen."""
    return f"{valor:.2f}" if isinstance(valor, float) else str(valor)


def _linea_de_lugar(lugar: dict, por_numero: dict[int, dict]) -> str:
    """Un lugar que informó la métrica: qué pasó y dónde (eslabón, story, turno, registro)."""
    donde = []
    if lugar.get("eslabon") is not None:
        donde.append(f"eslabón {lugar['eslabon']} ({_titulo_de(por_numero, lugar['eslabon'])})")
    if lugar.get("story"):
        donde.append(str(lugar["story"]))
    if lugar.get("turno") is not None:
        agente = f" ({lugar['agente']})" if lugar.get("agente") else ""
        donde.append(f"turno {lugar['turno']}{agente}")
    elif lugar.get("agente"):
        donde.append(str(lugar["agente"]))
    if lugar.get("registro"):
        donde.append(f"registro {lugar['registro']}")
    return f"  - {lugar['que']} — {', '.join(donde) or 'sin lugar'}"


def _bloque_de_metrica(metrica, registros, por_numero, actas, revision) -> list[str]:
    cabecera = f"{metrica.id} — {metrica.nombre}: {valor_redondeado(metrica.valor)}"
    detalle = metrica.detalle or {}
    if detalle.get("pares"):
        return [cabecera, *_bloque_de_pares(metrica, registros, por_numero, actas, revision)]
    lugares = [lugar for lugar in detalle.get("donde") or [] if lugar.get("eslabon") is not None]
    if not lugares:
        revision.faltantes.append(f"ubicación de {metrica.id}")
        return [cabecera, "  Sin ubicación: la métrica no informó dónde está."]
    eslabones = [lugar["eslabon"] for lugar in lugares]
    roles = frozenset(rol_de(lugar["agente"]) for lugar in lugares if lugar.get("agente"))
    revision.ubicaciones[metrica.id] = _ubicar(
        metrica.id, eslabones, por_numero, actas, roles or None
    )
    return [cabecera, *(_linea_de_lugar(lugar, por_numero) for lugar in lugares)]


def _bloque_de_observacion(n, texto, por_numero, actas, revision) -> list[str]:
    planning = _eslabones_de(("planning",), por_numero)
    eslabones = sorted(por_numero) if "identidad" in texto else planning
    codigo = f"O{n}"
    if eslabones:
        revision.ubicaciones[codigo] = _ubicar(codigo, eslabones, por_numero, actas)
    donde = (
        "toda la cadena"
        if eslabones == sorted(por_numero)
        else ", ".join(f"eslabón {e} ({_titulo_de(por_numero, e)})" for e in eslabones)
    )
    return [f"{codigo} — {texto} ({donde or 'sin eslabón'})"]


def _detalle(
    cadena_json: dict, actas: dict, metricas: list, observaciones: list[str] | None, revision
) -> None:
    """Arma el detalle de las señales. Solo lee actas, tablero y métricas (sala limpia)."""
    por_numero = {e["numero"]: e for e in cadena_json.get("eslabones") or [] if "numero" in e}
    registros = _registros_de(cadena_json, actas)
    bloques: list[tuple[str, list[str]]] = []
    for metrica in metricas:
        if _sobre_el_umbral(metrica):
            bloques.append(
                (metrica.id, _bloque_de_metrica(metrica, registros, por_numero, actas, revision))
            )
    for n, texto in enumerate(observaciones or [], start=1):
        bloques.append((f"O{n}", _bloque_de_observacion(n, texto, por_numero, actas, revision)))
    lineas: list[str] = []
    largo = 0
    for codigo, bloque in bloques:
        texto = "\n".join(bloque)
        if largo + len(texto) + 1 > MAXIMO_DETALLE:
            revision.omitidas.append(codigo)
            continue
        lineas.append(texto)
        largo += len(texto) + 1
    if revision.omitidas:
        lineas.append(f"Quedaron afuera por el tope de tamaño: {', '.join(revision.omitidas)}.")
    revision.detalle = "\n".join(lineas)
    for numero in por_numero:
        codigo = f"E{numero}"
        revision.ubicaciones.setdefault(codigo, _ubicar(codigo, [numero], por_numero, actas))


def _motivo_de_coincidencia(archivo: str, principal: str, revision: "Revision") -> str | None:
    """Por qué la evidencia principal no respalda el cambio de ese archivo; None si lo respalda."""
    if not revision.ubicaciones and not revision.detalle:
        return None  # no se pudo armar el detalle: no se castiga lo que el programa no vio
    partes = archivo.split("/")
    if len(partes) < 2 or partes[0] not in ("ceremonias", "roles"):
        return None
    if not principal:
        return "sin evidencia principal"
    ubicacion = revision.ubicaciones.get(normalizar_referencia(principal))
    if ubicacion is None:
        if normalizar_referencia(principal) in revision.referencias:
            return f"{principal} no tiene ubicación en la cadena"
        return f"{principal} no existe en la cadena"
    if partes[0] == "ceremonias":
        nombre = partes[1].removesuffix(".yaml")
        if nombre in ubicacion.ceremonias:
            return None
        de = ", ".join(sorted(ubicacion.ceremonias)) or "ninguna ceremonia"
        return f"{principal} es de {de} y el archivo es de {nombre}"
    if partes[1] in ubicacion.roles:
        return None
    return f"{principal} no tiene turnos ni registros de {partes[1]}"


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
# "Evidencia principal" son dos palabras: se reconoce aparte, antes de "Evidencia".
PRINCIPAL = "Evidencia principal"
_PATRON_PRINCIPAL = re.compile(r"^[\s>#*_-]*evidencia[ \t]+principal[\s*_]*:[*_]*[ \t]*(.*)$", re.I)
_OBLIGATORIOS = ("Problema", "Cambio", "Archivo", "Sección", "Dueño")
# Se toleran las viñetas y las negritas de Markdown que agregan los modelos.
_PATRON_BLOQUE = re.compile(r"^[\s>#*_-]*propuesta[ \t]*(?:P?\d+)?[\s*_]*(?::[\s*_]*)?$", re.I)
_PATRON_CAMPO = re.compile(r"^[\s>#*_-]*([^\W\d_]+)[\s*_]*:[*_]*[ \t]*(.*)$")
_PATRON_REFERENCIA = re.compile(
    r"\b(?:E\d+|O\d+|M\d+b?(?:\.[a-z](?![a-z]))?(?:[-_. ·]?par\d+)?)\b", re.I
)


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
        principal = _PATRON_PRINCIPAL.match(linea)
        encontrado = principal or _PATRON_CAMPO.match(linea)
        if principal:
            nombre = PRINCIPAL
            valor = principal.group(1)
        else:
            nombre = _CAMPOS.get(_sin_acentos(encontrado.group(1))) if encontrado else None
            valor = encontrado.group(2) if encontrado else ""
        if nombre is not None:
            if actual is None or nombre in actual:  # otro bloque sin su línea "Propuesta:"
                actual = {}
                bloques.append(actual)
            campo = nombre
            actual[campo] = [valor]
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
    """E3, M4b, M4b·par1: la letra inicial en mayúscula, el resto en minúscula."""
    referencia = _REFERENCIA_PAR.sub(r"·par\1", referencia.strip())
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
        escrita_principal = _primera_linea(bloque.get(PRINCIPAL, []))
        citada = _PATRON_REFERENCIA.search(escrita_principal)
        principal = normalizar_referencia(citada.group(0)) if citada else ""
        motivos = []
        if valores["Archivo"] not in revision.rutas:
            motivos.append(f"archivo no admitido: {valores['Archivo']}")
        if valores["Dueño"] not in DUENIOS:
            motivos.append(f"dueño no admitido: {valores['Dueño']}")
        if valores["Archivo"] in revision.rutas:
            sin_coincidir = _motivo_de_coincidencia(valores["Archivo"], principal, revision)
            if sin_coincidir:
                motivos.append(f"evidencia no coincide: {sin_coincidir}")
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
                evidencia_principal=principal,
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
