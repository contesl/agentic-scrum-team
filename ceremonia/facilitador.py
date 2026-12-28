"""El SM facilita ceremonias y la cadena: las arranca en segundo plano y las detiene (R3, R4, R8).

Los turnos van por A2A y las lecturas del tablero por MCP, como `sm`. El motor y el runner no
hacen red: acá se arman las funciones que usan.
"""

import asyncio
import contextlib
import json
from collections.abc import Awaitable, Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path

import httpx2
from a2a.types import InvalidParamsError
from mcp_types import TextContent

from agente.bucle import Pedido
from agente.cliente_a2a import enviar
from agente.configuracion import ConfigAgente, cargar_agente, leer_direcciones
from agente.entorno import Entorno, ErrorConfiguracion
from agente.herramientas import conectar_tablero
from agente.proveedores import Proveedor
from agente.registro import Registro
from ceremonia.acta import (
    Corrida,
    ahora,
    cerrar_actas_en_curso,
    escribir_acta,
    escribir_documento,
)
from ceremonia.acta_cadena import (
    APROBADA,
    CORTADA,
    DESCARTADA,
    ESLABON_EN_CURSO,
    ESPERANDO_APROBACION,
    RECHAZADA,
    escribir_acta_cadena,
)
from ceremonia.agenda import CADENA, Agenda, cargar_agenda, para_vuelta
from ceremonia.cadena import (
    NO_ES_CEREMONIA,
    RETROSPECTIVA,
    SIN_ESPERA,
    ConfigCadena,
    EntradaEslabon,
    Eslabon,
    aplicar_stories,
    buscar_esperando,
    buscar_pendiente,
    cargar_cadena,
    cerrar_cadenas_en_curso,
    cerrar_integridad,
    config_desde_dict,
    correr_cadena,
    crear_estado,
    leer_codigo,
    primer_eslabon_sin_terminar,
    reanudar,
)
from ceremonia.compuerta import Parametros
from ceremonia.contexto import crear_lector
from ceremonia.motor import Tablero, ejecutar, limites_efectivos
from ceremonia.retrospectiva import Revision, revision_de_cadena

CARPETA_ACTAS = "actas"
TIEMPO_TARJETA = 5
SOLO_EL_SM = "Solo el Scrum Master facilita ceremonias."
SOLO_EN_LA_CADENA = "La retrospectiva solo corre dentro de la cadena."
DETENIDA = "detenida por el usuario"
SE_DETUVO = "se detuvo el SM"
HERRAMIENTA_ESTIMAR = "estimar_story"
HERRAMIENTA_CREAR = "crear_story"
SIN_FEATURES = (
    "El tablero no tiene ninguna Feature. Cargala con: "
    "uv run python -m tablero.admin cargar-feature <archivo>"
)
SIN_REQUERIMIENTOS = "El archivo de requerimientos técnicos está vacío."


def tablero_usado(por_estado: dict) -> str:
    """El rechazo de una cadena nueva sobre un tablero que ya tiene stories, con su conteo."""
    conteo = ", ".join(f"{e} {n}" for e, n in por_estado.items() if n)
    return (
        f"El tablero ya tiene stories ({conteo}) y una cadena nueva parte sin ninguna. "
        "Para empezar de cero, con el equipo detenido: "
        "uv run python -m tablero.admin reiniciar --si y después "
        "uv run python -m tablero.admin cargar-feature <archivo>. "
        "Para seguir una cadena cortada: uv run python -m equipo cadena continuar"
    )


SIN_PENDIENTE = "No hay ninguna cadena sin terminar."
SIN_CADENA_EN_CURSO = "No hay ninguna cadena en curso."
SIN_CEREMONIA_EN_CURSO = "No hay ninguna ceremonia en curso."
CEREMONIA = "ceremonia"


def rechazar_ceremonias(
    procesar: Callable[[Pedido], Awaitable[str]],
) -> Callable[[Pedido], Awaitable[str]]:
    """Para los agentes que no facilitan: rechazan facilitar, detener y la cadena (FR-004)."""

    async def procesar_sin_ceremonias(pedido: Pedido) -> str:
        if pedido.facilitar is not None or pedido.detener_ceremonia or pedido.cadena is not None:
            raise InvalidParamsError(SOLO_EL_SM)
        return await procesar(pedido)

    return procesar_sin_ceremonias


async def levantado(url: str) -> bool:
    """Si el agente responde su Agent Card."""
    try:
        async with httpx2.AsyncClient(timeout=TIEMPO_TARJETA) as http:
            respuesta = await http.get(f"{url}.well-known/agent-card.json")
    except Exception:
        return False
    return respuesta.status_code == 200


def _tablero(config: ConfigAgente, id: str, registro: Registro | None = None) -> Tablero:
    """Lecturas del tablero con la identidad del facilitador y la ceremonia en curso.

    También registra en el tablero qué ceremonia está en curso (spec 013): lo hace este programa,
    con la credencial del SM, y no una herramienta de los agentes.
    """

    async def registrar_ceremonia(ceremonia: str | None) -> None:
        try:
            async with conectar_tablero(
                config.url_tablero, config.identidad.agente, config.clave_tablero, None
            ) as cliente:
                respuesta = await cliente.call_tool("registrar_ceremonia", {"ceremonia": ceremonia})
            if respuesta.is_error:
                texto = "".join(p.text for p in respuesta.content if isinstance(p, TextContent))
                raise RuntimeError(texto)
        except Exception as error:
            if registro is not None:
                registro.evento(
                    "aviso", f"No se pudo registrar la ceremonia en curso en el tablero: {error}"
                )
            raise

    async def llamar(herramienta: str, argumentos: dict) -> dict:
        async with conectar_tablero(
            config.url_tablero, config.identidad.agente, config.clave_tablero, id
        ) as cliente:
            respuesta = await cliente.call_tool(herramienta, argumentos)
        texto = "".join(p.text for p in respuesta.content if isinstance(p, TextContent))
        if respuesta.is_error:
            raise RuntimeError(f"El tablero rechazó {herramienta}: {texto}")
        return json.loads(texto)

    async def listar_stories(estado: str) -> list[dict]:
        return (await llamar("listar_stories", {"estado": estado}))["stories"]

    async def ver_story(story: str) -> dict:
        return (await llamar("ver_story", {"story": story}))["story"]

    async def ver_historial() -> list[dict]:
        return (await llamar("ver_historial", {"ceremonia": id}))["historial"]

    async def listar_todas() -> list[dict]:
        return (await llamar("listar_stories", {}))["stories"]

    async def listar_features() -> list[dict]:
        return (await llamar("listar_features", {}))["features"]

    async def ver_feature(feature: str) -> dict:
        return (await llamar("ver_feature", {"feature": feature}))["feature"]

    async def ver_resumen() -> dict:
        return (await llamar("ver_resumen", {}))["por_estado"]

    async def listar_sprints() -> list[dict]:
        return (await llamar("listar_sprints", {}))["sprints"]

    async def ver_sprint(sprint: str) -> dict:
        return (await llamar("ver_sprint", {"sprint": sprint}))["sprint"]

    async def ver_historial_de(ceremonia: str) -> list[dict]:
        return (await llamar("ver_historial", {"ceremonia": ceremonia}))["historial"]

    async def ver_integridad() -> dict:
        datos = await llamar("ver_integridad", {})
        return {c: datos.get(c) for c in ("entradas", "ultima_entrada", "ultimo_hash", "origen")}

    return Tablero(
        listar_stories,
        ver_story,
        ver_historial,
        listar_features=listar_features,
        ver_feature=ver_feature,
        listar_todas=listar_todas,
        ver_resumen=ver_resumen,
        listar_sprints=listar_sprints,
        ver_sprint=ver_sprint,
        ver_integridad=ver_integridad,
        ver_historial_de=ver_historial_de,
        registrar_ceremonia=registrar_ceremonia,
    )


@dataclass
class _Preparada:
    """Una corrida lista para correr: su agenda, su carpeta y su corrida inicial."""

    agenda: Agenda
    corrida: Corrida
    carpeta: Path


def crear_facilitador(
    config: ConfigAgente,
    entorno: Entorno,
    proveedor: Proveedor,
    raiz: Path,
    procesar: Callable[[Pedido], Awaitable[str]],
    registro: Registro,
) -> tuple[Callable[[Pedido], Awaitable[str]], Callable[[], Awaitable[None]]]:
    """Devuelve `procesar` envuelto (facilitar, detener y la cadena) y `apagar`."""
    equipo, urls, _ = leer_direcciones(raiz)
    propio = config.identidad.agente
    carpeta_actas = raiz / CARPETA_ACTAS
    # La única tarea en curso: una ceremonia o una cadena (FR-008).
    en_curso: dict = {"tarea": None, "id": None, "tipo": None}

    for id in cerrar_actas_en_curso(carpeta_actas, registro.ocultar):
        registro.evento(
            "aviso", f"El acta {id} había quedado en curso: se marcó como interrumpida."
        )
    for id in cerrar_cadenas_en_curso(carpeta_actas, registro.ocultar):
        registro.evento("aviso", f"La cadena {id} había quedado en curso: se marcó como cortada.")
    # Si este programa se cerró a la fuerza en medio de una ceremonia, el tablero sigue creyendo
    # que está en curso: al arrancar, ninguna lo está (spec 013). Es lo mejor que se puede hacer:
    # si el tablero no responde, el próximo arranque o la próxima ceremonia lo corrige.
    try:
        with ThreadPoolExecutor(1) as hilo:
            hilo.submit(
                lambda: asyncio.run(_tablero(config, "-").registrar_ceremonia(None))
            ).result(timeout=15)
    except Exception:
        pass

    def con_herramienta(agenda: Agenda, herramienta: str) -> tuple[str, ...]:
        return tuple(
            id for id in agenda.participantes if herramienta in cargar_agente(raiz, id).herramientas
        )

    def nuevo_id(nombre: str) -> str:
        return f"{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}_{nombre}"

    async def id_libre(nombre: str, carpeta_base: Path) -> str:
        id = nuevo_id(nombre)
        while (carpeta_base / id).exists():  # otra corrida terminó en este segundo
            await asyncio.sleep(0.2)
            id = nuevo_id(nombre)
        return id

    def parametros_sueltos() -> Parametros:
        """Una ceremonia suelta usa los parámetros de cadena.yaml (research R11)."""
        try:
            return cargar_cadena(raiz, equipo).parametros
        except ErrorConfiguracion:
            return Parametros()

    def error_de_uso(error: ErrorConfiguracion) -> InvalidParamsError:
        return InvalidParamsError("\n".join(error.problemas))

    def en_marcha() -> bool:
        tarea = en_curso["tarea"]
        return tarea is not None and not tarea.done()

    def exigir_libre() -> None:
        if not en_marcha():
            return
        if en_curso["tipo"] == CADENA:
            raise InvalidParamsError(
                f"Ya hay una cadena en curso: {en_curso['id']}. Esperá a que termine o "
                "detenela con: uv run python -m equipo cadena --detener"
            )
        raise InvalidParamsError(
            f"Ya hay una ceremonia en curso: {en_curso['id']}. Esperá a que termine o "
            "detenela con: uv run python -m equipo ceremonia --detener"
        )

    async def exigir_levantados(ids: list[str]) -> None:
        otros = [id for id in dict.fromkeys(ids) if id != propio]
        levantados = await asyncio.gather(*(levantado(urls[id]) for id in otros))
        faltan = [id for id, arriba in zip(otros, levantados, strict=True) if not arriba]
        if faltan:
            nombres = ", ".join(f"{equipo[id].nombre} ({id})" for id in faltan)
            raise InvalidParamsError(
                f"No están levantados: {nombres}. Levantá el equipo con: "
                "uv run python -m equipo levantar"
            )

    # --- una corrida (de una ceremonia suelta o de un eslabón) ---

    async def preparar_corrida(
        agenda: Agenda,
        nombre: str,
        vuelta: int,
        limites: dict,
        carpeta_base: Path,
        id_cadena: str | None,
    ) -> _Preparada:
        id = await id_libre(nombre, carpeta_base)
        corrida = Corrida(
            id=id,
            ceremonia=nombre,
            objetivo=agenda.objetivo,
            participantes={p: equipo[p].nombre for p in agenda.participantes},
            inicio=ahora(),
            proveedor=proveedor.nombre,
            modelo=proveedor.modelo,
            limites=limites,
            cadena=id_cadena,
            vuelta=vuelta,
        )
        try:
            escribir_acta(carpeta_base / id, corrida, registro.ocultar)
        except OSError as error:
            registro.evento("error", f"No se pudo escribir el acta de {id}: {error}")
        return _Preparada(agenda, corrida, carpeta_base / id)

    async def correr(
        preparada: _Preparada,
        parametros: Parametros,
        carpeta_cadena: Path | None = None,
        pendientes: dict[str, str] | None = None,
        revision: Revision | None = None,
    ) -> Corrida:
        """Corre la ceremonia hasta el final y deja su acta. Devuelve la corrida terminada."""
        agenda, corrida, carpeta = preparada.agenda, preparada.corrida, preparada.carpeta
        id = corrida.id
        ruta = f"{carpeta_cadena.name}/{id}" if carpeta_cadena is not None else id
        pasos_vistos = 0

        def al_cambiar(corrida: Corrida) -> None:
            nonlocal pasos_vistos
            for paso in corrida.pasos[pasos_vistos:]:
                story = f" — {paso.story}" if paso.story else ""
                registro.evento(
                    "ceremonia", f"Ceremonia {id}: paso {paso.numero} {paso.nombre}{story}"
                )
            pasos_vistos = len(corrida.pasos)
            try:
                escribir_acta(carpeta, corrida, registro.ocultar)
            except OSError as error:
                registro.evento("error", f"No se pudo escribir el acta de {id}: {error}")

        async def hablar(
            agente: str,
            texto: str,
            sin_consultas: bool = False,
            max_stories_nuevas: int | None = None,
        ) -> str:
            metadata: dict = {"ceremonia": id, "remitente": propio}
            if sin_consultas:
                metadata["sin_consultas"] = True
            if max_stories_nuevas is not None:
                metadata["max_stories_nuevas"] = max_stories_nuevas
            respuesta, _ = await enviar(
                urls[agente],
                texto,
                conversacion=f"{id}/{agente}",
                metadata=metadata,
                tiempo=entorno.tiempo_maximo_turno,
                clave=config.clave_a2a,
            )
            return respuesta

        def al_documento(archivo: str, texto: str) -> None:
            escribir_documento(carpeta, archivo, texto, registro.ocultar)

        tablero = _tablero(config, id, registro)
        al_cambiar(corrida)
        registro.evento("ceremonia", f"Ceremonia {id}: empieza. Acta: {CARPETA_ACTAS}/{ruta}/")
        try:
            await ejecutar(
                agenda,
                corrida,
                hablar,
                tablero,
                equipo,
                al_cambiar=al_cambiar,
                puede_estimar=con_herramienta(agenda, HERRAMIENTA_ESTIMAR),
                datos_contexto=crear_lector(
                    para_vuelta(agenda, corrida.vuelta).contexto,
                    tablero,
                    carpeta_cadena,
                    f"{CARPETA_ACTAS}/{carpeta_cadena.name}" if carpeta_cadena else None,
                    pendientes,
                ),
                limite_contexto=entorno.max_caracteres_contexto,
                al_documento=al_documento,
                parametros=parametros,
                puede_crear=con_herramienta(agenda, HERRAMIENTA_CREAR),
                revision=revision,
            )
        finally:
            como = corrida.como_termino + (f" ({corrida.motivo})" if corrida.motivo else "")
            registro.evento("ceremonia", f"Ceremonia {id}: terminó, {como}.")
        return corrida

    # --- ceremonia suelta ---

    async def facilitar(pedido: Pedido) -> str:
        nombre = pedido.facilitar
        if nombre == CADENA:
            raise InvalidParamsError(NO_ES_CEREMONIA)
        if nombre == RETROSPECTIVA:  # no tendría cadena que revisar (spec 010)
            raise InvalidParamsError(SOLO_EN_LA_CADENA)
        if nombre not in config.facilita:
            facilitadas = ", ".join(c for c in config.facilita if c != CADENA)
            raise InvalidParamsError(
                f"No facilito la ceremonia '{nombre}'. Ceremonias que facilito: {facilitadas}."
            )
        exigir_libre()
        try:
            agenda = cargar_agenda(raiz, nombre, equipo)
        except ErrorConfiguracion as error:
            raise error_de_uso(error) from None
        await exigir_levantados(list(agenda.participantes))

        limites = limites_efectivos(agenda, pedido.stories)
        preparada = await preparar_corrida(agenda, nombre, 1, limites, carpeta_actas, None)
        id = preparada.corrida.id
        en_curso.update(
            id=id,
            tipo=CEREMONIA,
            tarea=asyncio.create_task(correr(preparada, parametros_sueltos())),
        )
        return f"Ceremonia iniciada: {id}\nActa: {CARPETA_ACTAS}/{id}/"

    # --- cadena ---

    def participantes_de(config_cadena: ConfigCadena) -> list[str]:
        """Los participantes de todos los eslabones, en orden de aparición."""
        ids: list[str] = []
        for nombre in dict.fromkeys(e.ceremonia for e in config_cadena.eslabones):
            try:
                ids += cargar_agenda(raiz, nombre, equipo).participantes
            except ErrorConfiguracion as error:
                raise error_de_uso(error) from None
        return ids

    async def features_del_tablero() -> list[dict]:
        features = await _tablero(config, nuevo_id(CADENA)).listar_features()
        if not features:
            raise InvalidParamsError(SIN_FEATURES)
        return features

    def al_cambiar_cadena(carpeta: Path, id: str) -> Callable:
        visto: dict = {"eslabon": None}

        def al_cambiar(estado) -> None:
            actual = next((e for e in estado.eslabones if e.estado == ESLABON_EN_CURSO), None)
            clave = (actual.numero, len(actual.corridas)) if actual is not None else None
            if actual is not None and clave != visto["eslabon"]:
                registro.evento(
                    "ceremonia", f"Cadena {id}: eslabón {actual.numero} {actual.titulo}"
                )
            visto["eslabon"] = clave
            try:
                escribir_acta_cadena(carpeta, estado, registro.ocultar)
            except OSError as error:
                registro.evento("error", f"No se pudo escribir el acta de la cadena {id}: {error}")

        return al_cambiar

    def arrancar_cadena(estado, config_cadena: ConfigCadena, carpeta: Path) -> None:
        tablero_cadena = _tablero(config, estado.id)
        al_cambiar = al_cambiar_cadena(carpeta, estado.id)

        async def correr_eslabon(eslabon: Eslabon, entrada: EntradaEslabon) -> Corrida:
            agenda = cargar_agenda(raiz, eslabon.ceremonia, equipo)
            cambios = {}
            if eslabon.max_turnos is not None:
                cambios["max_turnos"] = eslabon.max_turnos
            if eslabon.max_stories is not None:
                cambios["max_stories"] = eslabon.max_stories
            agenda = replace(agenda, **cambios)
            parametros = entrada.config.parametros
            limites = limites_efectivos(agenda, None, parametros.max_fallidos_seguidos)
            preparada = await preparar_corrida(
                agenda, eslabon.ceremonia, eslabon.vuelta, limites, carpeta, estado.id
            )
            entrada.empezo(preparada.corrida.id)
            revision = None
            if eslabon.ceremonia == RETROSPECTIVA:
                revision = await asyncio.to_thread(
                    revision_de_cadena, raiz, estado.id, entrada.observaciones
                )
                for falta in revision.faltantes:
                    registro.evento("aviso", f"Retrospectiva sin {falta}.")
            return await correr(preparada, parametros, carpeta, dict(entrada.pendientes), revision)

        async def correr_todo() -> None:
            registro.evento("ceremonia", f"Cadena {estado.id}: empieza. Acta: actas/{estado.id}/")
            try:
                await correr_cadena(
                    estado,
                    config_cadena,
                    correr_eslabon,
                    tablero_cadena,
                    al_cambiar,
                    carpeta,
                    registro.ocultar,
                )
            finally:
                registro.evento("ceremonia", f"Cadena {estado.id}: {estado.estado}.")

        en_curso.update(id=estado.id, tipo=CADENA, tarea=asyncio.create_task(correr_todo()))

    async def iniciar_cadena(pedido: Pedido) -> str:
        exigir_libre()
        pendiente = buscar_pendiente(carpeta_actas)
        if pendiente is not None:
            _, cortada = pendiente
            eslabon = primer_eslabon_sin_terminar(cortada)
            donde = f"eslabón {eslabon.numero}: {eslabon.titulo}" if eslabon else "el final"
            situacion = "espera aprobación" if cortada.estado == ESPERANDO_APROBACION else "cortada"
            raise InvalidParamsError(
                f"Hay una cadena sin terminar: {cortada.id} ({situacion} en el {donde}). "
                "Continuala con: uv run python -m equipo cadena continuar, o descartala con: "
                "uv run python -m equipo cadena descartar"
            )
        try:
            config_cadena = cargar_cadena(raiz, equipo)
        except ErrorConfiguracion as error:
            raise error_de_uso(error) from None
        if pedido.stories is not None:
            config_cadena = aplicar_stories(config_cadena, pedido.stories)
        await exigir_levantados(participantes_de(config_cadena))
        features = await features_del_tablero()
        por_estado = await _tablero(config, nuevo_id(CADENA)).ver_resumen()
        if sum(por_estado.values()):
            raise InvalidParamsError(tablero_usado(por_estado))
        requerimientos = pedido.requerimientos or ""
        if not requerimientos.strip():
            raise InvalidParamsError(SIN_REQUERIMIENTOS)

        id = await id_libre(CADENA, carpeta_actas)
        carpeta = carpeta_actas / id
        escribir_documento(carpeta, "requerimientos.md", requerimientos, registro.ocultar)
        estado = crear_estado(
            id,
            config_cadena,
            pedido.requerimientos_archivo or "requerimientos.md",
            features,
            proveedor.nombre,
            proveedor.modelo,
            pedido.stories,
            codigo=await asyncio.to_thread(leer_codigo, raiz),
        )
        escribir_acta_cadena(carpeta, estado, registro.ocultar)
        arrancar_cadena(estado, config_cadena, carpeta)
        return f"Cadena iniciada: {id}\nActa: {CARPETA_ACTAS}/{id}/"

    async def continuar_cadena() -> str:
        exigir_libre()
        pendiente = buscar_pendiente(carpeta_actas)
        if pendiente is None:
            raise InvalidParamsError(SIN_PENDIENTE)
        carpeta, estado = pendiente
        if estado.estado == ESPERANDO_APROBACION:  # no se salta la aprobación
            raise InvalidParamsError(
                f"La cadena {estado.id} espera tu aprobación: uv run python -m equipo cadena "
                'aprobar, o cadena rechazar "<motivo>".'
            )
        config_cadena = config_desde_dict(estado.config)
        await exigir_levantados(participantes_de(config_cadena))
        await features_del_tablero()
        desde = primer_eslabon_sin_terminar(estado)
        reanudar(estado, proveedor.nombre, proveedor.modelo)
        escribir_acta_cadena(carpeta, estado, registro.ocultar)
        arrancar_cadena(estado, config_cadena, carpeta)
        donde = f"{desde.numero}: {desde.titulo}" if desde else "el final"
        return (
            f"Cadena continuada: {estado.id} (desde el eslabón {donde})\n"
            f"Acta: {CARPETA_ACTAS}/{estado.id}/"
        )

    def esperando_aprobacion() -> tuple[Path, object]:
        """La cadena que espera aprobación y su pedido, o un error de uso."""
        esperando = buscar_esperando(carpeta_actas)
        if esperando is None or not esperando[1].aprobacion_pendiente:
            raise InvalidParamsError(SIN_ESPERA)
        return esperando

    async def aprobar_cadena() -> str:
        exigir_libre()
        carpeta, estado = esperando_aprobacion()
        eslabon = estado.eslabones[estado.aprobacion_pendiente["eslabon"]]
        config_cadena = config_desde_dict(estado.config)
        await exigir_levantados(participantes_de(config_cadena))
        await features_del_tablero()
        eslabon.aprobacion = {
            **eslabon.aprobacion,
            "estado": APROBADA,
            "momento": ahora().isoformat(),
            "motivo": None,
        }
        estado.aprobacion_pendiente = None
        desde = primer_eslabon_sin_terminar(estado)
        reanudar(estado, proveedor.nombre, proveedor.modelo)
        escribir_acta_cadena(carpeta, estado, registro.ocultar)
        arrancar_cadena(estado, config_cadena, carpeta)
        donde = f"{desde.numero}: {desde.titulo}" if desde else "el final"
        return (
            f"Cadena aprobada: {estado.id} (sigue desde el eslabón {donde})\n"
            f"Acta: {CARPETA_ACTAS}/{estado.id}/"
        )

    async def rechazar_cadena(motivo: str | None) -> str:
        if not (motivo or "").strip():
            raise InvalidParamsError('Indicá el motivo: cadena rechazar "<motivo>".')
        exigir_libre()
        carpeta, estado = esperando_aprobacion()
        motivo = motivo.strip()
        eslabon = estado.eslabones[estado.aprobacion_pendiente["eslabon"]]
        eslabon.aprobacion = {
            **eslabon.aprobacion,
            "estado": RECHAZADA,
            "momento": ahora().isoformat(),
            "motivo": motivo,
        }
        estado.aprobacion_pendiente = None
        estado.estado = CORTADA
        estado.tramos[-1].motivo_fin = f"aprobación rechazada: {motivo}"
        escribir_acta_cadena(carpeta, estado, registro.ocultar)
        return (
            f"Cadena rechazada: {estado.id} ({motivo}). "
            "Descartala con: uv run python -m equipo cadena descartar, o corregí lo que haga "
            "falta y seguila con: uv run python -m equipo cadena continuar"
        )

    async def descartar_cadena() -> str:
        pendiente = buscar_pendiente(carpeta_actas)
        if pendiente is None:
            raise InvalidParamsError(SIN_PENDIENTE)
        carpeta, estado = pendiente
        estado.estado = DESCARTADA
        await cerrar_integridad(estado, carpeta, _tablero(config, estado.id))
        escribir_acta_cadena(carpeta, estado, registro.ocultar)
        return f"Cadena {estado.id} descartada."

    # --- detener ---

    async def detener(solo_cadena: bool) -> str:
        """Cancela lo que está en curso y espera a que complete el acta."""
        if not en_marcha() or (solo_cadena and en_curso["tipo"] != CADENA):
            return SIN_CADENA_EN_CURSO if solo_cadena else SIN_CEREMONIA_EN_CURSO
        tipo, id = en_curso["tipo"], en_curso["id"]
        await cancelar(DETENIDA)
        quien = "Cadena" if tipo == CADENA else "Ceremonia"
        return f"{quien} {id} detenida. Acta: {CARPETA_ACTAS}/{id}/"

    async def cancelar(motivo: str) -> None:
        if not en_marcha():
            return
        tarea = en_curso["tarea"]
        tarea.cancel(motivo)
        with contextlib.suppress(asyncio.CancelledError):
            await tarea

    async def atender_cadena(pedido: Pedido) -> str:
        if pedido.cadena == "iniciar":
            return await iniciar_cadena(pedido)
        if pedido.cadena == "continuar":
            return await continuar_cadena()
        if pedido.cadena == "descartar":
            return await descartar_cadena()
        if pedido.cadena == "aprobar":
            return await aprobar_cadena()
        if pedido.cadena == "rechazar":
            return await rechazar_cadena(pedido.motivo)
        return await detener(solo_cadena=True)

    async def procesar_con_ceremonias(pedido: Pedido) -> str:
        if pedido.facilitar is None and not pedido.detener_ceremonia and pedido.cadena is None:
            return await procesar(pedido)
        registro.evento("recibido", f"usuario: {pedido.texto}", pedido)
        if pedido.cadena is not None:
            if CADENA not in config.facilita:
                facilitadas = ", ".join(config.facilita)
                raise InvalidParamsError(
                    f"No facilito la cadena. Ceremonias que facilito: {facilitadas}."
                )
            texto = await atender_cadena(pedido)
        elif pedido.facilitar is not None:
            texto = await facilitar(pedido)
        else:
            texto = await detener(solo_cadena=False)
        registro.evento("respuesta", texto, pedido)
        return texto

    async def apagar() -> None:
        await cancelar(SE_DETUVO)

    return procesar_con_ceremonias, apagar
