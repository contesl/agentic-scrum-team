"""Motor de ceremonias: recorre la agenda, da los turnos y aplica el timebox (R5, R6, R9, R10).

Es determinístico y no hace red: recibe `hablar(agente, texto)` y el lector del tablero. No
escribe en el tablero: los cambios los hacen los agentes con sus herramientas.
"""

import asyncio
import contextlib
import inspect
import re
from collections import Counter
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import asdict, dataclass
from datetime import date
from typing import Any

from agente.cliente_a2a import ErrorConsulta
from ceremonia.acta import (
    COMPLETA,
    COMPLETO,
    FALLA,
    HABLO,
    INTERRUMPIDA,
    LIMITE_CEREMONIA,
    LIMITE_PASO,
    LIMITE_STORY,
    NO_EJECUTADO,
    PASO,
    REGISTRO,
    SIN_APORTES,
    SIN_CANDIDATAS,
    SIN_RESPUESTA,
    TIMEBOX,
    Cierre,
    Corrida,
    Estimacion,
    RechazoMotor,
    RegistroPaso,
    ResultadoStory,
    SprintPlanning,
    Turno,
    ahora,
    texto_compuerta,
)
from ceremonia.agenda import (
    DISCUSION,
    DOCUMENTO,
    EXPOSICION,
    POR_STORY,
    PROPUESTAS,
    PULL,
    RONDA,
    Agenda,
    Paso,
    para_vuelta,
)
from ceremonia.compuerta import Parametros, evaluar_compuerta, sprint_a_crear
from ceremonia.contexto import DatosContexto, armar_contexto
from ceremonia.retrospectiva import Revision, leer_propuestas
from tablero.configuracion import Identidad
from tablero.reglas import CRITERIOS_DOR, STORY_POINTS

_PATRON_PASO = re.compile(r"^\s*paso\s*\.?\s*$", re.IGNORECASE)
_PATRON_STORY = re.compile(r"^US-\d+$")
_PATRON_DROPPED = re.compile(
    r"^\s*(US-\d+)\s*:\s*Dropped\s*[—–-]\s*(.+)$", re.IGNORECASE | re.MULTILINE
)
_PATRON_TOMO = re.compile(r"^\s*Tomo\s*:\s*(US-\d+)\b(.*)$", re.IGNORECASE | re.MULTILINE)
_PATRON_EXCEPCION = re.compile(r"excepci[oó]n\s*DoR\s*:\s*(.*)$", re.IGNORECASE)
_PATRON_ESTIMACION = re.compile(r"^\s*estimaci[oó]n\s*:\s*(\d+)", re.IGNORECASE | re.MULTILINE)
INSTRUCCION_PULL = (
    'Respondé con una línea "Tomo: US-n" para tomar una story en Ready que '
    'entre en lo que queda de capacity, o "Tomo: US-n — excepción DoR: <motivo>" para una en '
    "Refining con story points, si el equipo decide incluirla igual. No la asignes vos: "
    "el sistema te pide registrarla.\nSi no tomás ninguna, respondé exactamente: Paso."
)
SIN_SPRINT = "no se creó el sprint"
PULL_SIN_SPRINT = "el pull no se ejecutó porque no se creó el sprint"
SIN_GOAL = "el sprint no tiene sprint goal"
INSTRUCCION_PASAR = "Si no tenés nada que agregar, respondé exactamente: Paso."
INSTRUCCION_CIERRE = (
    'Resumí en dos secciones, "Decisiones" y "Pendiente", lo que pasó en la ceremonia. '
    "No cambies el tablero."
)
INSTRUCCION_PROPUESTAS = (
    "Respondé con un bloque por propuesta, como máximo {maximo}:\n"
    "\n"
    "Propuesta:\n"
    "Problema: <qué se vio>\n"
    "Evidencia principal: <un solo código del detalle, por ejemplo M4b·par2: la señal que sostiene "
    "el problema y que es de la ceremonia o del rol del archivo>\n"
    "Evidencia: <de apoyo: E3, M2, O1 — una o más, separadas por coma>\n"
    "Cambio: <qué texto se agregaría o cambiaría>\n"
    'Archivo: <ruta de la lista "Archivos que se pueden proponer cambiar">\n'
    "Sección: <título de la sección o nombre del paso de la agenda>\n"
    "Dueño: <sm | po | ta | qe | dev>\n"
    "\n"
    "Una propuesta que no cita nada de la cadena queda marcada sin evidencia, y una cuya evidencia "
    "principal no es de la ceremonia o del rol del archivo, «evidencia no coincide». No cambies el "
    "tablero: las propuestas las decide la persona.\n"
    "Si no hay ninguna mejora que proponer, respondé exactamente: Paso."
)
MOTIVO_CANCELADA = "se canceló la ceremonia"
MOTIVO_SIN_MODELO = "el modelo dejó de responder (posible límite de uso del proveedor)"

Hablar = Callable[[str, str], Awaitable[str]]


async def _sin_lista(*_) -> list[dict]:
    return []


async def _sin_datos(*_) -> dict:
    return {}


FUNDAMENTOS = "fundamentos.md"


async def _sin_efecto(_ceremonia: str | None) -> None:
    return None


class ErrorDeRegistro(Exception):
    """El tablero no registró la ceremonia en curso: sin eso no se sigue (spec 013)."""


MOTIVO_SIN_REGISTRO = (
    "no se pudo registrar la ceremonia en curso en el tablero, y sin ese registro la ceremonia no "
    "arranca (no se sigue sin la protección del tablero)"
)


async def _registrar(tablero: "Tablero", ceremonia: str) -> None:
    """Registra la ceremonia en curso en el tablero. Si no se puede, levanta `ErrorDeRegistro`."""
    registrar = getattr(tablero, "registrar_ceremonia", None)
    if registrar is None:  # un lector del tablero sin registro (los de las pruebas del motor)
        return
    try:
        await registrar(ceremonia)
    except Exception as error:
        raise ErrorDeRegistro(f"{MOTIVO_SIN_REGISTRO}: {error}") from error


async def _cerrar_registro(tablero: "Tablero") -> None:
    """Le avisa al tablero que ya no hay ceremonia en curso. Si no se puede, la ceremonia ya
    terminó: queda sin cerrar hasta que el SM arranque de nuevo o la persona la cierre."""
    try:
        registrar = getattr(tablero, "registrar_ceremonia", None)
        if registrar is not None:
            await registrar(None)
    except Exception:
        pass


@dataclass(frozen=True)
class Tablero:
    """Lecturas del tablero que usa el motor. Todas async.

    Las lecturas de la spec 004 tienen valor por defecto (devuelven vacío), así los `Tablero(...)`
    de la spec 003 siguen armándose.
    """

    listar_stories: Callable[[str], Awaitable[list[dict]]]
    ver_story: Callable[[str], Awaitable[dict]]
    ver_historial: Callable[[], Awaitable[list[dict]]]
    listar_features: Callable[[], Awaitable[list[dict]]] = _sin_lista
    ver_feature: Callable[[str], Awaitable[dict]] = _sin_datos
    listar_todas: Callable[[], Awaitable[list[dict]]] = _sin_lista  # stories, sin filtro
    ver_resumen: Callable[[], Awaitable[dict]] = _sin_datos  # {estado: cantidad}
    listar_sprints: Callable[[], Awaitable[list[dict]]] = _sin_lista
    ver_sprint: Callable[[str], Awaitable[dict]] = _sin_datos
    # Spec 009: cantidad de entradas del historial, última con hash y origen de la cadena de hashes.
    ver_integridad: Callable[[], Awaitable[dict]] = _sin_datos
    # Spec 009: el historial de otra corrida, por su id (el de `ver_historial` es el de la propia).
    ver_historial_de: Callable[[str], Awaitable[list[dict]]] = _sin_lista
    # Spec 013: le avisa al tablero qué ceremonia está en curso (None: ninguna). Lo llama el
    # motor, no un agente.
    registrar_ceremonia: Callable[[str | None], Awaitable[None]] = _sin_efecto


class _Corte(Exception):
    """Se alcanzó un límite de la story o de la ceremonia."""

    def __init__(self, termino: str):
        super().__init__(termino)
        self.termino = termino


class _Interrumpida(Exception):
    """El proveedor dejó de responder: se corta la ceremonia (research R10)."""

    def __init__(self, motivo: str):
        super().__init__(motivo)
        self.motivo = motivo


def es_paso(texto: str) -> bool:
    return bool(_PATRON_PASO.match(texto))


def leer_estimacion(texto: str) -> int | None:
    """El valor de la línea "Estimación: <n>", si está en la escala del tablero."""
    encontrado = _PATRON_ESTIMACION.search(texto)
    if encontrado is None or int(encontrado.group(1)) not in STORY_POINTS:
        return None
    return int(encontrado.group(1))


def leer_toma(texto: str) -> tuple[str, str | None, str] | None:
    """La primera línea "Tomo: US-n" de la respuesta: (story, motivo de la excepción, línea)."""
    encontrada = _PATRON_TOMO.search(texto)
    if encontrada is None:
        return None
    excepcion = _PATRON_EXCEPCION.search(encontrada.group(2))
    motivo = excepcion.group(1).strip() if excepcion else None
    return encontrada.group(1).upper(), motivo, encontrada.group(0).strip()


def diverge(valores) -> bool:
    """Más de dos posiciones de distancia en la escala entre la menor y la mayor (R8)."""
    posiciones = [STORY_POINTS.index(v) for v in valores if v is not None]
    return len(posiciones) >= 2 and max(posiciones) - min(posiciones) > 2


def abre_segunda_ronda(valores, desde: int) -> bool:
    """Si la menor y la mayor distan `desde` posiciones o más en la escala (spec 005, R6)."""
    posiciones = [STORY_POINTS.index(v) for v in valores if v is not None]
    return len(posiciones) >= 2 and max(posiciones) - min(posiciones) >= desde


def valor_final(validos: list[int]) -> int | None:
    """El más votado; ante empate, el mayor."""
    if not validos:
        return None
    votos = Counter(validos)
    return max(votos, key=lambda valor: (votos[valor], valor))


def _numero_story(id: str) -> int:
    digitos = re.sub(r"\D", "", id)
    return int(digitos) if digitos else 0


def limites_efectivos(
    agenda: Agenda, stories: int | None = None, max_fallidos_seguidos: int | None = None
) -> dict[str, Any]:
    """Límites de la corrida. `stories` (del comando) solo puede achicar `max_stories`.

    `max_fallidos_seguidos` (solo en una cadena) corta la ceremonia si el modelo deja de responder.
    """
    max_stories = agenda.max_stories
    if stories is not None and max_stories is not None:
        max_stories = min(max_stories, stories)
    limites: dict[str, Any] = {"max_turnos": agenda.max_turnos, "max_stories": max_stories}
    pasos: dict[str, dict] = {}
    for paso in agenda.pasos:
        if paso.tipo == POR_STORY:
            limites["por_story_max_turnos"] = paso.max_turnos
        for interno in (paso, *paso.pasos):
            if interno.tipo == DISCUSION:
                pasos[interno.nombre] = {"max_vueltas": interno.max_vueltas}
    limites["pasos"] = pasos
    limites["segunda_ronda_desde"] = agenda.segunda_ronda_desde
    if max_fallidos_seguidos is not None:
        limites["max_fallidos_seguidos"] = max_fallidos_seguidos
    return limites


def _resultado_story(datos: dict) -> ResultadoStory:
    dor = {
        int(r["criterio"]): {
            "cumplido": bool(r["cumplido"]),
            "motivo": r.get("motivo"),
            "registrado_por": r.get("agente"),
        }
        for r in datos.get("dor") or []
    }
    return ResultadoStory(
        story=datos["id"],
        titulo=datos.get("titulo") or "",
        estado_final=datos.get("estado") or "",
        story_points=datos.get("story_points"),
        dor=dict(sorted(dor.items())),
        criterios_faltantes=[c for c in CRITERIOS_DOR if not dor.get(c, {}).get("cumplido")],
        prioridad=datos.get("prioridad"),
    )


async def ejecutar(
    agenda: Agenda,
    corrida: Corrida,
    hablar: Hablar,
    tablero: Tablero,
    equipo: Mapping[str, Identidad],
    al_cambiar: Callable[[Corrida], None] = lambda _: None,
    puede_estimar: tuple[str, ...] = (),
    *,
    datos_contexto: Callable[[], Awaitable[DatosContexto]] | None = None,
    limite_contexto: int = 8000,
    al_documento: Callable[[str, str], Any] | None = None,
    parametros: Parametros | None = None,
    puede_crear: tuple[str, ...] = (),
    revision: Revision | None = None,
) -> None:
    """Ejecuta la ceremonia completa sobre `corrida`, que queda con el resultado.

    `puede_estimar`: agentes con `estimar_story`; el primero de una ronda de estimación registra
    el valor final. `datos_contexto` lee lo que necesitan los bloques de contexto de la agenda
    (spec 004); `limite_contexto` es el máximo de caracteres del contexto de un turno;
    `al_documento(archivo, texto)` guarda el documento de un paso `documento`. `parametros` son
    los de la cadena (máximo de stories nuevas, compuerta, capacity) y `puede_crear` los agentes
    con `crear_story`, a los que se les aplica el máximo de stories nuevas de la agenda.
    `revision` trae los textos de la retrospectiva (spec 010).

    Si se cancela (el motivo viaja como mensaje de la cancelación) o falla, la corrida termina
    como interrumpida, con lo hecho hasta ese momento, y la cancelación se vuelve a levantar.
    """
    motor = _Motor(
        agenda,
        corrida,
        hablar,
        tablero,
        equipo,
        al_cambiar,
        puede_estimar,
        datos_contexto,
        limite_contexto,
        al_documento,
        parametros or Parametros(),
        puede_crear,
        revision,
    )
    try:
        await _registrar(tablero, corrida.id)
        await motor.recorrer()
    except asyncio.CancelledError as cancelacion:
        corrida.como_termino = INTERRUMPIDA
        corrida.motivo = str(cancelacion.args[0]) if cancelacion.args else MOTIVO_CANCELADA
        raise
    except ErrorDeRegistro as error:
        corrida.como_termino = INTERRUMPIDA
        corrida.motivo = str(error)
    except Exception as error:
        corrida.como_termino = INTERRUMPIDA
        corrida.motivo = f"error inesperado: {error}"
    finally:
        await motor.terminar()
        await _cerrar_registro(tablero)


class _Motor:
    """Estado de una corrida en curso. Uso interno de `ejecutar`."""

    def __init__(
        self,
        agenda,
        corrida,
        hablar,
        tablero,
        equipo,
        al_cambiar,
        puede_estimar,
        datos_contexto,
        limite_contexto,
        al_documento,
        parametros,
        puede_crear,
        revision=None,
    ):
        self.revision: Revision | None = revision
        self.fallidos_seguidos = 0
        self.sprint_id: str | None = None  # el sprint que creó esta corrida
        self.pull_sin_sprint = False
        self.parametros: Parametros = parametros
        self.puede_crear: tuple[str, ...] = puede_crear
        self.al_documento = al_documento
        self.fundamentos: str | None = None  # escritos por esta ceremonia
        self.agenda: Agenda = para_vuelta(agenda, corrida.vuelta)
        self.datos_contexto = datos_contexto
        self.limite_contexto: int = limite_contexto
        self.datos: DatosContexto | None = None
        self.hablaron: set[str] = set()  # agentes que ya tuvieron un turno en la corrida
        self.corrida: Corrida = corrida
        self.hablar: Hablar = hablar
        self.tablero: Tablero = tablero
        self.equipo: Mapping[str, Identidad] = equipo
        self.al_cambiar = al_cambiar
        self.puede_estimar: tuple[str, ...] = puede_estimar
        self.story: dict | None = None
        self.usados_story = 0
        self.max_story: int | None = None
        self.tratadas: list[str] = []
        self.reservados = 0  # turnos de los pasos `documento` finales, como el del cierre

    # --- recorrido ---

    async def recorrer(self) -> None:
        if self.hay_propuestas():
            self.corrida.propuestas = []
        if self.revision is not None:
            self.corrida.faltantes_revision = list(self.revision.faltantes)
        if self.agenda.criterio_entrada.features:
            hay_entrada = bool(await self.tablero.listar_features())
            self.corrida.candidatas = []
        else:
            hay_entrada = bool(await self.candidatas())
        if not hay_entrada:
            self.corrida.como_termino = SIN_CANDIDATAS
            return
        await self.preparar_planning()
        self.al_cambiar(self.corrida)
        *pasos, cierre = self.agenda.pasos
        # Los pasos `documento` pegados al cierre se reservan: el timebox no los corta.
        corte_en = len(pasos)
        while corte_en and pasos[corte_en - 1].tipo == DOCUMENTO:
            corte_en -= 1
        self.reservados = len(pasos) - corte_en
        posicion = 0
        while posicion < len(pasos):
            paso = pasos[posicion]
            if posicion >= corte_en:
                self.reservados = len(pasos) - posicion - 1
            try:
                await self.ejecutar_paso(paso)
            except _Corte:
                self.corrida.como_termino = TIMEBOX
                self.corrida.motivo = (
                    f"se alcanzó el máximo de {self.corrida.limites['max_turnos']} turnos de "
                    "la ceremonia"
                )
                siguiente = max(posicion + 1, corte_en)
                for pendiente in pasos[posicion + 1 : siguiente]:
                    self.no_ejecutado(pendiente)
                posicion = siguiente
                continue
            except _Interrumpida as corte:
                self.interrumpir(corte, [*pasos[posicion + 1 :], cierre])
                return
            posicion += 1
        try:
            self.revisar_corte()
        except _Interrumpida as corte:
            self.interrumpir(corte, [cierre])
            return
        await self.cerrar(cierre)
        if self.corrida.como_termino not in (TIMEBOX, INTERRUMPIDA):
            self.corrida.como_termino = COMPLETA

    async def ejecutar_paso(self, paso: Paso) -> None:
        if paso.tipo == POR_STORY:
            await self.por_story(paso)
        elif paso.tipo == EXPOSICION:
            await self.discutir(paso, vueltas=1)
        elif paso.tipo == DISCUSION:
            await self.discutir(paso, vueltas=paso.max_vueltas)
        elif paso.tipo == RONDA:
            await self.ronda(paso)
        elif paso.tipo == DOCUMENTO:
            await self.documento(paso)
        elif paso.tipo == PULL:
            await self.pull(paso)
        elif paso.tipo == PROPUESTAS:
            await self.propuestas(paso)

    async def terminar(self) -> None:
        """Lecturas finales del tablero (si responde) y última escritura del acta."""
        self.corrida.fin = ahora()
        try:
            for posicion, id in enumerate(self.tratadas):
                pendiente = self.corrida.resultados[posicion].pendiente
                resultado = _resultado_story(await self.tablero.ver_story(id))
                resultado.pendiente = pendiente
                self.corrida.resultados[posicion] = resultado
            historial = list(await self.tablero.ver_historial())
            if not self.hay_por_story():
                await self.resultados_sin_por_story(historial)
            self.corrida.cambios_tablero = historial
            await self.leer_sprint()
        except Exception:  # el tablero no responde: queda lo último leído
            pass
        self.asignar_motivos_dropped()
        self.al_cambiar(self.corrida)

    def asignar_motivos_dropped(self) -> None:
        """El motivo de cada Dropped sale de las líneas `US-n: Dropped — <motivo>` del PO (R14)."""
        motivos: dict[str, str] = {}
        for paso in self.corrida.pasos:
            for turno in paso.turnos:
                es_po = turno.agente in self.equipo and self.equipo[turno.agente].rol == "PO"
                if turno.resultado == HABLO and es_po:
                    for story, motivo in _PATRON_DROPPED.findall(turno.texto):
                        motivos[story.upper()] = motivo.strip()
        for resultado in self.corrida.resultados:
            if resultado.estado_final == "Dropped":
                resultado.motivo_dropped = motivos.get(resultado.story)

    def hay_por_story(self) -> bool:
        return any(paso.tipo == POR_STORY for paso in self.agenda.pasos)

    async def resultados_sin_por_story(self, historial: list[dict]) -> None:
        """Sin por_story: las stories que la corrida tocó y las candidatas (research R17)."""
        ids = set(self.corrida.candidatas)
        for entrada in historial:
            elemento = entrada.get("elemento") or ""
            if entrada.get("resultado") == "aceptado" and _PATRON_STORY.match(elemento):
                ids.add(elemento)
        self.corrida.resultados = [
            _resultado_story(await self.tablero.ver_story(id))
            for id in sorted(ids, key=_numero_story)
        ]

    # --- compuerta, sprint y pull (research R6, R12, R13) ---

    async def preparar_planning(self) -> None:
        """Calcula la compuerta y el sprint a crear, antes del primer turno."""
        if "compuerta" in self.agenda.contexto:
            detalladas = []
            for story in await self.tablero.listar_todas():
                if story["estado"] not in ("Ready", "Dropped"):
                    story = {**story, **await self.tablero.ver_story(story["id"])}
                detalladas.append(story)
            self.corrida.compuerta = evaluar_compuerta(detalladas, self.parametros.umbral_compuerta)
        if "sprint" in self.agenda.contexto:
            existentes = await self.tablero.listar_sprints()
            self.corrida.sprint = SprintPlanning(
                a_crear=sprint_a_crear(existentes, date.today(), self.parametros)
            )

    async def sprint_de_la_corrida(self) -> str | None:
        """El sprint que creó esta corrida: el `crear_sprint` aceptado de su historial."""
        if self.sprint_id is None:
            for entrada in await self.tablero.ver_historial():
                if (
                    entrada.get("accion") == "crear_sprint"
                    and entrada.get("resultado") == "aceptado"
                ):
                    self.sprint_id = entrada.get("elemento")
                    break
        return self.sprint_id

    async def leer_sprint(self) -> None:
        """Lo comprometido, el goal y los incumplimientos del sprint, según el tablero."""
        sprint = self.corrida.sprint
        if sprint is None:
            return
        sprint.id = await self.sprint_de_la_corrida()
        incumplimientos: list[str] = []
        if sprint.id is None:
            incumplimientos.append(SIN_SPRINT)
            if self.pull_sin_sprint:
                incumplimientos.append(PULL_SIN_SPRINT)
        else:
            datos = await self.tablero.ver_sprint(sprint.id)
            sprint.capacity = datos["capacity"]
            sprint.comprometido = datos["comprometido"]
            sprint.sprint_goal = (datos.get("sprint_goal") or "").strip() or None
            sprint.stories = [
                {
                    "story": s["id"],
                    "titulo": s.get("titulo", ""),
                    "story_points": s.get("story_points"),
                    "excepcion_dor": bool(s.get("excepcion_dor")),
                    "motivo_excepcion_dor": s.get("motivo_excepcion_dor"),
                }
                for s in datos.get("stories", [])
                if s["estado"] != "Dropped"
            ]
            sprint.capacity_superada = sprint.comprometido > sprint.capacity
            if sprint.sprint_goal is None:
                incumplimientos.append(SIN_GOAL)
            if sprint.capacity_superada:
                incumplimientos.append(
                    f"se superó la capacity del sprint: comprometido {sprint.comprometido} de "
                    f"{sprint.capacity}"
                )
        sprint.incumplimientos = incumplimientos

    async def pull(self, paso: Paso) -> None:
        """El Dev Team toma stories hasta la capacity; el motor valida cada decisión (R6)."""
        registro = self.nuevo_registro(paso)
        sprint_id = await self.sprint_de_la_corrida()
        if sprint_id is None:
            registro.termino_por = NO_EJECUTADO
            self.pull_sin_sprint = True
            return
        rechazos: dict[str, list[str]] = {}
        for _ in range(paso.max_vueltas):
            hubo_tomas = False
            for agente in paso.participantes:
                sprint = await self.tablero.ver_sprint(sprint_id)
                if not await self.entra_alguna(sprint):
                    registro.termino_por = COMPLETO
                    return
                self.exigir(1, registro)
                await self.cargar_datos()
                texto = self.texto_pull(paso, agente, registro, rechazos.pop(agente, []))
                turno = await self.pedir(self.contar(), agente, texto)
                turno.tipo = PULL
                registro.turnos.append(turno)
                self.al_cambiar(self.corrida)
                toma = leer_toma(turno.texto) if turno.resultado == HABLO else None
                if toma is None:
                    continue
                hubo_tomas = True
                story, excepcion, linea = toma
                motivo = await self.motivo_de_rechazo(story, excepcion, sprint)
                if motivo is not None:
                    rechazos.setdefault(agente, []).append(f"No se tomó {story}: {motivo}.")
                    self.corrida.rechazos_motor.append(
                        RechazoMotor(turno=turno.numero, agente=agente, pedido=linea, motivo=motivo)
                    )
                    self.corrida.sprint.tomas.append(
                        {"agente": agente, "story": story, "aceptada": False, "motivo": motivo}
                    )
                    self.al_cambiar(self.corrida)
                    continue
                self.exigir(1, registro)
                await self.cargar_datos()
                texto = self.texto_registro_pull(paso, agente, story, sprint_id, excepcion)
                registrado = await self.pedir(self.contar(), agente, texto)
                registrado.tipo = REGISTRO
                registro.turnos.append(registrado)
                self.corrida.sprint.tomas.append(
                    {"agente": agente, "story": story, "aceptada": True, "motivo": None}
                )
                self.al_cambiar(self.corrida)
            if not hubo_tomas:
                registro.termino_por = SIN_APORTES
                return
        registro.termino_por = LIMITE_PASO

    async def entra_alguna(self, sprint: dict) -> bool:
        """Si alguna story lista (o con story points en refinamiento) entra en lo que queda."""
        for story in await self.tablero.listar_todas():
            if story["estado"] not in ("Ready", "Refining"):
                continue
            puntos = story.get("story_points")
            if puntos is not None and story.get("sprint") != sprint["id"]:
                if puntos <= sprint["disponible"]:
                    return True
        return False

    async def motivo_de_rechazo(self, id: str, excepcion: str | None, sprint: dict) -> str | None:
        """Por qué no se puede tomar la story, o None si se puede."""
        try:
            story = await self.tablero.ver_story(id)
        except Exception:
            return "no existe"
        if story.get("sprint") == sprint["id"]:
            return "ya está en el sprint"
        if story["estado"] == "Refining":
            if not excepcion:
                return "falta el motivo de la excepción DoR"
        elif story["estado"] != "Ready":
            return "no está en Ready"
        puntos = story.get("story_points")
        if puntos is None:
            return "no tiene story points"
        if puntos > sprint["disponible"]:
            return (
                f"no entra en lo que queda de capacity (quedan {sprint['disponible']}, "
                f"tiene {puntos})"
            )
        return None

    # --- candidatas ---

    async def candidatas(self) -> list[dict]:
        """Stories en los estados de entrada, por prioridad y número de id."""
        vistas: dict[str, dict] = {}
        for estado in self.agenda.criterio_entrada.estados:
            for story in await self.tablero.listar_stories(estado):
                vistas.setdefault(story["id"], story)
        ordenadas = sorted(
            vistas.values(),
            key=lambda s: (s.get("prioridad") or 0, _numero_story(s["id"])),
        )
        self.corrida.candidatas = [story["id"] for story in ordenadas]
        return ordenadas

    # --- turnos y límites ---

    def disponibles(self) -> int:
        """Turnos que quedan, descontados los reservados (cierre y documentos finales)."""
        quedan = self.de_ceremonia()
        if self.story is not None and self.max_story is not None:
            quedan = min(quedan, self.max_story - self.usados_story)
        return quedan

    def de_ceremonia(self) -> int:
        usados = self.corrida.turnos_usados
        return self.corrida.limites["max_turnos"] - 1 - self.reservados - usados

    def revisar_corte(self) -> None:
        """Corta si el modelo dejó de responder `max_fallidos_seguidos` turnos seguidos."""
        limite = self.corrida.limites.get("max_fallidos_seguidos")
        if limite is not None and self.fallidos_seguidos >= limite:
            raise _Interrumpida(MOTIVO_SIN_MODELO)

    def interrumpir(self, corte: _Interrumpida, pendientes: list[Paso]) -> None:
        self.corrida.como_termino = INTERRUMPIDA
        self.corrida.motivo = corte.motivo
        for paso in pendientes:
            self.no_ejecutado(paso)

    def exigir(self, cantidad: int, registro: RegistroPaso) -> None:
        """Corta si no entran `cantidad` turnos más."""
        try:
            self.revisar_corte()
        except _Interrumpida:
            registro.termino_por = NO_EJECUTADO
            raise
        if cantidad <= self.disponibles():
            return
        termino = LIMITE_CEREMONIA if cantidad > self.de_ceremonia() else LIMITE_STORY
        registro.termino_por = termino
        self.al_cambiar(self.corrida)
        raise _Corte(termino)

    def nuevo_registro(self, paso: Paso) -> RegistroPaso:
        registro = RegistroPaso(
            numero=paso.numero,
            nombre=paso.nombre,
            tipo=paso.tipo,
            story=self.story["id"] if self.story is not None else None,
        )
        self.corrida.pasos.append(registro)
        return registro

    def no_ejecutado(self, paso: Paso) -> None:
        registro = self.nuevo_registro(paso)
        registro.termino_por = NO_EJECUTADO

    def contar(self) -> int:
        self.corrida.turnos_usados += 1
        if self.story is not None:
            self.usados_story += 1
        return self.corrida.turnos_usados

    async def pedir(
        self, numero: int, agente: str, texto: str, sin_consultas: bool = False
    ) -> Turno:
        """Un turno: la respuesta del agente o lo que impidió obtenerla.

        `sin_consultas`: el agente no puede consultar a otros en este turno (ronda independiente).
        """
        self.hablaron.add(agente)
        extra = {}
        if self.agenda.max_stories_nuevas and agente in self.puede_crear:
            extra["max_stories_nuevas"] = await self.restante_nuevas()
        try:
            respuesta = (
                await self.hablar(agente, texto, sin_consultas=sin_consultas, **extra)
            ).strip()
        except ErrorConsulta as error:
            resultado = FALLA if error.tipo == "error" else SIN_RESPUESTA
            self.fallidos_seguidos += 1
            return Turno(numero=numero, agente=agente, resultado=resultado, texto=str(error))
        self.fallidos_seguidos = 0
        resultado = PASO if not respuesta or es_paso(respuesta) else HABLO
        return Turno(numero=numero, agente=agente, resultado=resultado, texto=respuesta)

    async def restante_nuevas(self) -> int:
        """Lo que queda del máximo de stories nuevas: el máximo menos las creadas en la corrida."""
        creadas = sum(
            1
            for h in await self.tablero.ver_historial()
            if h.get("accion") == "crear_story" and h.get("resultado") == "aceptado"
        )
        return max(0, self.parametros.max_stories_nuevas - creadas)

    # --- tipos de paso ---

    async def discutir(self, paso: Paso, vueltas: int) -> None:
        """Exposición (una vuelta de un solo participante) o discusión por vueltas."""
        registro = self.nuevo_registro(paso)
        maximo = vueltas * len(paso.participantes)
        while True:
            aportes = False
            for agente in paso.participantes:
                self.exigir(1, registro)
                await self.cargar_datos()
                texto = self.texto_turno(paso, agente, registro)
                turno = await self.pedir(self.contar(), agente, texto)
                registro.turnos.append(turno)
                self.al_cambiar(self.corrida)
                aportes = aportes or turno.resultado == HABLO
            if paso.tipo == EXPOSICION:
                return
            if not aportes:
                registro.termino_por = SIN_APORTES
                return
            if len(registro.turnos) >= maximo:
                registro.termino_por = LIMITE_PASO
                return

    async def documento(self, paso: Paso) -> None:
        """Un turno del responsable: su respuesta es el documento (research R5).

        Si no hay respuesta, el documento no se produce y la ceremonia sigue.
        """
        registro = self.nuevo_registro(paso)
        self.exigir(1, registro)
        await self.cargar_datos()
        texto = self.texto_turno(paso, paso.responsable, registro)
        turno = await self.pedir(self.contar(), paso.responsable, texto)
        registro.turnos.append(turno)
        if turno.resultado == HABLO and self.al_documento is not None:
            guardado = self.al_documento(paso.archivo, turno.texto)
            if inspect.isawaitable(guardado):
                await guardado
            self.corrida.documento = paso.archivo
            if paso.archivo == FUNDAMENTOS:
                self.fundamentos = turno.texto
        self.al_cambiar(self.corrida)

    def hay_propuestas(self) -> bool:
        return any(paso.tipo == PROPUESTAS for paso in self.agenda.pasos)

    async def propuestas(self, paso: Paso) -> None:
        """Un turno del responsable con las mejoras que propone (spec 010).

        Si habló y no quedó ninguna, se le pide una corrección, una sola vez. Lo que no cumple el
        formato queda en los rechazos del motor; la ceremonia sigue igual.
        """
        registro = self.nuevo_registro(paso)
        try:
            self.exigir(1, registro)
        except _Corte:
            registro.termino_por = NO_EJECUTADO
            raise
        await self.cargar_datos()
        texto = self.texto_propuestas(paso, registro)
        motivos = await self.proponer(paso, registro, texto)
        if motivos and self.disponibles() >= 1:
            self.revisar_corte()
            await self.proponer(paso, registro, self.texto_correccion(paso, motivos))

    async def proponer(self, paso: Paso, registro: RegistroPaso, texto: str) -> list[str]:
        """Pide las propuestas. Devuelve por qué no quedó ninguna, si habló y no quedó ninguna."""
        turno = await self.pedir(self.contar(), paso.responsable, texto)
        registro.turnos.append(turno)
        motivos: list[str] = []
        if turno.resultado == HABLO:
            propuestas, rechazos, fuera = leer_propuestas(
                turno.texto, self.agenda.max_propuestas, self.revision or Revision()
            )
            for pedido, motivo in rechazos:
                self.corrida.rechazos_motor.append(
                    RechazoMotor(
                        turno=turno.numero, agente=turno.agente, pedido=pedido, motivo=motivo
                    )
                )
            self.corrida.propuestas = propuestas
            self.corrida.propuestas_fuera = fuera
            if not propuestas:
                motivos = [motivo for _, motivo in rechazos]
        self.al_cambiar(self.corrida)
        return motivos

    async def a_la_vez(self, agentes: tuple[str, ...], textos: dict[str, str]) -> list[Turno]:
        """Todos a la vez, sin consultas entre ellos; los turnos quedan en el orden fijo."""
        pedidos = [self.pedir(self.contar(), a, textos[a], sin_consultas=True) for a in agentes]
        return list(await asyncio.gather(*pedidos))

    async def ronda(self, paso: Paso) -> None:
        """Todos a la vez y sin ver a los demás; las respuestas se agregan en el orden fijo."""
        if paso.estimacion:
            await self.estimar(paso)
            return
        registro = self.nuevo_registro(paso)
        self.exigir(len(paso.participantes), registro)
        await self.cargar_datos()
        textos = {a: self.texto_turno(paso, a, registro) for a in paso.participantes}
        registro.turnos.extend(await self.a_la_vez(paso.participantes, textos))
        self.al_cambiar(self.corrida)

    def valores(self, turnos: list[Turno]) -> dict[str, int | None]:
        return {
            t.agente: leer_estimacion(t.texto) if t.resultado == HABLO else None for t in turnos
        }

    async def estimar(self, paso: Paso) -> None:
        """Planning poker (R8): ronda, y si diverge, una vuelta de discusión y una re-estimación."""
        registro = self.nuevo_registro(paso)
        estimacion = registro.estimacion = Estimacion()
        agentes = paso.participantes
        self.exigir(len(agentes) + 1, registro)  # la ronda y el registro del valor final
        await self.cargar_datos()
        textos = {a: self.texto_estimacion(paso, a) for a in agentes}
        ronda = await self.a_la_vez(agentes, textos)
        registro.turnos.extend(ronda)
        valores = self.valores(ronda)
        estimacion.rondas.append(valores)
        self.al_cambiar(self.corrida)

        corte = None
        if abre_segunda_ronda(valores.values(), self.agenda.segunda_ronda_desde):
            try:
                self.exigir(2 * len(agentes) + 1, registro)  # discusión, re-estimación, registro
            except _Corte as error:
                corte = error
            else:
                inicio = len(registro.turnos)
                await self.cargar_datos()
                for agente in agentes:
                    texto = self.texto_divergencia(paso, agente, registro, valores, inicio)
                    registro.turnos.append(await self.pedir(self.contar(), agente, texto))
                    self.al_cambiar(self.corrida)
                discusion = registro.turnos[inicio:]
                textos = {a: self.texto_estimacion(paso, a, valores, discusion) for a in agentes}
                ronda = await self.a_la_vez(agentes, textos)
                registro.turnos.extend(ronda)
                valores = self.valores(ronda)
                estimacion.rondas.append(valores)
                self.al_cambiar(self.corrida)

        validos = [v for v in valores.values() if v is not None]
        estimacion.divergente = diverge(validos)
        if estimacion.divergente:
            estimacion.final = max(validos)
            menor = next(a for a, v in valores.items() if v == min(validos))
            mayor = next(a for a, v in valores.items() if v == max(validos))
            estimacion.diferencia_anotada = (
                f"{self.equipo[menor].nombre} {min(validos)}, "
                f"{self.equipo[mayor].nombre} {max(validos)}"
            )
            if corte is not None:
                estimacion.diferencia_anotada += "; no hubo turnos para volver a estimar"
        else:
            estimacion.final = valor_final(validos)

        registrador = next((a for a in agentes if a in self.puede_estimar), None)
        if estimacion.final is not None and registrador is not None:
            await self.cargar_datos()
            texto = self.texto_registro(paso, estimacion, registrador)
            turno = await self.pedir(self.contar(), registrador, texto)
            turno.tipo = REGISTRO
            registro.turnos.append(turno)
            estimacion.registrado_por = registrador
        self.al_cambiar(self.corrida)
        if corte is not None:
            raise corte

    async def por_story(self, paso: Paso) -> None:
        candidatas = await self.candidatas()
        maximo = self.corrida.limites.get("max_stories") or len(candidatas)
        self.corrida.no_tratadas = [s["id"] for s in candidatas[maximo:]]
        for posicion, story in enumerate(candidatas[:maximo]):
            try:
                self.revisar_corte()
            except _Interrumpida:
                self.corrida.no_tratadas[:0] = [s["id"] for s in candidatas[posicion:maximo]]
                raise
            if self.disponibles() <= 0:  # no entra ni un turno: la story no se trata
                self.corrida.no_tratadas[:0] = [s["id"] for s in candidatas[posicion:maximo]]
                raise _Corte(LIMITE_CEREMONIA)
            self.story, self.usados_story, self.max_story = story, 0, paso.max_turnos
            pendiente = corte = None
            for indice, interno in enumerate(paso.pasos):
                try:
                    await self.ejecutar_paso(interno)
                except _Corte as error:
                    corte = error
                    faltan = paso.pasos[indice + 1 :]
                    for pendiente_paso in faltan:
                        self.no_ejecutado(pendiente_paso)
                    nombres = ", ".join([interno.nombre, *(p.nombre for p in faltan)])
                    if corte.termino == LIMITE_CEREMONIA:
                        limite = "de la ceremonia"
                    else:
                        limite = f"de {paso.max_turnos} turnos de la story"
                    pendiente = f"Se alcanzó el máximo {limite}; quedó sin hacer: {nombres}."
                    break
                except _Interrumpida as error:
                    corte = error
                    faltan = paso.pasos[indice + 1 :]
                    for pendiente_paso in faltan:
                        self.no_ejecutado(pendiente_paso)
                    nombres = ", ".join([interno.nombre, *(p.nombre for p in faltan)])
                    pendiente = (
                        f"La ceremonia se interrumpió ({error.motivo}); quedó sin hacer: {nombres}."
                    )
                    break
            self.story = None
            await self.cerrar_story(story["id"], pendiente)
            corta_la_ceremonia = isinstance(corte, _Interrumpida) or (
                corte is not None and corte.termino == LIMITE_CEREMONIA
            )
            if corta_la_ceremonia:
                self.corrida.no_tratadas[:0] = [s["id"] for s in candidatas[posicion + 1 : maximo]]
                raise corte

    async def cerrar_story(self, id: str, pendiente: str | None) -> None:
        resultado = _resultado_story(await self.tablero.ver_story(id))
        resultado.pendiente = pendiente
        self.tratadas.append(id)
        self.corrida.resultados.append(resultado)
        self.al_cambiar(self.corrida)

    async def cerrar(self, paso: Paso) -> None:
        """El cierre usa el turno reservado: se ejecuta siempre."""
        registro = self.nuevo_registro(paso)
        await self.cargar_datos()
        if not self.hay_por_story():
            with contextlib.suppress(Exception):  # el tablero no responde: sin resultado
                await self.resultados_sin_por_story(await self.tablero.ver_historial())
        with contextlib.suppress(Exception):
            await self.leer_sprint()
        turno = await self.pedir(self.contar(), paso.responsable, self.texto_cierre(paso))
        registro.turnos.append(turno)
        if turno.resultado == HABLO:
            self.corrida.cierre = Cierre(disponible=True, resumen=turno.texto)
        self.al_cambiar(self.corrida)

    # --- textos ---

    async def cargar_datos(self) -> None:
        """Lee lo que piden los bloques de contexto de la agenda (si los hay)."""
        if not self.agenda.contexto and not self.escribe_fundamentos():
            return
        if self.datos_contexto is not None:
            self.datos = await self.datos_contexto()
        else:
            self.datos = DatosContexto()
        if self.fundamentos is not None:
            self.datos.fundamentos = self.fundamentos
        if self.revision is not None:
            for bloque in ("resumen", "metricas", "observaciones", "detalle", "archivos"):
                if bloque in self.agenda.contexto:
                    setattr(self.datos, bloque, getattr(self.revision, bloque))
        if "cerradas" in self.agenda.contexto:
            self.datos.cerradas = [
                {
                    "story": r.story,
                    "titulo": r.titulo,
                    "estado": r.estado_final,
                    "story_points": r.story_points,
                    "criterios_faltantes": r.criterios_faltantes,
                }
                for r in self.corrida.resultados
            ]
        if self.corrida.compuerta is not None and "compuerta" in self.agenda.contexto:
            self.datos.compuerta = asdict(self.corrida.compuerta)
        if self.corrida.sprint is not None and "sprint" in self.agenda.contexto:
            id = await self.sprint_de_la_corrida()
            actual = await self.tablero.ver_sprint(id) if id else None
            self.datos.sprint = {"a_crear": self.corrida.sprint.a_crear, "actual": actual}

    def escribe_fundamentos(self) -> bool:
        return any(p.tipo == DOCUMENTO and p.archivo == FUNDAMENTOS for p in self.agenda.pasos)

    def contexto(self, agente: str, siempre: tuple[str, ...] = ()) -> list[str]:
        """Vuelta de la cadena y contexto de la ceremonia, después de "Qué se espera" (R4)."""
        lineas: list[str] = []
        if self.corrida.vuelta == 2:
            cadena = f" de la cadena {self.corrida.cadena}" if self.corrida.cadena else ""
            lineas.append(f"Vuelta: 2{cadena}")
        # Los bloques de `siempre` van aunque la agenda no los declare.
        bloques = self.agenda.contexto
        bloques += tuple(b for b in siempre if b not in bloques)
        if self.datos is not None and bloques:
            texto, recortados = armar_contexto(
                bloques,
                self.datos,
                agente not in self.hablaron,
                self.limite_contexto,
                siempre,
            )
            for bloque in recortados:
                if bloque not in self.corrida.contexto_recortado:
                    self.corrida.contexto_recortado.append(bloque)
            if texto:
                lineas += ["", *texto.split("\n")]
        return lineas

    def instruccion_propuestas(self) -> str:
        return INSTRUCCION_PROPUESTAS.format(maximo=self.agenda.max_propuestas)

    def texto_propuestas(self, paso: Paso, registro: RegistroPaso) -> str:
        """El turno de quien propone: la revisión completa a la vista y lo dicho antes."""
        bloques = ("resumen", "metricas", "observaciones", "detalle", "archivos")
        siempre = tuple(b for b in bloques if b in self.agenda.contexto)
        lineas = [
            *self.encabezado(paso),
            *self.contexto(paso.responsable, siempre),
            *self.pasos_anteriores(paso, registro),
            "",
            self.instruccion_propuestas(),
        ]
        return "\n".join(lineas)

    def texto_correccion(self, paso: Paso, motivos: list[str]) -> str:
        lineas = [
            *self.encabezado(paso),
            "",
            f"No quedó ninguna propuesta que se pueda registrar: {'; '.join(motivos)}.",
            "Corregila en una sola respuesta.",
            "",
            self.instruccion_propuestas(),
        ]
        return "\n".join(lineas)

    def encabezado(self, paso: Paso) -> list[str]:
        lineas = [
            f"[Ceremonia: {self.agenda.nombre} ({self.corrida.id})]",
            f"Paso: {paso.nombre} ({paso.numero} de {len(self.agenda.pasos)})",
        ]
        if self.story is not None:
            lineas.append(f"Story en curso: {self.story['id']} — {self.story.get('titulo', '')}")
        lineas.append(f"Qué se espera: {paso.se_espera}")
        return lineas

    def dicho(self, turno: Turno) -> str:
        nombre = self.equipo[turno.agente].nombre
        if turno.resultado == HABLO:
            return f"- {nombre}: {turno.texto}"
        if turno.resultado == PASO:
            return f"- {nombre}: (pasó)"
        return f"- {nombre}: (no respondió)"

    def texto_turno(self, paso: Paso, agente: str, registro: RegistroPaso) -> str:
        lineas = self.con_responsable(paso, agente)
        if paso.tipo != RONDA:
            propios = [i for i, t in enumerate(registro.turnos) if t.agente == agente]
            if not propios:
                lineas += self.pasos_anteriores(paso, registro)
            desde = propios[-1] + 1 if propios else 0
            nuevos = [self.dicho(t) for t in registro.turnos[desde:]]
            lineas += ["", "Lo dicho en este paso desde tu último turno:"]
            if nuevos:
                lineas += nuevos
            elif registro.turnos:
                lineas.append("(Nadie habló desde tu último turno.)")
            else:
                lineas.append("(Todavía no habló nadie en este paso.)")
        lineas += [
            "",
            self.instruccion_responder(agente, consultas=paso.tipo != RONDA),
            INSTRUCCION_PASAR,
        ]
        return "\n".join(lineas)

    def pasos_anteriores(self, paso: Paso, registro: RegistroPaso) -> list[str]:
        """Lo dicho antes de este paso, en una agenda que termina en propuestas (spec 010).

        Sin esto, quien discute y quien escribe las propuestas no habría oído las rondas.
        """
        con_propuestas = any(p.tipo == PROPUESTAS for p in self.agenda.pasos)
        if not con_propuestas or paso.tipo not in (DISCUSION, PROPUESTAS):
            return []
        dichos = [
            self.dicho(turno)
            for anterior in self.corrida.pasos
            if anterior is not registro
            for turno in anterior.turnos
            if turno.resultado == HABLO
        ]
        return ["", "Lo dicho en los pasos anteriores:", *dichos] if dichos else []

    def instruccion_responder(self, agente: str, consultas: bool = True) -> str:
        texto = f"Respondé lo que decidas como {self.equipo[agente].rol}. Podés usar tus "
        if consultas:
            return texto + "herramientas del tablero y consultar a otros."
        return texto + "herramientas del tablero."

    def con_responsable(self, paso: Paso, agente: str) -> list[str]:
        lineas = self.encabezado(paso)
        if agente != paso.responsable:
            lineas.append(f"Responsable del paso: {self.equipo[paso.responsable].nombre}")
        # El paso `documento` reescribe los fundamentos: los necesita a la vista.
        declarado = "fundamentos" in self.agenda.contexto
        siempre = ("fundamentos",) if paso.tipo == DOCUMENTO and declarado else ()
        return lineas + self.contexto(agente, siempre)

    def lista_valores(self, valores: dict[str, int | None]) -> list[str]:
        return [
            f"- {self.equipo[a].nombre}: {v if v is not None else 'sin estimación'}"
            for a, v in valores.items()
        ]

    def texto_estimacion(
        self,
        paso: Paso,
        agente: str,
        anteriores: dict[str, int | None] | None = None,
        discusion: list[Turno] = (),
    ) -> str:
        lineas = self.con_responsable(paso, agente)
        if anteriores is not None:
            lineas += ["", "Estimaciones de la ronda anterior:", *self.lista_valores(anteriores)]
            lineas += ["", "Lo que dijo cada uno después:", *(self.dicho(t) for t in discusion)]
            lineas += ["", "Volvé a estimar. Es la última ronda."]
        lineas += [
            "",
            'Respondé con una línea "Estimación: <n>" (1, 2, 3, 5, 8, 13 o 21) y una '
            "justificación breve. Podés usar tus herramientas del tablero para leer la story. "
            "No registres la estimación en el tablero.",
        ]
        return "\n".join(lineas)

    def texto_divergencia(
        self,
        paso: Paso,
        agente: str,
        registro: RegistroPaso,
        valores: dict[str, int | None],
        inicio: int,
    ) -> str:
        lineas = self.con_responsable(paso, agente)
        validos = [v for v in valores.values() if v is not None]
        cuanto = "muy distintas" if diverge(validos) else "distintas"
        lineas += ["", f"Las estimaciones fueron {cuanto}:", *self.lista_valores(valores)]
        menor = next(a for a, v in valores.items() if v == min(validos))
        mayor = next(a for a, v in valores.items() if v == max(validos))
        lineas += [
            f"{self.equipo[menor].nombre} (el más bajo, {min(validos)}) y "
            f"{self.equipo[mayor].nombre} (el más alto, {max(validos)}): expliquen por qué. "
            "Los demás pueden agregar.",
            "Explicá brevemente por qué estimaste lo que estimaste o qué te hace dudar. "
            "Después se vuelve a estimar una sola vez.",
            "",
            "Lo dicho en esta discusión hasta ahora:",
        ]
        dicho = [self.dicho(t) for t in registro.turnos[inicio:]]
        lineas += dicho or ["(Todavía no habló nadie.)"]
        lineas += ["", self.instruccion_responder(agente), INSTRUCCION_PASAR]
        return "\n".join(lineas)

    def texto_registro(self, paso: Paso, estimacion: Estimacion, agente: str) -> str:
        texto = (
            f"El equipo acordó {estimacion.final} story points para {self.story['id']}. "
            "Registralos en el tablero con estimar_story."
        )
        if estimacion.diferencia_anotada:
            texto += f" Quedó anotada la diferencia: {estimacion.diferencia_anotada}."
        return "\n".join([*self.encabezado(paso), *self.contexto(agente), "", texto])

    def texto_pull(
        self, paso: Paso, agente: str, registro: RegistroPaso, rechazos: list[str]
    ) -> str:
        lineas = self.con_responsable(paso, agente)
        pull = [(i, t) for i, t in enumerate(registro.turnos) if t.tipo == PULL]
        propios = [i for i, t in pull if t.agente == agente]
        desde = propios[-1] + 1 if propios else 0
        nuevos = [self.dicho(t) for i, t in pull if i >= desde]
        lineas += ["", "Lo dicho en este paso desde tu último turno:"]
        if nuevos:
            lineas += nuevos
        elif pull:
            lineas.append("(Nadie habló desde tu último turno.)")
        else:
            lineas.append("(Todavía no habló nadie en este paso.)")
        if rechazos:
            lineas += ["", *rechazos]
        return "\n".join([*lineas, "", INSTRUCCION_PULL])

    def texto_registro_pull(
        self, paso: Paso, agente: str, story: str, sprint: str, excepcion: str | None
    ) -> str:
        texto = (
            f"Asigná {story} al sprint {sprint} con asignar_sprint y pasala a Committed con "
            "cambiar_estado."
        )
        if excepcion:
            texto += f' Usá motivo_excepcion_dor: "{excepcion}".'
        return "\n".join([*self.encabezado(paso), *self.contexto(agente), "", texto])

    def texto_cierre_propuestas(self, paso: Paso) -> str:
        """El cierre de una agenda con propuestas: lo registrado, en lugar de las stories."""
        lineas = [
            *self.encabezado(paso),
            *self.contexto(paso.responsable),
            "",
            "Propuestas registradas (pendientes de que la persona decida):",
        ]
        lineas += [
            f"- {p.id} ({p.duenio}): {' '.join(p.problema.split())} — {p.archivo}"
            for p in self.corrida.propuestas or []
        ] or ["- Ninguna."]
        if self.corrida.como_termino == TIMEBOX:
            lineas.append(f"La ceremonia terminó por timebox: {self.corrida.motivo}.")
        return "\n".join([*lineas, "", INSTRUCCION_CIERRE])

    def texto_cierre(self, paso: Paso) -> str:
        if self.hay_propuestas():
            return self.texto_cierre_propuestas(paso)
        lineas = [
            *self.encabezado(paso),
            *self.contexto(
                paso.responsable, ("fundamentos",) if self.escribe_fundamentos() else ()
            ),
            "",
            "Resultado de la ceremonia, según el tablero:",
        ]
        for resultado in self.corrida.resultados:
            if resultado.criterios_faltantes:
                faltan = ", ".join(map(str, resultado.criterios_faltantes))
                detalle = f"faltan los criterios del DoR {faltan}"
            else:
                detalle = "DoR completo"
            puntos = resultado.story_points
            lineas.append(
                f"- {resultado.story} ({resultado.titulo}): {resultado.estado_final}, "
                f"{puntos if puntos is not None else 'sin'} story points, {detalle}."
            )
        if not self.corrida.resultados:
            lineas.append("- No se trató ninguna story.")
        if self.corrida.no_tratadas:
            lineas.append(f"Stories no tratadas: {', '.join(self.corrida.no_tratadas)}.")
        if self.corrida.compuerta is not None:
            lineas += ["Compuerta:", *texto_compuerta(asdict(self.corrida.compuerta))]
        sprint = self.corrida.sprint
        if sprint is not None and sprint.id is not None:
            goal = sprint.sprint_goal or "sin sprint goal"
            lineas.append(
                f"Sprint {sprint.id}: goal: {goal}; comprometido {sprint.comprometido} de "
                f"{sprint.capacity}."
            )
        if sprint is not None:
            lineas += [f"Incumplimiento: {i}." for i in sprint.incumplimientos]
        if self.corrida.como_termino == TIMEBOX:
            lineas.append(f"La ceremonia terminó por timebox: {self.corrida.motivo}.")
        lineas += ["", INSTRUCCION_CIERRE]
        return "\n".join(lineas)
