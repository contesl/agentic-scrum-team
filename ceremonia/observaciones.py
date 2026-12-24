"""Comprobaciones del resultado de una cadena (spec 009, Historia 2): funciones puras.

Miran el resultado, no la calidad: no leen títulos, descripciones ni decisiones de los agentes.
Cada comprobación devuelve las observaciones que encuentra (ninguna si todo cuadra).
"""

from collections.abc import Collection, Iterable, Mapping
from typing import Any

from tablero.configuracion import ACTOR_NO_AUTENTICADO

COMPROMETIDA = "Committed"
ACCION_CREAR_SPRINT = "crear_sprint"


def sprint_de_esta_cadena(
    sprint: Mapping[str, Any], historial_planning: Iterable[dict]
) -> list[str]:
    """1. El sprint figura como `crear_sprint` aceptado en el historial del Planning."""
    creado = any(
        e.get("accion") == ACCION_CREAR_SPRINT
        and e.get("resultado") == "aceptado"
        and e.get("elemento") == sprint["id"]
        for e in historial_planning
    )
    return [] if creado else [f"el sprint {sprint['id']} no lo creó esta cadena"]


def stories_de_las_features(sprint: Mapping[str, Any], features: Collection[str]) -> list[str]:
    """2. Cada story del sprint es de una Feature de la cadena (si trae su Feature)."""
    ajenas = [
        f"{s['id']} ({s['feature']})"
        for s in sprint.get("stories", [])
        if s.get("estado") != "Dropped" and s.get("feature") and s["feature"] not in features
    ]
    if not ajenas:
        return []
    return [f"stories del sprint de Features que no son de esta cadena: {', '.join(ajenas)}"]


def capacity_respetada(sprint: Mapping[str, Any]) -> list[str]:
    """3. Lo comprometido no pasa la capacity."""
    if sprint["comprometido"] <= sprint["capacity"]:
        return []
    return [
        f"se superó la capacity del sprint {sprint['id']}: comprometido {sprint['comprometido']} "
        f"de {sprint['capacity']}"
    ]


def hay_stories_comprometidas(sprint: Mapping[str, Any]) -> list[str]:
    """4. Hay al menos una story comprometida."""
    if any(s.get("estado") == COMPROMETIDA for s in sprint.get("stories", [])):
        return []
    return [f"el sprint {sprint['id']} no tiene ninguna story comprometida"]


def sin_rechazos_de_identidad(historiales: Mapping[str, Iterable[dict]]) -> list[str]:
    """5. Ninguna acción de la cadena fue rechazada por identidad (actor `no autenticado`)."""
    cantidad = sum(
        1
        for historial in historiales.values()
        for entrada in historial
        if entrada.get("agente") == ACTOR_NO_AUTENTICADO
    )
    if not cantidad:
        return []
    if cantidad == 1:
        texto = "1 acción de la cadena fue rechazada"
    else:
        texto = f"{cantidad} acciones de la cadena fueron rechazadas"
    return [f"{texto} por identidad ({ACTOR_NO_AUTENTICADO})"]


def comprobar_resultado(
    *,
    features: Collection[str],
    sprint: Mapping[str, Any] | None,
    historial_planning: Iterable[dict],
    historiales: Mapping[str, Iterable[dict]],
) -> list[str]:
    """Todas las observaciones del resultado, en el orden de las comprobaciones.

    `features`: ids de las Features de la cadena. `sprint`: lo que dice el tablero del sprint del
    Planning (`ver_sprint`), o None si la cadena no creó ninguno. `historiales`: el historial de
    cada corrida de la cadena, por id.
    """
    observaciones: list[str] = []
    if sprint is None:
        observaciones.append("la cadena no creó ningún sprint")
    else:
        observaciones += sprint_de_esta_cadena(sprint, historial_planning)
        observaciones += stories_de_las_features(sprint, features)
        observaciones += capacity_respetada(sprint)
        observaciones += hay_stories_comprometidas(sprint)
    return observaciones + sin_rechazos_de_identidad(historiales)
