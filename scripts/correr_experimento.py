"""Corrida del experimento de la spec 005 con el modelo que diga .env (research R11).

Uso, desde la raíz del repo y con el equipo detenido:

    uv run python scripts/correr_experimento.py                     # cadena nueva
    uv run python scripts/correr_experimento.py --continuar         # sigue la que quedó cortada
    uv run python scripts/correr_experimento.py --contra <id> ...   # además compara con la base

La primera vez guarda una copia del tablero, lo reinicia, carga experimento/spec-001-entrada.md,
levanta el equipo y dispara la cadena con experimento/requerimientos-tecnicos.md, sin límite de
stories. Al terminar mide la cadena. Detiene todo al terminar, también si algo falla.
No es un test de pytest.
"""

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from recorrido_cadena import CORTADA, PREFIJOS, _estado, _observaciones  # noqa: E402
from recorrido_equipo import (  # noqa: E402
    ENTORNO_PROCESOS,
    RAIZ,
    admin,
    detener,
    esperar_equipo,
    lanzar_equipo,
    revisar,
    titulo,
)

from agente.entorno import ErrorConfiguracion  # noqa: E402

FEATURE = "experimento/spec-001-entrada.md"
REQUERIMIENTOS = "experimento/requerimientos-tecnicos.md"


def comando_cadena(continuar: bool) -> list[str]:
    if continuar:
        return ["cadena", "continuar"]
    return ["cadena", "iniciar", "--requerimientos", REQUERIMIENTOS]


def comando_medir(id: str, contra: list[str]) -> list[str]:
    return ["medir", id, *(["--contra", *contra] if contra else [])]


def preparar_tablero(continuar: bool) -> str | None:
    """Copia, reinicia y carga la Feature. Al continuar no toca el tablero."""
    if continuar:
        return None
    copia = admin("copia").removeprefix("Copia guardada en ")
    volver = (
        f"Tu tablero anterior está en {copia}. Para volver a él, con el equipo detenido, copiá ese "
        "archivo sobre la base del tablero (datos/tablero.db)."
    )
    print(volver)
    admin("reiniciar", "--si")
    admin("cargar-feature", FEATURE)
    return volver


def correr_equipo(argumentos: list[str]) -> tuple[int, str | None]:
    """Corre `python -m equipo` mostrando su salida. Devuelve el código y el id de la cadena."""
    titulo(f"uv run python -m equipo {' '.join(argumentos)}")
    proceso = subprocess.Popen(
        [sys.executable, "-m", "equipo", *argumentos],
        env=ENTORNO_PROCESOS,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
    )
    id = None
    for linea in proceso.stdout:
        print(linea, end="", flush=True)
        for prefijo in PREFIJOS:
            if linea.startswith(prefijo):
                id = linea.removeprefix(prefijo).split()[0]
    return proceso.wait(), id


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Corrida del experimento de la spec 005.")
    parser.add_argument("--continuar", action="store_true", help="sigue la cadena cortada")
    parser.add_argument(
        "--contra", nargs="+", default=[], metavar="id_base", help="cadenas base para comparar"
    )
    args = parser.parse_args()

    proceso, volver, id, resultado = None, None, None, 1
    try:
        titulo("Revisión previa")
        configs, _ = revisar()
        volver = preparar_tablero(args.continuar)
        titulo("Equipo")
        try:
            proceso = lanzar_equipo()
            esperar_equipo(proceso, configs)
            codigo, id = correr_equipo(comando_cadena(args.continuar))
            if id and _estado(id) == "esperando_aprobacion":
                # La cadena viene con la aprobación humana activada antes del Sprint Planning.
                print("La cadena espera tu aprobación (viene activada): se aprueba con el comando.")
                codigo, id = correr_equipo(["cadena", "aprobar"])
        finally:
            titulo("Cierre")
            detener(proceso)
        estado = _estado(id) if id else None
        if estado == "cortada":
            contra = f" --contra {' '.join(args.contra)}" if args.contra else ""
            print(
                "La cadena quedó cortada (puede ser la cuota diaria del proveedor). Para seguir "
                f"otro día: uv run python scripts/correr_experimento.py --continuar{contra}"
            )
            resultado = CORTADA
        elif codigo == 0 and estado == "terminada":
            # `medir` solo lee actas y escribe las rutas de metricas.md y comparacion.md.
            resultado, _ = correr_equipo(comando_medir(id, args.contra))
        elif estado == "terminada_con_observaciones":
            print("La cadena terminó, pero su resultado no cuadra:", file=sys.stderr)
            for observacion in _observaciones(id):
                print(f"  - {observacion}.", file=sys.stderr)
            print(f"No se mide. Revisá {RAIZ / 'actas' / id / 'resumen.md'}.", file=sys.stderr)
        else:
            print(f"La cadena no terminó. Revisá {RAIZ / 'actas'}.", file=sys.stderr)
    except ErrorConfiguracion as error:
        print("\n".join(error.problemas), file=sys.stderr)
    except KeyboardInterrupt:
        print("Experimento interrumpido.", file=sys.stderr)

    if volver:
        print(volver)
    return resultado


if __name__ == "__main__":
    sys.exit(main())
