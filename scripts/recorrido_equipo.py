"""Prueba final de la spec 002 con el modelo que diga .env (quickstart, sección 5; tarea T068).

Uso, desde la raíz del repo y con el equipo detenido:

    uv run python scripts/recorrido_equipo.py

Guarda una copia del tablero, lo reinicia, carga una Feature de prueba, levanta el equipo, manda
tres mensajes y comprueba lo que quedó en el tablero y en los logs. Detiene todo al terminar,
también si algo falla. No es un test de pytest.
"""

import asyncio
import difflib
import os
import sqlite3
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

import httpx2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agente.cliente_a2a import ErrorConsulta, enviar
from agente.configuracion import ConfigAgente, puerto_libre
from agente.entorno import Entorno, ErrorConfiguracion
from agente.proveedor_compatible import traducir_error
from equipo import lanzador
from tablero.claves import leer_clave_a2a
from tablero.configuracion import cargar_sistema

REPO = Path(__file__).resolve().parent.parent
RAIZ = Path(".")
ENTORNO_PROCESOS = os.environ | {"PYTHONUTF8": "1", "PYTHONPATH": str(REPO)}
FEATURE = """\
# Pronóstico del tiempo para vecinos (Feature de prueba)

Los vecinos quieren consultar el pronóstico de los próximos siete días desde el teléfono, para
planificar sus salidas. Para cada día alcanza con la temperatura mínima, la máxima y si va a llover.
"""
CREAR = (
    "Creá una sola user story de prueba para la Feature F-1, con título, descripción y criterios "
    "de aceptación. Después decime su id."
)
CONSULTAR = (
    "Consultá a Product Owner qué tendría que ver el vecino si no hay datos del pronóstico, y "
    "contame qué te respondió."
)
RECORDAR = "¿Cuál es el título de la story que creaste recién?"


def titulo(texto: str) -> None:
    print(f"\n=== {texto}", flush=True)


# --- preparación ---


def revisar_ollama(entorno: Entorno) -> list[str]:
    try:
        respuesta = httpx2.get(f"{entorno.ollama_url}/api/tags", timeout=10)
        instalados = [modelo["name"] for modelo in respuesta.json()["models"]]
    except (httpx2.HTTPError, ValueError, KeyError, TypeError):
        return [f"Ollama no responde en {entorno.ollama_url}. Abrilo y volvé a probar."]
    modelo = entorno.ollama_modelo
    if modelo not in instalados and f"{modelo}:latest" not in instalados:
        return [f"El modelo {modelo} no está instalado. Descargalo con: ollama pull {modelo}"]
    return []


def revisar_compatible(entorno: Entorno) -> list[str]:
    """Que la API key funcione y el modelo exista. Pedir la lista de modelos no gasta cuota."""
    url, modelo = entorno.compatible_url, entorno.compatible_modelo
    try:
        respuesta = httpx2.get(
            f"{url}/models",
            headers={"Authorization": f"Bearer {entorno.compatible_api_key}"},
            timeout=30,
        )
    except httpx2.HTTPError:
        return [f"No hay conexión con {url}. Revisá la conexión a internet y COMPATIBLE_URL."]
    if respuesta.status_code == 404:
        return [f"{url} no tiene una lista de modelos. Revisá COMPATIBLE_URL en .env."]
    if not respuesta.is_success:
        return [f"No se pudo revisar el modelo: {traducir_error(respuesta, url, modelo)}"]
    try:
        # Gemini los lista como "models/<id>" y acepta las dos formas.
        disponibles = [m["id"].removeprefix("models/") for m in respuesta.json()["data"]]
    except (ValueError, KeyError, TypeError, AttributeError):
        return [f"{url} devolvió una lista de modelos que no se entiende. Revisá COMPATIBLE_URL."]
    buscado = modelo.removeprefix("models/")
    if buscado in disponibles:
        return []
    parecidos = difflib.get_close_matches(buscado, disponibles, n=10, cutoff=0)
    return [
        f"El modelo {modelo} (COMPATIBLE_MODELO) no existe en {url}. Algunos disponibles: "
        f"{', '.join(parecidos) or 'ninguno'}."
    ]


def revisar() -> tuple[list[ConfigAgente], Entorno]:
    """Todo lo que puede fallar antes de tocar el tablero."""
    configs, entorno, modelo, puerto_control = lanzador.validar(RAIZ, [])
    print(f"Modelo: {modelo}")
    problemas = []
    if not all(puerto_libre(host, puerto) for host, puerto in puertos(configs, puerto_control)):
        problemas.append(
            "Hay puertos del equipo ocupados. Si está levantado, detenelo con: "
            "uv run python -m equipo detener"
        )
    if entorno.modelo_proveedor == "ollama":
        problemas += revisar_ollama(entorno)
    elif entorno.modelo_proveedor == "compatible":
        problemas += revisar_compatible(entorno)
    if problemas:
        raise ErrorConfiguracion(problemas)
    return configs, entorno


def puertos(configs: list[ConfigAgente], puerto_control: int) -> list[tuple[str, int]]:
    tablero = httpx2.URL(configs[0].url_tablero)
    return [
        (lanzador.HOST_CONTROL, puerto_control),
        (tablero.host, tablero.port),
        *((config.host, config.puerto) for config in configs),
    ]


def admin(*argumentos: str) -> str:
    """Corre un comando de administración del tablero. Si falla, corta el recorrido."""
    proceso = subprocess.run(
        [sys.executable, "-m", "tablero.admin", *argumentos],
        env=ENTORNO_PROCESOS,
        capture_output=True,
        encoding="utf-8",
    )
    salida = (proceso.stdout + proceso.stderr).strip()
    print(salida, flush=True)
    if proceso.returncode != 0:
        raise ErrorConfiguracion([f"Falló 'tablero.admin {argumentos[0]}'."])
    return salida


def preparar_tablero() -> str:
    """Devuelve cómo volver al tablero que había."""
    copia = admin("copia").removeprefix("Copia guardada en ")
    volver = (
        f"Tu tablero anterior está en {copia}. Para volver a él, con el equipo detenido, copiá ese "
        "archivo sobre la base del tablero (datos/tablero.db)."
    )
    print(volver)
    admin("reiniciar", "--si")
    with tempfile.TemporaryDirectory() as carpeta:
        archivo = Path(carpeta) / "feature.md"
        archivo.write_text(FEATURE, encoding="utf-8")
        admin("cargar-feature", str(archivo))
    return volver


# --- equipo ---


def lanzar_equipo() -> subprocess.Popen:
    # En otro grupo, para que Ctrl+C le llegue solo a este script, que después detiene el equipo.
    grupo = (
        {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
        if os.name == "nt"
        else {"start_new_session": True}
    )
    return subprocess.Popen(
        [sys.executable, "-m", "equipo", "levantar"],
        env=ENTORNO_PROCESOS,
        stdin=subprocess.DEVNULL,
        **grupo,
    )


def esperar_equipo(proceso: subprocess.Popen, configs: list[ConfigAgente]) -> None:
    inicio = time.monotonic()
    while not all(lanzador.agente_listo(config) for config in configs):
        if proceso.poll() is not None:
            raise ErrorConfiguracion(["El equipo no se pudo levantar: el motivo está arriba."])
        time.sleep(0.5)
    print(f"(equipo listo en {time.monotonic() - inicio:.0f} segundos)", flush=True)


def detener(proceso: subprocess.Popen | None) -> None:
    if proceso is None:
        return
    lanzador.detener(RAIZ)
    try:
        proceso.wait(timeout=30)
    except subprocess.TimeoutExpired:
        proceso.kill()


def mandar(
    config: ConfigAgente, texto: str, ceremonia: str, entorno: Entorno, conversacion=None
) -> tuple[str | None, str | None]:
    """Respuesta y conversación, o (None, None) si el agente no respondió."""
    titulo(f"Mensaje a {config.identidad.nombre}: {texto}")
    inicio = time.monotonic()
    try:
        respuesta, conversacion = asyncio.run(
            enviar(
                config.url,
                texto,
                conversacion=conversacion,
                metadata={"ceremonia": ceremonia},
                tiempo=entorno.tiempo_maximo_mensaje,
                clave=leer_clave_a2a(RAIZ),
            )
        )
    except ErrorConsulta as error:
        print(f"SIN RESPUESTA: {error}", flush=True)
        return None, None
    print(f"RESPUESTA ({time.monotonic() - inicio:.0f} s): {respuesta}", flush=True)
    return respuesta, conversacion


def leer_base(consulta: str, valores: tuple = ()) -> list[dict]:
    """Una consulta a la base del tablero, abierta en solo lectura (como tablero.admin).

    El tablero exige la clave de un agente a quien le habla (spec 008). Estos recorridos no son
    agentes y su clave de cada levantada no sale del lanzador, así que leen la base directamente.
    """
    sistema = cargar_sistema(RAIZ / "config" / "sistema.yaml")["tablero"]
    ruta = (RAIZ / sistema["base_datos"]).resolve()
    conexion = sqlite3.connect(f"{ruta.as_uri()}?mode=ro", uri=True)
    conexion.row_factory = sqlite3.Row
    try:
        return [dict(fila) for fila in conexion.execute(consulta, valores)]
    finally:
        conexion.close()


def leer_historial(ceremonia: str) -> list[dict]:
    return leer_base("SELECT * FROM historial WHERE ceremonia = ? ORDER BY id", (ceremonia,))


# --- recorrido ---


def recorrer(agentes: dict[str, ConfigAgente], entorno: Entorno) -> dict[str, bool]:
    ceremonia = f"{datetime.now():%Y-%m-%d_%H-%M-%S}_prueba"
    log_po = RAIZ / "logs" / "po.log"
    inicio_log = log_po.stat().st_size if log_po.is_file() else 0

    _, conversacion = mandar(agentes["po"], CREAR, ceremonia, entorno)
    mandar(agentes["qe"], CONSULTAR, ceremonia, entorno)
    recuerdo = None
    if conversacion is not None:
        recuerdo, _ = mandar(agentes["po"], RECORDAR, ceremonia, entorno, conversacion)

    titulo(f"Historial del tablero en la ceremonia {ceremonia}")
    historial = leer_historial(ceremonia)
    for entrada in historial:
        motivo = f": {entrada['motivo_rechazo']}" if entrada["resultado"] == "rechazado" else ""
        print(
            f"  {entrada['momento']}  {entrada['agente']:<10} {entrada['accion']:<16} "
            f"{entrada['resultado']}{motivo}"
        )
    if not historial:
        print("  (sin entradas)")

    with open(log_po, "rb") as archivo:
        archivo.seek(inicio_log)
        log_nuevo = archivo.read().decode("utf-8")
    return {
        "El PO crea una story y queda en el historial, con la ceremonia": any(
            (entrada["agente"], entrada["accion"], entrada["resultado"])
            == ("po", "crear_story", "aceptado")
            for entrada in historial
        ),
        "El QE consulta al PO": f"| recibido | {agentes['qe'].identidad.nombre}: " in log_nuevo,
        "El PO responde otra pregunta en la misma conversación": bool(recuerdo),
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    proceso, volver = None, None
    resultados: dict[str, bool] = {}
    try:
        titulo("Revisión previa")
        configs, entorno = revisar()
        _, _, puerto_control = lanzador.leer_direcciones(RAIZ)
        titulo("Preparación del tablero")
        volver = preparar_tablero()
        titulo("Equipo")
        try:
            proceso = lanzar_equipo()
            esperar_equipo(proceso, configs)
            agentes = {config.identidad.agente: config for config in configs}
            resultados = recorrer(agentes, entorno)
        finally:
            titulo("Cierre")
            detener(proceso)
        resultados["Al cerrar no quedan puertos ocupados"] = all(
            puerto_libre(host, puerto) for host, puerto in puertos(configs, puerto_control)
        )
    except ErrorConfiguracion as error:
        print("\n".join(error.problemas), file=sys.stderr)
    except KeyboardInterrupt:
        print("Recorrido interrumpido.", file=sys.stderr)

    titulo("Resumen")
    for comprobacion, ok in resultados.items():
        print(f"  {'OK   ' if ok else 'FALLA'} {comprobacion}")
    completo = len(resultados) == 4 and all(resultados.values())
    print("Resultado: OK" if completo else "Resultado: FALLA")
    if volver:
        print(volver)
    return 0 if completo else 1


if __name__ == "__main__":
    sys.exit(main())
