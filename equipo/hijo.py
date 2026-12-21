"""Ejecuta un módulo y lo interrumpe cuando se cierra la entrada estándar (research R15).

Uso interno del lanzador: python -m equipo.hijo <módulo> [argumentos]. El lanzador cierra la
entrada para pedir un cierre ordenado. Si el lanzador muere de golpe, la cierra el sistema
operativo, así que ningún proceso queda huérfano.
"""

import os
import runpy
import signal
import sys
import threading


def vigilar_entrada() -> None:
    # os.read y no sys.stdin: un hilo bloqueado en sys.stdin puede hacer fallar la salida de Python.
    try:
        while os.read(0, 1024):
            pass
    except OSError:
        pass
    signal.raise_signal(signal.SIGINT)


def main() -> None:
    modulo, *argumentos = sys.argv[1:]
    sys.argv = [modulo, *argumentos]
    threading.Thread(target=vigilar_entrada, daemon=True).start()
    try:
        runpy.run_module(modulo, run_name="__main__", alter_sys=True)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
