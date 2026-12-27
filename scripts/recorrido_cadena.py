"""Prueba final de la spec 004 con el modelo que diga .env (quickstart, sección 4; tarea T058).

Uso, desde la raíz del repo y con el equipo detenido:

    uv run python scripts/recorrido_cadena.py              # cadena nueva
    uv run python scripts/recorrido_cadena.py --continuar  # sigue la que quedó cortada

La primera vez guarda una copia del tablero, lo reinicia, carga la Feature de prueba de
scripts/datos/feature-prueba.md, levanta el equipo y dispara la cadena con los requerimientos de
scripts/datos/requerimientos-prueba.md y `--stories 2`, mostrando el avance. Con la cuota diaria
del plan gratuito la cadena puede cortarse: el script lo dice y cómo seguir al día siguiente con
`--continuar` (no toca el tablero). Al terminar comprueba las actas, el documento de fundamentos,
la compuerta, el sprint y que la API key no aparezca en ningún archivo. Detiene todo al terminar,
también si algo falla. No es un test de pytest.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from recorrido_equipo import (  # noqa: E402
    ENTORNO_PROCESOS,
    RAIZ,
    admin,
    detener,
    esperar_equipo,
    lanzar_equipo,
    leer_base,
    puertos,
    revisar,
    titulo,
)

from agente.configuracion import puerto_libre  # noqa: E402
from agente.entorno import Entorno, ErrorConfiguracion  # noqa: E402
from ceremonia.agenda import cargar_agenda  # noqa: E402
from ceremonia.cadena import cargar_cadena  # noqa: E402
from equipo import lanzador  # noqa: E402

DATOS = Path(__file__).resolve().parent / "datos"
FEATURE = DATOS / "feature-prueba.md"
REQUERIMIENTOS = DATOS / "requerimientos-prueba.md"
STORIES = "2"
PREFIJOS = ("Cadena iniciada: ", "Cadena continuada: ", "Cadena aprobada: ")
CORTADA = 2  # código de salida: la cadena quedó cortada, no es un fallo


def agendas_de(cadena) -> list[str]:
    """Las agendas de los eslabones de `cadena.yaml`, sin repetir: se validan antes de empezar."""
    return list(dict.fromkeys(e.ceremonia for e in cadena.eslabones))


def comprobar_retrospectiva(estado: dict, carpeta: Path) -> dict[str, bool]:
    """Si la cadena tiene retrospectiva (spec 010), su acta trae la sección de propuestas."""
    eslabones = [e for e in estado["eslabones"] if e["ceremonia"] == "retrospectiva"]
    if not eslabones:
        return {}
    acta = carpeta / (eslabones[-1]["corridas"] or ["-"])[-1] / "acta.md"
    dejo = acta.is_file() and "\n## Propuestas\n" in f"\n{acta.read_text(encoding='utf-8')}"
    return {"La retrospectiva dejó su sección de propuestas": dejo}


def preparar_tablero() -> str:
    """Guarda una copia, reinicia y carga la Feature de prueba. Devuelve cómo volver al tablero."""
    copia = admin("copia").removeprefix("Copia guardada en ")
    volver = (
        f"Tu tablero anterior está en {copia}. Para volver a él, con el equipo detenido, copiá ese "
        "archivo sobre la base del tablero (datos/tablero.db)."
    )
    print(volver)
    admin("reiniciar", "--si")
    admin("cargar-feature", str(FEATURE))
    return volver


def disparar(continuar: bool) -> tuple[int, str | None]:
    """Corre el comando de la cadena mostrando su salida. Devuelve el código y el id.

    La cadena viene con la aprobación humana activada antes del Sprint Planning (spec 009): si
    queda esperando, el recorrido aprueba con el comando y sigue hasta el final.
    """
    if continuar:
        argumentos = ["cadena", "continuar"]
    else:
        argumentos = ["cadena", "iniciar", "--requerimientos", str(REQUERIMIENTOS)]
        argumentos += ["--stories", STORIES]
    codigo, id = ejecutar(argumentos)
    if id is not None and _estado(id) == "esperando_aprobacion":
        print(
            "\nLa cadena espera tu aprobación antes del Sprint Planning (viene activada): "
            "el recorrido aprueba con el comando."
        )
        codigo, id = ejecutar(["cadena", "aprobar"], id)
    return codigo, id


def ejecutar(argumentos: list[str], id: str | None = None) -> tuple[int, str | None]:
    """Corre `python -m equipo` mostrando su salida. Devuelve el código y el id de la cadena."""
    titulo(f"Cadena: uv run python -m equipo {' '.join(argumentos)}")
    proceso = subprocess.Popen(
        [sys.executable, "-m", "equipo", *argumentos],
        env=ENTORNO_PROCESOS,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
    )
    for linea in proceso.stdout:
        print(linea, end="", flush=True)
        for prefijo in PREFIJOS:
            if linea.startswith(prefijo):
                id = linea.removeprefix(prefijo).split()[0]
    return proceso.wait(), id


def _equipo(*argumentos: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "equipo", *argumentos],
        cwd=RAIZ,
        env=ENTORNO_PROCESOS,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )


def comprobar_backlog(id: str, estado: dict, carpeta: Path) -> dict[str, bool]:
    """Spec 011: la cadena dejó su backlog.md, figura en las huellas y el comando lo da al día."""
    if estado.get("estado") not in ("terminada", "terminada_con_observaciones"):
        return {}
    backlog = carpeta / "backlog.md"
    return {
        "La cadena dejó su backlog (backlog.md)": backlog.is_file()
        and f"# Backlog: {id}" in backlog.read_text(encoding="utf-8"),
        "backlog.md figura en las huellas de la cadena": "backlog.md"
        in (estado.get("huellas") or {}),
        "equipo backlog lo da al día": "ya está al día" in _equipo("backlog", id).stdout,
        "equipo verificar da íntegra": _equipo("verificar", id).returncode == 0,
    }


def comprobar_cadena(id: str | None, entorno: Entorno) -> dict[str, bool]:
    carpeta = RAIZ / "actas" / (id or "-")
    ruta = carpeta / "cadena.json"
    if id is None or not ruta.is_file():
        return {"Se creó el acta de la cadena (cadena.json)": False}
    estado = json.loads(ruta.read_text(encoding="utf-8"))
    secretos = [s for s in entorno.secretos if s]
    archivos = [a for a in carpeta.rglob("*") if a.is_file()]
    fundamentos = carpeta / "fundamentos.md"
    compuerta, sprint = estado.get("compuerta"), estado.get("sprint") or {}

    titulo(f"Acta de la cadena {id}")
    print(f"Estado: {estado['estado']}")
    for observacion in estado.get("observaciones") or []:
        print(f"  Observación: {observacion}.")
    for eslabon in estado["eslabones"]:
        print(f"  {eslabon['numero']}. {eslabon['titulo']}: {eslabon['como_termino'] or '—'}")
    if compuerta:
        print(f"Compuerta: {compuerta['listas']} de {compuerta['candidatas']} en Ready.")
    if sprint.get("id"):
        print(
            f"Sprint {sprint['id']}: goal {sprint.get('sprint_goal')!r}, comprometido "
            f"{sprint['comprometido']} de {sprint['capacity']}."
        )
    print(f"Leelo en: {carpeta / 'resumen.md'}")

    return {
        "La cadena terminó": estado["estado"] == "terminada",
        "El resultado no tiene observaciones": not estado.get("observaciones"),
        **comprobar_aprobacion(estado),
        **comprobar_retrospectiva(estado, carpeta),
        **comprobar_backlog(id, estado, carpeta),
        "Hay un acta (acta.md) por cada eslabón": all(
            e["corridas"] and (carpeta / e["corridas"][-1] / "acta.md").is_file()
            for e in estado["eslabones"]
        ),
        "Se guardó el documento de fundamentos": (
            fundamentos.is_file() and bool(fundamentos.read_text(encoding="utf-8").strip())
        ),
        "La compuerta quedó evaluada": compuerta is not None,
        "El sprint se creó y tiene sprint goal": bool(
            sprint.get("id") and sprint.get("sprint_goal")
        ),
        "Lo comprometido no pasa la capacity": bool(sprint.get("id"))
        and sprint["comprometido"] <= sprint["capacity"],
        "Ningún archivo de la cadena contiene la API key": not any(
            s in a.read_text(encoding="utf-8") for s in secretos for a in archivos
        ),
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Prueba final de la cadena de la spec 004.")
    parser.add_argument(
        "--continuar", action="store_true", help="sigue la cadena que quedó cortada"
    )
    continuar = parser.parse_args().continuar

    proceso, volver, cortada = None, None, False
    resultados: dict[str, bool] = {}
    try:
        titulo("Revisión previa")
        configs, entorno = revisar()
        equipo, _, puerto_control = lanzador.leer_direcciones(RAIZ)
        for ceremonia in agendas_de(cargar_cadena(RAIZ, equipo)):
            cargar_agenda(RAIZ, ceremonia, equipo)
        if not continuar:
            titulo("Preparación del tablero")
            volver = preparar_tablero()
        titulo("Equipo")
        try:
            proceso = lanzar_equipo()
            esperar_equipo(proceso, configs)
            codigo, id = disparar(continuar)
            cortada = codigo != 0 and id is not None and _estado(id) == "cortada"
            if cortada:
                print(
                    "\nLa cadena quedó cortada (puede ser la cuota diaria del proveedor). Para "
                    "seguir otro día: uv run python scripts/recorrido_cadena.py --continuar"
                )
            else:
                resultados = comprobar_cadena(id, entorno)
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
    completo = bool(resultados) and all(resultados.values())
    if cortada:
        print("Resultado: CORTADA (seguila con --continuar)")
    else:
        print("Resultado: OK" if completo else "Resultado: FALLA")
    if volver:
        print(volver)
    return CORTADA if cortada else (0 if completo else 1)


def comprobar_aprobacion(estado: dict) -> dict[str, bool]:
    """Si la cadena pidió aprobación, la decisión quedó en el historial a nombre del usuario."""
    pidio = [e for e in estado["eslabones"] if e.get("aprobacion")]
    if not pidio:
        return {}
    decisiones = leer_base(
        "SELECT agente, intervencion_humana FROM historial WHERE accion = ? AND elemento = ?",
        ("aprobar_cadena", estado["id"]),
    )
    return {
        "La aprobación quedó en el historial a nombre del usuario": bool(decisiones)
        and all(d["agente"] == "usuario" and d["intervencion_humana"] for d in decisiones)
    }


def _estado(id: str) -> str | None:
    try:
        datos = json.loads((RAIZ / "actas" / id / "cadena.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return datos.get("estado")


def _observaciones(id: str) -> list[str]:
    """Por qué el resultado de la cadena no cuadra (spec 009), de su `cadena.json`."""
    try:
        datos = json.loads((RAIZ / "actas" / id / "cadena.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return datos.get("observaciones") or []


if __name__ == "__main__":
    sys.exit(main())
