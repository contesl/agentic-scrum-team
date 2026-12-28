"""Servidor MCP del tablero: herramientas delgadas sobre el servicio (research R1, R2, R4)."""

import os
import sys
from collections.abc import Callable, Mapping
from typing import Any

from mcp.server.mcpserver import Context, MCPServer
from mcp_types import CallToolResult, TextContent

from tablero import servicio
from tablero.almacen import Almacen
from tablero.almacen_sqlite import AlmacenSqlite
from tablero.claves import leer_claves
from tablero.configuracion import (
    ACTOR_NO_AUTENTICADO,
    Identidad,
    cargar_equipo,
    cargar_sistema,
    resolver_identidad,
    validar_ceremonia,
)

INSTRUCCIONES = (
    "Tablero del equipo Scrum. Acá viven las Features, las user stories, el Definition of Ready, "
    "los riesgos, dependencias y action items, los sprints y el historial de cambios. "
    "El tablero hace cumplir las reglas del proceso: si un pedido no está permitido para tu rol "
    "o le falta algo, lo rechaza con un mensaje que explica por qué."
)


def _encabezado(encabezados: Mapping[str, str], nombre: str) -> str | None:
    return next(
        (valor for clave, valor in encabezados.items() if clave.lower() == nombre.lower()), None
    )


def contexto(
    ctx: Context,
    almacen: Almacen,
    equipo: Mapping[str, Identidad],
    claves: Mapping[str, str],
    accion: str,
    pedido: dict,
) -> tuple[Identidad, str | None]:
    """Identidad (clave) y ceremonia (X-Ceremonia) del pedido; si no sirven, Rechazo.

    El rechazo de identidad se registra con el actor neutro y el nombre declarado en el motivo;
    nunca la clave recibida.
    """
    encabezados = ctx.headers or {}
    identidad = resolver_identidad(encabezados, equipo, claves)
    ceremonia = _encabezado(encabezados, "X-Ceremonia")
    if isinstance(identidad, str):
        declarado = (_encabezado(encabezados, "X-Agente") or "").strip()
        detalle = f"decía ser '{declarado}'" if declarado else "no dijo quién era"
        servicio.registrar_rechazo(
            almacen,
            ACTOR_NO_AUTENTICADO,
            "",
            ceremonia,
            accion,
            pedido,
            f"{identidad} ({detalle})",
            regla="no_autenticado",
        )
        raise servicio.Rechazo(identidad, "no_autenticado")
    motivo = validar_ceremonia(ceremonia)
    if motivo is not None:
        servicio.registrar_rechazo(
            almacen,
            identidad.agente,
            identidad.rol,
            ceremonia,
            accion,
            pedido,
            motivo,
            regla="ceremonia_invalida",
        )
        raise servicio.Rechazo(motivo, "ceremonia_invalida")
    return identidad, ceremonia


def error(mensaje: str) -> CallToolResult:
    """Resultado con isError: true y el mensaje tal cual.

    No se usa ToolError porque el SDK le antepone "Error executing tool <nombre>:" en inglés.
    """
    return CallToolResult(content=[TextContent(type="text", text=mensaje)], is_error=True)


def llamar(
    ctx: Context,
    almacen: Almacen,
    equipo: Mapping[str, Identidad],
    claves: Mapping[str, str],
    accion: str,
    funcion: Callable[..., Any],
    respuesta: Callable[[Any], dict[str, Any]],
    **params: Any,
) -> Any:
    """Resuelve identidad y ceremonia, llama al servicio y arma la respuesta o el error."""
    try:
        identidad, ceremonia = contexto(ctx, almacen, equipo, claves, accion, params)
        datos = funcion(almacen, identidad, ceremonia, **params)
    except servicio.Rechazo as rechazo:
        return error(str(rechazo))
    return respuesta(datos)


def _cantidad(cantidad: int, singular: str, plural: str) -> str:
    return (
        f"Hay 1 {singular} en el tablero."
        if cantidad == 1
        else f"Hay {cantidad} {plural} en el tablero."
    )


def _encontradas(cantidad: int, *filtros: str | None) -> str:
    if not any(filtro is not None for filtro in filtros):
        return _cantidad(cantidad, "story", "stories")
    if cantidad == 1:
        return "Hay 1 story que cumple los filtros."
    return f"Hay {cantidad} stories que cumplen los filtros."


def crear_servidor(
    almacen: Almacen, equipo: Mapping[str, Identidad], claves: Mapping[str, str]
) -> MCPServer:
    """`claves` es obligatorio: no hay forma de levantar el tablero sin comprobar identidades."""
    servidor = MCPServer("tablero", instructions=INSTRUCCIONES)

    def atender(ctx, accion, funcion, respuesta, **params):
        return llamar(ctx, almacen, equipo, claves, accion, funcion, respuesta, **params)

    # Forma de respuesta de toda lectura: {"mensaje": ..., "<datos>": ...}, nunca una lista suelta.

    @servidor.tool(description="Lista las Features del tablero. La usan todos los roles.")
    def listar_features(ctx: Context) -> dict[str, Any]:
        return atender(
            ctx,
            "listar_features",
            servicio.listar_features,
            lambda features: {
                "mensaje": _cantidad(len(features), "Feature", "Features"),
                "features": features,
            },
        )

    @servidor.tool(
        description=(
            "Muestra una Feature del tablero (título, descripción y prioridad) por su id, "
            "por ejemplo F-1. La usan todos los roles."
        )
    )
    def ver_feature(feature: str, ctx: Context) -> dict[str, Any]:
        return atender(
            ctx,
            "ver_feature",
            servicio.ver_feature,
            lambda datos: {"mensaje": f"Feature {datos['id']}.", "feature": datos},
            feature=feature,
        )

    # --- Stories ---

    @servidor.tool(
        description=(
            "Crea una user story en Draft vinculada a una Feature. Solo la usa el PO. "
            "Título, descripción y criterios de aceptación son obligatorios; tipo puede ser "
            "Business o Enabler."
        )
    )
    def crear_story(
        feature: str,
        titulo: str,
        descripcion: str,
        criterios_aceptacion: str,
        ctx: Context,
        tipo: str | None = None,
        informacion_sensible: bool = False,
    ) -> dict[str, Any]:
        return atender(
            ctx,
            "crear_story",
            servicio.crear_story,
            lambda story: {"mensaje": f"Story {story['id']} creada en Draft.", "story": story},
            feature=feature,
            titulo=titulo,
            descripcion=descripcion,
            criterios_aceptacion=criterios_aceptacion,
            tipo=tipo,
            informacion_sensible=informacion_sensible,
        )

    @servidor.tool(
        description=(
            "Lista las user stories del tablero. Filtros opcionales por estado, Feature (F-n) y "
            "sprint (S-n); si se combinan, devuelve las que cumplen todos. Ordena por prioridad "
            "(1 primero) y luego por id. Sin filtro de estado incluye todas, también las Dropped "
            "y Done. La usan todos los roles."
        )
    )
    def listar_stories(
        ctx: Context,
        estado: str | None = None,
        feature: str | None = None,
        sprint: str | None = None,
    ) -> dict[str, Any]:
        return atender(
            ctx,
            "listar_stories",
            servicio.listar_stories,
            lambda stories: {
                "mensaje": _encontradas(len(stories), estado, feature, sprint),
                "stories": stories,
            },
            estado=estado,
            feature=feature,
            sprint=sprint,
        )

    @servidor.tool(
        description=(
            "Muestra una user story por su id (US-n): todos sus campos, el resultado del DoR "
            "por criterio, sus riesgos, dependencias y action items, y su historial. "
            "La usan todos los roles."
        )
    )
    def ver_story(story: str, ctx: Context) -> dict[str, Any]:
        return atender(
            ctx,
            "ver_story",
            servicio.ver_story,
            lambda datos: {"mensaje": f"Story {datos['id']} en {datos['estado']}.", "story": datos},
            story=story,
        )

    @servidor.tool(
        description=(
            "Muestra cuántas user stories hay en cada estado del tablero y el total. "
            "La usan todos los roles."
        )
    )
    def ver_resumen(ctx: Context) -> dict[str, Any]:
        return atender(
            ctx,
            "ver_resumen",
            servicio.ver_resumen,
            lambda datos: {
                "mensaje": _cantidad(datos["total"], "story", "stories"),
                **datos,
            },
        )

    @servidor.tool(
        description=(
            "Muestra cuántas entradas tiene el historial, el hash de la última entrada y el "
            "origen de la cadena de hashes que protege el historial. La usan todos los roles."
        )
    )
    def ver_integridad(ctx: Context) -> dict[str, Any]:
        return atender(
            ctx,
            "ver_integridad",
            servicio.ver_integridad,
            lambda datos: {
                "mensaje": f"El historial tiene {datos['entradas']} entradas.",
                **datos,
            },
        )

    @servidor.tool(
        description=(
            "Mueve una user story (US-n) a otro estado. Solo se permiten estas transiciones: "
            "Draft → Prioritized (PO); Prioritized → Refining (PO); Refining → Ready"
            " (SM, TA, QE o Dev; con los 10 criterios del DoR cumplidos y story "
            "points); Ready → Committed (TA, QE o Dev; con story points y "
            "sprint); Refining → Committed (TA, QE o Dev; excepción DoR: con "
            "motivo_excepcion_dor, story points y sprint); Committed → Building (Dev); "
            "Building → To Test (Dev); To Test → Testing "
            "(QE); Testing → Verified o → Building si falló (QE); Verified → "
            "Done (PO); cualquier estado salvo Done → Dropped (PO). Done y Dropped son "
            "finales. motivo_excepcion_dor solo se usa en la excepción DoR."
        )
    )
    def cambiar_estado(
        story: str, estado: str, ctx: Context, motivo_excepcion_dor: str | None = None
    ) -> dict[str, Any]:
        return atender(
            ctx,
            "cambiar_estado",
            servicio.cambiar_estado,
            lambda resultado: resultado,
            story=story,
            estado=estado,
            motivo_excepcion_dor=motivo_excepcion_dor,
        )

    # --- Campos de la story (US5): devuelven {"mensaje", "story"} o {"mensaje", "dor"} ---

    def tal_cual(resultado):
        return resultado

    @servidor.tool(
        description=(
            "Cambia campos de una user story (US-n). Solo la usa el PO. Indicá al menos uno: "
            "titulo, descripcion, criterios_aceptacion, tipo (Business o Enabler), "
            "informacion_sensible (true/false), prioridad (1 Critical a 5 Very Low). Si un valor "
            "no es válido no se cambia ninguno. En Ready, cambiar descripción o "
            "criterios la vuelve a Refining y borra su DoR; desde Committed esos dos ya "
            "no se pueden cambiar."
        )
    )
    def editar_story(
        story: str,
        ctx: Context,
        titulo: str | None = None,
        descripcion: str | None = None,
        criterios_aceptacion: str | None = None,
        tipo: str | None = None,
        informacion_sensible: bool | None = None,
        prioridad: int | None = None,
    ) -> dict[str, Any]:
        return atender(
            ctx,
            "editar_story",
            servicio.editar_story,
            tal_cual,
            story=story,
            titulo=titulo,
            descripcion=descripcion,
            criterios_aceptacion=criterios_aceptacion,
            tipo=tipo,
            informacion_sensible=informacion_sensible,
            prioridad=prioridad,
        )

    @servidor.tool(
        description=(
            "Registra la estimación de una user story: story_points (1, 2, 3, 5, 8, 13 o 21) y/o "
            "riesgo (1 High, 2 Medium, 3 Low). La usan el TA, el QE y los Dev. Desde Committed "
            "los story points quedan fijos."
        )
    )
    def estimar_story(
        story: str,
        ctx: Context,
        story_points: int | None = None,
        riesgo: int | None = None,
    ) -> dict[str, Any]:
        return atender(
            ctx,
            "estimar_story",
            servicio.estimar_story,
            tal_cual,
            story=story,
            story_points=story_points,
            riesgo=riesgo,
        )

    @servidor.tool(
        description=(
            "Registra el resultado de un criterio del Definition of Ready (1 a 10) de una user "
            "story: cumplido o no y el motivo (obligatorio siempre). Reemplaza el resultado "
            "anterior del criterio. Criterios 5 y 8: los registra el QE; 7: el TA; 10: el SM; "
            "1 a 4, 6 y 9: el SM, el TA, el QE o los Dev."
        )
    )
    def registrar_dor(
        story: str, criterio: int, cumplido: bool, motivo: str, ctx: Context
    ) -> dict[str, Any]:
        return atender(
            ctx,
            "registrar_dor",
            servicio.registrar_dor,
            tal_cual,
            story=story,
            criterio=criterio,
            cumplido=cumplido,
            motivo=motivo,
        )

    @servidor.tool(
        description=(
            "Pone una user story en un sprint existente (S-n), o la pasa a otro sprint. La usan "
            "el SM, el TA, el QE y los Dev."
        )
    )
    def asignar_sprint(story: str, sprint: str, ctx: Context) -> dict[str, Any]:
        return atender(
            ctx, "asignar_sprint", servicio.asignar_sprint, tal_cual, story=story, sprint=sprint
        )

    @servidor.tool(
        description=(
            "Deja una user story sin sprint. No se puede desde Committed en adelante. La usan "
            "el SM, el TA, el QE y los Dev."
        )
    )
    def quitar_sprint(story: str, ctx: Context) -> dict[str, Any]:
        return atender(ctx, "quitar_sprint", servicio.quitar_sprint, tal_cual, story=story)

    @servidor.tool(
        description=(
            "Te asigna una user story a vos (el agente que la pide). Solo si no la tiene otro. "
            "La usan el TA, el QE y los Dev."
        )
    )
    def tomar_story(story: str, ctx: Context) -> dict[str, Any]:
        return atender(ctx, "tomar_story", servicio.tomar_story, tal_cual, story=story)

    @servidor.tool(
        description=(
            "Deja sin asignar una user story que tenés asignada vos. La usan el TA, el QE y "
            "los Dev."
        )
    )
    def soltar_story(story: str, ctx: Context) -> dict[str, Any]:
        return atender(ctx, "soltar_story", servicio.soltar_story, tal_cual, story=story)

    @servidor.tool(
        description=(
            "Marca una user story como bloqueada (bloqueada=true, con motivo obligatorio) o la "
            "desbloquea (bloqueada=false). La usan el SM, el TA, el QE y los Dev."
        )
    )
    def marcar_bloqueo(
        story: str, bloqueada: bool, ctx: Context, motivo: str | None = None
    ) -> dict[str, Any]:
        return atender(
            ctx,
            "marcar_bloqueo",
            servicio.marcar_bloqueo,
            tal_cual,
            story=story,
            bloqueada=bloqueada,
            motivo=motivo,
        )

    # --- Registros: riesgos, dependencias y action items (US7) ---

    @servidor.tool(
        description=(
            "Crea un registro abierto vinculado a una user story: tipo (riesgo, dependencia o "
            "action item), descripción y responsable (un rol: PO, SM, TA, QE, Dev, o el id de un "
            "agente del equipo). La usan todos los roles."
        )
    )
    def crear_registro(
        story: str, tipo: str, descripcion: str, responsable: str, ctx: Context
    ) -> dict[str, Any]:
        def crear(almacen, identidad, ceremonia, **params):
            return servicio.crear_registro(
                almacen, identidad, ceremonia, ids_agentes=set(equipo), **params
            )

        return atender(
            ctx,
            "crear_registro",
            crear,
            tal_cual,
            story=story,
            tipo=tipo,
            descripcion=descripcion,
            responsable=responsable,
        )

    @servidor.tool(
        description="Cierra un riesgo, dependencia o action item (R-n). La usan todos los roles."
    )
    def cerrar_registro(registro: str, ctx: Context) -> dict[str, Any]:
        return atender(
            ctx, "cerrar_registro", servicio.cerrar_registro, tal_cual, registro=registro
        )

    # --- Ceremonia en curso (spec 013) ---

    @servidor.tool(
        description=(
            "Registra qué ceremonia está en curso, o ninguna si es null. La usa solo el programa "
            "que facilita las ceremonias, con la credencial del SM: no es una herramienta de los "
            "agentes y ningún rol la tiene. Mientras hay una ceremonia en curso, el tablero solo "
            "acepta escrituras que declaran esa ceremonia, y ninguna durante una retrospectiva."
        )
    )
    def registrar_ceremonia(ceremonia: str | None, ctx: Context) -> dict[str, Any]:
        return atender(
            ctx, "registrar_ceremonia", servicio.registrar_ceremonia, tal_cual, ceremonia=ceremonia
        )

    # --- Sprints (US8) ---

    @servidor.tool(
        description=(
            "Crea un sprint: nombre, inicio y fin (AAAA-MM-DD), capacity en story points (entero "
            "mayor que 0) y Sprint Goal opcional. Solo la usa el SM."
        )
    )
    def crear_sprint(
        nombre: str,
        inicio: str,
        fin: str,
        capacity: int,
        ctx: Context,
        sprint_goal: str | None = None,
    ) -> dict[str, Any]:
        return atender(
            ctx,
            "crear_sprint",
            servicio.crear_sprint,
            lambda sprint: {"mensaje": f"Sprint {sprint['id']} creado.", "sprint": sprint},
            nombre=nombre,
            inicio=inicio,
            fin=fin,
            capacity=capacity,
            sprint_goal=sprint_goal,
        )

    @servidor.tool(
        description=(
            "Cambia la capacity y/o el Sprint Goal de un sprint (S-n); un Sprint Goal vacío lo "
            "borra. Solo la usa el SM."
        )
    )
    def editar_sprint(
        sprint: str,
        ctx: Context,
        capacity: int | None = None,
        sprint_goal: str | None = None,
    ) -> dict[str, Any]:
        return atender(
            ctx,
            "editar_sprint",
            servicio.editar_sprint,
            lambda datos: {"mensaje": f"Sprint {datos['id']} actualizado.", "sprint": datos},
            sprint=sprint,
            capacity=capacity,
            sprint_goal=sprint_goal,
        )

    @servidor.tool(description="Lista los sprints del tablero. La usan todos los roles.")
    def listar_sprints(ctx: Context) -> dict[str, Any]:
        return atender(
            ctx,
            "listar_sprints",
            servicio.listar_sprints,
            lambda sprints: {
                "mensaje": _cantidad(len(sprints), "sprint", "sprints"),
                "sprints": sprints,
            },
        )

    @servidor.tool(
        description=(
            "Muestra un sprint (S-n) con sus stories, lo comprometido (suma de story points), la "
            "capacity y lo disponible (puede ser negativo). La usan todos los roles."
        )
    )
    def ver_sprint(sprint: str, ctx: Context) -> dict[str, Any]:
        return atender(
            ctx,
            "ver_sprint",
            servicio.ver_sprint,
            lambda datos: {
                "mensaje": (
                    f"Sprint {datos['id']}: {datos['comprometido']} de {datos['capacity']} "
                    "story points comprometidos."
                ),
                "sprint": datos,
            },
            sprint=sprint,
        )

    # --- Historial (US6) ---

    @servidor.tool(
        description=(
            "Muestra el historial del tablero en orden: cambios aceptados y pedidos rechazados, "
            "con agente, rol, momento y ceremonia. Filtros opcionales: story (US-n) y ceremonia "
            "(AAAA-MM-DD_HH-MM-SS_<ceremonia>). La usan todos los roles."
        )
    )
    def ver_historial(
        ctx: Context, story: str | None = None, ceremonia: str | None = None
    ) -> dict[str, Any]:
        return atender(
            ctx,
            "ver_historial",
            servicio.ver_historial,
            lambda entradas: {
                "mensaje": (
                    "Hay 1 entrada en el historial."
                    if len(entradas) == 1
                    else f"Hay {len(entradas)} entradas en el historial."
                ),
                "historial": entradas,
            },
            story=story,
            ceremonia=ceremonia,
        )

    return servidor


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sistema = cargar_sistema("config/sistema.yaml")["tablero"]
    equipo = cargar_equipo("config/equipo.yaml")
    try:
        claves = leer_claves(os.environ, equipo)
    except ValueError as problema:
        print(f"El tablero no arranca: {problema}", file=sys.stderr, flush=True)
        raise SystemExit(1) from None
    almacen = AlmacenSqlite(sistema["base_datos"])
    servidor = crear_servidor(almacen, equipo, claves)
    print(f"Tablero escuchando en http://{sistema['host']}:{sistema['puerto']}/mcp", flush=True)
    servidor.run("streamable-http", host=sistema["host"], port=sistema["puerto"])


if __name__ == "__main__":
    main()
