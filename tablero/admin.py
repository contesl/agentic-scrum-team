"""Comandos de administración del tablero para el usuario humano (contracts/comandos-admin.md)."""

import argparse
import json
import sqlite3
import sys
from pathlib import Path

from tablero import servicio
from tablero.almacen_sqlite import AlmacenSqlite
from tablero.configuracion import IDENTIDAD_USUARIO, cargar_sistema
from tablero.integridad import comparar_ancla, corto, verificar_historial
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


def cerrar_ceremonia(args: argparse.Namespace, almacen: AlmacenSqlite, sistema: dict) -> int:
    """Cierra la ceremonia que el tablero cree en curso (spec 013), tras un cierre forzado."""
    antes = servicio.cerrar_ceremonia_en_curso(almacen)
    print(f"Se cerró la ceremonia en curso: {antes}." if antes else "No había ninguna en curso.")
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


# --- decision-cadena (spec 009): la aprobación o el rechazo del usuario ---

CODIGO_YA_REGISTRADA = 10


def decision_cadena(args: argparse.Namespace, almacen: AlmacenSqlite, sistema: dict) -> int:
    """Escribe la decisión del usuario en el historial; una sola vez por espera."""
    motivo = (args.motivo or "").strip() or None
    if args.decision == "rechazar" and motivo is None:
        print("Indicá el motivo del rechazo.", file=sys.stderr)
        return 1
    resultado, previa = servicio.registrar_decision_humana(
        almacen, args.decision, args.cadena, args.eslabon, args.espera, motivo
    )
    if resultado == "ya_registrada":
        print("Ya estaba registrada para esta espera: no se escribió otra.")
        return CODIGO_YA_REGISTRADA
    if resultado == "contraria":
        que = "una aprobación registrada" if previa == "aprobar" else "un rechazo registrado"
        print(f"Esta espera ya tiene {que}: no se puede cambiar.", file=sys.stderr)
        return 1
    print(
        f"Decisión registrada: {args.decision} la cadena {args.cadena} "
        f"(eslabón {args.eslabon}, espera {args.espera})."
    )
    return 0


# --- decision-propuesta (spec 010): lo que el usuario decide sobre la retrospectiva ---


def decision_propuesta(args: argparse.Namespace, almacen: AlmacenSqlite, sistema: dict) -> int:
    """Escribe la decisión en el historial; una sola vez por propuesta.

    Siempre que la decisión queda registrada, la primera línea son su momento y su motivo en JSON
    (los del historial), que es lo que `equipo propuestas` copia en `decisiones.json`.
    """
    motivo = (args.motivo or "").strip() or None
    if args.decision == "descartar" and motivo is None:
        print("Indicá el motivo del descarte.", file=sys.stderr)
        return 1
    resultado, entrada = servicio.registrar_decision_propuesta(
        almacen, args.decision, args.cadena, args.corrida, args.propuesta, motivo
    )
    if resultado == "contraria":
        que = "una aprobación" if entrada["accion"] == "aprobar_propuesta" else "un descarte"
        print(
            f"La propuesta {args.propuesta} ya tiene {que} en el historial: no se puede cambiar.",
            file=sys.stderr,
        )
        return 1
    datos = {"momento": entrada["momento"], "motivo": entrada["pedido"]["motivo"]}
    print(json.dumps(datos, ensure_ascii=False))
    return 0 if resultado == "escrita" else CODIGO_YA_REGISTRADA


# --- verificar (spec 009): solo lee ---

CARPETA_ACTAS = "actas"
FINALES = ("terminada", "terminada_con_observaciones", "descartada")


def _filas_del_historial(ruta: Path) -> list[dict]:
    """Las filas crudas del historial, con la base abierta en solo lectura (no la migra)."""
    conexion = sqlite3.connect(f"{ruta.resolve().as_uri()}?mode=ro", uri=True)
    conexion.row_factory = sqlite3.Row
    try:
        return [dict(fila) for fila in conexion.execute("SELECT * FROM historial ORDER BY id")]
    finally:
        conexion.close()


def _cadenas_cerradas(carpeta: Path, solo: str | None) -> list[tuple[str, dict]]:
    """El `cadena.json` de cada cadena cerrada de `actas/` (o solo el de `solo`)."""
    cadenas = []
    for archivo in sorted(carpeta.glob("*/cadena.json")):
        if solo is not None and archivo.parent.name != solo:
            continue
        try:
            datos = json.loads(archivo.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        cadenas.append((archivo.parent.name, datos))
    return cadenas


def verificar(args: argparse.Namespace, sistema: dict) -> int:
    """Comprueba el encadenado del historial y el ancla de cada cadena cerrada. No modifica nada."""
    ruta = Path(sistema["tablero"]["base_datos"])
    if not ruta.is_file():
        print(f"No existe la base del tablero ({ruta}): no hay historial que verificar.")
        return 1
    filas = _filas_del_historial(ruta)
    resultado = verificar_historial(filas)
    if not resultado.integro:
        print(f"Historial alterado: {resultado.motivo}.")
        return 1
    cadenas = _cadenas_cerradas(Path(CARPETA_ACTAS), args.cadena)
    if args.cadena is not None and not cadenas:
        print(f"No existe la cadena {args.cadena}.")
        return 1
    codigo, sin_ancla = 0, []
    for id, datos in cadenas:
        if datos.get("estado") not in FINALES:
            if args.cadena is not None:
                print(f"La cadena {id} todavía no está cerrada: no tiene ancla del historial.")
            continue
        if not datos.get("historial"):
            sin_ancla.append(id)
            continue
        estado, texto = comparar_ancla(filas, resultado, datos["historial"])
        if estado == "otra_epoca":
            print(f"La cadena {id} es de otra época del tablero: su ancla no es comparable.")
        elif estado == "recortado":
            print(f"Historial recortado o reescrito: la cadena {id} {texto}.")
            codigo = 1
    if sin_ancla:
        quienes = sin_ancla[0] if args.cadena else ", ".join(sin_ancla)
        aviso = "no tiene ancla del historial" if args.cadena else "sin ancla del historial"
        print(f"La cadena {quienes} {aviso}." if args.cadena else f"Cadenas {aviso}: {quienes}.")
    if codigo == 0:
        print(
            f"Historial íntegro: {resultado.verificadas} entradas verificadas "
            f"({resultado.sin_hash} anteriores sin hash). Última: {corto(resultado.ultimo_hash)}."
        )
    return codigo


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
        "cerrar-ceremonia",
        help="Cierra la ceremonia que el tablero cree en curso, tras un cierre forzado del SM.",
    ).set_defaults(funcion=cerrar_ceremonia)

    subcomandos.add_parser(
        "resumen", help="Muestra cuántas stories hay en cada estado."
    ).set_defaults(funcion=resumen)

    recuperar_story = subcomandos.add_parser(
        "recuperar", help="Saca una story de Dropped y la pasa al estado indicado."
    )
    recuperar_story.add_argument("story", help="Id de la story, por ejemplo US-3.")
    recuperar_story.add_argument("estado", help='Estado destino, por ejemplo "Prioritized".')
    recuperar_story.set_defaults(funcion=recuperar)

    decision = subcomandos.add_parser(
        "decision-cadena", help="Registra la aprobación o el rechazo de una cadena en espera."
    )
    decision.add_argument("decision", choices=["aprobar", "rechazar"])
    decision.add_argument("cadena", help="id de la cadena")
    decision.add_argument("--eslabon", type=int, required=True, help="número del eslabón")
    decision.add_argument("--espera", type=int, required=True, help="número de la espera")
    decision.add_argument("--motivo", help="obligatorio con rechazar")
    decision.set_defaults(funcion=decision_cadena)

    propuesta = subcomandos.add_parser(
        "decision-propuesta", help="Registra que se aprobó o descartó una propuesta."
    )
    propuesta.add_argument("decision", choices=["aprobar", "descartar"])
    propuesta.add_argument("cadena", help="id de la cadena")
    propuesta.add_argument("--corrida", required=True, help="corrida de la retrospectiva")
    propuesta.add_argument("--propuesta", required=True, help="id de la propuesta, p. ej. P1")
    propuesta.add_argument("--motivo", help="obligatorio con descartar")
    propuesta.set_defaults(funcion=decision_propuesta)

    comprobar = subcomandos.add_parser(
        "verificar", help="Comprueba que el historial no se alteró (solo lee)."
    )
    comprobar.add_argument(
        "--cadena", metavar="ID", help="compara solo el ancla de esta cadena cerrada"
    )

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
        if args.comando == "verificar":  # no abre el almacén: no migra ni escribe nada
            return verificar(args, sistema)
        almacen = AlmacenSqlite(sistema["tablero"]["base_datos"])
        return args.funcion(args, almacen, sistema)
    except (Rechazo, ValueError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
