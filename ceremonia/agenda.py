"""Agenda de una ceremonia: lee y valida ceremonias/<nombre>.yaml (contracts/agenda.md)."""

import re
from collections.abc import Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import yaml

from agente.configuracion import ruta_rol
from agente.entorno import ErrorConfiguracion
from tablero.configuracion import Identidad
from tablero.reglas import ESTADOS

CARPETA = "ceremonias"
EXPOSICION = "exposicion"
DISCUSION = "discusion"
RONDA = "ronda_independiente"
POR_STORY = "por_story"
CIERRE = "cierre"
DOCUMENTO = "documento"
PULL = "pull"
PROPUESTAS = "propuestas"  # spec 010: las propuestas de la retrospectiva
TIPOS = (EXPOSICION, DISCUSION, RONDA, POR_STORY, CIERRE, DOCUMENTO, PULL, PROPUESTAS)
CONTEXTOS = (
    "features",
    "requerimientos",
    "fundamentos",
    "backlog",
    "dor_faltante",
    "compuerta",
    "sprint",
    "cerradas",
    "resumen",
    "metricas",
    "observaciones",
    "detalle",
    "archivos",
)
ROLES_PULL = ("TA", "QE", "Dev")
EQUIPO_YAML = "config/equipo.yaml"
CADENA = "cadena"  # nombre reservado: no es una ceremonia (contracts/cadena-yaml.md)
_PATRON_NOMBRE = re.compile(r"^[a-z0-9-]+$")
_PATRON_ARCHIVO = re.compile(r"^[a-z0-9-]+\.md$")
_TEXTOS = ("objetivo", "facilitador", "criterio_salida")


@dataclass(frozen=True)
class CriterioEntrada:
    estados: tuple[str, ...]
    features: bool = False  # alcanza con que haya una Feature (spec 004, research R3)


@dataclass(frozen=True)
class Paso:
    numero: str  # posición en la agenda: "2", "3.1"…
    nombre: str
    tipo: str
    responsable: str
    participantes: tuple[str, ...]  # orden de los turnos
    se_espera: str
    max_vueltas: int | None = None  # solo discusion y pull
    estimacion: bool = False  # solo ronda_independiente
    max_turnos: int | None = None  # solo por_story: turnos del bloque de cada story
    pasos: tuple["Paso", ...] = ()  # solo por_story
    archivo: str | None = None  # solo documento


@dataclass(frozen=True)
class SegundaVuelta:
    """Lo que reemplaza a `criterio_entrada` y `contexto` en la vuelta 2 de una cadena."""

    criterio_entrada: CriterioEntrada | None = None
    contexto: tuple[str, ...] | None = None


@dataclass(frozen=True)
class Agenda:
    nombre: str
    objetivo: str
    facilitador: str
    participantes: tuple[str, ...]
    criterio_entrada: CriterioEntrada
    criterio_salida: str
    max_turnos: int
    max_stories: int | None
    pasos: tuple[Paso, ...]
    titulo: str = ""
    contexto: tuple[str, ...] = ()
    max_stories_nuevas: bool = False
    segunda_vuelta: SegundaVuelta | None = None
    segunda_ronda_desde: int = 3  # distancia (en posiciones) que abre la segunda ronda
    max_propuestas: int | None = None  # con un paso propuestas


def para_vuelta(agenda: Agenda, vuelta: int) -> Agenda:
    """La agenda que corre en esa vuelta: con la segunda vuelta, reemplaza entrada y contexto."""
    segunda = agenda.segunda_vuelta
    if vuelta != 2 or segunda is None:
        return agenda
    cambios = {}
    if segunda.criterio_entrada is not None:
        cambios["criterio_entrada"] = segunda.criterio_entrada
    if segunda.contexto is not None:
        cambios["contexto"] = segunda.contexto
    return replace(agenda, **cambios)


def facilita_de(raiz: Path, identidad: Identidad) -> list:
    """Ceremonias del 'facilita' del rol. Los errores de ese archivo los informa el agente."""
    try:
        datos = yaml.safe_load(
            (raiz / ruta_rol(identidad.rol) / "agente.yaml").read_text(encoding="utf-8-sig")
        )
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return []
    facilita = datos.get("facilita") if isinstance(datos, dict) else None
    return facilita if isinstance(facilita, list) else []


def _herramientas(raiz: Path, identidad: Identidad) -> list:
    """Herramientas del rol, leídas de su agente.yaml (los errores los informa el agente)."""
    try:
        datos = yaml.safe_load(
            (raiz / ruta_rol(identidad.rol) / "agente.yaml").read_text(encoding="utf-8-sig")
        )
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return []
    herramientas = datos.get("herramientas") if isinstance(datos, dict) else None
    return herramientas if isinstance(herramientas, list) else []


def ruta_agenda(nombre: str) -> str:
    return f"{CARPETA}/{nombre}.yaml"


def listar_ceremonias(raiz: Path) -> list[str]:
    carpeta = raiz / CARPETA
    if not carpeta.is_dir():
        return []
    return sorted(
        ruta.stem for ruta in carpeta.glob("*.yaml") if ruta.is_file() and ruta.stem != CADENA
    )


# --- validadores: agregan a `problemas` lo que encuentran ---


def _es_texto(valor: Any) -> bool:
    return isinstance(valor, str) and bool(valor.strip())


def _es_entero(valor: Any, minimo: int) -> bool:
    return type(valor) is int and valor >= minimo


def _entero(datos: dict, campo: str, minimo: int, donde: str, problemas: list[str]) -> int | None:
    if campo not in datos:
        problemas.append(f"{donde}: falta '{campo}'.")
        return None
    if not _es_entero(datos[campo], minimo):
        problemas.append(f"{donde}: '{campo}' tiene que ser un número entero, {minimo} o más.")
        return None
    return datos[campo]


def _agentes(
    valor: Any,
    campo: str,
    permitidos: Mapping[str, Any],
    equipo: Mapping[str, Identidad],
    donde: str,
    problemas: list[str],
) -> tuple[str, ...]:
    """Lista de ids sin repetir, todos del equipo y de `permitidos`."""
    if not isinstance(valor, list) or not valor:
        problemas.append(f"{donde}: falta '{campo}'.")
        return ()
    vistos: list[str] = []
    for id in valor:
        id = str(id)
        if id not in equipo:
            problemas.append(f"{donde}: '{id}' no es un agente de {EQUIPO_YAML}.")
        elif id not in permitidos:
            problemas.append(f"{donde}: '{id}' no está en los participantes de la ceremonia.")
        elif id in vistos:
            problemas.append(f"{donde}: '{id}' está repetido en '{campo}'.")
        else:
            vistos.append(id)
    return tuple(vistos)


def _leer_paso(
    datos: Any,
    numero: str,
    dentro_de_por_story: bool,
    participantes: tuple[str, ...],
    equipo: Mapping[str, Identidad],
    ruta: str,
    problemas: list[str],
) -> Paso | None:
    datos = datos if isinstance(datos, dict) else {}
    nombre = datos.get("nombre")
    etiqueta = f'"{nombre.strip()}"' if _es_texto(nombre) else "sin nombre"
    donde = f"{ruta}, paso {numero} ({etiqueta})"
    antes = len(problemas)
    if not _es_texto(nombre):
        problemas.append(f"{donde}: falta 'nombre'.")

    tipo = datos.get("tipo")
    if tipo not in TIPOS:
        if tipo is None:
            problemas.append(f"{donde}: falta 'tipo'.")
        else:
            problemas.append(
                f"{donde}: tipo '{tipo}' desconocido. Tipos válidos: {', '.join(TIPOS)}."
            )
        return None
    if dentro_de_por_story and tipo == POR_STORY:
        problemas.append(f"{donde}: no puede haber un por_story dentro de otro.")
        return None
    if dentro_de_por_story and tipo == CIERRE:
        problemas.append(f"{donde}: no puede haber un cierre dentro de un por_story.")
        return None
    if dentro_de_por_story and tipo in (DOCUMENTO, PULL, PROPUESTAS):
        problemas.append(f"{donde}: no puede haber un paso {tipo} dentro de un por_story.")
        return None

    responsable = datos.get("responsable")
    if not _es_texto(responsable):
        problemas.append(f"{donde}: falta 'responsable'.")
    else:
        _agentes([responsable], "responsable", participantes, equipo, donde, problemas)

    if tipo in (EXPOSICION, CIERRE, DOCUMENTO, PROPUESTAS):
        if "participantes" in datos:
            problemas.append(
                f"{donde}: un paso {tipo} no lleva 'participantes' (participa solo el responsable)."
            )
        de_paso = (str(responsable),)
    elif tipo == POR_STORY:
        de_paso = ()
    else:
        de_paso = _agentes(
            datos.get("participantes"), "participantes", participantes, equipo, donde, problemas
        )
        if tipo == PULL:
            for id in de_paso:
                if equipo[id].rol not in ROLES_PULL:
                    problemas.append(
                        f"{donde}: '{id}' no es del Dev Team; en un paso pull participan TA, QE "
                        "y Devs."
                    )

    se_espera = datos.get("se_espera")
    if tipo != POR_STORY and not _es_texto(se_espera):
        problemas.append(f"{donde}: falta 'se_espera'.")

    max_vueltas = max_turnos = None
    if tipo in (DISCUSION, PULL):
        max_vueltas = _entero(datos, "max_vueltas", 1, donde, problemas)
    elif "max_vueltas" in datos:
        problemas.append(f"{donde}: 'max_vueltas' solo va en un paso discusion.")
    archivo = None
    if tipo == DOCUMENTO:
        archivo = datos.get("archivo")
        if archivo is None:
            problemas.append(f"{donde}: falta 'archivo'.")
        elif not isinstance(archivo, str) or not _PATRON_ARCHIVO.match(archivo):
            problemas.append(f"{donde}: 'archivo' tiene que ser un nombre .md sin carpetas.")
    elif "archivo" in datos:
        problemas.append(f"{donde}: 'archivo' solo va en un paso documento.")
    estimacion = datos.get("estimacion", False)
    if "estimacion" in datos and tipo != RONDA:
        problemas.append(f"{donde}: 'estimacion' solo va en un paso ronda_independiente.")
    elif not isinstance(estimacion, bool):
        problemas.append(f"{donde}: 'estimacion' tiene que ser true o false.")

    internos: tuple[Paso, ...] = ()
    if tipo == POR_STORY:
        max_turnos = _entero(datos, "max_turnos", 1, donde, problemas)
        lista = datos.get("pasos")
        if not isinstance(lista, list) or not lista:
            problemas.append(f"{donde}: un paso por_story necesita al menos un paso adentro.")
        else:
            internos = _leer_pasos(
                lista, f"{numero}.", True, participantes, equipo, ruta, problemas
            )
    else:
        if "max_turnos" in datos:
            problemas.append(f"{donde}: 'max_turnos' solo va en un paso por_story.")
        if "pasos" in datos:
            problemas.append(f"{donde}: 'pasos' solo va en un paso por_story.")

    if len(problemas) > antes:
        return None
    return Paso(
        numero=numero,
        nombre=nombre.strip(),
        tipo=tipo,
        responsable=str(responsable),
        participantes=de_paso,
        se_espera=se_espera.strip() if _es_texto(se_espera) else "",
        max_vueltas=max_vueltas,
        estimacion=estimacion is True,
        max_turnos=max_turnos,
        pasos=internos,
        archivo=archivo if isinstance(archivo, str) else None,
    )


def _leer_pasos(
    lista: list,
    prefijo: str,
    dentro_de_por_story: bool,
    participantes: tuple[str, ...],
    equipo: Mapping[str, Identidad],
    ruta: str,
    problemas: list[str],
) -> tuple[Paso, ...]:
    pasos = []
    nombres: set[str] = set()
    for posicion, datos in enumerate(lista, start=1):
        numero = f"{prefijo}{posicion}"
        nombre = datos.get("nombre") if isinstance(datos, dict) else None
        if _es_texto(nombre):
            if nombre.strip() in nombres:
                problemas.append(
                    f'{ruta}, paso {numero} ("{nombre.strip()}"): el nombre de paso '
                    f'"{nombre.strip()}" está repetido.'
                )
            nombres.add(nombre.strip())
        paso = _leer_paso(
            datos, numero, dentro_de_por_story, participantes, equipo, ruta, problemas
        )
        if paso is not None:
            pasos.append(paso)
    return tuple(pasos)


def _leer_criterio(criterio: Any, ruta: str, problemas: list[str]) -> CriterioEntrada | None:
    """`estados: [..]` (spec 003) o `features: true` (spec 004), exactamente uno."""
    if not isinstance(criterio, dict):
        problemas.append(f"{ruta}: falta 'criterio_entrada' con una lista de 'estados'.")
        return None
    solo_uno = ("estados" in criterio) != ("features" in criterio)
    if not solo_uno or criterio.get("features", True) is not True:
        problemas.append(
            f"{ruta}: 'criterio_entrada' lleva 'estados' o 'features: true', no los dos."
        )
        return None
    if "features" in criterio:
        return CriterioEntrada(estados=(), features=True)
    estados = criterio["estados"]
    if not isinstance(estados, list) or not estados:
        problemas.append(f"{ruta}: falta 'criterio_entrada' con una lista de 'estados'.")
        return None
    for estado in estados:
        if estado not in ESTADOS:
            problemas.append(f"{ruta}: 'criterio_entrada' tiene un estado inválido: {estado}.")
    return CriterioEntrada(estados=tuple(estados))


def _leer_contexto(valor: Any, ruta: str, problemas: list[str]) -> tuple[str, ...]:
    """Lista sin repetir de bloques de CONTEXTOS."""
    if not isinstance(valor, list):
        problemas.append(f"{ruta}: 'contexto' tiene que ser una lista.")
        return ()
    vistos: list[str] = []
    for nombre in valor:
        if nombre not in CONTEXTOS:
            problemas.append(
                f"{ruta}: contexto desconocido '{nombre}'. Contextos válidos: "
                f"{', '.join(CONTEXTOS)}."
            )
        elif nombre in vistos:
            problemas.append(f"{ruta}: el contexto '{nombre}' está repetido.")
        else:
            vistos.append(nombre)
    return tuple(vistos)


def _leer_segunda_vuelta(valor: Any, ruta: str, problemas: list[str]) -> SegundaVuelta | None:
    if valor is None:
        return None
    if not isinstance(valor, dict) or not ({"criterio_entrada", "contexto"} & valor.keys()):
        problemas.append(f"{ruta}: 'segunda_vuelta' lleva 'criterio_entrada' y/o 'contexto'.")
        return None
    entrada = None
    if "criterio_entrada" in valor:
        entrada = _leer_criterio(valor["criterio_entrada"], ruta, problemas)
    contexto = None
    if "contexto" in valor:
        contexto = _leer_contexto(valor["contexto"], ruta, problemas)
    return SegundaVuelta(criterio_entrada=entrada, contexto=contexto)


def _leer_archivo(raiz: Path, nombre: str) -> dict:
    ruta = ruta_agenda(nombre)
    archivo = raiz / ruta
    if not archivo.is_file():
        disponibles = ", ".join(listar_ceremonias(raiz)) or "ninguna"
        raise ErrorConfiguracion(
            [f"La ceremonia '{nombre}' no existe. Ceremonias disponibles: {disponibles}."]
        )
    try:
        datos = yaml.safe_load(archivo.read_text(encoding="utf-8-sig"))
    except yaml.YAMLError as error:
        raise ErrorConfiguracion([f"El archivo {ruta} está mal formado: {error}"]) from None
    except (OSError, UnicodeDecodeError):
        raise ErrorConfiguracion(
            [f"No se pudo leer {ruta}: tiene que ser un archivo de texto en UTF-8."]
        ) from None
    if not isinstance(datos, dict):
        raise ErrorConfiguracion([f"El archivo {ruta} está vacío o no tiene el formato esperado."])
    return datos


def cargar_agenda(raiz: Path, nombre: str, equipo: Mapping[str, Identidad]) -> Agenda:
    """La agenda validada. Junta todos los problemas en un ErrorConfiguracion."""
    datos = _leer_archivo(raiz, nombre)
    ruta = ruta_agenda(nombre)
    problemas: list[str] = []

    if datos.get("nombre") != nombre or not _PATRON_NOMBRE.match(nombre):
        problemas.append(f"{ruta}: 'nombre' tiene que ser '{nombre}'.")
    problemas += [
        f"{ruta}: falta '{campo}'." for campo in _TEXTOS if not _es_texto(datos.get(campo))
    ]
    if "participantes" not in datos:
        problemas.append(f"{ruta}: falta 'participantes'.")
        participantes: tuple[str, ...] = ()
    else:
        participantes = _agentes(
            datos["participantes"], "participantes", equipo, equipo, ruta, problemas
        )

    facilitador = datos.get("facilitador")
    if _es_texto(facilitador) and facilitador not in participantes:
        problemas.append(
            f"{ruta}: el 'facilitador' '{facilitador}' no está en los participantes de la "
            "ceremonia."
        )
    elif _es_texto(facilitador) and nombre not in facilita_de(raiz, equipo[facilitador]):
        problemas.append(
            f"{ruta}: 'facilitador' es '{facilitador}', pero "
            f"{ruta_rol(equipo[facilitador].rol)}/agente.yaml no tiene 'facilita: [{nombre}]'."
        )

    entrada = None
    if "criterio_entrada" not in datos:
        problemas.append(f"{ruta}: falta 'criterio_entrada'.")
    else:
        entrada = _leer_criterio(datos["criterio_entrada"], ruta, problemas)

    max_turnos = _entero(datos, "max_turnos", 2, ruta, problemas)

    lista = datos.get("pasos")
    pasos: tuple[Paso, ...] = ()
    if not isinstance(lista, list) or not lista:
        problemas.append(f"{ruta}: falta 'pasos'.")
        lista = []
    else:
        pasos = _leer_pasos(lista, "", False, participantes, equipo, ruta, problemas)

    tipos = [d.get("tipo") if isinstance(d, dict) else None for d in lista]
    if lista and (tipos.count(CIERRE) != 1 or tipos[-1] != CIERRE):
        problemas.append(f"{ruta}: tiene que haber un único paso cierre y tiene que ser el último.")
    elif lista and _es_texto(facilitador):
        cierre = lista[-1]
        if cierre.get("responsable") != facilitador:
            problemas.append(
                f'{ruta}, paso {len(lista)} ("{cierre.get("nombre")}"): el responsable del '
                f"cierre tiene que ser el facilitador ('{facilitador}')."
            )

    max_stories = None
    if POR_STORY in tipos:
        if "max_stories" not in datos:
            problemas.append(f"{ruta}: falta 'max_stories' (la agenda tiene un paso por_story).")
        else:
            max_stories = _entero(datos, "max_stories", 1, ruta, problemas)
    elif "max_stories" in datos:
        max_stories = _entero(datos, "max_stories", 1, ruta, problemas)

    contexto = _leer_contexto(datos.get("contexto", []), ruta, problemas)
    tipos_de_paso = [d.get("tipo") if isinstance(d, dict) else None for d in lista]
    if tipos_de_paso.count(PULL) > 1:
        problemas.append(f"{ruta}: solo puede haber un paso pull.")
    hay_pull = PULL in tipos_de_paso
    if tipos_de_paso.count(PROPUESTAS) > 1:
        problemas.append(f"{ruta}: solo puede haber un paso propuestas.")
    max_propuestas = None
    if PROPUESTAS in tipos_de_paso or "max_propuestas" in datos:
        max_propuestas = _entero(datos, "max_propuestas", 1, ruta, problemas)
    if "cerradas" in contexto and POR_STORY not in tipos_de_paso:
        problemas.append(f"{ruta}: el contexto 'cerradas' necesita un paso por_story.")
    for nombre_contexto in ("compuerta", "sprint"):
        if nombre_contexto in contexto and not hay_pull:
            problemas.append(f"{ruta}: el contexto '{nombre_contexto}' necesita un paso pull.")
    if hay_pull and not {"compuerta", "sprint"} <= set(contexto):
        problemas.append(f"{ruta}: un paso pull necesita los contextos 'compuerta' y 'sprint'.")

    titulo = datos.get("titulo", nombre)
    if not _es_texto(titulo):
        problemas.append(f"{ruta}: 'titulo' tiene que ser un texto no vacío.")

    limita = datos.get("max_stories_nuevas", False)
    if not isinstance(limita, bool):
        problemas.append(f"{ruta}: 'max_stories_nuevas' tiene que ser true o false.")
    elif limita and not any(
        "crear_story" in _herramientas(raiz, equipo[id]) for id in participantes
    ):
        problemas.append(
            f"{ruta}: 'max_stories_nuevas' necesita un participante con la herramienta crear_story."
        )

    segunda = _leer_segunda_vuelta(datos.get("segunda_vuelta"), ruta, problemas)

    segunda_ronda_desde = 3
    if "segunda_ronda_desde" in datos:
        if not _es_entero(datos["segunda_ronda_desde"], 1):
            problemas.append(
                f"{ruta}: 'segunda_ronda_desde' tiene que ser un número entero, 1 o más."
            )
        else:
            segunda_ronda_desde = datos["segunda_ronda_desde"]
            if not any(p.estimacion for paso in pasos for p in (paso, *paso.pasos)):
                problemas.append(f"{ruta}: 'segunda_ronda_desde' necesita un paso de estimación.")

    if problemas:
        raise ErrorConfiguracion(problemas)
    return Agenda(
        nombre=nombre,
        objetivo=datos["objetivo"].strip(),
        facilitador=facilitador,
        participantes=participantes,
        criterio_entrada=entrada,
        criterio_salida=datos["criterio_salida"].strip(),
        max_turnos=max_turnos,
        max_stories=max_stories,
        pasos=pasos,
        titulo=titulo.strip(),
        contexto=contexto,
        max_stories_nuevas=limita,
        segunda_vuelta=segunda,
        segunda_ronda_desde=segunda_ronda_desde,
        max_propuestas=max_propuestas,
    )
