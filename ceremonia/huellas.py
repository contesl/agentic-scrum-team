"""Huellas de los archivos de acta de una cadena (spec 009): se guardan al cerrarla y se verifican.

Solo biblioteca estándar. La huella de un archivo es el SHA-256 hexadecimal de su contenido en
bytes; la clave es la ruta relativa a la carpeta de la cadena, con `/` como separador.
`cadena.json` no tiene huella (no puede contener la propia). `resumen.md` entra con la huella del
texto que se escribe: `escribir_acta_cadena` la agrega al cerrar. La verificación compara archivos
y no regenera nada, así que no depende de la versión del código que escribió el resumen.
"""

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

CADENA_JSON = "cadena.json"
RESUMEN = "resumen.md"
FINALES = ("terminada", "terminada_con_observaciones", "descartada")

# ResultadoHuellas.estado
INTEGRA = "integra"
ALTERADA = "alterada"
NO_CERRADA = "no_cerrada"
ANTERIOR = "anterior"


def huella_de(texto_o_bytes: str | bytes) -> str:
    datos = texto_o_bytes.encode("utf-8") if isinstance(texto_o_bytes, str) else texto_o_bytes
    return hashlib.sha256(datos).hexdigest()


def _huellas(carpeta: Path, excluir: set[str]) -> dict[str, str]:
    huellas = {}
    for archivo in sorted(carpeta.rglob("*")):
        ruta = archivo.relative_to(carpeta).as_posix()
        if archivo.is_file() and ruta not in excluir and not ruta.endswith(".tmp"):
            huellas[ruta] = huella_de(archivo.read_bytes())
    return huellas


def calcular_huellas(carpeta: Path) -> dict[str, str]:
    """Las huellas de todos los archivos de la cadena, menos `cadena.json` y el `resumen.md` que hay
    en disco (los dos se reescriben en la misma operación que cierra la cadena)."""
    return _huellas(carpeta, {CADENA_JSON, RESUMEN})


@dataclass
class ResultadoHuellas:
    estado: str
    verificados: int = 0
    problemas: list[tuple[str, str]] = field(
        default_factory=list
    )  # (modificado|falta|agregado, ruta)


def verificar_huellas(carpeta: Path, datos: dict) -> ResultadoHuellas:
    """Compara las huellas guardadas en `cadena.json` con los archivos de hoy. No escribe nada."""
    if datos.get("estado") not in FINALES:
        return ResultadoHuellas(NO_CERRADA)
    guardadas = datos.get("huellas")
    if not guardadas:
        return ResultadoHuellas(ANTERIOR)
    actuales = _huellas(carpeta, {CADENA_JSON})
    problemas = []
    for ruta in sorted(guardadas):
        if ruta not in actuales:
            problemas.append(("falta", ruta))
        elif actuales[ruta] != guardadas[ruta]:
            problemas.append(("modificado", ruta))
    problemas += [("agregado", ruta) for ruta in sorted(actuales) if ruta not in guardadas]
    estado = ALTERADA if problemas else INTEGRA
    return ResultadoHuellas(
        estado, len(guardadas) - sum(1 for t, _ in problemas if t != "agregado"), problemas
    )
