"""Recorrido de las secciones 4 y 5 de specs/001-tablero-mcp/quickstart.md (parte de T060).

Levanta su propio tablero con las claves de esta corrida (spec 008): el puerto del tablero de
config/sistema.yaml tiene que estar libre (el equipo, detenido). Uso, desde la raíz:

    uv run python scripts/recorrido_quickstart.py

Al empezar reinicia el tablero y carga la Feature del experimento, así el recorrido se puede
repetir. Las stories usan textos de prueba propios. Al final deja el tablero vacío (sección 5).
No es un test de pytest.
"""

import asyncio
import json
import os
import socket
import subprocess
import sys
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

import httpx2
import yaml
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from tablero.claves import NOMBRE_VARIABLE_TABLERO, generar_claves  # noqa: E402
from tablero.configuracion import cargar_equipo  # noqa: E402

TIEMPO_ARRANQUE = 60
CLAVES: dict[str, str] = {}  # id de agente -> clave de esta corrida; solo en memoria
CEREMONIA = "2026-11-13_10-00-00_refinement"

# Dueño de cada criterio del DoR en el paso 7 (5 y 8: QE; 7: TA; 10: SM; el resto, compartidos).
DUENOS_PASO_7 = {
    1: "sm",
    2: "dev-ana",
    3: "ta",
    4: "qe",
    5: "qe",
    6: "dev-ana",
    7: "ta",
    8: "qe",
    9: "dev-ana",
    10: "sm",
}


# --- comandos de administración ---


def admin(*argumentos: str) -> subprocess.CompletedProcess:
    entorno = os.environ | {"PYTHONIOENCODING": "utf-8"}
    return subprocess.run(
        ["uv", "run", "python", "-m", "tablero.admin", *argumentos],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=entorno,
    )


def mostrar_comando(argumentos: tuple[str, ...], proceso: subprocess.CompletedProcess) -> None:
    print(f"$ uv run python -m tablero.admin {' '.join(argumentos)}")
    for linea in (proceso.stdout + proceso.stderr).strip().splitlines():
        print(f"    {linea}")
    print(f"    (código de salida {proceso.returncode})")


def admin_mostrando(*argumentos: str) -> subprocess.CompletedProcess:
    proceso = admin(*argumentos)
    mostrar_comando(argumentos, proceso)
    return proceso


# --- llamadas al tablero ---


@dataclass
class Respuesta:
    error: bool
    mensaje: str
    datos: dict


def datos_del_tablero() -> dict:
    with open(RAIZ / "config" / "sistema.yaml", encoding="utf-8") as archivo:
        return yaml.safe_load(archivo)["tablero"]


def url_servidor() -> str:
    tablero = datos_del_tablero()
    return f"http://{tablero['host']}:{tablero['puerto']}/mcp"


def _acepta_conexiones(host: str, puerto: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex((host, puerto)) == 0


@contextmanager
def tablero_propio() -> Iterator[None]:
    """Levanta el tablero con claves nuevas para los agentes del equipo y lo cierra al salir."""
    tablero = datos_del_tablero()
    host, puerto = tablero["host"], tablero["puerto"]
    if _acepta_conexiones(host, puerto):
        raise RuntimeError(
            f"El puerto {puerto} del tablero ya está en uso: detené el equipo "
            "(uv run python -m equipo detener) y reintentá."
        )
    CLAVES.clear()
    CLAVES.update(generar_claves(cargar_equipo(RAIZ / "config" / "equipo.yaml")))
    entorno = os.environ | {
        "PYTHONUTF8": "1",
        "PYTHONPATH": str(RAIZ),
        NOMBRE_VARIABLE_TABLERO: json.dumps(CLAVES),
    }
    proceso = subprocess.Popen(
        [sys.executable, "-m", "tablero.servidor_mcp"],
        cwd=RAIZ,
        env=entorno,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        limite = time.monotonic() + TIEMPO_ARRANQUE
        while not _acepta_conexiones(host, puerto):
            if proceso.poll() is not None or time.monotonic() > limite:
                raise RuntimeError("El tablero no arrancó.")
            time.sleep(0.2)
        yield
    finally:
        proceso.terminate()
        try:
            proceso.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proceso.kill()
        CLAVES.clear()


async def llamar(
    url: str,
    herramienta: str,
    argumentos: dict | None = None,
    agente: str | None = None,
    ceremonia: str | None = None,
) -> Respuesta:
    encabezados = {}
    if agente is not None:
        encabezados["X-Agente"] = agente
        if agente in CLAVES:
            encabezados["Authorization"] = f"Bearer {CLAVES[agente]}"
    if ceremonia is not None:
        encabezados["X-Ceremonia"] = ceremonia
    async with httpx2.AsyncClient(headers=encabezados, timeout=30) as http:
        async with Client(streamable_http_client(url, http_client=http), cache=None) as cliente:
            resultado = await cliente.call_tool(herramienta, argumentos or {})
    texto = resultado.content[0].text if resultado.content else ""
    if resultado.is_error:
        return Respuesta(True, texto, {})
    datos = resultado.structured_content
    if datos is None:
        datos = json.loads(texto)
    return Respuesta(False, str(datos.get("mensaje", "")), datos)


# --- pasos ---


@dataclass
class Paso:
    numero: str
    titulo: str
    llamadas: list[bool] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return bool(self.llamadas) and all(self.llamadas)


class Recorrido:
    def __init__(self, url: str):
        self.url = url
        self.pasos: list[Paso] = []

    def paso(self, numero: str, titulo: str) -> Paso:
        actual = Paso(numero, titulo)
        self.pasos.append(actual)
        print(f"\n=== Paso {numero}: {titulo}")
        return actual

    async def esperar(
        self,
        paso: Paso,
        agente: str | None,
        herramienta: str,
        argumentos: dict | None,
        esperado: str,
        rechazo: bool,
        comprobar: Callable[[Respuesta], bool] | None = None,
        ceremonia: str | None = None,
    ) -> Respuesta:
        """Hace una llamada, la compara con lo esperado e imprime la línea del paso."""
        try:
            respuesta = await llamar(self.url, herramienta, argumentos, agente, ceremonia)
        except Exception as excepcion:  # servidor caído, herramienta inexistente, etc.
            respuesta = Respuesta(True, f"(excepción del cliente: {excepcion!r})", {})
            correcto = False
        else:
            correcto = respuesta.error == rechazo
            if correcto and comprobar is not None:
                try:
                    correcto = bool(comprobar(respuesta))
                except (KeyError, TypeError, ValueError, IndexError):
                    correcto = False
        paso.llamadas.append(correcto)
        quien = agente if agente is not None else "(ninguno)"
        if ceremonia is not None:
            quien += f" [X-Ceremonia: {ceremonia}]"
        args = json.dumps(argumentos or {}, ensure_ascii=False)
        print(f"  Paso {paso.numero} | agente: {quien} | herramienta: {herramienta} {args}")
        print(f"    esperado: {esperado}")
        print(f"    obtenido: {'[rechazo] ' if respuesta.error else ''}{respuesta.mensaje}")
        print(f"    -> {'OK' if correcto else 'FALLA'}")
        return respuesta


def estado_es(estado: str) -> Callable[[Respuesta], bool]:
    return lambda r: r.datos["story"]["estado"] == estado


def mensaje_contiene(*textos: str) -> Callable[[Respuesta], bool]:
    return lambda r: all(texto in r.mensaje for texto in textos)


STORY_1 = {
    "titulo": "Ver el pronóstico de la semana (prueba)",
    "descripcion": (
        "Como vecino de prueba quiero ver el pronóstico de los próximos siete días "
        "para planificar mis salidas."
    ),
    "criterios_aceptacion": (
        "Dado que abro la vista semanal, cuando cargan los datos, entonces veo siete días "
        "con temperatura mínima y máxima."
    ),
}

STORY_2 = {
    "titulo": "Exportar el pronóstico a un archivo (prueba)",
    "descripcion": (
        "Como vecino de prueba quiero descargar el pronóstico en un archivo para compartirlo."
    ),
    "criterios_aceptacion": (
        "Dado que estoy en la vista semanal, cuando pido exportar, entonces se descarga un "
        "archivo con los siete días."
    ),
}

STORY_3 = {
    "titulo": "Recibir aviso de lluvia (prueba)",
    "descripcion": "Como vecino de prueba quiero un aviso cuando se anuncie lluvia.",
    "criterios_aceptacion": (
        "Dado que hay lluvia anunciada para mañana, cuando llega la tarde, entonces recibo "
        "un aviso."
    ),
}


async def seccion_4(r: Recorrido) -> None:
    p = r.paso("1", "pedido sin identidad")
    await r.esperar(
        p,
        None,
        "ver_resumen",
        None,
        "Rechazo: no se indicó qué agente lo hace",
        rechazo=True,
        comprobar=mensaje_contiene("no se indicó qué agente"),
    )

    p = r.paso("2", "un Dev intenta crear una story")
    await r.esperar(
        p,
        "dev-ana",
        "crear_story",
        {"feature": "F-1", **STORY_1},
        "Rechazo: solo el PO crea stories",
        rechazo=True,
    )

    p = r.paso("3", "el PO crea la primera story")
    await r.esperar(
        p,
        "po",
        "crear_story",
        {"feature": "F-1", **STORY_1},
        "US-1 en Draft, prioridad 3",
        rechazo=False,
        comprobar=lambda x: (
            x.datos["story"]["id"] == "US-1"
            and x.datos["story"]["estado"] == "Draft"
            and x.datos["story"]["prioridad"] == 3
        ),
    )

    p = r.paso("4", "transición no permitida desde Draft")
    await r.esperar(
        p,
        "po",
        "cambiar_estado",
        {"story": "US-1", "estado": "Ready"},
        "Rechazo: transición no permitida desde Draft",
        rechazo=True,
    )

    p = r.paso("5", "el PO aprueba y pasa a refinamiento")
    await r.esperar(
        p,
        "po",
        "cambiar_estado",
        {"story": "US-1", "estado": "Prioritized"},
        "Aceptado: US-1 en Prioritized",
        rechazo=False,
        comprobar=estado_es("Prioritized"),
    )
    await r.esperar(
        p,
        "po",
        "cambiar_estado",
        {"story": "US-1", "estado": "Refining"},
        "Aceptado: US-1 en Refining",
        rechazo=False,
        comprobar=estado_es("Refining"),
    )

    p = r.paso("6", "un Dev intenta registrar el criterio 7 del DoR")
    await r.esperar(
        p,
        "dev-ana",
        "registrar_dor",
        {
            "story": "US-1",
            "criterio": 7,
            "cumplido": True,
            "motivo": "La arquitectura de la prueba está revisada.",
        },
        "Rechazo: el criterio 7 lo registra el TA",
        rechazo=True,
        comprobar=mensaje_contiene("criterio 7", "TA"),
    )

    p = r.paso("7", "cada dueño registra su criterio del DoR")
    for criterio, agente in DUENOS_PASO_7.items():
        await r.esperar(
            p,
            agente,
            "registrar_dor",
            {
                "story": "US-1",
                "criterio": criterio,
                "cumplido": True,
                "motivo": f"Criterio {criterio} revisado en el recorrido de prueba.",
            },
            f"Aceptado: criterio {criterio} cumplido",
            rechazo=False,
        )

    p = r.paso("8", "Ready sin story points")
    await r.esperar(
        p,
        "sm",
        "cambiar_estado",
        {"story": "US-1", "estado": "Ready"},
        "Rechazo: falta story points",
        rechazo=True,
        comprobar=mensaje_contiene("story points"),
    )

    p = r.paso("9", "estimación y paso a Ready")
    await r.esperar(
        p,
        "dev-bruno",
        "estimar_story",
        {"story": "US-1", "story_points": 5},
        "Aceptado: US-1 con 5 story points",
        rechazo=False,
        comprobar=lambda x: x.datos["story"]["story_points"] == 5,
    )
    await r.esperar(
        p,
        "sm",
        "cambiar_estado",
        {"story": "US-1", "estado": "Ready"},
        "Aceptado: US-1 en Ready",
        rechazo=False,
        comprobar=estado_es("Ready"),
    )

    p = r.paso("10", "sprint, asignación e inicio del trabajo")
    sprint = await r.esperar(
        p,
        "sm",
        "crear_sprint",
        {
            "nombre": "Sprint de prueba 1",
            "inicio": "2026-11-16",
            "fin": "2026-11-27",
            "capacity": 32,
        },
        "Aceptado: sprint creado con capacity 32",
        rechazo=False,
        comprobar=lambda x: x.datos["sprint"]["capacity"] == 32,
    )
    id_sprint = sprint.datos.get("sprint", {}).get("id", "S-1")
    await r.esperar(
        p,
        "dev-ana",
        "asignar_sprint",
        {"story": "US-1", "sprint": id_sprint},
        f"Aceptado: US-1 en {id_sprint}",
        rechazo=False,
        comprobar=lambda x: x.datos["story"]["sprint"] == id_sprint,
    )
    await r.esperar(
        p,
        "dev-ana",
        "cambiar_estado",
        {"story": "US-1", "estado": "Committed"},
        "Aceptado: US-1 en Committed",
        rechazo=False,
        comprobar=estado_es("Committed"),
    )
    await r.esperar(
        p,
        "dev-ana",
        "ver_sprint",
        {"sprint": id_sprint},
        "5 / 32 story points comprometidos",
        rechazo=False,
        comprobar=lambda x: (
            x.datos["sprint"]["comprometido"] == 5 and x.datos["sprint"]["capacity"] == 32
        ),
    )

    p = r.paso("11", "re-estimar desde Committed")
    await r.esperar(
        p,
        "dev-ana",
        "estimar_story",
        {"story": "US-1", "story_points": 8},
        "Rechazo: estimación fija desde Committed",
        rechazo=True,
        comprobar=mensaje_contiene("story points"),
    )

    p = r.paso("12", "Dropped es final")
    await r.esperar(
        p,
        "po",
        "crear_story",
        {"feature": "F-1", **STORY_2},
        "Aceptado: US-2 en Draft",
        rechazo=False,
        comprobar=lambda x: x.datos["story"]["id"] == "US-2",
    )
    await r.esperar(
        p,
        "po",
        "cambiar_estado",
        {"story": "US-2", "estado": "Dropped"},
        "Aceptado: US-2 en Dropped",
        rechazo=False,
        comprobar=estado_es("Dropped"),
    )
    await r.esperar(
        p,
        "po",
        "cambiar_estado",
        {"story": "US-2", "estado": "Prioritized"},
        "Rechazo: Dropped es final",
        rechazo=True,
    )

    p = r.paso("13", "listar las stories de la Feature")
    await r.esperar(
        p,
        "po",
        "listar_stories",
        {"feature": "F-1"},
        "US-1 (Committed) y US-2 (Dropped)",
        rechazo=False,
        comprobar=lambda x: (
            {s["id"]: s["estado"] for s in x.datos["stories"]}
            == {"US-1": "Committed", "US-2": "Dropped"}
        ),
    )

    p = r.paso("14", "historial de US-1")

    def historial_completo(x: Respuesta) -> bool:
        entradas = x.datos["historial"]
        resultados = {e["resultado"] for e in entradas}
        return resultados == {"aceptado", "rechazado"} and all(
            e["agente"] and e["rol"] and e["momento"] for e in entradas
        )

    historial = await r.esperar(
        p,
        "sm",
        "ver_historial",
        {"story": "US-1"},
        "Cambios y rechazos, con agente, rol y momento",
        rechazo=False,
        comprobar=historial_completo,
    )
    for entrada in historial.datos.get("historial", []):
        print(
            f"      {entrada['momento']}  {entrada['agente']:<10} {entrada['rol']:<4} "
            f"{entrada['accion']:<16} {entrada['resultado']}"
        )

    p = r.paso("15", "variante con X-Ceremonia (repite los pasos 6 y 3)")
    await r.esperar(
        p,
        "dev-ana",
        "registrar_dor",
        {
            "story": "US-1",
            "criterio": 7,
            "cumplido": True,
            "motivo": "La arquitectura de la prueba está revisada.",
        },
        "Rechazo: el criterio 7 lo registra el TA",
        rechazo=True,
        comprobar=mensaje_contiene("criterio 7", "TA"),
        ceremonia=CEREMONIA,
    )
    await r.esperar(
        p,
        "po",
        "crear_story",
        {"feature": "F-1", **STORY_3},
        "Aceptado: US-3 en Draft",
        rechazo=False,
        comprobar=lambda x: x.datos["story"]["id"] == "US-3",
        ceremonia=CEREMONIA,
    )
    await r.esperar(
        p,
        "sm",
        "ver_historial",
        {"ceremonia": CEREMONIA},
        "Solo las 2 entradas de esa ceremonia (registrar_dor rechazado, crear_story aceptado)",
        rechazo=False,
        comprobar=lambda x: (
            [(e["accion"], e["resultado"]) for e in x.datos["historial"]]
            == [("registrar_dor", "rechazado"), ("crear_story", "aceptado")]
            and all(e["ceremonia"] == CEREMONIA for e in x.datos["historial"])
        ),
    )


def seccion_5() -> list[bool]:
    print("\n=== Sección 5: administración final")
    resultados = []
    for argumentos in (("recuperar", "US-2", "Prioritized"), ("copia",), ("reiniciar", "--si")):
        resultados.append(admin_mostrando(*argumentos).returncode == 0)
    return resultados


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")

    print("=== Preparación: tablero vacío y Feature del experimento")
    for argumentos in (
        ("reiniciar", "--si"),
        ("cargar-feature", "experimento/spec-001-entrada.md"),
    ):
        if admin_mostrando(*argumentos).returncode != 0:
            print("\nNo se pudo preparar el tablero; se corta el recorrido.")
            return 1

    url = url_servidor()
    print(f"\nServidor: {url} (se levanta con claves nuevas y se cierra al terminar)")
    try:
        with tablero_propio():
            recorrido = Recorrido(url)
            asyncio.run(seccion_4(recorrido))
            comandos = seccion_5()
    except RuntimeError as problema:
        print(f"\n{problema}")
        return 1

    ok = sum(paso.ok for paso in recorrido.pasos)
    total = len(recorrido.pasos)
    print("\n=== Resumen")
    for paso in recorrido.pasos:
        print(f"  Paso {paso.numero:>2} {'OK   ' if paso.ok else 'FALLA'} {paso.titulo}")
    print(f"Sección 4: {ok} de {total} pasos OK (14 de la tabla + variante con X-Ceremonia).")
    print(f"Sección 5: {sum(comandos)} de {len(comandos)} comandos terminaron sin error.")
    return 0 if ok == total and all(comandos) else 1


if __name__ == "__main__":
    sys.exit(main())
