"""Compuerta antes del Planning, capacity y sprint a crear (research R11, R12, R13).

Funciones puras sobre lo leído del tablero. El motor las usa; los números son del código, nunca de
lo que dicen los agentes.
"""

from dataclasses import dataclass
from datetime import date, timedelta

from ceremonia.acta import Compuerta
from ceremonia.contexto import criterios_faltantes


@dataclass(frozen=True)
class Parametros:
    """Parámetros de la cadena que usan el motor y el runner (contracts/cadena-yaml.md)."""

    max_stories_nuevas: int = 6  # por corrida de Story Writing
    integrantes_ejecucion: int = 4
    puntos_por_integrante: int = 8
    reserva: int = 25  # porcentaje, de 20 a 25
    duracion_sprint_dias: int = 14
    umbral_compuerta: int = 90  # cumplida si el porcentaje en Ready es MAYOR
    max_fallidos_seguidos: int = 6


def capacity(parametros: Parametros) -> int:
    """floor(integrantes × puntos por integrante × (100 − reserva) / 100)."""
    total = parametros.integrantes_ejecucion * parametros.puntos_por_integrante
    return total * (100 - parametros.reserva) // 100


def _numero(id: str) -> int:
    digitos = "".join(c for c in id if c.isdigit())
    return int(digitos) if digitos else 0


def evaluar_compuerta(stories: list[dict], umbral: int) -> Compuerta:
    """Candidatas (no Dropped), listas (Ready) y lo que falta de cada una.

    `stories` trae el DoR de cada una (como `ver_story`) para nombrar los criterios que faltan.
    """
    candidatas = [s for s in stories if s["estado"] != "Dropped"]
    listas = [s for s in candidatas if s["estado"] == "Ready"]
    porcentaje = len(listas) / len(candidatas) * 100 if candidatas else 0.0
    faltan = [
        {
            "story": s["id"],
            "titulo": s.get("titulo", ""),
            "estado": s["estado"],
            "criterios_faltantes": [c["criterio"] for c in criterios_faltantes(s)],
        }
        for s in sorted(
            (s for s in candidatas if s["estado"] != "Ready"),
            key=lambda s: (s.get("prioridad") or 0, _numero(s["id"])),
        )
    ]
    return Compuerta(
        candidatas=len(candidatas),
        listas=len(listas),
        porcentaje=porcentaje,
        umbral=umbral,
        cumplida=bool(candidatas) and porcentaje > umbral,
        faltan=faltan,
    )


def sprint_a_crear(sprints_existentes: list[dict], hoy: date, parametros: Parametros) -> dict:
    """Nombre, fechas y capacity del sprint que el SM tiene que crear (research R13)."""
    fin = hoy + timedelta(days=parametros.duracion_sprint_dias - 1)
    return {
        "nombre": f"Sprint {len(sprints_existentes) + 1}",
        "inicio": hoy.isoformat(),
        "fin": fin.isoformat(),
        "capacity": capacity(parametros),
    }
