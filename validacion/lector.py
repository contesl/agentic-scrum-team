"""Lee las actas de una cadena para medirla (spec 005, research R1, data-model §2).

Solo lee archivos de `actas/` y, desde la spec 006, de `logs/`: no usa red, ningún modelo ni el
tablero (FR-034). Las actas de las
specs 003 y 004 se leen con valores por defecto para los campos que todavía no existían.
"""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ceremonia.acta import leer_acta

CARPETA_ACTAS = "actas"
CARPETA_LOGS = "logs"
_PATRON_ID = re.compile(r"^\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}_cadena$")
# Campos que agregó la spec 004 al acta de una corrida, con el valor que tienen si faltan.
CAMPOS_POR_DEFECTO: dict[str, Any] = {
    "cadena": None,
    "vuelta": 1,
    "contexto_recortado": [],
    "documento": None,
    "compuerta": None,
    "sprint": None,
    "rechazos_motor": [],
    "pasos": [],
    "resultados": [],
    "cambios_tablero": [],
}
# Campos que agregó la spec 004 al resultado de cada story.
CAMPOS_DE_RESULTADO: dict[str, Any] = {"prioridad": None, "motivo_dropped": None, "dor": {}}


class ErrorMedicion(Exception):
    """Un problema de uso o de lectura: el mensaje es el que ve el usuario."""


@dataclass
class LlamadaLeida:
    """Una llamada a una herramienta del tablero, según el log del agente."""

    herramienta: str
    argumentos: dict
    aceptada: bool = False


@dataclass
class EslabonLeido:
    numero: int
    ceremonia: str
    vuelta: int
    titulo: str
    estado: str  # pendiente, en_curso, terminado o interrumpido
    como_termino: str | None
    motivo: str | None
    corridas: list[str]
    acta: dict | None  # el `acta.json` de la última corrida, o None si no se pudo leer

    @property
    def terminado(self) -> bool:
        return self.estado == "terminado"


@dataclass
class CadenaLeida:
    id: str
    carpeta: Path
    estado: str
    datos: dict  # el `cadena.json` tal cual
    eslabones: list[EslabonLeido] = field(default_factory=list)
    fundamentos: str | None = None  # el `fundamentos.md` de la carpeta de la cadena
    # (id de corrida, agente) → las llamadas de cada uno de sus turnos, según `logs/` (spec 006)
    turnos_de_log: dict[tuple[str, str], list[list[LlamadaLeida]]] = field(default_factory=dict)

    # los `fundamentos.md` que dejó cada eslabón, en orden (spec 006)
    versiones_de_fundamentos: list[str] = field(default_factory=list)

    @property
    def faltan(self) -> list[int]:
        """Los eslabones de los que no hay acta que leer (pendientes o con el acta ilegible)."""
        return [e.numero for e in self.eslabones if e.acta is None]

    def eslabones_de(self, ceremonia: str) -> list[EslabonLeido]:
        """Los eslabones de una ceremonia que tienen acta, en orden."""
        return [e for e in self.eslabones if e.ceremonia == ceremonia and e.acta is not None]


def validar_id(id: str) -> str:
    if not _PATRON_ID.match(id):
        raise ErrorMedicion(f"'{id}' no es un id de cadena (AAAA-MM-DD_HH-MM-SS_cadena).")
    return id


def listar_cadenas(raiz: Path) -> list[str]:
    """Los ids de las carpetas de `actas/` que tienen formato de cadena."""
    carpeta = Path(raiz) / CARPETA_ACTAS
    if not carpeta.is_dir():
        return []
    return sorted(p.name for p in carpeta.iterdir() if p.is_dir() and _PATRON_ID.match(p.name))


def _completar_acta(acta: dict) -> dict:
    for campo, defecto in CAMPOS_POR_DEFECTO.items():
        acta.setdefault(campo, list(defecto) if isinstance(defecto, list) else defecto)
    for resultado in acta["resultados"]:
        for campo, defecto in CAMPOS_DE_RESULTADO.items():
            resultado.setdefault(campo, dict(defecto) if isinstance(defecto, dict) else defecto)
    return acta


def _leer_eslabon(carpeta: Path, datos: dict) -> EslabonLeido:
    corridas = list(datos.get("corridas") or [])
    acta = leer_acta(carpeta / corridas[-1] / "acta.json") if corridas else None
    return EslabonLeido(
        numero=datos["numero"],
        ceremonia=datos["ceremonia"],
        vuelta=datos.get("vuelta", 1),
        titulo=datos.get("titulo") or datos["ceremonia"],
        estado=datos["estado"],
        como_termino=datos.get("como_termino"),
        motivo=datos.get("motivo"),
        corridas=corridas,
        acta=_completar_acta(acta) if acta is not None else None,
    )


def _argumentos(texto: str) -> dict:
    try:
        datos = json.loads(texto)
    except ValueError:
        return {}
    return datos if isinstance(datos, dict) else {}


def _leer_logs(raiz: Path, corridas: set[str]) -> dict[tuple[str, str], list[list[LlamadaLeida]]]:
    """Los turnos de cada agente en esas corridas (contracts/metricas.md de la spec 006).

    Cada evento `recibido` de la conversación `<corrida>/<agente>` abre un turno; las consultas
    entre agentes usan otra conversación y no cuentan. Las líneas de continuación se ignoran.
    """
    turnos: dict[tuple[str, str], list[list[LlamadaLeida]]] = {}
    for ruta in sorted((Path(raiz) / CARPETA_LOGS).glob("*.log")):
        agente = ruta.stem
        try:
            texto = ruta.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for linea in texto.split("\n"):
            columnas = linea.split(" | ", 4)
            if len(columnas) != 5:
                continue
            _, corrida, conversacion, tipo, contenido = columnas
            if corrida not in corridas or conversacion != f"{corrida}/{agente}":
                continue
            propios = turnos.setdefault((corrida, agente), [])
            if tipo == "recibido":
                propios.append([])
            elif tipo == "herramienta" and propios:
                nombre, _, argumentos = contenido.strip().partition(" ")
                propios[-1].append(LlamadaLeida(nombre, _argumentos(argumentos)))
            elif tipo == "resultado" and propios and propios[-1]:
                if contenido.startswith("aceptado"):
                    propios[-1][-1].aceptada = True
    return turnos


def _leer_texto(ruta: Path) -> str | None:
    try:
        return ruta.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def leer_cadena(raiz: Path, id: str) -> CadenaLeida:
    """La cadena `actas/<id>/` con sus eslabones y sus actas. Levanta `ErrorMedicion`."""
    validar_id(id)
    carpeta = Path(raiz) / CARPETA_ACTAS / id
    if not carpeta.is_dir():
        disponibles = ", ".join(listar_cadenas(raiz)) or "ninguna"
        raise ErrorMedicion(f"No existe actas/{id}/. Cadenas disponibles: {disponibles}.")
    datos = leer_acta(carpeta / "cadena.json")
    if (
        datos is None
        or not isinstance(datos.get("eslabones"), list)
        or not isinstance(datos.get("estado"), str)
    ):
        raise ErrorMedicion(f"actas/{id}/ no tiene un cadena.json legible.")
    try:
        eslabones = [_leer_eslabon(carpeta, e) for e in datos["eslabones"]]
    except (KeyError, TypeError):
        raise ErrorMedicion(f"actas/{id}/ no tiene un cadena.json legible.") from None
    fundamentos = _leer_texto(carpeta / "fundamentos.md")
    versiones = [
        _leer_texto(carpeta / e.corridas[-1] / "fundamentos.md") for e in eslabones if e.corridas
    ]
    return CadenaLeida(
        id=id,
        carpeta=carpeta,
        estado=datos["estado"],
        datos=datos,
        eslabones=eslabones,
        fundamentos=fundamentos,
        versiones_de_fundamentos=[v for v in versiones if v is not None],
        turnos_de_log=_leer_logs(raiz, {c for e in eslabones for c in e.corridas}),
    )
