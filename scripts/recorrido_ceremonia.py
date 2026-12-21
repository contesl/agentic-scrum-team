"""Prueba final de la spec 003 con el modelo que diga .env (quickstart, sección 4; tarea T044).

Uso, desde la raíz del repo y con el equipo detenido:

    uv run python scripts/recorrido_ceremonia.py

Guarda una copia del tablero, lo reinicia, carga una Feature de prueba, levanta el equipo, le pide
al PO que cree y apruebe dos stories, dispara un Backlog Refinement de una story y comprueba
el acta. Detiene todo al terminar, también si algo falla. No es un test de pytest.
"""

import asyncio
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from recorrido_equipo import (  # noqa: E402
    ENTORNO_PROCESOS,
    RAIZ,
    detener,
    esperar_equipo,
    lanzar_equipo,
    mandar,
    preparar_tablero,
    puertos,
    revisar,
    titulo,
)

from agente.configuracion import ConfigAgente, puerto_libre  # noqa: E402
from agente.entorno import Entorno, ErrorConfiguracion  # noqa: E402
from agente.herramientas import conectar_tablero  # noqa: E402
from ceremonia.agenda import POR_STORY, cargar_agenda  # noqa: E402
from equipo import lanzador  # noqa: E402

CEREMONIA = "refinement"
PREPARAR = (
    "Creá dos user stories de prueba para la Feature F-1, cada una con título, descripción y "
    "criterios de aceptación, y aprobalas: pasalas de Draft a Prioritized. Después decime sus ids."
)
COMPROBACIONES = 6


async def stories_aprobadas(config: ConfigAgente) -> list[str]:
    async with conectar_tablero(config.url_tablero, config.identidad.agente) as cliente:
        resultado = await cliente.call_tool("listar_stories", {"estado": "Prioritized"})
    return [story["id"] for story in json.loads(resultado.content[0].text)["stories"]]


def disparar() -> tuple[int, str | None]:
    """Corre el comando de la ceremonia mostrando su salida. Devuelve el código y el id."""
    titulo(f"Ceremonia: uv run python -m equipo ceremonia {CEREMONIA} --stories 1")
    proceso = subprocess.Popen(
        [sys.executable, "-m", "equipo", "ceremonia", CEREMONIA, "--stories", "1"],
        env=ENTORNO_PROCESOS,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
    )
    id = None
    for linea in proceso.stdout:
        print(linea, end="", flush=True)
        if linea.startswith("Ceremonia iniciada: "):
            id = linea.removeprefix("Ceremonia iniciada: ").strip()
    return proceso.wait(), id


def comprobar_acta(id: str | None, entorno: Entorno, equipo) -> dict[str, bool]:
    carpeta = RAIZ / "actas" / (id or "-")
    archivos = [carpeta / "acta.json", carpeta / "acta.md"]
    if id is None or not all(archivo.is_file() for archivo in archivos):
        return {"Se creó el acta (acta.json y acta.md)": False}
    datos = json.loads(archivos[0].read_text(encoding="utf-8"))
    agenda = cargar_agenda(RAIZ, CEREMONIA, equipo)
    # El paso contenedor por_story no se registra en el acta: solo sus pasos internos.
    esperados = {
        p.numero
        for paso in agenda.pasos
        for p in (paso.pasos if paso.tipo == POR_STORY else (paso,))
    }
    hechos = {p["numero"] for p in datos["pasos"] if p["termino_por"] != "no_ejecutado"}
    resultados = datos["resultados"]
    secretos = [s for s in entorno.secretos if s]
    textos = [archivo.read_text(encoding="utf-8") for archivo in archivos]

    titulo(f"Acta {id}")
    print(f"Terminó: {datos['como_termino']} ({datos['turnos_usados']} turnos)")
    for resultado in resultados:
        faltan = ", ".join(map(str, resultado["criterios_faltantes"])) or "ninguno"
        print(
            f"  {resultado['story']}: {resultado['estado_final']}, "
            f"{resultado['story_points']} story points, criterios faltantes: {faltan}"
        )
    print(f"Leela en: {archivos[1]}")

    return {
        "Se creó el acta (acta.json y acta.md)": True,
        "El acta tiene todos los pasos de la agenda": esperados <= hechos,
        "Hay al menos un criterio del DoR registrado": any(r["dor"] for r in resultados),
        "Cada story tratada quedó en Ready o en Refining con lo faltante": (
            bool(resultados)
            and all(
                (r["estado_final"] == "Ready" and not r["criterios_faltantes"])
                or (r["estado_final"] == "Refining" and r["criterios_faltantes"])
                for r in resultados
            )
        ),
        "El acta no contiene secretos": not any(s in t for s in secretos for t in textos),
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    proceso, volver = None, None
    resultados: dict[str, bool] = {}
    try:
        titulo("Revisión previa")
        configs, entorno = revisar()
        equipo, _, puerto_control = lanzador.leer_direcciones(RAIZ)
        cargar_agenda(RAIZ, CEREMONIA, equipo)
        titulo("Preparación del tablero")
        volver = preparar_tablero()
        titulo("Equipo")
        try:
            proceso = lanzar_equipo()
            esperar_equipo(proceso, configs)
            agentes = {config.identidad.agente: config for config in configs}
            preparacion = f"{datetime.now():%Y-%m-%d_%H-%M-%S}_preparacion"
            mandar(agentes["po"], PREPARAR, preparacion, entorno)
            aprobadas = asyncio.run(stories_aprobadas(agentes["sm"]))
            print(f"Stories en Prioritized: {', '.join(aprobadas) or 'ninguna'}")
            if not aprobadas:
                raise ErrorConfiguracion(
                    [
                        "El PO no dejó ninguna story en Prioritized: no hay candidatas para el "
                        "Refinement."
                    ]
                )
            _, id = disparar()
            resultados = comprobar_acta(id, entorno, equipo)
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
    completo = len(resultados) == COMPROBACIONES and all(resultados.values())
    print("Resultado: OK" if completo else "Resultado: FALLA")
    if volver:
        print(volver)
    return 0 if completo else 1


if __name__ == "__main__":
    sys.exit(main())
