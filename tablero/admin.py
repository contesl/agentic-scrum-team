"""Comandos de administración del tablero para el usuario humano (contracts/comandos-admin.md)."""

import argparse
import sys
from pathlib import Path

from tablero import servicio
from tablero.almacen_sqlite import AlmacenSqlite
from tablero.configuracion import IDENTIDAD_USUARIO, cargar_sistema
from tablero.reglas import PRIORIDAD_POR_DEFECTO, PRIORIDADES
from tablero.servicio import Rechazo


def cargar_feature(args: argparse.Namespace, almacen: AlmacenSqlite, sistema: dict) -> int:
    ruta = Path(args.archivo)
    if not ruta.is_file():
        print(f"No se puede cargar la Feature: el archivo {ruta} no existe.", file=sys.stderr)
        return 1
    try:
        texto = ruta.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        print(
            f"No se puede cargar la Feature: el archivo {ruta} no está en UTF-8. "
            "Guardalo con codificación UTF-8 y volvé a intentar.",
            file=sys.stderr,
        )
        return 1
    if not texto.strip():
        print(f"No se puede cargar la Feature: el archivo {ruta} está vacío.", file=sys.stderr)
        return 1
    feature = servicio.cargar_feature(almacen, texto, args.prioridad)
    print(
        f'Feature {feature["id"]} cargada: "{feature["titulo"]}" '
        f"(prioridad {feature['prioridad']})."
    )
    return 0


CONFIRMACION = "¿Seguro que querés vaciar el tablero? Escribí si para confirmar: "


def reiniciar(args: argparse.Namespace, almacen: AlmacenSqlite, sistema: dict) -> int:
    if not args.si:
        try:
            respuesta = input(CONFIRMACION)
        except EOFError:
            respuesta = ""
        if respuesta.strip().lower() != "si":
            print("No se vació el tablero: no se confirmó con si.", file=sys.stderr)
            return 1
    servicio.reiniciar(almacen)
    print("Tablero vacío.")
    return 0


def copia(args: argparse.Namespace, almacen: AlmacenSqlite, sistema: dict) -> int:
    ruta = servicio.copiar(almacen, Path(sistema["tablero"]["copias"]))
    print(f"Copia guardada en {ruta}")
    return 0


def resumen(args: argparse.Namespace, almacen: AlmacenSqlite, sistema: dict) -> int:
    datos = servicio.ver_resumen(almacen, IDENTIDAD_USUARIO, None)
    for estado, cantidad in datos["por_estado"].items():
        print(f"{estado:<22} {cantidad}")
    print(f"{'Total':<22} {datos['total']}")
    return 0


def recuperar(args: argparse.Namespace, almacen: AlmacenSqlite, sistema: dict) -> int:
    story = servicio.recuperar_story(almacen, args.story, args.estado)
    print(f"Story {story['id']} recuperada: de Dropped a {story['estado']}.")
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m tablero.admin", description="Administración del tablero."
    )
    subcomandos = parser.add_subparsers(dest="comando", required=True, metavar="comando")

    cargar = subcomandos.add_parser(
        "cargar-feature", help="Carga una Feature desde un archivo Markdown."
    )
    cargar.add_argument("archivo", help="Ruta del archivo Markdown (UTF-8).")
    cargar.add_argument(
        "--prioridad",
        type=int,
        choices=list(PRIORIDADES),
        default=PRIORIDAD_POR_DEFECTO,
        help="Prioridad de 1 (Critical) a 5 (Very Low). Por defecto 3.",
    )
    cargar.set_defaults(funcion=cargar_feature)

    vaciar = subcomandos.add_parser(
        "reiniciar", help="Vacía el tablero y vuelve la numeración a cero. Pide confirmación."
    )
    vaciar.add_argument("--si", action="store_true", help="Confirma sin preguntar.")
    vaciar.set_defaults(funcion=reiniciar)

    subcomandos.add_parser(
        "copia", help="Guarda una copia del tablero con fecha y hora en el nombre."
    ).set_defaults(funcion=copia)

    subcomandos.add_parser(
        "resumen", help="Muestra cuántas stories hay en cada estado."
    ).set_defaults(funcion=resumen)

    recuperar_story = subcomandos.add_parser(
        "recuperar", help="Saca una story de Dropped y la pasa al estado indicado."
    )
    recuperar_story.add_argument("story", help="Id de la story, por ejemplo US-3.")
    recuperar_story.add_argument("estado", help='Estado destino, por ejemplo "Prioritized".')
    recuperar_story.set_defaults(funcion=recuperar)

    return parser


def main(argv: list[str] | None = None, *, sistema: dict | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        args = _parser().parse_args(argv)
    except SystemExit as salida:
        return int(salida.code or 0)
    try:
        if sistema is None:
            sistema = cargar_sistema("config/sistema.yaml")
        almacen = AlmacenSqlite(sistema["tablero"]["base_datos"])
        return args.funcion(args, almacen, sistema)
    except (Rechazo, ValueError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
