"""Levanta y detiene el tablero y los agentes como procesos (research R15)."""

import asyncio
import json
import os
import signal
import socket
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path

import httpx2

from agente.__main__ import cargar
from agente.configuracion import SISTEMA_YAML, ConfigAgente, leer_direcciones, puerto_libre
from agente.entorno import Entorno, ErrorConfiguracion
from agente.herramientas import listar_herramientas_tablero
from tablero.claves import (
    NOMBRE_VARIABLE_A2A,
    NOMBRE_VARIABLE_AGENTE,
    NOMBRE_VARIABLE_TABLERO,
    borrar_clave_a2a,
    generar_clave_a2a,
    generar_claves,
    guardar_clave_a2a,
)

HOST_CONTROL = "127.0.0.1"
SALUDO = b"scrum-agentico\n"
PEDIDO_DETENER = b"detener\n"
CONFIRMACION = b"listo\n"
TABLERO = "tablero"

ESPERA = 0.2
TIEMPO_SALUDO = 5
TIEMPO_CIERRE = 10
TIEMPO_DETENER = 60
LINEAS_LOG = 15


def avisar(mensaje: str) -> None:
    print(mensaje, file=sys.stderr, flush=True)


# --- puerto de control ---


def _leer_linea(conexion: socket.socket) -> bytes:
    """Una línea corta, o lo que haya llegado si no es una línea."""
    recibido = b""
    while not recibido.endswith(b"\n") and len(recibido) < len(SALUDO):
        parte = conexion.recv(len(SALUDO) - len(recibido))
        if not parte:
            break
        recibido += parte
    return recibido


def es_lanzador(conexion: socket.socket) -> bool:
    conexion.settimeout(TIEMPO_SALUDO)
    try:
        return _leer_linea(conexion) == SALUDO
    except OSError:
        return False


def atender_control(
    escucha: socket.socket, cerrar: threading.Event, terminado: threading.Event
) -> None:
    """Atiende pedidos de cierre hasta que el equipo termine. Ignora todo lo demás."""
    escucha.settimeout(ESPERA)
    while not terminado.is_set():
        try:
            conexion, _ = escucha.accept()
        except TimeoutError:
            continue
        with conexion:
            try:
                conexion.settimeout(TIEMPO_SALUDO)
                conexion.sendall(SALUDO)
                if _leer_linea(conexion) == PEDIDO_DETENER:
                    cerrar.set()
                    terminado.wait()
                    conexion.sendall(CONFIRMACION)
            except OSError:
                continue


def detener(raiz: Path) -> int:
    """Le pide al lanzador que cierre todo y espera a que termine."""
    _, _, puerto = leer_direcciones(raiz)
    try:
        conexion = socket.create_connection((HOST_CONTROL, puerto), timeout=TIEMPO_SALUDO)
    except OSError:
        print("No hay nada que detener.")
        return 0
    with conexion:
        if not es_lanzador(conexion):
            avisar(f"El puerto {puerto} ({SISTEMA_YAML}) lo usa otro programa: no se detuvo nada.")
            return 1
        conexion.settimeout(TIEMPO_DETENER)
        try:
            conexion.sendall(PEDIDO_DETENER)
            confirmado = _leer_linea(conexion) == CONFIRMACION
        except OSError:
            confirmado = False
    if not confirmado:
        avisar("El equipo no confirmó que se detuvo. Revisá la terminal donde lo levantaste.")
        return 1
    print("Equipo detenido.")
    return 0


# --- procesos ---


def lanzar(
    raiz: Path, nombre: str, argumentos: list[str], entorno_extra: dict[str, str] | None = None
) -> subprocess.Popen:
    """Proceso en su propio grupo, para que Ctrl+C le llegue solo al lanzador.

    `entorno_extra` es lo que solo ese proceso tiene que ver (su clave). Las claves que el propio
    lanzador hubiera heredado no pasan a los hijos: cada uno recibe únicamente la suya.
    """
    repo = str(Path(__file__).resolve().parent.parent)
    rutas = [repo, *filter(None, [os.environ.get("PYTHONPATH")])]
    heredado = {
        k: v
        for k, v in os.environ.items()
        if k not in (NOMBRE_VARIABLE_AGENTE, NOMBRE_VARIABLE_TABLERO, NOMBRE_VARIABLE_A2A)
    }
    opciones = {
        "args": [sys.executable, "-m", "equipo.hijo", *argumentos],
        "cwd": raiz,
        "env": heredado
        | {"PYTHONUTF8": "1", "PYTHONPATH": os.pathsep.join(rutas)}
        | (entorno_extra or {}),
        "stdin": subprocess.PIPE,
    }
    if os.name == "nt":
        opciones["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        opciones["start_new_session"] = True
    if nombre != TABLERO:
        return subprocess.Popen(**opciones)
    # El servidor del tablero escribe una línea por pedido: taparía lo que hacen los agentes.
    with open(_log_tablero(raiz), "ab") as log:
        return subprocess.Popen(**opciones, stdout=log, stderr=subprocess.STDOUT)


def _log_tablero(raiz: Path) -> Path:
    ruta = raiz / "logs" / f"{TABLERO}.log"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    return ruta


def cerrar_procesos(procesos: list[subprocess.Popen]) -> None:
    """Pide el cierre ordenado de todos y fuerza a los que no terminan a tiempo."""
    for proceso in procesos:
        try:
            proceso.stdin.close()
        except OSError:
            pass  # ya había terminado
    limite = time.monotonic() + TIEMPO_CIERRE
    for proceso in procesos:
        try:
            proceso.wait(timeout=max(0, limite - time.monotonic()))
        except subprocess.TimeoutExpired:
            proceso.kill()
            proceso.wait()


# --- espera ---


def _acepta_conexiones(host: str, puerto: int) -> bool:
    """Se conecta en lugar de probar el puerto ocupándolo: se lo quitaría al que arranca."""
    with socket.socket() as s:
        s.settimeout(ESPERA)
        return s.connect_ex((host, puerto)) == 0


def tablero_listo(config: ConfigAgente) -> bool:
    url = httpx2.URL(config.url_tablero)
    if not _acepta_conexiones(url.host, url.port):
        return False
    try:
        asyncio.run(
            listar_herramientas_tablero(
                config.url_tablero, config.identidad.agente, config.clave_tablero
            )
        )
    except ErrorConfiguracion:
        return False
    return True


def agente_listo(config: ConfigAgente) -> bool:
    if not _acepta_conexiones(config.host, config.puerto):
        return False
    try:
        tarjeta = httpx2.get(f"{config.url}.well-known/agent-card.json", timeout=TIEMPO_SALUDO)
        return tarjeta.json()["name"] == config.identidad.nombre
    except (httpx2.HTTPError, ValueError, KeyError, TypeError):
        return False


def esperar_listos(
    pendientes: dict[str, tuple[subprocess.Popen, Callable[[], bool]]],
    limite: float,
    tiempo: float,
    cerrar: threading.Event,
) -> str | None:
    """Espera a que todos estén listos. Devuelve None, o por qué no se pudo."""
    pendientes = dict(pendientes)
    while pendientes:
        for nombre, (proceso, listo) in list(pendientes.items()):
            if cerrar.is_set():
                return "El arranque se interrumpió."
            codigo = proceso.poll()
            if codigo is not None:
                return f"{nombre} no arrancó: terminó con código {codigo}."
            if listo():
                del pendientes[nombre]
        if pendientes and time.monotonic() > limite:
            nombres = ", ".join(pendientes)
            verbo = "estuvo listo" if len(pendientes) == 1 else "estuvieron listos"
            return f"{nombres} no {verbo} en {tiempo:g} segundos (TIEMPO_MAXIMO_ARRANQUE en .env)."
        cerrar.wait(ESPERA)
    return None


# --- levantar ---


def validar(raiz: Path, ids: list[str]) -> tuple[list[ConfigAgente], Entorno, str, int]:
    """Configuración de todos los pedidos. Junta los problemas, sin repetirlos."""
    equipo, _, puerto_control = leer_direcciones(raiz)
    problemas: dict[str, None] = {}
    cargados = []
    for id in dict.fromkeys(ids or equipo):
        try:
            cargados.append(cargar(raiz, id))
        except ErrorConfiguracion as error:
            problemas |= dict.fromkeys(error.problemas)
    if problemas:
        raise ErrorConfiguracion(list(problemas))
    configs = [config for config, _, _ in cargados]
    _, entorno, proveedor = cargados[0]
    return configs, entorno, f"{proveedor.nombre}, {proveedor.modelo}", puerto_control


def validar_puertos(configs: list[ConfigAgente]) -> None:
    url = httpx2.URL(configs[0].url_tablero)
    puertos = [(TABLERO, url.host, url.port)]
    puertos += [(config.identidad.agente, config.host, config.puerto) for config in configs]
    problemas = [
        f"El puerto {puerto} de '{nombre}' ({SISTEMA_YAML}) está ocupado."
        for nombre, host, puerto in puertos
        if not puerto_libre(host, puerto)
    ]
    if problemas:
        raise ErrorConfiguracion(problemas)


def abrir_control(puerto: int) -> socket.socket:
    """El puerto de control también evita levantar el equipo dos veces."""
    escucha = socket.socket()
    try:
        if os.name != "nt":
            escucha.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        escucha.bind((HOST_CONTROL, puerto))
        escucha.listen()
        return escucha
    except OSError:
        escucha.close()
    problema = f"El puerto {puerto} de 'lanzador' ({SISTEMA_YAML}) está ocupado por otro programa."
    try:
        with socket.create_connection((HOST_CONTROL, puerto), timeout=TIEMPO_SALUDO) as conexion:
            if es_lanzador(conexion):
                problema = (
                    "El equipo ya está levantado. Detenelo con: uv run python -m equipo detener"
                )
    except OSError:
        pass
    raise ErrorConfiguracion([problema])


@contextmanager
def senales_de_cierre(cerrar: threading.Event) -> Iterator[None]:
    """Ctrl+C, y Ctrl+Break en Windows, piden el cierre ordenado en lugar de interrumpir."""
    senales = [signal.SIGINT, *([signal.SIGBREAK] if os.name == "nt" else [])]
    anteriores = {s: signal.signal(s, lambda *_: cerrar.set()) for s in senales}
    try:
        yield
    finally:
        for senal, anterior in anteriores.items():
            signal.signal(senal, anterior)


def arrancar(
    raiz: Path,
    configs: list[ConfigAgente],
    entorno: Entorno,
    modelo: str,
    procesos: dict[str, subprocess.Popen],
    cerrar: threading.Event,
) -> str | None:
    """Levanta el tablero y después los agentes, con un único plazo. Devuelve el problema."""
    tiempo = entorno.tiempo_maximo_arranque
    limite = time.monotonic() + tiempo
    # Claves de esta levantada, solo de los agentes que se levantan: no se escriben en ningún lado.
    claves = generar_claves([config.identidad.agente for config in configs])
    configs = [replace(config, clave_tablero=claves[config.identidad.agente]) for config in configs]
    # Clave de A2A de esta levantada (spec 012): los agentes la reciben por el entorno y la
    # persona, para los comandos `equipo`, en `datos/clave-a2a` hasta que se detenga el equipo.
    clave_a2a = generar_clave_a2a()
    guardar_clave_a2a(raiz, clave_a2a)
    print("Levantando el tablero...", flush=True)
    procesos[TABLERO] = lanzar(
        raiz, TABLERO, ["tablero.servidor_mcp"], {NOMBRE_VARIABLE_TABLERO: json.dumps(claves)}
    )
    tablero = {"El tablero": (procesos[TABLERO], lambda: tablero_listo(configs[0]))}
    problema = esperar_listos(tablero, limite, tiempo, cerrar)
    if problema is not None:
        if procesos[TABLERO].poll() is not None and _log_tablero(raiz).is_file():
            log = _log_tablero(raiz).read_text(encoding="utf-8", errors="replace").splitlines()
            problema = "\n  ".join([problema, *log[-LINEAS_LOG:]])
        return problema

    cantidad = "1 agente" if len(configs) == 1 else f"{len(configs)} agentes"
    print(f"Levantando {cantidad} (modelo: {modelo})...", flush=True)
    pendientes = {}
    for config in configs:
        id = config.identidad.agente
        procesos[id] = lanzar(
            raiz,
            id,
            ["agente", "--agente", id],
            {NOMBRE_VARIABLE_AGENTE: claves[id], NOMBRE_VARIABLE_A2A: clave_a2a},
        )
        pendientes[config.identidad.nombre] = (
            procesos[id],
            lambda config=config: agente_listo(config),
        )
    return esperar_listos(pendientes, limite, tiempo, cerrar)


def acompanar(
    configs: list[ConfigAgente], procesos: dict[str, subprocess.Popen], cerrar: threading.Event
) -> None:
    """Espera el pedido de cierre. Avisa, una vez, si algún proceso termina solo."""
    nombres = {TABLERO: "El tablero"}
    nombres |= {config.identidad.agente: config.identidad.nombre for config in configs}
    while not cerrar.wait(ESPERA):
        for id in list(nombres):
            codigo = procesos[id].poll()
            if codigo is not None:
                avisar(f"{nombres.pop(id)} terminó solo, con código {codigo}. El resto sigue.")


def levantar(raiz: Path, ids: list[str]) -> int:
    configs, entorno, modelo, puerto_control = validar(raiz, ids)
    cerrar, terminado = threading.Event(), threading.Event()
    procesos: dict[str, subprocess.Popen] = {}
    with abrir_control(puerto_control) as escucha, senales_de_cierre(cerrar):
        validar_puertos(configs)
        control = threading.Thread(
            target=atender_control, args=(escucha, cerrar, terminado), daemon=True
        )
        control.start()
        try:
            problema = arrancar(raiz, configs, entorno, modelo, procesos, cerrar)
            if problema is None:
                ancho = max(len(config.identidad.nombre) for config in configs)
                ancho = max(ancho, len("Tablero"))
                print("Equipo listo:")
                print(f"  {'Tablero':<{ancho}}  {configs[0].url_tablero}")
                for config in configs:
                    print(f"  {config.identidad.nombre:<{ancho}}  {config.url}")
                print("Ctrl+C para detener todo.", flush=True)
                acompanar(configs, procesos, cerrar)
            else:
                avisar(f"{problema}\nNo se pudo levantar el equipo: se detiene todo.")
        finally:
            tablero = procesos.pop(TABLERO, None)
            cerrar_procesos(list(procesos.values()))
            cerrar_procesos([tablero] if tablero is not None else [])
            borrar_clave_a2a(raiz)
            terminado.set()
            control.join(TIEMPO_SALUDO)
        if problema is None:
            print("Equipo detenido.", flush=True)
    return 0 if problema is None else 1
