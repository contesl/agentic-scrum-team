"""Fixtures y helpers de los tests del tablero. Textos de prueba propios (sala limpia)."""

import asyncio
import io
import re
import shutil
import socket
import threading
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, asynccontextmanager, contextmanager
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlparse

import httpx2
import pytest
import uvicorn
import yaml
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

from agente.__main__ import armar_app
from agente.cliente_a2a import enviar as _enviar
from agente.configuracion import cargar_agente
from agente.entorno import cargar_entorno
from agente.herramientas import listar_herramientas_tablero
from agente.proveedores import crear_falso
from agente.registro import Registro
from tablero.almacen_sqlite import AlmacenSqlite
from tablero.claves import guardar_clave_a2a
from tablero.configuracion import Identidad
from tablero.reglas import CRITERIOS_DOR, DUENOS_DOR, ESTADOS
from tablero.servidor_mcp import crear_servidor

RAIZ_REPO = Path(__file__).resolve().parent.parent

# Agenda mínima que facilita el SM en el proyecto de prueba (spec 003).
AGENDA_PRUEBA = {
    "nombre": "prueba",
    "objetivo": "Ceremonia de prueba.",
    "facilitador": "sm",
    "participantes": ["po", "sm", "qe"],
    "criterio_entrada": {"estados": ["Prioritized", "Refining"]},
    "criterio_salida": "Salida de prueba.",
    "max_turnos": 20,
    "pasos": [
        {
            "nombre": "Presentación",
            "tipo": "exposicion",
            "responsable": "po",
            "se_espera": "Presentá las candidatas.",
        },
        {
            "nombre": "Opiniones",
            "tipo": "discusion",
            "responsable": "po",
            "participantes": ["po", "qe"],
            "se_espera": "Opiná sobre las candidatas.",
            "max_vueltas": 1,
        },
        {"nombre": "Cierre", "tipo": "cierre", "responsable": "sm", "se_espera": "Resumí."},
    ],
}

EQUIPO = {
    "sm": Identidad("sm", "Scrum Master", "SM"),
    "po": Identidad("po", "Product Owner", "PO"),
    "ta": Identidad("ta", "Tech Architect", "TA"),
    "qe": Identidad("qe", "Quality Engineer", "QE"),
    "dev-ana": Identidad("dev-ana", "Dev Ana", "Dev"),
    "dev-bruno": Identidad("dev-bruno", "Dev Bruno", "Dev"),
}

# Claves de prueba propias (spec 008): una por agente, con texto reconocible. Ninguna es real.
CLAVES = {id: f"clave-de-prueba-{id}" for id in EQUIPO}
# Clave de A2A de prueba (spec 012): la de la "levantada" de los tests. No es real.
CLAVE_A2A = "clave-a2a-de-prueba"
DE_PRUEBA = object()  # "mandá la clave de prueba del agente"


def cargar_agente_de_prueba(raiz, id):
    """La config del agente con su clave de prueba, como la deja el lanzador en un proceso real."""
    return replace(cargar_agente(raiz, id), clave_tablero=CLAVES[id], clave_a2a=CLAVE_A2A)


async def enviar(url, texto, **opciones):
    """`enviar` del cliente A2A con la clave de A2A de prueba, salvo que se pase otra."""
    return await _enviar(url, texto, **({"clave": CLAVE_A2A} | opciones))


# --- almacén e identidades ---


@pytest.fixture
def almacen():
    return AlmacenSqlite(":memory:")


@pytest.fixture
def equipo():
    return dict(EQUIPO)


@pytest.fixture
def po():
    return EQUIPO["po"]


@pytest.fixture
def sm():
    return EQUIPO["sm"]


@pytest.fixture
def ta():
    return EQUIPO["ta"]


@pytest.fixture
def qe():
    return EQUIPO["qe"]


@pytest.fixture
def dev_ana():
    return EQUIPO["dev-ana"]


@pytest.fixture
def dev_bruno():
    return EQUIPO["dev-bruno"]


# --- sembrado directo con el almacén (sin pasar por las reglas) ---

MOMENTO = "2026-01-01T10:00:00-03:00"


def sembrar_feature(almacen, titulo="Feature de prueba", prioridad=3):
    id = almacen.siguiente_id("F")
    almacen.agregar_feature(
        {
            "id": id,
            "titulo": titulo,
            "descripcion": f"# {titulo}\n\nDescripción de la feature de prueba.",
            "prioridad": prioridad,
            "creada": MOMENTO,
        }
    )
    return id


def sembrar_sprint(almacen, capacity=20, nombre="Sprint de prueba"):
    id = almacen.siguiente_id("S")
    almacen.agregar_sprint(
        {
            "id": id,
            "nombre": nombre,
            "inicio": "2026-01-05",
            "fin": "2026-01-16",
            "capacity": capacity,
            "sprint_goal": None,
        }
    )
    return id


def sembrar_story(almacen, feature, estado="Draft", **campos):
    id = almacen.siguiente_id("US")
    story = {
        "id": id,
        "feature": feature,
        "titulo": f"Story de prueba {id}",
        "descripcion": "Como usuario de prueba quiero algo para probar el tablero.",
        "criterios_aceptacion": "Dado algo, cuando pasa algo, entonces se ve algo.",
        "estado": estado,
        "tipo": None,
        "informacion_sensible": False,
        "prioridad": 3,
        "story_points": None,
        "riesgo": None,
        "sprint": None,
        "asignada_a": None,
        "bloqueada": False,
        "motivo_bloqueo": None,
        "excepcion_dor": False,
        "motivo_excepcion_dor": None,
        "creada": MOMENTO,
        "actualizada": MOMENTO,
    }
    story.update(campos)
    almacen.agregar_story(story)
    return id


def sembrar_dor_completo(almacen, story):
    for criterio in CRITERIOS_DOR:
        rol = sorted(DUENOS_DOR[criterio])[0]
        almacen.guardar_dor(
            {
                "story": story,
                "criterio": criterio,
                "cumplido": True,
                "motivo": f"Criterio {criterio} revisado en la prueba.",
                "agente": rol.lower(),
                "rol": rol,
                "registrado": MOMENTO,
            }
        )


def historial(almacen, story=None):
    return almacen.listar_historial(story=story)


# --- servidor MCP de punta a punta (research R9) ---


def _puerto_libre():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def servidor(tmp_path):
    """Levanta el tablero por HTTP en un puerto libre. Devuelve (url, almacen)."""
    almacen = AlmacenSqlite(tmp_path / "tablero.db")
    app = crear_servidor(almacen, dict(EQUIPO), dict(CLAVES)).streamable_http_app()
    puerto = _puerto_libre()
    with servir_en_hilo(app, puerto):
        yield f"http://127.0.0.1:{puerto}/mcp", almacen


@contextmanager
def servir_en_hilo(app, puerto):
    config = uvicorn.Config(
        app, host="127.0.0.1", port=puerto, log_level="warning", timeout_graceful_shutdown=5
    )
    servidor_http = uvicorn.Server(config)
    hilo = threading.Thread(target=servidor_http.run, daemon=True)
    hilo.start()
    limite = time.monotonic() + 10
    while not servidor_http.started:
        if time.monotonic() > limite:
            raise RuntimeError("El servidor de prueba no arrancó.")
        time.sleep(0.05)
    try:
        yield
    finally:
        servidor_http.should_exit = True
        hilo.join(timeout=10)


@asynccontextmanager
async def conectar(url, agente=None, ceremonia=None, clave=DE_PRUEBA):
    """Cliente del tablero. `clave`: la de prueba del agente (por defecto), otra, o None para no
    mandar ninguna."""
    encabezados = {}
    if agente is not None:
        encabezados["X-Agente"] = agente
    if clave is DE_PRUEBA:
        clave = CLAVES.get(agente)
    if clave is not None:
        encabezados["Authorization"] = f"Bearer {clave}"
    if ceremonia is not None:
        encabezados["X-Ceremonia"] = ceremonia
    async with httpx2.AsyncClient(headers=encabezados, timeout=30) as http:
        async with Client(streamable_http_client(url, http_client=http), cache=None) as cliente:
            yield cliente


async def llamar(url, herramienta, argumentos=None, agente=None, ceremonia=None, clave=DE_PRUEBA):
    async with conectar(url, agente, ceremonia, clave) as cliente:
        return await cliente.call_tool(herramienta, argumentos or {})


# --- proyecto mínimo para los agentes (spec 002) ---

HERRAMIENTAS_PRUEBA = {
    "sm": ["ver_resumen", "crear_sprint", "cambiar_estado"],
    "po": ["listar_features", "crear_story", "cambiar_estado"],
    "ta": ["ver_story", "registrar_dor", "crear_registro"],
    "qe": ["ver_story", "registrar_dor", "crear_registro"],
    "dev": ["ver_story", "estimar_story", "cambiar_estado"],
}


def _puertos_libres(cantidad):
    """Puertos libres y distintos entre sí: se reservan todos antes de soltarlos."""
    sockets = [socket.socket() for _ in range(cantidad)]
    try:
        for s in sockets:
            s.bind(("127.0.0.1", 0))
        return [s.getsockname()[1] for s in sockets]
    finally:
        for s in sockets:
            s.close()


def escribir_yaml(ruta, datos):
    ruta.write_text(yaml.safe_dump(datos, allow_unicode=True, sort_keys=False), encoding="utf-8")


def editar_yaml(ruta, cambio):
    """Lee el YAML, se lo pasa a `cambio` (que lo modifica) y lo vuelve a escribir."""
    datos = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    cambio(datos)
    escribir_yaml(ruta, datos)


def escribir_env(raiz, **variables):
    texto = "".join(f"{nombre}={valor}\n" for nombre, valor in variables.items())
    (raiz / ".env").write_text(texto, encoding="utf-8")


def usar_tablero(raiz, url):
    """Apunta el proyecto al tablero de la fixture `servidor`."""
    partes = urlparse(url)

    def cambio(datos):
        datos["tablero"].update(host=partes.hostname, puerto=partes.port)

    editar_yaml(raiz / "config" / "sistema.yaml", cambio)


@pytest.fixture
def proyecto(tmp_path):
    """Proyecto mínimo válido, con puertos libres. El tablero queda apagado: ver usar_tablero."""
    (tmp_path / "config").mkdir()
    puerto_tablero, puerto_lanzador, *puertos = _puertos_libres(2 + len(EQUIPO))
    agentes = [{"id": i.agente, "nombre": i.nombre, "rol": i.rol} for i in EQUIPO.values()]
    for agente in agentes:
        if agente["rol"] == "Dev":
            agente["personalidad"] = f"Personalidad de prueba de {agente['nombre']}."
    escribir_yaml(tmp_path / "config" / "equipo.yaml", {"agentes": agentes})
    escribir_yaml(
        tmp_path / "config" / "sistema.yaml",
        {
            "tablero": {
                "host": "127.0.0.1",
                "puerto": puerto_tablero,
                "base_datos": "tablero.db",  # el mismo archivo que usa la fixture `servidor`
                "copias": "datos/copias",
            },
            "agentes": {
                "host": "127.0.0.1",
                "puertos": dict(zip(EQUIPO, puertos, strict=True)),
            },
            "lanzador": {"puerto": puerto_lanzador},
        },
    )
    for rol, herramientas in HERRAMIENTAS_PRUEBA.items():
        carpeta = tmp_path / "roles" / rol
        (carpeta / "conocimiento").mkdir(parents=True)
        (carpeta / "instrucciones.md").write_text(
            f"Instrucciones de prueba del rol {rol}.\n", encoding="utf-8"
        )
        escribir_yaml(
            carpeta / "agente.yaml",
            {
                "descripcion": f"Descripción de prueba del rol {rol}.",
                "cuando_consultarlo": f"Dudas de prueba sobre {rol}.",
                "skills": [
                    {
                        "id": f"skill-{rol}",
                        "nombre": f"Skill de {rol}",
                        "descripcion": f"Lo que sabe hacer {rol}.",
                        "etiquetas": ["prueba"],
                    }
                ],
                "herramientas": herramientas,
                "consultas": "todos",
            },
        )
    escribir_yaml(
        tmp_path / "guion.yaml", {id: [{"texto": f"Respuesta de {id}."}] for id in EQUIPO}
    )
    # Ceremonias (spec 003): las del repo, más una de prueba que facilita el SM.
    if (RAIZ_REPO / "ceremonias").is_dir():
        shutil.copytree(RAIZ_REPO / "ceremonias", tmp_path / "ceremonias")
    escribir_agenda(tmp_path, "prueba", AGENDA_PRUEBA)
    editar_yaml(tmp_path / "roles" / "sm" / "agente.yaml", lambda d: d.update(facilita=["prueba"]))
    escribir_env(tmp_path, MODELO_PROVEEDOR="falso", MODELO_GUION="guion.yaml")
    guardar_clave_a2a(tmp_path, CLAVE_A2A)  # lo que deja el lanzador para los comandos `equipo`
    return tmp_path


@pytest.fixture
def levantar_agente(proyecto, servidor):
    """Función que levanta un agente del proyecto, conectado al tablero de la fixture `servidor`.

    `envolver` recibe la función `responder` del modelo falso y devuelve la que se va a usar.
    Los demás argumentos cambian campos del entorno.
    """
    usar_tablero(proyecto, servidor[0])
    with ThreadPoolExecutor(1) as hilo:  # aparte, por si el test ya tiene un bucle de eventos
        listar = hilo.submit(
            lambda: asyncio.run(listar_herramientas_tablero(servidor[0], "po", CLAVES["po"]))
        )
        disponibles = listar.result()
    with ExitStack() as levantados:

        def levantar(id, guion, envolver=None, **cambios_entorno):
            config = cargar_agente_de_prueba(proyecto, id)
            entorno = replace(
                cargar_entorno(proyecto),
                clave_tablero=CLAVES[id],
                clave_a2a=CLAVE_A2A,
                **cambios_entorno,
            )
            proveedor = crear_falso(id, guion)
            if envolver is not None:
                proveedor = replace(proveedor, responder=envolver(proveedor.responder))
            salida = io.StringIO()
            registro = Registro(
                id,
                config.identidad.nombre,
                config.identidad.rol,
                proyecto,
                secretos=entorno.secretos,
                salida=salida,
            )
            app = armar_app(config, entorno, proveedor, disponibles, registro, raiz=proyecto)
            propio = levantados.enter_context(ExitStack())
            propio.enter_context(servir_en_hilo(app, config.puerto))
            return SimpleNamespace(
                url=config.url,
                config=config,
                pedidos=proveedor.pedidos,
                log=registro.ruta,
                salida=salida,
                detener=propio.close,
            )

        yield levantar


# --- ceremonias (spec 003): participantes y tablero simulados, sin red ---


def participantes_simulados(guion):
    """Función `async hablar(agente, texto) -> str` que responde según el guion de cada agente.

    El guion de un agente es una lista de respuestas, que se usan en orden, o un texto que se
    repite siempre. Una respuesta puede ser un texto, una excepción (se levanta) o una función
    async `(texto) -> str` (p. ej. para esperar un evento). Lo recibido queda en `hablar.recibidos`
    y la mayor cantidad de pedidos en curso a la vez, en `hablar.simultaneos`.
    """
    pendientes = {agente: r if isinstance(r, str) else list(r) for agente, r in guion.items()}
    en_curso = 0

    async def hablar(agente, texto, sin_consultas=False, max_stories_nuevas=None):
        nonlocal en_curso
        hablar.recibidos.append((agente, texto))
        hablar.sin_consultas.append((agente, sin_consultas))
        hablar.max_stories.append((agente, max_stories_nuevas))
        en_curso += 1
        hablar.simultaneos = max(hablar.simultaneos, en_curso)
        try:
            await asyncio.sleep(0)  # deja arrancar a los demás pedidos de una ronda
            respuestas = pendientes.get(agente)
            if isinstance(respuestas, str):
                return respuestas
            if not respuestas:
                raise AssertionError(f"El guion de prueba no tiene más respuestas para {agente}.")
            respuesta = respuestas.pop(0)
            if isinstance(respuesta, BaseException):
                raise respuesta
            if callable(respuesta):
                return await respuesta(texto)
            return respuesta
        finally:
            en_curso -= 1

    hablar.recibidos = []
    hablar.sin_consultas = []
    hablar.max_stories = []
    hablar.simultaneos = 0
    return hablar


def story_simulada(
    id, estado="Prioritized", prioridad=3, titulo=None, story_points=None, dor=(), **campos
):
    return {
        "id": id,
        "titulo": titulo or f"Story de prueba {id}",
        "estado": estado,
        "prioridad": prioridad,
        "story_points": story_points,
        "dor": list(dor),
        **campos,
    }


def feature_simulada(id="F-1", titulo=None, prioridad=2, descripcion=None):
    return {
        "id": id,
        "titulo": titulo or f"Feature de prueba {id}",
        "descripcion": descripcion or f"Texto de la feature de prueba {id}.",
        "prioridad": prioridad,
    }


def sprint_simulado(id="S-1", nombre="Sprint 1", capacity=24, sprint_goal=None):
    return {
        "id": id,
        "nombre": nombre,
        "inicio": "2026-12-07",
        "fin": "2026-12-20",
        "capacity": capacity,
        "sprint_goal": sprint_goal,
    }


def tablero_simulado(stories=(), historial=(), features=(), sprints=()):
    """Lector del tablero en memoria.

    `tablero.stories`, `.historial`, `.features` y `.sprints` (diccionarios por id, salvo el
    historial) se pueden cambiar durante el test.
    """
    tablero = SimpleNamespace(
        stories={s["id"]: s for s in stories},
        historial=list(historial),
        features={f["id"]: f for f in features},
        sprints={s["id"]: s for s in sprints},
    )

    async def listar_stories(estado):
        return [dict(s) for s in tablero.stories.values() if s["estado"] == estado]

    async def ver_story(id):
        return dict(tablero.stories[id])

    async def ver_historial():
        return list(tablero.historial)

    async def listar_todas():
        return [dict(s) for s in tablero.stories.values()]

    async def listar_features():
        return [dict(f) for f in tablero.features.values()]

    async def ver_feature(id):
        return dict(tablero.features[id])

    async def ver_resumen():
        conteo = dict.fromkeys(ESTADOS, 0)
        for story in tablero.stories.values():
            conteo[story["estado"]] += 1
        return conteo

    async def listar_sprints():
        return [dict(s) for s in tablero.sprints.values()]

    async def ver_sprint(id):
        # Igual que tablero/servicio.py (ver_sprint): comprometido sin las Dropped.
        datos = dict(tablero.sprints[id])
        stories = [dict(s) for s in tablero.stories.values() if s.get("sprint") == id]
        comprometido = sum(s["story_points"] or 0 for s in stories if s["estado"] != "Dropped")
        return {
            **datos,
            "stories": stories,
            "comprometido": comprometido,
            "disponible": datos["capacity"] - comprometido,
        }

    tablero.listar_stories = listar_stories
    tablero.ver_story = ver_story
    tablero.ver_historial = ver_historial
    tablero.listar_todas = listar_todas
    tablero.listar_features = listar_features
    tablero.ver_feature = ver_feature
    tablero.ver_resumen = ver_resumen
    tablero.listar_sprints = listar_sprints
    tablero.ver_sprint = ver_sprint
    return tablero


def escribir_agenda(raiz, nombre, datos):
    (raiz / "ceremonias").mkdir(exist_ok=True)
    escribir_yaml(raiz / "ceremonias" / f"{nombre}.yaml", datos)
    return raiz / "ceremonias" / f"{nombre}.yaml"


# --- marcador `lento` (spec 004, research R21): tests que levantan servidores ---

_ARCHIVOS_LENTOS = (
    "test_servidor_mcp.py",
    "test_agente_a2a.py",
    "test_equipo.py",
    "test_ceremonia_comando.py",
    "test_cadena_comando.py",
)


def pytest_addoption(parser):
    parser.addoption(
        "--modelo-real",
        action="store_true",
        default=False,
        help="corre los tests marcados modelo_real (usan un modelo real y pueden tener costo)",
    )


def saltear_modelo_real(items, activado):
    """Saltea los tests con la marca `modelo_real` salvo que se haya pedido con --modelo-real."""
    if activado:
        return
    salto = pytest.mark.skip(reason="usa un modelo real: correr con --modelo-real")
    for item in items:
        if any(item.iter_markers(name="modelo_real")):
            item.add_marker(salto)


def pytest_collection_modifyitems(config, items):
    saltear_modelo_real(items, config.getoption("--modelo-real"))
    for item in items:
        nombre = Path(str(item.path)).name
        if nombre in _ARCHIVOS_LENTOS or (nombre.startswith("test_") and "punta_a_punta" in nombre):
            item.add_marker(pytest.mark.lento)


# --- cadena (spec 004): eslabones simulados, sin motor ni red ---


def ceremonia_simulada(resultados=()):
    """Función `async correr(eslabon, entrada) -> Corrida` para el runner de la cadena.

    `resultados` se usa en orden, una por llamada (después, "completa"). Cada uno es un texto con
    cómo terminó, un diccionario (`como_termino`, `motivo`, `documento` y `documento_texto`,
    `resultados`: lista de dicts de `ResultadoStory`), una excepción (se levanta), o una función
    `(eslabon, entrada)` —sync o async— que devuelve alguno de los anteriores (p. ej. para cambiar
    el tablero simulado o esperar a que la cancelen). Cada corrida deja su acta en
    `entrada.carpeta/<id>/`. Lo recibido queda en `correr.llamadas`.
    """
    from ceremonia.acta import (
        Corrida,
        ResultadoStory,
        SprintPlanning,
        ahora,
        escribir_acta,
        escribir_documento,
    )

    pendientes = list(resultados)

    async def correr(eslabon, entrada):
        correr.llamadas.append((eslabon, entrada))
        item = pendientes.pop(0) if pendientes else "completa"
        if callable(item):
            item = item(eslabon, entrada)
            if asyncio.iscoroutine(item):
                item = await item
        if isinstance(item, BaseException):
            raise item
        datos = {"como_termino": item} if isinstance(item, str) else dict(item)
        id = f"2026-12-07_10-{len(correr.llamadas):02d}-00_{eslabon.ceremonia}"
        entrada.empezo(id)
        corrida = Corrida(
            id=id,
            ceremonia=eslabon.ceremonia,
            objetivo="Objetivo de prueba.",
            inicio=ahora(),
            fin=ahora(),
            proveedor="falso",
            modelo="guion.yaml",
            limites={"max_turnos": eslabon.max_turnos or 20, "max_stories": eslabon.max_stories},
            como_termino=datos.get("como_termino", "completa"),
            motivo=datos.get("motivo"),
            documento=datos.get("documento"),
            cadena=entrada.id_cadena,
            vuelta=eslabon.vuelta,
            resultados=[ResultadoStory(**r) for r in datos.get("resultados", [])],
        )
        if datos.get("sprint") is not None:  # el sprint que el Planning dice haber creado
            corrida.sprint = SprintPlanning(**datos["sprint"])
        escribir_acta(entrada.carpeta / id, corrida, lambda texto: texto)
        if datos.get("documento_texto") is not None:
            escribir_documento(
                entrada.carpeta / id, corrida.documento, datos["documento_texto"], lambda t: t
            )
        return corrida

    correr.llamadas = []
    return correr


# --- sala limpia (spec 005): términos del dominio que no pueden llegar a los agentes ---

ARCHIVO_TERMINOS = RAIZ_REPO / "tests" / "datos" / "terminos_prohibidos.txt"


def sin_acentos(texto):
    """Minúsculas y sin acentos, para comparar palabras sin importar cómo se escribieron."""
    descompuesto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in descompuesto if unicodedata.category(c) != "Mn")


def terminos_prohibidos(ruta=ARCHIVO_TERMINOS):
    """Los términos de `tests/datos/terminos_prohibidos.txt`, sin comentarios ni líneas vacías."""
    lineas = (linea.strip() for linea in ruta.read_text(encoding="utf-8").splitlines())
    return [sin_acentos(linea) for linea in lineas if linea and not linea.startswith("#")]


def terminos_en(texto, terminos=None):
    """Los términos prohibidos que aparecen en `texto` como palabra completa."""
    palabras = set(re.findall(r"\w+", sin_acentos(texto)))
    return sorted(set(terminos if terminos is not None else terminos_prohibidos()) & palabras)
