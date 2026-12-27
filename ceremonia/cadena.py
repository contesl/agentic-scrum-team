"""La cadena de preparación del sprint: configuración, runner y continuación (spec 004).

La configuración (`ceremonias/cadena.yaml`) es inmutable. El runner corre los eslabones uno tras
otro, guarda el estado después de cada uno y no hace red: recibe la función que corre un eslabón y
el lector del tablero (research R8, R9).
"""

import asyncio
import contextlib
import subprocess
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

from agente.configuracion import ruta_rol
from agente.entorno import ErrorConfiguracion
from ceremonia.acta import (
    INTERRUMPIDA,
    MOTIVO_SE_CERRO,
    Corrida,
    ahora,
    convertir,
    escribir_documento,
    leer_acta,
)
from ceremonia.acta_cadena import (
    APROBADA,
    AVISO_PROVEEDOR,
    CORTADA,
    EN_CURSO,
    ESLABON_EN_CURSO,
    ESPERANDO_APROBACION,
    FIN_ESPERA,
    FIN_TERMINADA,
    INTERRUMPIDO,
    PENDIENTE,
    PENDIENTE_APROBACION,
    TERMINADA,
    TERMINADA_CON_OBSERVACIONES,
    TERMINADO,
    CorridaCadena,
    EslabonCorrido,
    Tramo,
    desde_dict,
    escribir_acta_cadena,
)
from ceremonia.agenda import (
    CADENA,
    POR_STORY,
    cargar_agenda,
    facilita_de,
    listar_ceremonias,
    ruta_agenda,
)
from ceremonia.backlog import escribir_backlog
from ceremonia.compuerta import Parametros, capacity, evaluar_compuerta
from ceremonia.contexto import criterios_faltantes
from ceremonia.huellas import calcular_huellas
from ceremonia.motor import MOTIVO_CANCELADA, SIN_GOAL
from ceremonia.observaciones import comprobar_resultado
from tablero.configuracion import Identidad

RUTA_CADENA = ruta_agenda(CADENA)
PLANNING = "planning"
RETROSPECTIVA = "retrospectiva"  # spec 010: lo único que puede ir después del planning
VUELTAS = (1, 2)
# Parámetros de `cadena.yaml`: nombre → (mínimo, valor por defecto de `Parametros`)
PARAMETROS = (
    "max_stories_nuevas",
    "integrantes_ejecucion",
    "puntos_por_integrante",
    "reserva",
    "duracion_sprint_dias",
    "umbral_compuerta",
    "max_fallidos_seguidos",
)
_CAMPOS_ESLABON = ("ceremonia", "vuelta", "max_turnos", "max_stories", "requiere_aprobacion")


@dataclass(frozen=True)
class Eslabon:
    numero: int  # posición, desde 0 (0 = Fundamentos)
    ceremonia: str
    vuelta: int = 1
    max_turnos: int | None = None  # reemplaza el de la agenda
    max_stories: int | None = None  # reemplaza el de la agenda (solo con por_story)
    # Spec 009: la cadena se detiene antes de este eslabón hasta que una persona apruebe.
    requiere_aprobacion: bool = False


@dataclass(frozen=True)
class ConfigCadena:
    objetivo: str
    parametros: Parametros
    eslabones: tuple[Eslabon, ...]
    titulos: Mapping[str, str]  # ceremonia → título legible de su agenda


def titulo_eslabon(config: ConfigCadena, eslabon: Eslabon) -> str:
    """Nombre legible del eslabón; `#vuelta` solo si la ceremonia aparece más de una vez."""
    titulo = config.titulos.get(eslabon.ceremonia, eslabon.ceremonia)
    repetida = sum(1 for e in config.eslabones if e.ceremonia == eslabon.ceremonia) > 1
    return f"{titulo} #{eslabon.vuelta}" if repetida else titulo


def aplicar_stories(config: ConfigCadena, stories: int) -> ConfigCadena:
    """`--stories N` del comando: achica el máximo de stories nuevas y el de cada eslabón."""
    parametros = replace(
        config.parametros, max_stories_nuevas=min(config.parametros.max_stories_nuevas, stories)
    )
    eslabones = tuple(
        replace(e, max_stories=min(e.max_stories, stories)) if e.max_stories is not None else e
        for e in config.eslabones
    )
    return replace(config, parametros=parametros, eslabones=eslabones)


# --- lectura y validación ---


def _entero(valor: Any, minimo: int) -> bool:
    return type(valor) is int and valor >= minimo


def _leer_archivo(raiz: Path) -> dict:
    archivo = raiz / RUTA_CADENA
    if not archivo.is_file():
        raise ErrorConfiguracion([f"No existe {RUTA_CADENA}."])
    try:
        datos = yaml.safe_load(archivo.read_text(encoding="utf-8-sig"))
    except yaml.YAMLError as error:
        raise ErrorConfiguracion([f"El archivo {RUTA_CADENA} está mal formado: {error}"]) from None
    except (OSError, UnicodeDecodeError):
        raise ErrorConfiguracion(
            [f"No se pudo leer {RUTA_CADENA}: tiene que ser un archivo de texto en UTF-8."]
        ) from None
    if not isinstance(datos, dict):
        raise ErrorConfiguracion(
            [f"El archivo {RUTA_CADENA} está vacío o no tiene el formato esperado."]
        )
    return datos


def _leer_parametros(datos: Any, problemas: list[str]) -> Parametros:
    donde = f"{RUTA_CADENA}, parametros"
    if not isinstance(datos, dict):
        problemas.append(f"{RUTA_CADENA}: falta 'parametros'.")
        return Parametros()
    valores: dict[str, int] = {}
    for nombre in PARAMETROS:
        if nombre not in datos:
            problemas.append(f"{donde}: falta '{nombre}'.")
        elif not _entero(datos[nombre], 1 if nombre != "umbral_compuerta" else 0):
            minimo = 0 if nombre == "umbral_compuerta" else 1
            problemas.append(f"{donde}: '{nombre}' tiene que ser un número entero, {minimo} o más.")
        else:
            valores[nombre] = datos[nombre]
    if "reserva" in valores and not 20 <= valores["reserva"] <= 25:
        problemas.append(f"{donde}: 'reserva' tiene que estar entre 20 y 25.")
        del valores["reserva"]
    if "umbral_compuerta" in valores and valores["umbral_compuerta"] > 100:
        problemas.append(f"{donde}: 'umbral_compuerta' tiene que estar entre 0 y 100.")
        del valores["umbral_compuerta"]
    parametros = replace(Parametros(), **valores)
    capacidad = {"integrantes_ejecucion", "puntos_por_integrante", "reserva"} <= valores.keys()
    if capacidad and capacity(parametros) < 1:
        problemas.append(f"{donde}: la capacity da 0; revisá integrantes, puntos y reserva.")
    return parametros


def _leer_eslabon(
    numero: int,
    datos: Any,
    raiz: Path,
    equipo: Mapping[str, Identidad],
    sm: Identidad | None,
    titulos: dict[str, str],
    problemas: list[str],
) -> Eslabon | None:
    donde = f"{RUTA_CADENA}, eslabón {numero}"
    if not isinstance(datos, dict):
        problemas.append(f"{donde}: tiene que ser un diccionario con 'ceremonia'.")
        return None
    antes = len(problemas)
    for campo in datos:
        if campo not in _CAMPOS_ESLABON:
            problemas.append(f"{donde}: campo desconocido '{campo}'.")
    nombre = datos.get("ceremonia")
    vuelta = datos.get("vuelta", 1)
    if type(vuelta) is not int or vuelta not in VUELTAS:
        problemas.append(f"{donde}: 'vuelta' tiene que ser 1 o 2.")
    max_turnos = datos.get("max_turnos")
    if max_turnos is not None and not _entero(max_turnos, 2):
        problemas.append(f"{donde}: 'max_turnos' tiene que ser un número entero, 2 o más.")
    max_stories = datos.get("max_stories")
    if max_stories is not None and not _entero(max_stories, 1):
        problemas.append(f"{donde}: 'max_stories' tiene que ser un número entero, 1 o más.")
    aprobacion = datos.get("requiere_aprobacion", False)
    if type(aprobacion) is not bool:
        problemas.append(f"{donde}: 'requiere_aprobacion' tiene que ser true o false.")

    if not isinstance(nombre, str) or not nombre.strip():
        problemas.append(f"{donde}: falta 'ceremonia'.")
    elif nombre == CADENA or nombre not in listar_ceremonias(raiz):
        disponibles = ", ".join(listar_ceremonias(raiz)) or "ninguna"
        problemas.append(
            f"{donde}: la ceremonia '{nombre}' no existe. Ceremonias disponibles: {disponibles}."
        )
    elif sm is not None and nombre not in facilita_de(raiz, sm):
        problemas.append(
            f"{donde}: {ruta_rol(sm.rol)}/agente.yaml no tiene 'facilita: [{nombre}]'."
        )
    else:
        try:
            agenda = cargar_agenda(raiz, nombre, equipo)
        except ErrorConfiguracion as error:
            problemas += [f"{donde}: {problema}" for problema in error.problemas]
        else:
            titulos[nombre] = agenda.titulo or nombre
            if max_stories is not None and not any(p.tipo == POR_STORY for p in agenda.pasos):
                problemas.append(
                    f"{donde}: 'max_stories' solo va en una ceremonia con un paso por_story."
                )
    if len(problemas) > antes:
        return None
    return Eslabon(
        numero=numero,
        ceremonia=nombre,
        vuelta=vuelta,
        max_turnos=max_turnos,
        max_stories=max_stories,
        requiere_aprobacion=aprobacion is True,
    )


def _exigir_planning_al_final(lista: list, problemas: list[str]) -> None:
    """`planning` es el último eslabón, o el penúltimo seguido de `retrospectiva` (spec 010)."""
    nombres = [e.get("ceremonia") if isinstance(e, dict) else None for e in lista]
    antes = nombres[:-1] if nombres[-1] == RETROSPECTIVA else nombres
    if not antes or antes[-1] != PLANNING:
        problemas.append(f"{RUTA_CADENA}: el último eslabón tiene que ser '{PLANNING}'.")
    elif RETROSPECTIVA in antes:
        problemas.append(
            f"{RUTA_CADENA}: '{RETROSPECTIVA}' va una sola vez, después de '{PLANNING}'."
        )


def cargar_cadena(raiz: Path, equipo: Mapping[str, Identidad]) -> ConfigCadena:
    """La configuración validada. Junta todos los problemas en un ErrorConfiguracion."""
    datos = _leer_archivo(raiz)
    problemas: list[str] = []
    parametros = _leer_parametros(datos.get("parametros"), problemas)

    sm = next((identidad for identidad in equipo.values() if identidad.rol == "SM"), None)
    if sm is None:
        problemas.append("config/equipo.yaml no tiene un agente con el rol SM.")
    lista = datos.get("eslabones")
    titulos: dict[str, str] = {}
    eslabones: list[Eslabon] = []
    if not isinstance(lista, list) or not lista:
        problemas.append(f"{RUTA_CADENA}: falta 'eslabones'.")
    else:
        for numero, eslabon in enumerate(lista):
            leido = _leer_eslabon(numero, eslabon, raiz, equipo, sm, titulos, problemas)
            if leido is not None:
                eslabones.append(leido)
        _exigir_planning_al_final(lista, problemas)
    objetivo = datos.get("objetivo")
    if problemas:
        raise ErrorConfiguracion(problemas)
    return ConfigCadena(
        objetivo=objetivo.strip() if isinstance(objetivo, str) else "",
        parametros=parametros,
        eslabones=tuple(eslabones),
        titulos=titulos,
    )


# --- estado de la cadena ---

REFINEMENT = "refinement"
ARCHIVO_FUNDAMENTOS = "fundamentos.md"
PREFIJO_ERROR = "error inesperado: "


def config_a_dict(config: ConfigCadena, stories: int | None = None) -> dict:
    """La configuración como se guarda en `cadena.json` (incluye `stories` del comando)."""
    return {**convertir(config), "stories": stories}


def config_desde_dict(datos: dict) -> ConfigCadena:
    return ConfigCadena(
        objetivo=datos["objetivo"],
        parametros=Parametros(**datos["parametros"]),
        eslabones=tuple(Eslabon(**e) for e in datos["eslabones"]),
        titulos=dict(datos["titulos"]),
    )


def nuevo_tramo(estado: CorridaCadena, proveedor: str, modelo: str) -> Tramo:
    tramo = Tramo(numero=len(estado.tramos) + 1, inicio=ahora(), proveedor=proveedor, modelo=modelo)
    estado.tramos.append(tramo)
    return tramo


def leer_codigo(raiz: Path, ejecutar: Callable = subprocess.run) -> dict | None:
    """El commit y si hay cambios sin commitear; `None` si no hay git o falla (research R3)."""

    def git(*argumentos: str) -> str:
        proceso = ejecutar(
            ["git", *argumentos],
            cwd=raiz,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        proceso.check_returncode()
        return proceso.stdout.strip()

    try:
        commit = git("rev-parse", "HEAD")
        return {"commit": commit, "cambios_sin_commitear": bool(git("status", "--porcelain"))}
    except (OSError, subprocess.SubprocessError):
        return None


def crear_estado(
    id: str,
    config: ConfigCadena,
    requerimientos: str,
    features: list[dict],
    proveedor: str,
    modelo: str,
    stories: int | None = None,
    codigo: dict | None = None,
) -> CorridaCadena:
    """El estado de una cadena que arranca: todos los eslabones pendientes y el primer tramo."""
    estado = CorridaCadena(
        id=id,
        config=config_a_dict(config, stories),
        requerimientos=requerimientos,
        codigo=codigo,
        features=[
            {"id": f["id"], "titulo": f["titulo"], "prioridad": f.get("prioridad")}
            for f in features
        ],
        eslabones=[
            EslabonCorrido(
                numero=e.numero,
                ceremonia=e.ceremonia,
                vuelta=e.vuelta,
                titulo=titulo_eslabon(config, e),
            )
            for e in config.eslabones
        ],
    )
    nuevo_tramo(estado, proveedor, modelo)
    return estado


def reanudar(estado: CorridaCadena, proveedor: str, modelo: str) -> Tramo:
    """Continuar una cadena cortada: vuelve a `en_curso` con un tramo nuevo."""
    estado.estado = EN_CURSO
    return nuevo_tramo(estado, proveedor, modelo)


def primer_eslabon_sin_terminar(estado: CorridaCadena) -> EslabonCorrido | None:
    return next((e for e in estado.eslabones if e.estado != TERMINADO), None)


# --- el runner ---


@dataclass(frozen=True)
class EntradaEslabon:
    """Lo que el runner le da a quien corre un eslabón."""

    id_cadena: str
    carpeta: Path  # actas/<id_cadena>
    config: ConfigCadena
    pendientes: Mapping[str, str]  # story → lo que quedó pendiente en el último Refinement
    empezo: Callable[[str], None]  # avisa el id de la corrida cuando empieza
    # Spec 010: solo para la retrospectiva; `None` si no se pudieron calcular.
    observaciones: list[str] | None = None


CorrerEslabon = Callable[[Eslabon, EntradaEslabon], Awaitable[Corrida]]


def pendientes_del_refinement(estado: CorridaCadena, carpeta: Path) -> dict[str, str]:
    """El `pendiente` por story del acta del último Refinement terminado de la cadena (R2)."""
    for eslabon in reversed(estado.eslabones):
        if eslabon.ceremonia == REFINEMENT and eslabon.estado == TERMINADO and eslabon.corridas:
            acta = leer_acta(carpeta / eslabon.corridas[-1] / "acta.json")
            if acta is None:
                return {}
            return {
                r["story"]: r["pendiente"] for r in acta.get("resultados", []) if r["pendiente"]
            }
    return {}


def _motivo_de_cancelacion(cancelacion: asyncio.CancelledError) -> str:
    return str(cancelacion.args[0]) if cancelacion.args else MOTIVO_CANCELADA


def _motivo_de_fin(motivo: str | None) -> str:
    """El motivo de un tramo cortado: `falla: <detalle>` si el eslabón se cayó por un error."""
    motivo = motivo or "interrumpida"
    if motivo.startswith(PREFIJO_ERROR):
        return f"falla: {motivo.removeprefix(PREFIJO_ERROR)}"
    return motivo


async def _pedir_aprobacion(
    estado: CorridaCadena,
    eslabon: EslabonCorrido,
    config: ConfigCadena,
    tablero: Any,
    tramo: Tramo,
) -> None:
    """Detiene la cadena antes de `eslabon` hasta que una persona apruebe (spec 009).

    Deja lo que hay que aprobar: las candidatas y la compuerta, leídas del tablero. No corre el
    eslabón ni usa el modelo. Cada pedido de aprobación lleva su número de espera (1, 2, ...): el
    rechazo y el continuar abren una espera nueva.
    """
    candidatas: list[dict] = []
    compuerta = None
    try:
        vivas = [s for s in await tablero.listar_todas() if s["estado"] != "Dropped"]
        candidatas = [
            {"story": s["id"], "titulo": s.get("titulo", ""), "estado": s["estado"]} for s in vivas
        ]
        detalladas = [await tablero.ver_story(s["id"]) for s in vivas]
        compuerta = convertir(evaluar_compuerta(detalladas, config.parametros.umbral_compuerta))
    except Exception:  # el tablero no responde: se espera igual, sin el detalle
        pass
    espera = (eslabon.aprobacion or {}).get("espera", 0) + 1
    eslabon.aprobacion = {
        "estado": PENDIENTE_APROBACION,
        "espera": espera,
        "momento": None,
        "motivo": None,
    }
    estado.aprobacion_pendiente = {
        "eslabon": eslabon.numero,
        "espera": espera,
        "candidatas": candidatas,
        "compuerta": compuerta,
    }
    estado.estado = ESPERANDO_APROBACION
    tramo.fin = ahora()
    tramo.motivo_fin = FIN_ESPERA


def _cortar(estado: CorridaCadena, tramo: Tramo, motivo: str) -> None:
    estado.estado = CORTADA
    tramo.fin = ahora()
    tramo.motivo_fin = motivo


async def correr_cadena(
    estado: CorridaCadena,
    config: ConfigCadena,
    correr_eslabon: CorrerEslabon,
    tablero: Any,
    al_cambiar: Callable[[CorridaCadena], None],
    carpeta: Path,
    ocultar: Callable[[str], str] = lambda texto: texto,
) -> None:
    """Corre los eslabones desde el primero sin terminar y deja la cadena terminada o cortada.

    Un eslabón completo, por timebox o sin candidatas no corta la cadena; uno interrumpido sí.
    Una cancelación cierra el tramo con su motivo y se vuelve a levantar.
    """
    tramo = estado.tramos[-1]
    actual: EslabonCorrido | None = None
    try:
        for eslabon_corrido in estado.eslabones:
            if eslabon_corrido.estado == TERMINADO:
                continue
            actual = eslabon_corrido
            eslabon = config.eslabones[eslabon_corrido.numero]
            if eslabon.requiere_aprobacion and (
                (eslabon_corrido.aprobacion or {}).get("estado") != APROBADA
            ):
                await _pedir_aprobacion(estado, eslabon_corrido, config, tablero, tramo)
                await _fin(estado, carpeta, tablero, al_cambiar, ocultar)
                return
            eslabon_corrido.estado = ESLABON_EN_CURSO
            eslabon_corrido.como_termino = eslabon_corrido.motivo = None
            tramo.eslabones.append(eslabon_corrido.numero)
            al_cambiar(estado)

            observaciones = None
            if eslabon.ceremonia == RETROSPECTIVA:
                with contextlib.suppress(Exception):  # sin tablero la retrospectiva corre igual
                    observaciones = await observaciones_de(estado, tablero)

            def empezo(id: str, e: EslabonCorrido = eslabon_corrido) -> None:
                e.corridas.append(id)
                al_cambiar(estado)

            entrada = EntradaEslabon(
                id_cadena=estado.id,
                carpeta=carpeta,
                config=config,
                pendientes=pendientes_del_refinement(estado, carpeta),
                empezo=empezo,
                observaciones=observaciones,
            )
            try:
                corrida = await correr_eslabon(eslabon, entrada)
            except asyncio.CancelledError as cancelacion:
                motivo = _motivo_de_cancelacion(cancelacion)
                eslabon_corrido.estado = INTERRUMPIDO
                eslabon_corrido.como_termino, eslabon_corrido.motivo = INTERRUMPIDA, motivo
                _cortar(estado, tramo, motivo)
                await _fin(estado, carpeta, tablero, al_cambiar, ocultar)
                raise
            except Exception as error:
                eslabon_corrido.estado = INTERRUMPIDO
                eslabon_corrido.como_termino = INTERRUMPIDA
                eslabon_corrido.motivo = f"{PREFIJO_ERROR}{error}"
                _cortar(estado, tramo, _motivo_de_fin(eslabon_corrido.motivo))
                await _fin(estado, carpeta, tablero, al_cambiar, ocultar)
                return
            eslabon_corrido.como_termino = corrida.como_termino
            eslabon_corrido.motivo = corrida.motivo
            interrumpido = corrida.como_termino == INTERRUMPIDA
            eslabon_corrido.estado = INTERRUMPIDO if interrumpido else TERMINADO
            if interrumpido:
                _cortar(estado, tramo, _motivo_de_fin(corrida.motivo))
            await _cerrar_eslabon(eslabon_corrido, corrida, tablero, carpeta, ocultar)
            if interrumpido:
                await _fin(estado, carpeta, tablero, al_cambiar, ocultar)
                return
            al_cambiar(estado)
        estado.estado = TERMINADA
        tramo.fin = ahora()
        tramo.motivo_fin = FIN_TERMINADA
        await _fin(estado, carpeta, tablero, al_cambiar, ocultar)
    except asyncio.CancelledError as cancelacion:
        if actual is not None and actual.estado == ESLABON_EN_CURSO and not actual.corridas:
            actual.estado = PENDIENTE  # la detención llegó antes de que el eslabón empezara
        if estado.estado != CORTADA:
            _cortar(estado, tramo, _motivo_de_cancelacion(cancelacion))
        await _fin(estado, carpeta, tablero, al_cambiar, ocultar)
        raise


async def _fin(
    estado: CorridaCadena,
    carpeta: Path,
    tablero: Any,
    al_cambiar: Callable[[CorridaCadena], None],
    ocultar: Callable[[str], str] = lambda texto: texto,
) -> None:
    """Al terminar o cortarse la cadena: completa el resumen con lo que dice el tablero.

    Orden del cierre (spec 009): `completar_resumen` → observaciones → `cerrar_integridad` →
    escribir. Al cerrar una cadena que terminó se guardan las huellas de las actas y el ancla del
    historial; una cortada, que se puede continuar, no los guarda. Desde la spec 011, antes de las
    huellas se escribe `backlog.md`, así que entra en ellas; si no se puede, se avisa y sigue.
    """
    with contextlib.suppress(Exception):  # el tablero no responde: el resumen queda como estaba
        await completar_resumen(estado, carpeta, tablero)
    if estado.estado == TERMINADA:
        with contextlib.suppress(Exception):  # sin tablero no se inventan observaciones
            await comprobar_resultado_de(estado, tablero)
    if estado.estado in (TERMINADA, TERMINADA_CON_OBSERVACIONES):
        try:
            escribir_backlog(carpeta, ocultar, estado.estado)
        except Exception as error:  # el backlog no es motivo para dejar la cadena sin cerrar
            estado.avisos = [*estado.avisos, f"no se pudo escribir backlog.md: {error}"]
        await cerrar_integridad(estado, carpeta, tablero)
    al_cambiar(estado)


async def comprobar_resultado_de(estado: CorridaCadena, tablero: Any) -> None:
    """Comprueba el resultado con lo que dice el tablero (no con lo que dijeron los agentes).

    Si algo no cuadra, la cadena queda `terminada_con_observaciones` con la lista completa. Son
    comprobaciones sobre el resultado: no juzgan la calidad de las stories ni las decisiones.
    """
    estado.observaciones = await observaciones_de(estado, tablero)
    if estado.observaciones:
        estado.estado = TERMINADA_CON_OBSERVACIONES


async def observaciones_de(estado: CorridaCadena, tablero: Any) -> list[str]:
    """Las observaciones del resultado hasta ahora, sin cambiar el estado de la cadena.

    Antes del cierre (la retrospectiva, spec 010) el resumen todavía no tiene el sprint: sale del
    `crear_sprint` aceptado en el historial del Planning.
    """
    sprint_id = (estado.sprint or {}).get("id")
    planning = next((e for e in reversed(estado.eslabones) if e.ceremonia == PLANNING), None)
    historiales = {
        corrida: list(await tablero.ver_historial_de(corrida))
        for eslabon in estado.eslabones
        for corrida in eslabon.corridas
    }
    historial_planning = historiales.get(planning.corridas[-1], []) if planning else []
    if sprint_id is None:
        sprint_id = next(
            (
                e.get("elemento")
                for e in historial_planning
                if e.get("accion") == "crear_sprint" and e.get("resultado") == "aceptado"
            ),
            None,
        )
    sprint = await tablero.ver_sprint(sprint_id) if sprint_id else None
    return comprobar_resultado(
        features=[f["id"] for f in estado.features],
        sprint=sprint,
        historial_planning=historial_planning,
        historiales=historiales,
    )


async def cerrar_integridad(estado: CorridaCadena, carpeta: Path, tablero: Any) -> None:
    """Guarda en `cadena.json` el ancla del historial y la huella de cada archivo de acta.

    Si el tablero no responde, la cadena queda sin ancla (se avisa al verificar, no es un error).
    """
    try:
        ancla = dict(await tablero.ver_integridad())
    except Exception:
        ancla = {}
    estado.historial = ancla if ancla.get("entradas") is not None else None
    estado.huellas = calcular_huellas(carpeta)


async def completar_resumen(estado: CorridaCadena, carpeta: Path, tablero: Any) -> None:
    """Compuerta y sprint del Planning, lo pendiente y los avisos (FR-035, FR-036).

    La compuerta la calculó el motor al empezar el Planning; el sprint y lo pendiente se vuelven a
    leer del tablero, no de lo que dijeron los agentes.
    """
    planning = next((e for e in reversed(estado.eslabones) if e.ceremonia == PLANNING), None)
    acta = None
    if planning is not None and planning.corridas:
        acta = leer_acta(carpeta / planning.corridas[-1] / "acta.json")
    estado.compuerta = acta.get("compuerta") if acta else None
    sprint = dict(acta["sprint"]) if acta and acta.get("sprint") else None
    en_sprint: set[str] = set()
    if sprint is not None and sprint.get("id"):
        datos = await tablero.ver_sprint(sprint["id"])
        stories = [s for s in datos.get("stories", []) if s["estado"] != "Dropped"]
        en_sprint = {s["id"] for s in stories}
        sprint.update(
            capacity=datos["capacity"],
            comprometido=datos["comprometido"],
            sprint_goal=(datos.get("sprint_goal") or "").strip() or None,
            stories=[
                {
                    "story": s["id"],
                    "titulo": s.get("titulo", ""),
                    "story_points": s.get("story_points"),
                    "excepcion_dor": bool(s.get("excepcion_dor")),
                    "motivo_excepcion_dor": s.get("motivo_excepcion_dor"),
                }
                for s in stories
            ],
            capacity_superada=datos["comprometido"] > datos["capacity"],
        )
        sprint["incumplimientos"] = [
            *([SIN_GOAL] if sprint["sprint_goal"] is None else []),
            *(
                [
                    f"se superó la capacity del sprint: comprometido {datos['comprometido']} "
                    f"de {datos['capacity']}"
                ]
                if sprint["capacity_superada"]
                else []
            ),
        ]
    estado.sprint = sprint
    pendiente = []
    for story in await tablero.listar_todas():
        if story["estado"] == "Dropped" or story["id"] in en_sprint or story.get("sprint"):
            continue
        faltan = [c["criterio"] for c in criterios_faltantes(await tablero.ver_story(story["id"]))]
        if faltan:
            pendiente.append(
                {
                    "story": story["id"],
                    "titulo": story.get("titulo", ""),
                    "estado": story["estado"],
                    "criterios_faltantes": faltan,
                }
            )
    estado.pendiente = pendiente
    pares = list(dict.fromkeys(f"{t.proveedor}, {t.modelo}" for t in estado.tramos))
    estado.avisos = (
        [f"{AVISO_PROVEEDOR}: {' → '.join(pares)}"] if len(pares) > 1 else []
    )


async def _cerrar_eslabon(
    eslabon: EslabonCorrido,
    corrida: Corrida,
    tablero: Any,
    carpeta: Path,
    ocultar: Callable[[str], str],
) -> None:
    """Lo que se hace al terminar un eslabón: copia de fundamentos y conteo del tablero."""
    if corrida.documento == ARCHIVO_FUNDAMENTOS:
        try:
            texto = (carpeta / corrida.id / corrida.documento).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            texto = None
        if texto is not None:
            escribir_documento(carpeta, ARCHIVO_FUNDAMENTOS, texto, ocultar)
    try:
        eslabon.conteo = dict(await tablero.ver_resumen())
    except Exception:  # el tablero no responde: el resumen sigue sin ese conteo
        eslabon.conteo = None


# --- continuación y cortes por cierre del SM (research R9) ---

NO_ES_CEREMONIA = (
    "'cadena' no es una ceremonia. Para la cadena: "
    "uv run python -m equipo cadena iniciar --requerimientos <archivo>"
)
CARPETA_ACTAS_CADENA = "actas"


def leer_estado(carpeta: Path) -> CorridaCadena | None:
    """El estado guardado en `<carpeta>/cadena.json`, o None si no se puede leer."""
    datos = leer_acta(carpeta / "cadena.json")
    if datos is None:
        return None
    try:
        return desde_dict(datos)
    except (KeyError, TypeError, ValueError):
        return None


SIN_ESPERA = "No hay ninguna cadena esperando aprobación."


def buscar_pendiente(carpeta_actas: Path) -> tuple[Path, CorridaCadena] | None:
    """La cadena sin terminar (cortada o esperando aprobación; hay una sola), con su carpeta.

    Si hubiera varias, la más reciente.
    """
    for archivo in sorted(carpeta_actas.glob("*/cadena.json"), reverse=True):
        estado = leer_estado(archivo.parent)
        if estado is not None and estado.estado in (CORTADA, ESPERANDO_APROBACION):
            return archivo.parent, estado
    return None


def buscar_esperando(carpeta_actas: Path) -> tuple[Path, CorridaCadena] | None:
    """La cadena que espera aprobación (spec 009), con su carpeta, o None."""
    pendiente = buscar_pendiente(carpeta_actas)
    if pendiente is not None and pendiente[1].estado == ESPERANDO_APROBACION:
        return pendiente
    return None


def cerrar_cadenas_en_curso(carpeta_actas: Path, ocultar: Callable[[str], str]) -> list[str]:
    """Pasa a cortadas las cadenas que quedaron en curso (el SM se cerró de golpe).

    Se llama al arrancar el SM, después de cerrar las actas de las corridas en curso. Devuelve los
    ids que marcó.
    """
    marcadas = []
    for archivo in sorted(carpeta_actas.glob("*/cadena.json")):
        estado = leer_estado(archivo.parent)
        if estado is None or estado.estado != EN_CURSO:
            continue
        ultimo = estado.tramos[-1].inicio if estado.tramos else ahora()
        for eslabon in estado.eslabones:
            if eslabon.estado != ESLABON_EN_CURSO:
                continue
            if not eslabon.corridas:
                eslabon.estado = PENDIENTE  # no llegó a empezar
                continue
            eslabon.estado = INTERRUMPIDO
            eslabon.como_termino, eslabon.motivo = INTERRUMPIDA, MOTIVO_SE_CERRO
            acta = leer_acta(archivo.parent / eslabon.corridas[-1] / "acta.json")
            if acta is not None and acta.get("fin"):
                ultimo = max(ultimo, datetime.fromisoformat(acta["fin"]))
        estado.estado = CORTADA
        if estado.tramos and estado.tramos[-1].fin is None:
            estado.tramos[-1].fin = ultimo
            estado.tramos[-1].motivo_fin = MOTIVO_SE_CERRO
        escribir_acta_cadena(archivo.parent, estado, ocultar)
        marcadas.append(estado.id)
    return marcadas
