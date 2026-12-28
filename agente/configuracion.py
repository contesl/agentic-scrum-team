"""Lee y valida config/ y roles/, y arma las instrucciones de sistema de cada agente."""

import os
import socket
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from agente.entorno import ErrorConfiguracion
from tablero.configuracion import Identidad, cargar_equipo, cargar_sistema

EQUIPO_YAML = "config/equipo.yaml"
SISTEMA_YAML = "config/sistema.yaml"
TIPOS_CONOCIMIENTO = (".md", ".txt")
CARPETA_CEREMONIAS = "ceremonias"


@dataclass(frozen=True)
class Consultable:
    id: str
    nombre: str
    rol: str
    url: str
    cuando_consultarlo: str


@dataclass(frozen=True)
class ConfigAgente:
    identidad: Identidad
    personalidad: str | None
    host: str
    puerto: int
    url: str
    descripcion: str
    skills: tuple[dict, ...]
    herramientas: tuple[str, ...]
    consultables: tuple[Consultable, ...]
    equipo: Mapping[str, Identidad]
    url_tablero: str
    sistema: str
    facilita: tuple[str, ...] = ()  # ceremonias que facilita (spec 003)
    caracteres_conocimiento: int = 0  # suma de roles/<rol>/conocimiento/
    # Clave del agente ante el tablero (spec 008). La entrega el lanzador en el entorno del proceso;
    # cargar_agente no la lee.
    clave_tablero: str = field(default="", repr=False)
    # Clave de A2A de la levantada (spec 012): la exige el servidor A2A del agente y la manda su
    # cliente. También la entrega el lanzador en el entorno del proceso.
    clave_a2a: str = field(default="", repr=False)


def ruta_rol(rol: str) -> str:
    return f"roles/{rol.lower()}"


def puerto_libre(host: str, puerto: int) -> bool:
    with socket.socket() as s:
        if os.name != "nt":
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind((host, puerto))
        except OSError:
            return False
    return True


# --- lectura; cada función agrega a `problemas` lo que encuentra ---


def _es_texto(valor: Any) -> bool:
    return isinstance(valor, str) and bool(valor.strip())


def _leer_texto(raiz: Path, ruta: str, problemas: list[str]) -> str | None:
    try:
        return (raiz / ruta).read_text(encoding="utf-8-sig").strip()
    except FileNotFoundError:
        problemas.append(f"Falta el archivo {ruta}.")
    except (OSError, UnicodeDecodeError):
        problemas.append(f"No se pudo leer {ruta}: tiene que ser un archivo de texto en UTF-8.")
    return None


def _leer_yaml(raiz: Path, ruta: str, problemas: list[str]) -> dict | None:
    texto = _leer_texto(raiz, ruta, problemas)
    if texto is None:
        return None
    try:
        datos = yaml.safe_load(texto)
    except yaml.YAMLError as error:
        problemas.append(f"El archivo {ruta} está mal formado: {error}")
        return None
    if not isinstance(datos, dict):
        problemas.append(f"El archivo {ruta} está vacío o no tiene el formato esperado.")
        return None
    return datos


def _leer_con_tablero(raiz: Path, ruta: str, cargar, problemas: list[str]) -> Any:
    """Lee el archivo con la misma función que usa el tablero, si el YAML está bien formado."""
    if _leer_yaml(raiz, ruta, problemas) is None:
        return None
    try:
        return cargar(raiz / ruta)
    except ValueError as error:
        problemas.append(f"{ruta}: {error}")
    except (AttributeError, TypeError):
        problemas.append(f"El archivo {ruta} no tiene el formato esperado.")
    return None


def _leer_puertos(
    sistema: dict, ids: Iterable[str], problemas: list[str]
) -> tuple[str, dict[str, int]]:
    agentes = sistema.get("agentes")
    if not isinstance(agentes, dict) or not isinstance(agentes.get("puertos"), dict):
        problemas.append(f"Falta la sección 'agentes' con 'puertos' en {SISTEMA_YAML}.")
        return "", {}
    host = agentes.get("host")
    if not _es_texto(host):
        problemas.append(f"Falta 'host' en la sección 'agentes' de {SISTEMA_YAML}.")
        host = ""
    lanzador = sistema.get("lanzador")
    candidatos = {
        "tablero": sistema["tablero"]["puerto"],
        "lanzador": lanzador.get("puerto") if isinstance(lanzador, dict) else None,
    } | {id: agentes["puertos"].get(id) for id in ids}

    usados: dict[int, str] = {}
    puertos = {}
    for nombre, puerto in candidatos.items():
        if puerto is None:
            problemas.append(f"Falta el puerto de '{nombre}' en {SISTEMA_YAML}.")
        elif type(puerto) is not int or not 1024 <= puerto <= 65535:
            problemas.append(
                f"El puerto de '{nombre}' en {SISTEMA_YAML} tiene que ser un entero entre 1024 y "
                f"65535 (se leyó {puerto!r})."
            )
        elif puerto in usados:
            problemas.append(
                f"El puerto {puerto} está repetido en {SISTEMA_YAML}: lo usan "
                f"'{usados[puerto]}' y '{nombre}'."
            )
        else:
            usados[puerto] = nombre
            puertos[nombre] = puerto
    return host, puertos


def _problemas_skills(skills: Any) -> list[str]:
    if not isinstance(skills, list) or not skills:
        return ["falta 'skills', con al menos una skill"]
    encontrados = []
    for numero, skill in enumerate(skills, start=1):
        datos = skill if isinstance(skill, dict) else {}
        faltan = [c for c in ("id", "nombre", "descripcion") if not _es_texto(datos.get(c))]
        etiquetas = datos.get("etiquetas")
        if not isinstance(etiquetas, list) or not etiquetas or not all(map(_es_texto, etiquetas)):
            faltan.append("etiquetas")
        if faltan:
            encontrados.append(f"a la skill {numero} le falta {', '.join(faltan)}")
    return encontrados


def _leer_agente_yaml(
    raiz: Path, rol: str, equipo: Mapping[str, Identidad], problemas: list[str]
) -> dict | None:
    """Datos de roles/<rol>/agente.yaml, o None si tiene algún problema."""
    ruta = f"{ruta_rol(rol)}/agente.yaml"
    datos = _leer_yaml(raiz, ruta, problemas)
    if datos is None:
        return None
    encontrados = [
        f"falta '{campo}'"
        for campo in ("descripcion", "cuando_consultarlo")
        if not _es_texto(datos.get(campo))
    ]
    encontrados += _problemas_skills(datos.get("skills"))

    herramientas = datos.get("herramientas")
    if not isinstance(herramientas, list) or not all(map(_es_texto, herramientas)):
        encontrados.append("falta 'herramientas', una lista de herramientas del tablero")
    else:
        repetidas = sorted({h for h in herramientas if herramientas.count(h) > 1})
        if repetidas:
            encontrados.append(f"hay herramientas repetidas: {', '.join(repetidas)}")

    consultas = datos.get("consultas")
    if isinstance(consultas, list):
        ids = list(equipo)
        desconocidos = [str(id) for id in consultas if id not in ids]
        if desconocidos:
            encontrados.append(
                f"'consultas' tiene agentes que no están en {EQUIPO_YAML}: "
                f"{', '.join(desconocidos)}"
            )
    elif consultas != "todos":
        encontrados.append("falta 'consultas': 'todos' o una lista de ids de agentes")

    facilita = datos.get("facilita", [])
    if not isinstance(facilita, list) or not all(map(_es_texto, facilita)):
        encontrados.append("'facilita' tiene que ser una lista de nombres de ceremonias")
    else:
        encontrados += [
            f"la ceremonia '{nombre}' de 'facilita' no existe en {CARPETA_CEREMONIAS}/"
            for nombre in facilita
            if not (raiz / CARPETA_CEREMONIAS / f"{nombre}.yaml").is_file()
        ]

    problemas.extend(f"{ruta}: {encontrado}." for encontrado in encontrados)
    return None if encontrados else datos


def _leer_conocimiento(raiz: Path, rol: str, problemas: list[str]) -> list[tuple[str, str]]:
    carpeta = f"{ruta_rol(rol)}/conocimiento"
    if not (raiz / carpeta).is_dir():
        return []
    documentos = []
    for archivo in sorted((raiz / carpeta).iterdir(), key=lambda ruta: ruta.name):
        if archivo.name.startswith("."):
            continue
        ruta = f"{carpeta}/{archivo.name}"
        if not archivo.is_file() or archivo.suffix.lower() not in TIPOS_CONOCIMIENTO:
            problemas.append(
                f"{ruta} no se puede usar como conocimiento: solo se admiten archivos "
                f"{' y '.join(TIPOS_CONOCIMIENTO)}."
            )
            continue
        texto = _leer_texto(raiz, ruta, problemas)
        if texto is not None:
            documentos.append((archivo.name, texto))
    return documentos


def _leer_personalidad(raiz: Path, id: str, problemas: list[str]) -> str | None:
    """La personalidad no la lee el tablero: es un dato propio de los agentes."""
    datos = _leer_yaml(raiz, EQUIPO_YAML, problemas)
    agente = next(a for a in datos["agentes"] if str(a.get("id", "")).strip() == id)
    if "personalidad" not in agente:
        return None
    if not _es_texto(agente["personalidad"]):
        problemas.append(f"La personalidad de '{id}' en {EQUIPO_YAML} está vacía o no es texto.")
        return None
    return agente["personalidad"].strip()


# --- armado ---


def armar_instrucciones(
    identidad: Identidad,
    equipo: Mapping[str, Identidad],
    instrucciones: str,
    personalidad: str | None,
    conocimiento: list[tuple[str, str]],
) -> str:
    """Instrucciones de sistema, fijas mientras el agente está levantado (R8, R13)."""
    integrantes = "\n".join(f"- {i.nombre} (rol {i.rol}, id {i.agente})" for i in equipo.values())
    partes = [
        f"Sos {identidad.nombre}, integrante de un equipo Scrum. Tu rol es {identidad.rol} y tu "
        f"id es {identidad.agente}.\n\nIntegrantes del equipo:\n{integrantes}",
        instrucciones,
    ]
    if personalidad:
        partes.append(f"# Tu personalidad\n\n{personalidad}")
    partes += [f"# Documento: {nombre}\n\n{texto}" for nombre, texto in conocimiento]
    return "\n\n".join(partes)


def leer_direcciones(raiz: Path) -> tuple[Mapping[str, Identidad], dict[str, str], int]:
    """Equipo, URL de cada agente y puerto del lanzador. No mira roles/ ni .env."""
    problemas: list[str] = []
    equipo = _leer_con_tablero(raiz, EQUIPO_YAML, cargar_equipo, problemas)
    sistema = _leer_con_tablero(raiz, SISTEMA_YAML, cargar_sistema, problemas)
    if not problemas:
        host, puertos = _leer_puertos(sistema, equipo, problemas)
    if problemas:
        raise ErrorConfiguracion(problemas)
    urls = {id: f"http://{host}:{puertos[id]}/" for id in equipo}
    return equipo, urls, puertos["lanzador"]


def cargar_agente(raiz: Path, id: str) -> ConfigAgente:
    """Configuración completa del agente. Junta todos los problemas en un ErrorConfiguracion."""
    problemas: list[str] = []
    equipo = _leer_con_tablero(raiz, EQUIPO_YAML, cargar_equipo, problemas)
    sistema = _leer_con_tablero(raiz, SISTEMA_YAML, cargar_sistema, problemas)
    if equipo is None:
        raise ErrorConfiguracion(problemas)
    if id not in equipo:
        problemas.append(
            f"El agente '{id}' no está en {EQUIPO_YAML}. Agentes válidos: {', '.join(equipo)}."
        )
        raise ErrorConfiguracion(problemas)

    identidad = equipo[id]
    host, puertos = _leer_puertos(sistema, equipo, problemas) if sistema else ("", {})
    personalidad = _leer_personalidad(raiz, id, problemas)

    carpeta = ruta_rol(identidad.rol)
    if not (raiz / carpeta).is_dir():
        problemas.append(f"Falta la carpeta {carpeta}/ del rol {identidad.rol}.")
        raise ErrorConfiguracion(problemas)
    instrucciones = _leer_texto(raiz, f"{carpeta}/instrucciones.md", problemas)
    if instrucciones == "":
        problemas.append(f"El archivo {carpeta}/instrucciones.md está vacío.")
    conocimiento = _leer_conocimiento(raiz, identidad.rol, problemas)

    rol = _leer_agente_yaml(raiz, identidad.rol, equipo, problemas)
    roles = {identidad.rol: rol}
    ids = [] if rol is None else equipo if rol["consultas"] == "todos" else rol["consultas"]
    ids = [otro for otro in dict.fromkeys(ids) if otro != id]
    for otro in ids:
        if equipo[otro].rol not in roles:
            roles[equipo[otro].rol] = _leer_agente_yaml(raiz, equipo[otro].rol, equipo, problemas)

    if problemas:
        raise ErrorConfiguracion(problemas)

    def url(otro: str) -> str:
        return f"http://{host}:{puertos[otro]}/"

    tablero = sistema["tablero"]
    return ConfigAgente(
        identidad=identidad,
        personalidad=personalidad,
        host=host,
        puerto=puertos[id],
        url=url(id),
        descripcion=rol["descripcion"].strip(),
        skills=tuple(rol["skills"]),
        herramientas=tuple(rol["herramientas"]),
        consultables=tuple(
            Consultable(
                id=otro,
                nombre=equipo[otro].nombre,
                rol=equipo[otro].rol,
                url=url(otro),
                cuando_consultarlo=roles[equipo[otro].rol]["cuando_consultarlo"].strip(),
            )
            for otro in ids
        ),
        equipo=equipo,
        url_tablero=f"http://{tablero['host']}:{tablero['puerto']}/mcp",
        sistema=armar_instrucciones(identidad, equipo, instrucciones, personalidad, conocimiento),
        facilita=tuple(nombre.strip() for nombre in rol.get("facilita", [])),
        caracteres_conocimiento=sum(len(texto) for _, texto in conocimiento),
    )


def validar_herramientas(config: ConfigAgente, disponibles: Collection[str]) -> list[str]:
    """Un problema por cada herramienta de agente.yaml que el tablero no tiene."""
    ruta = f"{ruta_rol(config.identidad.rol)}/agente.yaml"
    return [
        f"{ruta}: la herramienta '{herramienta}' no existe en el tablero."
        for herramienta in config.herramientas
        if herramienta not in disponibles
    ]
