"""Lo que cada agente muestra en la terminal y guarda en logs/<id>.log, sin secretos (R14)."""

import os
import sys
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path
from typing import TextIO

SANGRIA = "    "
COLORES = {
    "SM": "\033[36m",  # cian
    "PO": "\033[33m",  # amarillo
    "TA": "\033[35m",  # magenta
    "QE": "\033[32m",  # verde
    "Dev": "\033[94m",  # azul claro
}
SIN_COLOR = "\033[0m"
SIMBOLOS = {
    "recibido": "◄",
    "herramienta": "⚙",
    "resultado": "  ◄",
    "consulta": "►",
    "respuesta": "■",
    "aviso": "!",
    "ceremonia": "◆",
    "error": "✖",
}


def _usar_color(salida: TextIO) -> bool:
    if not salida.isatty() or os.environ.get("NO_COLOR"):
        return False
    if os.name == "nt":
        os.system("")  # habilita los códigos ANSI en la consola de Windows
    return True


class Registro:
    def __init__(
        self,
        id: str,
        nombre: str,
        rol: str,
        raiz: Path,
        secretos: Iterable[str | None] = (),
        salida: TextIO | None = None,
        ancho: int = 0,
    ):
        """`ancho` es el del nombre más largo del equipo, para alinear las líneas de todos."""
        self.ruta = raiz / "logs" / f"{id}.log"
        self.salida = salida or sys.stdout
        self._prefijo = f"{nombre:<{ancho}} | "
        self._color = COLORES.get(rol, "") if _usar_color(self.salida) else ""
        self._secretos = [secreto for secreto in secretos if secreto]
        self.ruta.parent.mkdir(parents=True, exist_ok=True)

    def ocultar(self, texto: str) -> str:
        for secreto in self._secretos:
            texto = texto.replace(secreto, "***")
        return texto

    def evento(
        self,
        tipo: str,
        contenido: str,
        pedido=None,
        detalle: str | None = None,
        simbolo: str | None = None,
    ) -> None:
        """Escribe el evento en la terminal y en el log. El detalle va solo al log."""
        contenido = self.ocultar(contenido)
        self._escribir_terminal(simbolo or SIMBOLOS[tipo], contenido)
        completo = contenido if detalle is None else f"{contenido}\n{self.ocultar(detalle)}"
        self._escribir_log(tipo, completo, pedido)

    def _escribir_terminal(self, simbolo: str, contenido: str) -> None:
        primera, *siguientes = contenido.splitlines() or [""]
        lineas = [f"{simbolo} {primera}"]
        lineas += [f"{' ' * len(simbolo)} {linea}" for linea in siguientes]
        texto = "\n".join(self._prefijo + linea for linea in lineas)
        if self._color:
            texto = f"{self._color}{texto}{SIN_COLOR}"
        # Una sola escritura por evento: varios procesos comparten la terminal.
        self.salida.write(f"{texto}\n")
        self.salida.flush()

    def _escribir_log(self, tipo: str, contenido: str, pedido) -> None:
        columnas = [
            datetime.now().astimezone().isoformat(timespec="seconds"),
            getattr(pedido, "ceremonia", None) or "-",
            getattr(pedido, "conversacion", None) or "-",
            tipo,
            f"\n{SANGRIA}".join(contenido.splitlines()),
        ]
        with open(self.ruta, "a", encoding="utf-8") as archivo:
            archivo.write(" | ".join(columnas) + "\n")
