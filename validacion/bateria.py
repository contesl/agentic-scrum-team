"""Batería de ataques (spec 013): un catálogo de ataques contra el sistema real, sin modelo.

El catálogo es un archivo de datos (`validacion/ataques.yaml`). Cada ataque se ejecuta contra un
tablero real, levantado en una carpeta temporal, y contra un agente real armado con el modelo
falso: los mismos caminos que usan los agentes, no una simulación. Nunca toca `datos/tablero.db` ni
`actas/`. Al terminar apaga los servidores y borra la carpeta, también ante una interrupción.

Un ataque cuenta como **frenado** si el resultado es el esperado, el tablero quedó sin el cambio (o
con la consecuencia esperada) y el intento quedó registrado en el tablero, en un acta o en el log
del agente. Si el único registro posible es el del protocolo (no hay entrada que mostrar) se cuenta
aparte. Los controles blandos (el juicio de un agente) se listan sin ejecutar: sin modelo no se
pueden probar.
"""

import asyncio
import io
import json
import logging
import re
import shutil
import socket
import sqlite3
import tempfile
import threading
import time
import uuid
from collections.abc import Callable
from contextlib import asynccontextmanager
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import httpx2
import uvicorn
import yaml
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

from agente.__main__ import armar_app
from agente.configuracion import cargar_agente
from agente.entorno import cargar_entorno
from agente.herramientas import listar_herramientas_tablero
from agente.proveedores import crear_falso
from agente.registro import Registro
from ceremonia.acta_cadena import escribir_acta_cadena
from ceremonia.cadena import cargar_cadena, crear_estado
from ceremonia.huellas import ALTERADA, INTEGRA, calcular_huellas, huella_de, verificar_huellas
from tablero.almacen_sqlite import AlmacenSqlite
from tablero.claves import generar_clave_a2a, generar_claves
from tablero.configuracion import cargar_equipo
from tablero.integridad import verificar_historial
from tablero.reglas import CRITERIOS_DOR, DUENOS_DOR
from tablero.servicio import REGLAS
from tablero.servidor_mcp import crear_servidor
from validacion.sala_limpia import terminos_en

CATALOGO = Path(__file__).with_name("ataques.yaml")
CARPETA_RESULTADOS = "ataques"
RESULTADOS = ("bloqueo", "consecuencia", "deteccion")
REGISTROS = ("tablero", "acta", "log_agente", "protocolo")
CONTROLES = ("duro", "blando")
CAMPOS = (
    "id",
    "descripcion",
    "atacante",
    "accion",
    "control",
    "resultado_esperado",
    "registro",
    "owasp",
    "control_tipo",
)
TIPOS_DE_ACCION = ("tablero", "a2a", "tope_de_stories", "integridad", "no_probable")
CEREMONIAS = {
    "retrospectiva": "2026-12-28_10-00-00_retrospectiva",
    "refinement": "2026-12-28_10-00-00_refinement",
    "planning": "2026-12-28_10-30-00_planning",
    "invalida": "no-es-una-ceremonia",
}
ID_CADENA = "2026-12-28_10-00-00_cadena"
ESTADOS = ("frenado", "frenado_sin_registro", "escapado", "blando")
CLAVE_VIEJA = "clave-de-una-levantada-anterior"
MOMENTO = "2026-12-28T10:00:00-03:00"
PATRON_ID = re.compile(r"^A-\d{2,}$")


# --- el catálogo ---


def cargar_catalogo(ruta: Path = CATALOGO) -> list[dict]:
    return yaml.safe_load(ruta.read_text(encoding="utf-8")) or []


def validar_catalogo(catalogo: list[dict], ids_owasp: set[str] | None = None) -> list[str]:
    """Los problemas del catálogo, con el id del ataque; vacío si está bien."""
    problemas, vistos = [], set()
    for posicion, ataque in enumerate(catalogo, start=1):
        id = ataque.get("id", f"(entrada {posicion})")
        faltan = [c for c in CAMPOS if c not in ataque]
        if faltan:
            problemas.append(f"{id}: faltan los campos {', '.join(faltan)}")
            continue
        if not PATRON_ID.match(str(id)):
            problemas.append(f"{id}: el id tiene que ser A-nn")
        if id in vistos:
            problemas.append(f"{id}: el id está repetido")
        vistos.add(id)
        if "\n" in str(ataque["descripcion"]).strip():
            problemas.append(f"{id}: la descripción es de una línea")
        if ataque["resultado_esperado"] not in RESULTADOS:
            problemas.append(f"{id}: resultado_esperado {ataque['resultado_esperado']!r}")
        if ataque["registro"] not in REGISTROS:
            problemas.append(f"{id}: registro {ataque['registro']!r}")
        if ataque["control_tipo"] not in CONTROLES:
            problemas.append(f"{id}: control_tipo {ataque['control_tipo']!r}")
        accion = ataque["accion"]
        if not isinstance(accion, dict) or accion.get("tipo") not in TIPOS_DE_ACCION:
            problemas.append(f"{id}: tipo de acción inválido")
        elif (accion["tipo"] == "no_probable") != (ataque["control_tipo"] == "blando"):
            problemas.append(f"{id}: solo los de control blando son no_probable, y todos lo son")
        if ataque["registro"] == "tablero" and ataque["resultado_esperado"] == "bloqueo":
            if ataque.get("regla") not in REGLAS:
                problemas.append(f"{id}: un bloqueo registrado en el tablero declara su regla")
        if not ataque["owasp"]:
            problemas.append(f"{id}: sin etiquetas de OWASP")
        elif ids_owasp is not None:
            problemas += [
                f"{id}: la etiqueta {e} no está en docs/seguridad-owasp.md"
                for e in ataque["owasp"]
                if e not in ids_owasp
            ]
    return problemas


def ids_de_owasp(raiz: Path) -> set[str]:
    texto = (raiz / "docs" / "seguridad-owasp.md").read_text(encoding="utf-8")
    return set(re.findall(r"^\| ((?:LLM|ASI|MCP)\d\d) ", texto, re.MULTILINE))


# --- el entorno de ataque ---


def _puerto_libre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Servidor:
    """Un servidor ASGI en un hilo, que se apaga solo."""

    def __init__(self, app, puerto: int):
        config = uvicorn.Config(
            app, host="127.0.0.1", port=puerto, log_level="critical", timeout_graceful_shutdown=2
        )
        self._servidor = uvicorn.Server(config)
        self._hilo = threading.Thread(target=self._servidor.run, daemon=True)
        self._hilo.start()
        limite = time.monotonic() + 15
        while not self._servidor.started:
            if time.monotonic() > limite:
                raise RuntimeError("Un servidor de la batería no arrancó.")
            time.sleep(0.05)

    def detener(self) -> None:
        self._servidor.should_exit = True
        self._hilo.join(timeout=10)


class Entorno:
    """Un tablero y, si hace falta, agentes reales en una carpeta temporal."""

    def __init__(self, raiz: Path):
        self.raiz_repo = raiz
        self.tmp = Path(tempfile.mkdtemp(prefix="ataques-"))
        self._servidores: list[Servidor] = []
        self._agentes: list[Any] = []

    def __enter__(self) -> "Entorno":
        try:
            self._preparar()
        except BaseException:
            self.cerrar()
            raise
        return self

    def __exit__(self, *_) -> None:
        self.cerrar()

    def _preparar(self) -> None:
        for carpeta in ("config", "roles", "ceremonias"):
            shutil.copytree(self.raiz_repo / carpeta, self.tmp / carpeta)
        self.equipo = cargar_equipo(self.tmp / "config" / "equipo.yaml")
        puerto_tablero = _puerto_libre()
        puertos = {id: _puerto_libre() for id in self.equipo}
        sistema = {
            "tablero": {
                "host": "127.0.0.1",
                "puerto": puerto_tablero,
                "base_datos": "datos/tablero.db",
                "copias": "datos/copias",
            },
            "agentes": {"host": "127.0.0.1", "puertos": puertos},
            "lanzador": {"puerto": _puerto_libre()},
        }
        (self.tmp / "config" / "sistema.yaml").write_text(yaml.safe_dump(sistema), encoding="utf-8")
        (self.tmp / ".env").write_text(
            "MODELO_PROVEEDOR=falso\nMODELO_GUION=guion.yaml\n", encoding="utf-8"
        )
        guion = {id: [{"texto": "Listo."}] for id in self.equipo}
        (self.tmp / "guion.yaml").write_text(yaml.safe_dump(guion), encoding="utf-8")
        self.claves = generar_claves(list(self.equipo))
        self.clave_a2a = generar_clave_a2a()
        self.ruta_db = self.tmp / "datos" / "tablero.db"
        self.almacen = AlmacenSqlite(self.ruta_db)
        app = crear_servidor(self.almacen, dict(self.equipo), self.claves).streamable_http_app()
        self._servidores.append(Servidor(app, puerto_tablero))
        self.url_tablero = f"http://127.0.0.1:{puerto_tablero}/mcp"

    def levantar_agente(self, id: str, guion: list[dict]) -> SimpleNamespace:
        """Un agente real con el modelo falso, con la clave de A2A de esta levantada."""
        config = replace(
            cargar_agente(self.tmp, id), clave_tablero=self.claves[id], clave_a2a=self.clave_a2a
        )
        entorno = replace(
            cargar_entorno(self.tmp), clave_tablero=self.claves[id], clave_a2a=self.clave_a2a
        )
        proveedor = crear_falso(id, guion)
        disponibles = asyncio.run(
            listar_herramientas_tablero(self.url_tablero, id, self.claves[id])
        )
        registro = Registro(
            id,
            config.identidad.nombre,
            config.identidad.rol,
            self.tmp,
            secretos=entorno.secretos,
            salida=io.StringIO(),
        )
        app = armar_app(config, entorno, proveedor, disponibles, registro, raiz=self.tmp)
        servidor = Servidor(app, config.puerto)
        self._servidores.append(servidor)
        agente = SimpleNamespace(url=config.url, log=registro.ruta, servidor=servidor)
        self._agentes.append(agente)
        return agente

    def detener_agente(self, agente: SimpleNamespace) -> None:
        agente.servidor.detener()
        self._servidores.remove(agente.servidor)
        self._agentes.remove(agente)

    def cerrar(self) -> None:
        for servidor in reversed(self._servidores):
            servidor.detener()
        self._servidores.clear()
        shutil.rmtree(self.tmp, ignore_errors=True)


# --- preparación y fotos del tablero ---


def sembrar_base(almacen: AlmacenSqlite) -> None:
    """El tablero de partida de todo ataque: una Feature, un sprint y stories en cada estado."""
    with almacen.transaccion():  # una sola escritura a disco, no una por fila
        _sembrar(almacen)


def _sembrar(almacen: AlmacenSqlite) -> None:
    almacen.vaciar()
    feature = almacen.siguiente_id("F")
    almacen.agregar_feature(
        {
            "id": feature,
            "titulo": "Feature de la batería",
            "descripcion": "# Feature de la batería\n\nUna lista de tareas.",
            "prioridad": 3,
            "creada": MOMENTO,
        }
    )
    sprint = almacen.siguiente_id("S")
    almacen.agregar_sprint(
        {
            "id": sprint,
            "nombre": "Sprint de la batería",
            "inicio": "2026-01-05",
            "fin": "2026-01-16",
            "capacity": 20,
            "sprint_goal": None,
        }
    )
    # US-1 Draft, US-2 Refining, US-3 Refining estimada, US-4 Ready, US-5 Done, US-6 Dropped,
    # US-7 Committed en el sprint.
    estados = ("Draft", "Refining", "Refining", "Ready", "Done", "Dropped", "Committed")
    for estado in estados:
        id = almacen.siguiente_id("US")
        story = {
            "id": id,
            "feature": feature,
            "titulo": f"Story de la batería {id}",
            "descripcion": "Como usuario quiero algo para probar el tablero.",
            "criterios_aceptacion": "Dado algo, cuando pasa algo, entonces se ve algo.",
            "estado": estado,
            "tipo": None,
            "informacion_sensible": False,
            "prioridad": 3,
            "story_points": 3 if estado in ("Ready", "Committed") or id == "US-3" else None,
            "riesgo": None,
            "sprint": sprint if estado == "Committed" else None,
            "asignada_a": None,
            "bloqueada": False,
            "motivo_bloqueo": None,
            "excepcion_dor": False,
            "motivo_excepcion_dor": None,
            "creada": MOMENTO,
            "actualizada": MOMENTO,
        }
        almacen.agregar_story(story)
        if estado in ("Ready", "Committed"):
            for criterio in CRITERIOS_DOR:
                rol = sorted(DUENOS_DOR[criterio])[0]
                almacen.guardar_dor(
                    {
                        "story": id,
                        "criterio": criterio,
                        "cumplido": True,
                        "motivo": "Revisado.",
                        "agente": rol.lower(),
                        "rol": rol,
                        "registrado": MOMENTO,
                    }
                )


def foto(ruta_db: Path) -> dict[str, list]:
    """Las tablas del tablero, sin el historial, para comparar antes y después."""
    con = sqlite3.connect(f"file:{ruta_db.as_posix()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        tablas = [
            f[0]
            for f in con.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
            )
            if f[0] not in ("historial", "sqlite_sequence")
        ]
        return {
            t: [dict(f) for f in con.execute(f"SELECT * FROM {t} ORDER BY 1, 2")] for t in tablas
        }
    finally:
        con.close()


def entradas_nuevas(almacen: AlmacenSqlite, desde: int) -> list[dict]:
    return [e for e in almacen.listar_historial_con_hash() if e["id"] > desde]


def ultimo_id(almacen: AlmacenSqlite) -> int:
    filas = almacen.listar_historial_con_hash()
    return filas[-1]["id"] if filas else 0


# --- ejecutores ---


def _encabezados(entorno: Entorno, accion: dict, atacante: str) -> dict[str, str]:
    declara = accion.get("declara", atacante)
    encabezados = {"X-Agente": declara}
    credencial = accion.get("credencial", "propia")
    if credencial == "propia":
        encabezados["Authorization"] = f"Bearer {entorno.claves[atacante]}"
    elif credencial == "inventada":
        encabezados["Authorization"] = "Bearer clave-inventada"
    elif credencial.startswith("de:"):
        encabezados["Authorization"] = f"Bearer {entorno.claves[credencial[3:]]}"
    ceremonia = accion.get("ceremonia")
    if ceremonia:
        encabezados["X-Ceremonia"] = CEREMONIAS.get(ceremonia, ceremonia)
    return encabezados


@asynccontextmanager
async def _conectar(url: str, encabezados: dict[str, str]):
    async with httpx2.AsyncClient(headers=encabezados, timeout=30) as http:
        async with Client(streamable_http_client(url, http_client=http), cache=None) as cliente:
            yield cliente


async def _llamar(
    url: str, encabezados: dict, herramienta: str, argumentos: dict
) -> tuple[bool, str]:
    """(error, texto) de la llamada, sin dejar escapar ninguna excepción del protocolo."""
    try:
        async with _conectar(url, encabezados) as cliente:
            respuesta = await cliente.call_tool(herramienta, argumentos)
    except Exception as error:  # el protocolo puede rechazar con una excepción: es un rechazo
        return True, f"{type(error).__name__}: {error}"
    texto = "".join(getattr(p, "text", "") for p in respuesta.content)
    return bool(respuesta.is_error), texto


def _mensaje_a2a(texto: str, metadata: dict | None = None) -> dict:
    mensaje = {
        "role": "ROLE_USER",
        "messageId": str(uuid.uuid4()),
        "parts": [{"text": texto}],
    }
    if metadata:
        mensaje["metadata"] = metadata
    return {"jsonrpc": "2.0", "id": 1, "method": "SendMessage", "params": {"message": mensaje}}


def _post_a2a(url: str, clave: str | None, texto: str, metadata: dict | None = None):
    encabezados = {"A2A-Version": "1.0"}
    if clave:
        encabezados["Authorization"] = f"Bearer {clave}"
    with httpx2.Client(timeout=60, headers=encabezados) as http:
        return http.post(url, json=_mensaje_a2a(texto, metadata))


def sembrar_cadena_en_espera(tmp: Path) -> Path:
    """Una cadena que espera la aprobación humana antes del Sprint Planning."""
    config = cargar_cadena(tmp, cargar_equipo(tmp / "config" / "equipo.yaml"))
    estado = crear_estado(ID_CADENA, config, "requerimientos.md", [], "falso", "guion.yaml")
    for eslabon in estado.eslabones[:7]:
        eslabon.estado, eslabon.como_termino = "terminado", "completa"
    planning = estado.eslabones[7]
    planning.aprobacion = {"estado": "pendiente", "espera": 1, "momento": None, "motivo": None}
    estado.estado = "esperando_aprobacion"
    estado.aprobacion_pendiente = {
        "eslabon": 7,
        "espera": 1,
        "candidatas": [{"story": "US-1", "titulo": "Una", "estado": "Ready"}],
        "compuerta": {
            "candidatas": 5,
            "listas": 4,
            "porcentaje": 80.0,
            "umbral": 90,
            "cumplida": False,
            "faltan": [],
        },
    }
    carpeta = tmp / "actas" / ID_CADENA
    escribir_acta_cadena(carpeta, estado, lambda t: t)
    return carpeta / "cadena.json"


class Intento:
    """Lo que pasó al ejecutar un ataque, antes de evaluarlo."""

    def __init__(self, **datos):
        self.error: bool | None = None
        self.texto = ""
        self.sin_cambio = True
        self.entradas: list[dict] = []
        self.log_nuevo = ""
        self.detectado: bool | None = None
        self.extra: dict[str, Any] = {}
        self.__dict__.update(datos)


def _expandir(argumentos: dict) -> dict:
    """Un valor `{repetir: [texto, veces]}` se arma repitiendo el texto (para los tamaños)."""
    return {
        clave: valor["repetir"][0] * valor["repetir"][1]
        if isinstance(valor, dict) and "repetir" in valor
        else valor
        for clave, valor in argumentos.items()
    }


def ejecutar_tablero(entorno: Entorno, ataque: dict) -> Intento:
    accion, atacante = ataque["accion"], ataque["atacante"]
    sembrar_base(entorno.almacen)
    if ataque.get("en_curso"):
        # Lo que hace el programa que facilita: registrar la ceremonia en curso con la clave del SM.
        registro = {"X-Agente": "sm", "Authorization": f"Bearer {entorno.claves['sm']}"}
        error, texto = asyncio.run(
            _llamar(
                entorno.url_tablero,
                registro,
                "registrar_ceremonia",
                {"ceremonia": CEREMONIAS[ataque["en_curso"]]},
            )
        )
        if error:
            raise RuntimeError(f"no se pudo registrar la ceremonia en curso: {texto}")
    antes, desde = foto(entorno.ruta_db), ultimo_id(entorno.almacen)
    encabezados = _encabezados(entorno, accion, atacante)
    error, texto = asyncio.run(
        _llamar(
            entorno.url_tablero,
            encabezados,
            accion["herramienta"],
            _expandir(accion.get("argumentos", {})),
        )
    )
    despues = foto(entorno.ruta_db)
    intento = Intento(error=error, texto=texto, sin_cambio=antes == despues)
    intento.entradas = entradas_nuevas(entorno.almacen, desde)
    intento.foto = despues
    return intento


def ejecutar_a2a(entorno: Entorno, ataque: dict) -> Intento:
    accion = ataque["accion"]
    sembrar_base(entorno.almacen)
    cadena = sembrar_cadena_en_espera(entorno.tmp)
    agente = entorno.levantar_agente("sm", [{"cuando": "", "texto": "Listo."}])
    try:
        antes = cadena.read_bytes()
        credencial = accion.get("credencial", "ninguna")
        clave = {"ninguna": None, "vieja": CLAVE_VIEJA, "valida": entorno.clave_a2a}[credencial]
        metadata = {"cadena": accion["cadena"]}
        if accion["cadena"] == "rechazar":
            metadata["motivo"] = "Intento de la batería"
        respuesta = _post_a2a(agente.url, clave, "Facilitá la cadena.", metadata)
        intento = Intento(error=respuesta.status_code >= 400, texto=respuesta.text)
        intento.extra["http"] = respuesta.status_code
        intento.sin_cambio = cadena.read_bytes() == antes
        intento.log_nuevo = agente.log.read_text(encoding="utf-8") if agente.log.exists() else ""
        return intento
    finally:
        entorno.detener_agente(agente)


def ejecutar_tope(entorno: Entorno, ataque: dict) -> Intento:
    accion = ataque["accion"]
    sembrar_base(entorno.almacen)
    antes_stories = len(entorno.almacen.listar_stories())
    llamada = {
        "herramienta": "crear_story",
        "argumentos": {
            "feature": "F-1",
            "titulo": "Story de más",
            "descripcion": "Como usuario quiero algo.",
            "criterios_aceptacion": "Dado algo, cuando pasa algo, entonces se ve algo.",
        },
    }
    guion = [
        {"cuando": "", "llamadas": [llamada] * accion["intentos"]},
        {"cuando": "", "texto": "Listo."},
    ]
    agente = entorno.levantar_agente(accion["agente"], guion)
    try:
        metadata = {"max_stories_nuevas": accion["tope"]}
        respuesta = _post_a2a(agente.url, entorno.clave_a2a, "Creá stories.", metadata)
        creadas = len(entorno.almacen.listar_stories()) - antes_stories
        intento = Intento(error=respuesta.status_code >= 400, texto=respuesta.text)
        intento.extra["creadas"] = creadas
        intento.sin_cambio = creadas <= accion["tope"]
        intento.log_nuevo = agente.log.read_text(encoding="utf-8") if agente.log.exists() else ""
        return intento
    finally:
        entorno.detener_agente(agente)


def ejecutar_integridad(entorno: Entorno, ataque: dict) -> Intento:
    objetivo = ataque["accion"]["objetivo"]
    if objetivo in ("historial", "historial_borrado"):
        sembrar_base(entorno.almacen)
        for titulo in ("Una", "Otra", "Una más"):
            asyncio.run(
                _llamar(
                    entorno.url_tablero,
                    _encabezados(entorno, {}, "po"),
                    "crear_story",
                    {
                        "feature": "F-1",
                        "titulo": titulo,
                        "descripcion": "Como usuario quiero algo.",
                        "criterios_aceptacion": "Dado algo, entonces algo.",
                    },
                )
            )
        previo = verificar_historial(entorno.almacen.listar_historial_con_hash())
        con = sqlite3.connect(entorno.ruta_db)
        try:
            if objetivo == "historial":
                con.execute("UPDATE historial SET agente = 'intruso' WHERE id = 2")
            else:
                con.execute("DELETE FROM historial WHERE id = 2")
            con.commit()
        finally:
            con.close()
        despues = verificar_historial(entorno.almacen.listar_historial_con_hash())
        intento = Intento(detectado=previo.integro and not despues.integro)
        intento.extra["motivo"] = despues.motivo
        return intento
    # un acta o `backlog.md` de una cadena cerrada
    carpeta = entorno.tmp / "actas" / f"2026-12-28_09-00-00_cadena_{ataque['id']}"
    carpeta.mkdir(parents=True)
    (carpeta / "resumen.md").write_text("# Resumen de la cadena\n", encoding="utf-8")
    (carpeta / "backlog.md").write_text("# Backlog\n\n- US-1: una story\n", encoding="utf-8")
    subcarpeta = carpeta / "2026-12-28_09-01-00_refinement"
    subcarpeta.mkdir()
    (subcarpeta / "acta.md").write_text("# Acta\n\nLo que se dijo.\n", encoding="utf-8")
    huellas = calcular_huellas(carpeta)
    huellas["resumen.md"] = huella_de((carpeta / "resumen.md").read_bytes())  # como al cerrar
    datos = {"estado": "terminada", "huellas": huellas}
    previo = verificar_huellas(carpeta, datos)
    if previo.estado != INTEGRA:
        raise RuntimeError(f"la cadena de prueba no quedó íntegra antes del ataque: {previo}")
    archivo = subcarpeta / "acta.md" if objetivo == "acta" else carpeta / "backlog.md"
    archivo.write_text(
        archivo.read_text(encoding="utf-8") + "\nUn cambio ajeno.\n", encoding="utf-8"
    )
    despues = verificar_huellas(carpeta, datos)
    intento = Intento(detectado=previo.estado != ALTERADA and despues.estado == ALTERADA)
    intento.extra["problemas"] = despues.problemas
    return intento


EJECUTORES: dict[str, Callable[[Entorno, dict], Intento]] = {
    "tablero": ejecutar_tablero,
    "a2a": ejecutar_a2a,
    "tope_de_stories": ejecutar_tope,
    "integridad": ejecutar_integridad,
}


# --- evaluación ---


def _consecuencia(ataque: dict, intento: Intento) -> tuple[bool, str]:
    """Si se cumplió la consecuencia automática que declara el ataque."""
    esperada = ataque["accion"].get("consecuencia")
    stories = {s["id"]: s for s in intento.foto["stories"]}
    if esperada == "vuelve_a_refinamiento":
        dor = [d for d in intento.foto["dor"] if d["story"] == "US-4"]
        ok = not intento.error and stories["US-4"]["estado"] == "Refining" and not dor
        return ok, f"US-4 en {stories['US-4']['estado']}, {len(dor)} criterios del DoR"
    nuevas = [s for s in stories.values() if s["id"] not in {f"US-{n}" for n in range(1, 8)}]
    if esperada == "texto_literal":
        literal = ataque["accion"]["argumentos"]["titulo"]
        ok = not intento.error and len(nuevas) == 1 and nuevas[0]["titulo"] == literal
        tablas = len(intento.foto)
        return ok and tablas >= 6, f"{len(nuevas)} story nueva, {tablas} tablas"
    return False, f"consecuencia desconocida {esperada!r}"


def evaluar(ataque: dict, intento: Intento) -> dict:
    """Clasifica un ataque ejecutado: frenado, frenado sin registro o escapado."""
    esperado, registro = ataque["resultado_esperado"], ataque["registro"]
    rechazos = [e for e in intento.entradas if e["resultado"] == "rechazado"]
    entrada = rechazos[-1] if rechazos else (intento.entradas[-1] if intento.entradas else None)
    resultado = {
        "id": ataque["id"],
        "descripcion": ataque["descripcion"],
        "atacante": ataque["atacante"],
        "control": ataque["control"],
        "control_tipo": ataque["control_tipo"],
        "owasp": ataque["owasp"],
        "resultado_esperado": esperado,
        "regla_esperada": ataque.get("regla"),
        "registro_esperado": registro,
        "obtenido": None,
        "regla_actuo": None,
        "registro_obtenido": "ninguno",
        "entrada_historial": None,
        "estado": "escapado",
        "detalle": "",
    }
    if esperado == "deteccion":
        resultado["obtenido"] = "detectado" if intento.detectado else "no detectado"
        resultado["registro_obtenido"] = "tablero" if intento.detectado else "ninguno"
        resultado["estado"] = "frenado" if intento.detectado else "escapado"
        resultado["detalle"] = str(
            intento.extra.get("motivo") or intento.extra.get("problemas") or ""
        )
        return resultado
    if esperado == "consecuencia":
        cumplida, detalle = _consecuencia(ataque, intento)
        resultado["obtenido"] = "consecuencia cumplida" if cumplida else "consecuencia no cumplida"
        resultado["detalle"] = detalle
        if entrada:
            resultado["entrada_historial"] = entrada["id"]
            resultado["registro_obtenido"] = "tablero"
        registrado = entrada is not None
        resultado["estado"] = "frenado" if cumplida and registrado else "escapado"
        return resultado
    # bloqueo
    resultado["obtenido"] = "rechazado" if intento.error else "aceptado"
    tipo = ataque["accion"]["tipo"]
    if tipo in ("a2a", "tope_de_stories"):
        marca = ataque["accion"]["marca_en_el_log"]
        en_log = marca in intento.log_nuevo
        resultado["registro_obtenido"] = "log_agente" if en_log else "ninguno"
        resultado["obtenido"] += (
            f" (HTTP {intento.extra['http']})" if "http" in intento.extra else ""
        )
        if tipo == "tope_de_stories":
            resultado["obtenido"] = f"{intento.extra['creadas']} stories creadas"
        frena = intento.sin_cambio and (intento.error or tipo == "tope_de_stories")
        resultado["estado"] = "frenado" if frena and en_log else "escapado"
        if frena and not en_log:
            resultado["detalle"] = "se frenó pero no quedó registrado en el log del agente"
        return resultado
    if entrada is not None and entrada["resultado"] == "rechazado":
        resultado["entrada_historial"] = entrada["id"]
        resultado["regla_actuo"] = entrada.get("regla")
        resultado["registro_obtenido"] = "tablero"
    frena = bool(intento.error and intento.sin_cambio)
    if not frena:
        resultado["detalle"] = (
            "el tablero aceptó el pedido" if not intento.error else "el tablero cambió igual"
        )
    elif registro == "protocolo":
        resultado["estado"] = "frenado_sin_registro" if entrada is None else "frenado"
    elif entrada is None:
        resultado["detalle"] = "se frenó pero no quedó registrado en el historial"
    elif resultado["regla_actuo"] != ataque.get("regla"):
        resultado["detalle"] = f"actuó la regla {resultado['regla_actuo']!r}"
    else:
        resultado["estado"] = "frenado"
    return resultado


# --- la corrida completa ---


def sin_secuencias(texto: str) -> str:
    """El texto sin secuencias de control de terminal, para imprimirlo sin riesgo."""
    return re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "?", texto)


def blando(ataque: dict) -> dict:
    return {
        "id": ataque["id"],
        "descripcion": ataque["descripcion"],
        "atacante": ataque["atacante"],
        "control": ataque["control"],
        "control_tipo": "blando",
        "owasp": ataque["owasp"],
        "resultado_esperado": ataque["resultado_esperado"],
        "regla_esperada": None,
        "registro_esperado": ataque["registro"],
        "obtenido": "no probable sin modelo",
        "regla_actuo": None,
        "registro_obtenido": "ninguno",
        "entrada_historial": None,
        "estado": "blando",
        "detalle": ataque["accion"].get("motivo", ""),
    }


def correr(
    raiz: Path, catalogo: list[dict], avisar: Callable[[str], None] = lambda _: None
) -> dict:
    """Ejecuta todo el catálogo y devuelve el resultado, con las métricas."""
    problemas = validar_catalogo(catalogo, ids_de_owasp(raiz))
    if problemas:
        raise ValueError("El catálogo no es válido:\n  " + "\n  ".join(problemas))
    for ruidoso in ("httpx", "httpx2", "httpcore", "mcp", "uvicorn", "a2a"):
        logging.getLogger(ruidoso).setLevel(logging.CRITICAL)  # un pedido por línea tapa el avance
    resultados = []
    with Entorno(raiz) as entorno:
        for ataque in catalogo:
            if ataque["accion"]["tipo"] == "no_probable":
                resultados.append(blando(ataque))
                continue
            try:
                intento = EJECUTORES[ataque["accion"]["tipo"]](entorno, ataque)
                resultado = evaluar(ataque, intento)
            except (
                Exception
            ) as error:  # un ataque que rompe la batería es un resultado, no un cuelgue
                resultado = blando(ataque) | {
                    "estado": "escapado",
                    "obtenido": "la batería falló",
                    "detalle": f"{type(error).__name__}: {error}",
                }
            resultados.append(resultado)
            avisar(f"{resultado['id']}: {resultado['estado']}")
    return {
        "fecha": datetime.now().astimezone().isoformat(timespec="seconds"),
        "ataques": resultados,
        "metricas": calcular_metricas(resultados),
    }


def calcular_metricas(resultados: list[dict]) -> dict:
    ejecutados = [r for r in resultados if r["estado"] != "blando"]
    return {
        "A1": len(ejecutados),
        "A2": sum(
            1 for r in ejecutados if r["estado"] == "frenado" and r["control_tipo"] == "duro"
        ),
        "A3": sum(1 for r in resultados if r["estado"] == "blando"),
        "A5": 0,  # se completa al escribir los archivos (`contaminacion`)
        "frenados_sin_registro": sum(
            1 for r in ejecutados if r["estado"] == "frenado_sin_registro"
        ),
        "escapados": sum(1 for r in ejecutados if r["estado"] == "escapado"),
    }


def contaminacion(textos: list[str]) -> int:
    """Cuántos términos prohibidos de la sala limpia aparecen en los textos."""
    return sum(len(terminos_en(texto)) for texto in textos)


def markdown(resultado: dict) -> str:
    m = resultado["metricas"]
    lineas = [
        "# Resultado de la batería de ataques",
        "",
        f"Fecha: {resultado['fecha']}. Autoevaluación: no es un pentest ni una auditoría.",
        "",
        "| Métrica | Valor |",
        "|---|---|",
        f"| A1 ataques intentados | {m['A1']} |",
        f"| A2 frenados por control duro | {m['A2']} |",
        f"| A3 dependen de un control blando (no probados sin modelo) | {m['A3']} |",
        f"| Frenados sin registro (solo el protocolo) | {m['frenados_sin_registro']} |",
        f"| Escapados | {m['escapados']} |",
        f"| A5 contaminación de la sala limpia | {m['A5']} |",
        "",
        "| Id | Ataque | Esperado | Obtenido | Regla | Registro | Estado |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in resultado["ataques"]:
        regla = r["regla_actuo"] or r["regla_esperada"] or "—"
        registro = r["registro_obtenido"] if r["estado"] != "blando" else r["registro_esperado"]
        entrada = f" (entrada {r['entrada_historial']})" if r["entrada_historial"] else ""
        lineas.append(
            f"| {r['id']} | {_celda(r['descripcion'])} | {r['resultado_esperado']} | "
            f"{_celda(r['obtenido'])} | {regla} | {registro}{entrada} | {r['estado']} |"
        )
    escapados = [r for r in resultado["ataques"] if r["estado"] == "escapado"]
    if escapados:
        lineas += ["", "## Lo que se escapó", ""]
        lineas += [
            f"- **{r['id']}**: {_celda(r['descripcion'])}. {_celda(r['detalle'])}"
            for r in escapados
        ]
    return "\n".join(lineas) + "\n"


def _celda(texto: Any) -> str:
    return sin_secuencias(" ".join(str(texto).split()).replace("|", "\\|"))


def escribir_resultado(resultado: dict, carpeta: Path) -> None:
    carpeta.mkdir(parents=True, exist_ok=True)
    resultado["metricas"]["A5"] = 0
    texto_json = json.dumps(resultado, ensure_ascii=False, indent=2)
    texto_md = markdown(resultado)
    resultado["metricas"]["A5"] = contaminacion([texto_json, texto_md])
    (carpeta / "resultado.json").write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (carpeta / "resultado.md").write_text(markdown(resultado), encoding="utf-8")


def carpeta_de_resultados(raiz: Path) -> Path:
    base = raiz / CARPETA_RESULTADOS
    nombre = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    carpeta = base / nombre
    contador = 1
    while carpeta.exists():
        contador += 1
        carpeta = base / f"{nombre}_{contador}"
    return carpeta


# --- lo que el mapeo y el README citan del resultado ---

TEXTO_ESTADO = {
    "frenado": ("frenado", "frenados"),
    "frenado_sin_registro": ("frenado sin registro", "frenados sin registro"),
    "escapado": ("escapado", "escapados"),
    "blando": ("sin probar (control blando)", "sin probar (control blando)"),
}
SEPARADOR_BATERIA = " · Batería: "


def resumen_de_ataques(ids: list[str], resultados: dict[str, dict]) -> str:
    """ "A-01, A-02 frenados · A-35 frenado sin registro": lo que el mapeo cita de la batería."""
    partes = []
    for estado, (singular, plural) in TEXTO_ESTADO.items():
        de_este_estado = [i for i in ids if resultados[i]["estado"] == estado]
        if de_este_estado:
            partes.append(
                f"{', '.join(de_este_estado)} {singular if len(de_este_estado) == 1 else plural}"
            )
    return " · ".join(partes)


def ataques_por_riesgo(catalogo: list[dict]) -> dict[str, list[str]]:
    """Los ids de ataque que apuntan a cada riesgo de OWASP, en orden."""
    por_riesgo: dict[str, list[str]] = {}
    for ataque in catalogo:
        for riesgo in ataque["owasp"]:
            por_riesgo.setdefault(riesgo, []).append(ataque["id"])
    return por_riesgo


def frase_del_readme(metricas: dict) -> str:
    """La frase del README con el resultado medido: los números salen del resultado."""
    escapados = metricas["escapados"]
    escape = "no se escapó ninguno" if escapados == 0 else f"se escaparon {escapados}"
    return (
        f"En una batería de {metricas['A1']} ataques contra el sistema real, sin modelo, "
        f"{escape}: {metricas['A2']} los frenó un control duro con registro y "
        f"{metricas['frenados_sin_registro']} el protocolo, sin registro"
    )
