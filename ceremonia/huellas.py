"""Huellas de los archivos de acta de una cadena (spec 009): se guardan al cerrarla y se verifican.

Solo biblioteca estándar. La huella de un archivo es el SHA-256 hexadecimal de su contenido en
bytes; la clave es la ruta relativa a la carpeta de la cadena, con `/` como separador.
`cadena.json` no tiene huella (no puede contener la propia). `resumen.md` entra con la huella del
texto que se escribe: `escribir_acta_cadena` la agrega al cerrar. La verificación compara archivos
y no regenera nada, así que no depende de la versión del código que escribió el resumen.
`metricas.json`, `metricas.md`, `comparacion.json` y `comparacion.md`, en la raíz de la carpeta,
quedan fuera: son derivados de las actas y `equipo medir` los regenera, también después de cerrar la
cadena. `backlog.md` (spec 011) también se regenera desde las actas, pero entra en las huellas si
estaba cuando se cerró la cadena; si lo agregó `equipo backlog` después, se trata como un derivado.
Su huella no cuenta la línea de la retrospectiva (`LINEA_RETROSPECTIVA`): esa línea cuenta lo que
decidió la persona, y eso pasa después del cierre, como con `decisiones.json`.
`decisiones.json` (spec 010), también en la raíz, queda fuera: la persona decide sobre las
propuestas después del cierre; su copia a prueba de alteraciones está en el historial del tablero.
"""

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

CADENA_JSON = "cadena.json"
RESUMEN = "resumen.md"
DERIVADOS = ("metricas.json", "metricas.md", "comparacion.json", "comparacion.md")
BACKLOG = "backlog.md"  # derivado solo si no figura entre las huellas guardadas
DECISIONES = "decisiones.json"
LINEA_RETROSPECTIVA = b"- **Retrospectiva**:"  # de `backlog.md`; queda fuera de su huella
FINALES = ("terminada", "terminada_con_observaciones", "descartada")

# ResultadoHuellas.estado
INTEGRA = "integra"
ALTERADA = "alterada"
NO_CERRADA = "no_cerrada"
ANTERIOR = "anterior"


def huella_de(texto_o_bytes: str | bytes) -> str:
    datos = texto_o_bytes.encode("utf-8") if isinstance(texto_o_bytes, str) else texto_o_bytes
    return hashlib.sha256(datos).hexdigest()


def sin_retrospectiva(datos: bytes) -> bytes:
    lineas = datos.split(b"\n")
    return b"\n".join(linea for linea in lineas if not linea.startswith(LINEA_RETROSPECTIVA))


def _huellas(carpeta: Path, excluir: set[str]) -> dict[str, str]:
    huellas = {}
    for archivo in sorted(carpeta.rglob("*")):
        ruta = archivo.relative_to(carpeta).as_posix()
        if archivo.is_file() and ruta not in excluir and not ruta.endswith(".tmp"):
            datos = archivo.read_bytes()
            huellas[ruta] = huella_de(sin_retrospectiva(datos) if ruta == BACKLOG else datos)
    return huellas


def calcular_huellas(carpeta: Path) -> dict[str, str]:
    """Las huellas de todos los archivos de la cadena, menos `cadena.json` y el `resumen.md` que hay
    en disco (los dos se reescriben en la misma operación que cierra la cadena) y los derivados."""
    return _huellas(carpeta, {CADENA_JSON, RESUMEN, DECISIONES, *DERIVADOS})


@dataclass
class ResultadoHuellas:
    estado: str
    verificados: int = 0
    problemas: list[tuple[str, str]] = field(
        default_factory=list
    )  # (modificado|falta|agregado, ruta)
    ignorados: list[str] = field(default_factory=list)  # derivados presentes, sin comparar
    decisiones: bool = False  # hay un decisiones.json, sin comparar


def verificar_huellas(carpeta: Path, datos: dict) -> ResultadoHuellas:
    """Compara las huellas guardadas en `cadena.json` con los archivos de hoy. No escribe nada."""
    if datos.get("estado") not in FINALES:
        return ResultadoHuellas(NO_CERRADA)
    guardadas = datos.get("huellas")
    if not guardadas:
        return ResultadoHuellas(ANTERIOR)
    # Una cadena medida antes de cerrarse puede tener los derivados entre sus huellas.
    guardadas = {ruta: valor for ruta, valor in guardadas.items() if ruta not in DERIVADOS}
    sueltos = () if BACKLOG in guardadas else (BACKLOG,)
    actuales = _huellas(carpeta, {CADENA_JSON, DECISIONES, *DERIVADOS, *sueltos})
    problemas = []
    for ruta in sorted(guardadas):
        if ruta not in actuales:
            problemas.append(("falta", ruta))
        elif actuales[ruta] != guardadas[ruta]:
            problemas.append(("modificado", ruta))
    problemas += [("agregado", ruta) for ruta in sorted(actuales) if ruta not in guardadas]
    estado = ALTERADA if problemas else INTEGRA
    verificados = len(guardadas) - sum(1 for t, _ in problemas if t != "agregado")
    ignorados = [ruta for ruta in (*DERIVADOS, *sueltos) if (carpeta / ruta).is_file()]
    decisiones = (carpeta / DECISIONES).is_file()
    return ResultadoHuellas(estado, verificados, problemas, ignorados, decisiones)
