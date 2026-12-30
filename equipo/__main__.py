"""Comandos del usuario: python -m equipo levantar | detener | mensaje | ceremonia | cadena…"""

import argparse
import asyncio
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from agente.cliente_a2a import ErrorConsulta, enviar
from agente.configuracion import EQUIPO_YAML, leer_direcciones
from agente.entorno import ErrorConfiguracion, cargar_entorno
from ceremonia.acta import (
    COMO_TERMINO_TEXTO,
    EN_CURSO,
    INTERRUMPIDA,
    evidencia_de,
    leer_acta,
    marcas_de,
)
from ceremonia.acta_cadena import (
    CORTADA,
    ESPERANDO_APROBACION,
    TERMINADA,
    TERMINADA_CON_OBSERVACIONES,
)
from ceremonia.acta_cadena import EN_CURSO as CADENA_EN_CURSO
from ceremonia.agenda import CADENA, cargar_agenda
from ceremonia.backlog import (
    BACKLOG_MD,
    ErrorBacklog,
    armar_backlog,
    escribir_backlog,
    reconstruir_backlog,
)
from ceremonia.cadena import NO_ES_CEREMONIA, SIN_ESPERA, buscar_esperando, cargar_cadena
from ceremonia.facilitador import CARPETA_ACTAS, levantado
from ceremonia.huellas import (
    ALTERADA,
    ANTERIOR,
    CADENA_JSON,
    INTEGRA,
    NO_CERRADA,
    huella_de,
    sin_retrospectiva,
    verificar_huellas,
)
from ceremonia.retrospectiva import (
    ErrorPropuestas,
    PropuestasDeCadena,
    buscar_decision,
    escribir_decision,
    leer_decisiones,
    propuestas_de_cadena,
)
from equipo import lanzador
from tablero.claves import leer_clave_a2a
from tablero.configuracion import IDENTIDAD_USUARIO, validar_ceremonia
from validacion.informe import (
    armar_markdown_comparacion,
    comparar,
    escribir,
    medir_cadena,
    resumen_comparacion,
    resumen_terminal,
)
from validacion.lector import ErrorMedicion, leer_cadena, listar_cadenas, validar_id
from validacion.metricas import medir as calcular_metricas


def mandar_mensaje(
    raiz: Path, id: str, texto: str, ceremonia: str | None, conversacion: str | None
) -> int:
    equipo, urls, _ = leer_direcciones(raiz)
    problemas = []
    if id not in equipo:
        problemas.append(
            f"El agente '{id}' no está en {EQUIPO_YAML}. Agentes válidos: {', '.join(equipo)}."
        )
    if not texto.strip():
        problemas.append("El mensaje no tiene texto.")
    motivo = validar_ceremonia(ceremonia)
    if motivo is not None:
        problemas.append(motivo)
    if problemas:
        raise ErrorConfiguracion(problemas)

    metadata = {} if ceremonia is None else {"ceremonia": ceremonia}
    tiempo = cargar_entorno(raiz).tiempo_maximo_mensaje
    nombre = equipo[id].nombre
    try:
        respuesta, conversacion = asyncio.run(
            enviar(
                urls[id],
                texto,
                conversacion=conversacion,
                metadata=metadata,
                tiempo=tiempo,
                clave=leer_clave_a2a(raiz),
            )
        )
    except ErrorConsulta as error:
        mensajes = {
            "no_disponible": (
                f"{nombre} no está levantado en {urls[id]}. Levantalo con: "
                f"uv run python -m equipo levantar {id}"
            ),
            "tiempo": f"{nombre} no respondió en {tiempo:g} segundos.",
            "error": f"{nombre}: {error}",
        }
        raise ErrorConfiguracion([mensajes[error.tipo]]) from None
    print(respuesta)
    print(f"(conversación: {conversacion})")
    return 0


# --- ceremonia (spec 003, contracts/comando.md) ---

FACILITADOR = "sm"  # a quién se le pide detener la ceremonia en curso
TIEMPO_FACILITAR = 60
ESPERA_AVANCE = 1.0
_PATRON_INICIADA = re.compile(r"Ceremonia iniciada: (\S+)")


def _esperar() -> None:
    time.sleep(ESPERA_AVANCE)


def _pedir(raiz: Path, id: str, texto: str, metadata: dict) -> str:
    equipo, urls, _ = leer_direcciones(raiz)
    nombre = equipo[id].nombre
    try:
        respuesta, _ = asyncio.run(
            enviar(
                urls[id],
                texto,
                metadata=metadata,
                tiempo=TIEMPO_FACILITAR,
                clave=leer_clave_a2a(raiz),
            )
        )
    except ErrorConsulta as error:
        mensajes = {
            "no_disponible": (
                f"{nombre} no está levantado en {urls[id]}. Levantá el equipo con: "
                "uv run python -m equipo levantar"
            ),
            "tiempo": f"{nombre} no respondió en {TIEMPO_FACILITAR} segundos.",
            "error": f"{nombre}: {error}",
        }
        raise ErrorConfiguracion([mensajes[error.tipo]]) from None
    return respuesta


def _linea_turno(turno: dict, nombres: dict) -> str:
    quien = nombres.get(turno["agente"], turno["agente"])
    texto = {
        "paso": "(pasó)",
        "sin_respuesta": "(no respondió)",
        "falla": f"(falla: {turno['texto']})",
    }.get(turno["resultado"], turno["texto"])
    return f"  #{turno['numero']} {quien}: " + "\n      ".join(texto.splitlines() or [""])


def _mostrar_avance(datos: dict, mostrados: dict[int, int], estimaciones: set[int]) -> None:
    nombres = datos.get("participantes") or {}
    pasos = datos["pasos"]
    terminada = datos["como_termino"] != EN_CURSO
    for indice, paso in enumerate(pasos):
        if indice not in mostrados:
            story = f" — {paso['story']}" if paso["story"] else ""
            print(f"[Paso {paso['numero']} {paso['nombre']}{story}]", flush=True)
            mostrados[indice] = 0
        for turno in paso["turnos"][mostrados[indice] :]:
            print(_linea_turno(turno, nombres), flush=True)
        mostrados[indice] = len(paso["turnos"])
        completo = terminada or indice < len(pasos) - 1
        estimacion = paso.get("estimacion")
        if completo and estimacion and indice not in estimaciones:
            estimaciones.add(indice)
            if estimacion["final"] is None:
                print(f"Estimación de {paso['story']}: sin valor final.", flush=True)
            else:
                quien = estimacion["registrado_por"]
                registrada = f" (registrada por {nombres.get(quien, quien)})" if quien else ""
                print(
                    f"Estimación de {paso['story']}: {estimacion['final']} story points"
                    f"{registrada}.",
                    flush=True,
                )


def _mostrar_resumen(datos: dict) -> None:
    como = COMO_TERMINO_TEXTO.get(datos["como_termino"], datos["como_termino"])
    if datos["motivo"]:
        como += f": {datos['motivo']}"
    turnos = f"{datos['turnos_usados']} de {datos['limites']['max_turnos']} turnos"
    print(f"Ceremonia {datos['id']} terminada: {como} ({turnos}).")
    for resultado in datos["resultados"]:
        faltan = resultado["criterios_faltantes"]
        if faltan:
            detalle = f" — faltan los criterios {', '.join(map(str, faltan))}"
        elif resultado["story_points"] is not None:
            detalle = f" ({resultado['story_points']} story points)"
        else:
            detalle = ""
        print(f"  {resultado['story']}: {resultado['estado_final']}{detalle}")
    if datos["no_tratadas"]:
        print(f"  No tratadas: {', '.join(datos['no_tratadas'])}")
    print(f"Acta: {CARPETA_ACTAS}/{datos['id']}/acta.md", flush=True)


def seguir_avance(raiz: Path, id: str, url: str, nombre: str, tiempo: float) -> int:
    """Muestra el avance leyendo el acta hasta que la ceremonia termina."""
    ruta = raiz / CARPETA_ACTAS / id / "acta.json"
    mostrados: dict[int, int] = {}
    estimaciones: set[int] = set()
    anterior = None
    ultimo_cambio = time.monotonic()
    try:
        while True:
            datos = leer_acta(ruta)
            if datos is not None:
                if datos != anterior:
                    anterior, ultimo_cambio = datos, time.monotonic()
                _mostrar_avance(datos, mostrados, estimaciones)
                if datos["como_termino"] != EN_CURSO:
                    _mostrar_resumen(datos)
                    return 1 if datos["como_termino"] == INTERRUMPIDA else 0
            if time.monotonic() - ultimo_cambio > tiempo:
                if not asyncio.run(levantado(url)):
                    print(
                        f"El {nombre} dejó de responder. El acta quedó en {CARPETA_ACTAS}/{id}/",
                        file=sys.stderr,
                    )
                    return 1
                ultimo_cambio = time.monotonic()
            _esperar()
    except KeyboardInterrupt:
        print(
            "La ceremonia sigue. Para detenerla: uv run python -m equipo ceremonia --detener. "
            f"Acta: {CARPETA_ACTAS}/{id}/",
            file=sys.stderr,
        )
        return 1


def ceremonia(raiz: Path, nombre: str | None, stories: int | None, detener: bool) -> int:
    problemas = []
    if nombre == CADENA:
        raise ErrorConfiguracion([NO_ES_CEREMONIA])
    if detener and (nombre is not None or stories is not None):
        problemas.append("--detener no va con el nombre de una ceremonia ni con --stories.")
    elif not detener and nombre is None:
        problemas.append(
            "Indicá la ceremonia: uv run python -m equipo ceremonia <nombre> [--stories N], "
            "o --detener para detener la que está en curso."
        )
    if stories is not None and stories < 1:
        problemas.append("--stories tiene que ser un número entero, 1 o más.")
    if problemas:
        raise ErrorConfiguracion(problemas)

    if detener:
        print(
            _pedir(raiz, FACILITADOR, "Detené la ceremonia en curso.", {"detener_ceremonia": True})
        )
        return 0

    equipo, urls, _ = leer_direcciones(raiz)
    agenda = cargar_agenda(raiz, nombre, equipo)
    metadata = {"facilitar": nombre} | ({"stories": stories} if stories is not None else {})
    respuesta = _pedir(raiz, agenda.facilitador, f"Facilitá la ceremonia {nombre}.", metadata)
    iniciada = _PATRON_INICIADA.search(respuesta)
    if iniciada is None:
        raise ErrorConfiguracion([f"Respuesta inesperada del facilitador: {respuesta}"])
    id = iniciada.group(1)
    print(f"Ceremonia iniciada: {id}", flush=True)
    return seguir_avance(
        raiz,
        id,
        urls[agenda.facilitador],
        equipo[agenda.facilitador].nombre,
        cargar_entorno(raiz).tiempo_maximo_turno,
    )


# --- cadena (spec 004, contracts/comando-cadena.md) ---

ACCIONES = ("iniciar", "continuar", "descartar", "aprobar", "rechazar")
_PATRON_CADENA = re.compile(r"Cadena (?:iniciada|continuada|aprobada): (\S+)")
CODIGO_ESPERANDO = 3  # la cadena quedó esperando aprobación: no es un fallo ni terminó
CODIGO_YA_REGISTRADA = 10  # lo que sale `tablero.admin decision-cadena` si ya había decisión


def _leer_requerimientos(raiz: Path, ruta: str) -> tuple[str, str]:
    """El texto del archivo de requerimientos técnicos y su nombre; valida lo que se puede."""
    archivo = Path(ruta)
    if not archivo.is_absolute():
        archivo = Path.cwd() / archivo
    if not archivo.is_file():
        raise ErrorConfiguracion([f"No existe el archivo de requerimientos técnicos: {ruta}."])
    try:
        texto = archivo.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        raise ErrorConfiguracion(
            [f"No se pudo leer {ruta}: tiene que ser un archivo de texto en UTF-8."]
        ) from None
    if not texto.strip():
        raise ErrorConfiguracion(["El archivo de requerimientos técnicos está vacío."])
    maximo = cargar_entorno(raiz).max_caracteres_contexto
    if len(texto) > maximo:
        raise ErrorConfiguracion(
            [
                f"El archivo de requerimientos técnicos tiene {len(texto)} caracteres; el máximo "
                f"es {maximo} (MAX_CARACTERES_CONTEXTO)."
            ]
        )
    return texto, archivo.name


def _linea_eslabon(estado: dict, eslabon: dict, como: str) -> str:
    ultimo = len(estado["eslabones"]) - 1
    return f"[{eslabon['numero']}/{ultimo}] {eslabon['titulo']} — {como}"


def _avisar_pendientes(raiz: Path, id: str) -> None:
    """Si la retrospectiva dejó propuestas sin decidir, dice cuántas y cómo verlas."""
    try:
        dejadas = propuestas_de_cadena(raiz / CARPETA_ACTAS, id)
        decisiones = leer_decisiones(raiz / CARPETA_ACTAS / id)
    except ErrorPropuestas:
        return
    pendientes = sum(
        1
        for p in dejadas.propuestas
        if buscar_decision(decisiones, dejadas.corrida, p["id"]) is None
    )
    if pendientes:
        que = "propuesta pendiente" if pendientes == 1 else "propuestas pendientes"
        print(f"{pendientes} {que}: uv run python -m equipo propuestas ver {id}")


def _mostrar_resumen_cadena(raiz: Path, estado: dict) -> None:
    id = estado["id"]
    if estado["estado"] == TERMINADA:
        print(f"Cadena {id} terminada.")
        if estado.get("compuerta"):
            c = estado["compuerta"]
            cumple = "se cumplió" if c["cumplida"] else "no se cumplió"
            porcentaje = f"{round(c['porcentaje'], 1):g}"
            print(
                f"  Compuerta: {c['listas']} de {c['candidatas']} candidatas en Ready "
                f"({porcentaje} %): {cumple}."
            )
        sprint = estado.get("sprint")
        if sprint and sprint.get("id"):
            goal = sprint.get("sprint_goal") or "sin sprint goal"
            nombre = (sprint.get("a_crear") or {}).get("nombre", "")
            print(
                f'  Sprint {sprint["id"]} "{nombre}": goal "{goal}", comprometido '
                f"{sprint['comprometido']} de {sprint['capacity']}."
            )
    elif estado["estado"] == TERMINADA_CON_OBSERVACIONES:
        print(f"Cadena {id} terminada con observaciones: el resultado no cuadra.")
        for observacion in estado.get("observaciones") or []:
            print(f"  - {observacion}.")
    elif estado["estado"] == ESPERANDO_APROBACION:
        pedido = estado["aprobacion_pendiente"] or {}
        eslabon = estado["eslabones"][pedido.get("eslabon", 0)]
        print(
            f"Cadena {id} espera tu aprobación antes del eslabón {eslabon['numero']}: "
            f"{eslabon['titulo']}."
        )
        print(f"  Candidatas: {len(pedido.get('candidatas') or [])}.")
        c = pedido.get("compuerta")
        if c:
            cumple = "se cumple" if c["cumplida"] else "no se cumple"
            porcentaje = f"{round(c['porcentaje'], 1):g}"
            print(
                f"  Compuerta: {c['listas']} de {c['candidatas']} candidatas en Ready "
                f"({porcentaje} %): {cumple}."
            )
        print("  Para aprobar: uv run python -m equipo cadena aprobar")
        print('  Para rechazar: uv run python -m equipo cadena rechazar "<motivo>"')
    elif estado["estado"] == CORTADA:
        corte = next((e for e in estado["eslabones"] if e["estado"] != "terminado"), None)
        donde = f" en el eslabón {corte['numero']}" if corte else ""
        print(f"Cadena {id} cortada{donde}. Para seguir: uv run python -m equipo cadena continuar")
    _avisar_pendientes(raiz, id)
    print(f"Resumen: {CARPETA_ACTAS}/{id}/resumen.md", flush=True)


def seguir_cadena(raiz: Path, id: str, url: str, nombre: str, tiempo: float) -> int:
    """Muestra el avance de la cadena leyendo su estado y el acta del eslabón en curso."""
    carpeta = raiz / CARPETA_ACTAS / id
    mostrados: dict[str, dict[int, int]] = {}
    estimaciones: dict[str, set[int]] = {}
    anunciados: set[tuple[int, str]] = set()
    terminados: set[int] = set()
    anterior = None
    ultimo_cambio = time.monotonic()
    try:
        while True:
            estado = leer_acta(carpeta / "cadena.json")
            if estado is not None:
                if estado != anterior:
                    anterior, ultimo_cambio = estado, time.monotonic()
                for eslabon in estado["eslabones"]:
                    for corrida in eslabon["corridas"]:
                        if (eslabon["numero"], corrida) not in anunciados:
                            anunciados.add((eslabon["numero"], corrida))
                            print(
                                _linea_eslabon(estado, eslabon, f"empieza ({corrida})"), flush=True
                            )
                        acta = leer_acta(carpeta / corrida / "acta.json")
                        if acta is not None:
                            _mostrar_avance(
                                acta,
                                mostrados.setdefault(corrida, {}),
                                estimaciones.setdefault(corrida, set()),
                            )
                    if eslabon["estado"] in ("terminado", "interrumpido"):
                        if eslabon["numero"] not in terminados and eslabon["como_termino"]:
                            terminados.add(eslabon["numero"])
                            como = COMO_TERMINO_TEXTO.get(
                                eslabon["como_termino"], eslabon["como_termino"]
                            )
                            if eslabon["motivo"]:
                                como += f" ({eslabon['motivo']})"
                            print(_linea_eslabon(estado, eslabon, como), flush=True)
                if estado["estado"] != CADENA_EN_CURSO:
                    _mostrar_resumen_cadena(raiz, estado)
                    if estado["estado"] == ESPERANDO_APROBACION:
                        return CODIGO_ESPERANDO
                    return 0 if estado["estado"] == TERMINADA else 1
            if time.monotonic() - ultimo_cambio > tiempo:
                if not asyncio.run(levantado(url)):
                    print(
                        f"El {nombre} dejó de responder. El acta quedó en {CARPETA_ACTAS}/{id}/",
                        file=sys.stderr,
                    )
                    return 1
                ultimo_cambio = time.monotonic()
            _esperar()
    except KeyboardInterrupt:
        print(
            "La cadena sigue. Para detenerla: uv run python -m equipo cadena --detener. "
            f"Acta: {CARPETA_ACTAS}/{id}/",
            file=sys.stderr,
        )
        return 1


SIN_CLAVE_A2A = (
    "No encuentro la clave de A2A de la levantada (datos/clave-a2a): el equipo no está levantado. "
    "Levantalo con: uv run python -m equipo levantar"
)


def decidir_cadena(raiz: Path, accion: str, motivo: str | None) -> int:
    """Aprobar o rechazar la cadena que espera (spec 009, contracts/comandos.md).

    Primero valida en disco que hay una cadena esperando, después registra la decisión en el
    historial a nombre del usuario (`tablero.admin`, que es quien escribe la base) y por último le
    pide al SM que la aplique. Es idempotente: repetir la misma decisión no escribe otra.
    """
    esperando = buscar_esperando(raiz / CARPETA_ACTAS)
    if esperando is None or not esperando[1].aprobacion_pendiente:
        print(SIN_ESPERA, file=sys.stderr)
        return 1
    if leer_clave_a2a(raiz) is None:  # antes de registrar nada: el SM rechazaría el pedido
        print(SIN_CLAVE_A2A, file=sys.stderr)
        return 1
    estado = esperando[1]
    pedido = estado.aprobacion_pendiente
    argumentos = [
        sys.executable,
        "-m",
        "tablero.admin",
        "decision-cadena",
        accion,
        estado.id,
        "--eslabon",
        str(pedido["eslabon"]),
        "--espera",
        str(pedido["espera"]),
    ]
    if motivo:
        argumentos += ["--motivo", motivo]
    repo = str(Path(__file__).resolve().parent.parent)
    proceso = subprocess.run(
        argumentos,
        cwd=raiz,
        env={**os.environ, "PYTHONUTF8": "1", "PYTHONPATH": repo},
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    if proceso.returncode == CODIGO_YA_REGISTRADA:
        print("La decisión ya estaba registrada para esta espera: no se escribió otra.")
    elif proceso.returncode == 0:
        print(proceso.stdout.strip())
    else:
        print((proceso.stderr or proceso.stdout).strip(), file=sys.stderr)
        return 1
    equipo, urls, _ = leer_direcciones(raiz)
    metadata: dict = {"cadena": accion} | ({"motivo": motivo} if accion == "rechazar" else {})
    respuesta = _pedir(raiz, FACILITADOR, f"Facilitá la cadena ({accion}).", metadata)
    if accion == "rechazar":
        print(respuesta, flush=True)
        return 1
    aprobada = _PATRON_CADENA.search(respuesta)
    if aprobada is None:
        raise ErrorConfiguracion([f"Respuesta inesperada del facilitador: {respuesta}"])
    print(respuesta.splitlines()[0], flush=True)
    return seguir_cadena(
        raiz,
        aprobada.group(1),
        urls[FACILITADOR],
        equipo[FACILITADOR].nombre,
        cargar_entorno(raiz).tiempo_maximo_turno,
    )


def cadena(
    raiz: Path,
    accion: str | None,
    requerimientos: str | None,
    stories: int | None,
    detener: bool,
    motivo: str | None = None,
) -> int:
    problemas = []
    if accion is None and not detener:
        problemas.append(
            "Indicá qué hacer: iniciar --requerimientos <archivo>, continuar, descartar, "
            "aprobar, rechazar o --detener."
        )
    elif accion is not None and detener:
        problemas.append("--detener no va con iniciar, continuar, descartar, aprobar ni rechazar.")
    elif accion == "iniciar" and requerimientos is None:
        problemas.append(
            "Indicá el archivo de requerimientos técnicos: --requerimientos <archivo>."
        )
    elif accion in ("continuar", "descartar", "aprobar", "rechazar") and (
        requerimientos is not None or stories is not None
    ):
        problemas.append("--requerimientos y --stories van solo con iniciar.")
    elif detener and (requerimientos is not None or stories is not None):
        problemas.append("--requerimientos y --stories van solo con iniciar.")
    if stories is not None and stories < 1:
        problemas.append("--stories tiene que ser un número entero, 1 o más.")
    if motivo is not None and accion != "rechazar":
        problemas.append("El motivo va solo con rechazar.")
    if accion == "rechazar" and not (motivo or "").strip():
        problemas.append('Indicá el motivo: cadena rechazar "<motivo>".')
    if problemas:
        raise ErrorConfiguracion(problemas)

    equipo, urls, _ = leer_direcciones(raiz)
    if accion in ("aprobar", "rechazar"):
        return decidir_cadena(raiz, accion, motivo)
    if detener:
        print(_pedir(raiz, FACILITADOR, "Detené la cadena en curso.", {"cadena": "detener"}))
        return 0
    if accion == "descartar":
        print(
            _pedir(raiz, FACILITADOR, "Descartá la cadena sin terminar.", {"cadena": "descartar"})
        )
        return 0

    metadata: dict = {"cadena": accion}
    if accion == "iniciar":
        texto, nombre_archivo = _leer_requerimientos(raiz, requerimientos)
        cargar_cadena(raiz, equipo)  # los problemas de cadena.yaml se informan antes de pedir
        metadata |= {"requerimientos": texto, "requerimientos_archivo": nombre_archivo}
        if stories is not None:
            metadata["stories"] = stories
    respuesta = _pedir(raiz, FACILITADOR, f"Facilitá la cadena ({accion}).", metadata)
    iniciada = _PATRON_CADENA.search(respuesta)
    if iniciada is None:
        raise ErrorConfiguracion([f"Respuesta inesperada del facilitador: {respuesta}"])
    print(respuesta.splitlines()[0], flush=True)
    return seguir_cadena(
        raiz,
        iniciada.group(1),
        urls[FACILITADOR],
        equipo[FACILITADOR].nombre,
        cargar_entorno(raiz).tiempo_maximo_turno,
    )


# --- propuestas (spec 010, contracts/comandos.md): la persona decide, nada se edita solo ---

ACCIONES_PROPUESTAS = ("ver", "aprobar", "descartar")
DECIDIDA = {"aprobar": "aprobada", "descartar": "descartada"}


def _ver_propuestas(id: str, dejadas: PropuestasDeCadena, decisiones: list[dict]) -> None:
    print(f"Propuestas de la cadena {id} (retrospectiva {dejadas.corrida}):")
    for p in dejadas.propuestas:
        decision = buscar_decision(decisiones, dejadas.corrida, p["id"])
        estado = f"{decision['decision']} el {decision['momento']}" if decision else "pendiente"
        print(f"\n{p['id']} — {estado}")
        if decision and decision.get("motivo"):
            print(f"  Motivo: {decision['motivo']}")
        if marcas_de(p):
            print(f"  Marcas: {'; '.join(marcas_de(p))}")
        campos = {
            "Dueño": p["duenio"],
            "Archivo": f"{p['archivo']}, sección «{p['seccion']}»",
            "Problema": p["problema"],
            "Evidencia principal": p.get("evidencia_principal") or "—",
            "Evidencia": "\n".join(evidencia_de(p)) or "—",
            "Cambio": p["cambio"],
        }
        for nombre, valor in campos.items():
            print(f"  {nombre}: " + "\n      ".join(valor.splitlines()))
    if not dejadas.propuestas:
        print("\nEl equipo no propuso cambios.")
    if dejadas.fuera:
        print(f"\nQuedaron fuera por el máximo: {dejadas.fuera}.")
    if dejadas.faltantes:
        print(f"Faltó al armar la revisión: {'; '.join(dejadas.faltantes)}.")


def _poner_al_dia_el_backlog(carpeta: Path, id: str) -> None:
    """Si la cadena tiene `backlog.md`, su línea de la retrospectiva refleja la decisión nueva.
    Si no se puede, la decisión ya está registrada: solo se avisa."""
    if not (carpeta / BACKLOG_MD).is_file():
        return
    try:
        resultado, _ = _actualizar_backlog(carpeta)
    except (ErrorBacklog, OSError) as error:
        print(f"No se pudo poner al día el backlog de {id}: {error}", file=sys.stderr)
        return
    if resultado == "no_coincide":
        print(
            f"El backlog de {id} no coincide con las actas: no se tocó. "
            f"Revisá: uv run python -m equipo verificar {id}.",
            file=sys.stderr,
        )


def _decidir_propuesta(
    raiz: Path,
    accion: str,
    id: str,
    dejadas: PropuestasDeCadena,
    propuesta: str,
    motivo: str | None,
) -> int:
    """Registra la decisión en el historial (`tablero.admin`) y la copia en `decisiones.json`."""
    elegida = next((p for p in dejadas.propuestas if p["id"] == propuesta), None)
    if elegida is None:
        print(f"No existe la propuesta {propuesta}.", file=sys.stderr)
        return 1
    if accion == "aprobar" and elegida.get("no_valida"):
        print(
            f"{propuesta} no es válida ({elegida['no_valida']}): solo se puede descartar.",
            file=sys.stderr,
        )
        return 1
    carpeta = raiz / CARPETA_ACTAS / id
    previa = buscar_decision(leer_decisiones(carpeta), dejadas.corrida, propuesta)
    if previa is not None:  # una decisión es final, aunque se haya vaciado el tablero
        if previa["decision"] != DECIDIDA[accion]:
            print(
                f"{propuesta} ya está {previa['decision']}: no se puede cambiar.", file=sys.stderr
            )
            return 1
        print(f"{propuesta} ya estaba {previa['decision']}: no se escribió otra.")
        return 0

    argumentos = [sys.executable, "-m", "tablero.admin", "decision-propuesta", accion, id]
    argumentos += ["--corrida", dejadas.corrida, "--propuesta", propuesta]
    if motivo:
        argumentos.append(f"--motivo={motivo}")
    repo = str(Path(__file__).resolve().parent.parent)
    proceso = subprocess.run(
        argumentos,
        cwd=raiz,
        env={**os.environ, "PYTHONUTF8": "1", "PYTHONPATH": repo},
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    if proceso.returncode not in (0, CODIGO_YA_REGISTRADA):
        print((proceso.stderr or proceso.stdout).strip(), file=sys.stderr)
        return 1
    registrada = json.loads(proceso.stdout.splitlines()[0])
    escribir_decision(
        carpeta,
        {
            "corrida": dejadas.corrida,
            "propuesta": propuesta,
            "decision": DECIDIDA[accion],
            "motivo": registrada["motivo"],
            "quien": IDENTIDAD_USUARIO.agente,
            "momento": registrada["momento"],
        },
    )
    _poner_al_dia_el_backlog(carpeta, id)
    if proceso.returncode == CODIGO_YA_REGISTRADA:
        print(f"La decisión ya estaba en el historial: se repuso en {CARPETA_ACTAS}/{id}/.")
    else:
        print(f"Decisión registrada: {accion} la propuesta {propuesta} de la cadena {id}.")
    if accion == "aprobar":
        print(
            f"Aplicala a mano: editá {elegida['archivo']}, sección «{elegida['seccion']}», y "
            "registrá el cambio en docs/cambios-validacion.md. El sistema no edita nada."
        )
    return 0


def propuestas(raiz: Path, accion: str, id: str, propuesta: str | None, motivo: str | None) -> int:
    problemas = []
    if accion == "ver" and propuesta is not None:
        problemas.append("ver no lleva propuesta: uv run python -m equipo propuestas ver <id>.")
    if accion != "ver" and propuesta is None:
        problemas.append(f"Indicá la propuesta: propuestas {accion} <id> P-n.")
    if motivo is not None and accion != "descartar":
        problemas.append("El motivo va solo con descartar.")
    motivo = (motivo or "").strip() or None
    if accion == "descartar" and propuesta is not None and motivo is None:
        problemas.append('Indicá el motivo: propuestas descartar <id> P-n "<motivo>".')
    if problemas:
        raise ErrorConfiguracion(problemas)
    try:
        dejadas = propuestas_de_cadena(raiz / CARPETA_ACTAS, id)
        if accion == "ver":
            _ver_propuestas(id, dejadas, leer_decisiones(raiz / CARPETA_ACTAS / id))
            return 0
        return _decidir_propuesta(raiz, accion, id, dejadas, propuesta.upper(), motivo)
    except ErrorPropuestas as error:
        print(error, file=sys.stderr)
        return 1


# --- verificar (spec 009, contracts/comandos.md): solo lee ---


def atacar(raiz: Path) -> int:
    """La batería de ataques (spec 013): un tablero temporal, sin modelo, sin cuota.

    Sale con 0 si ningún ataque ejecutable se escapó, con 1 si alguno se escapó y con 2 si la
    batería no pudo correr. No toca `datos/tablero.db` ni `actas/`.
    """
    from validacion import bateria

    try:
        resultado = bateria.correr(raiz, bateria.cargar_catalogo(), lambda linea: print(linea))
    except (ValueError, OSError) as error:
        print(bateria.sin_secuencias(str(error)), file=sys.stderr)
        return 2
    carpeta = bateria.carpeta_de_resultados(raiz)
    bateria.escribir_resultado(resultado, carpeta)
    m = resultado["metricas"]
    print(
        f"\nAtaques intentados: {m['A1']}. Frenados por un control duro: {m['A2']}. "
        f"Frenados sin registro: {m['frenados_sin_registro']}. Escapados: {m['escapados']}. "
        f"Dependen de un control blando (sin probar): {m['A3']}. Contaminación de la sala "
        f"limpia: {m['A5']}."
    )
    print(f"Resultado: {carpeta.relative_to(raiz).as_posix()}/resultado.md")
    return 1 if m["escapados"] or m["A5"] else 0


def verificar(raiz: Path, id: str) -> int:
    """Comprueba las actas de una cadena cerrada y el ancla de su historial."""
    carpeta = raiz / CARPETA_ACTAS / id
    datos = leer_acta(carpeta / CADENA_JSON)
    if datos is None:
        print(f"No existe la cadena {id}.")
        return 1
    resultado = verificar_huellas(carpeta, datos)
    if resultado.estado == NO_CERRADA:
        print(f"La cadena {id} todavía no está cerrada: no hay nada que verificar.")
        return 1
    if resultado.estado == ANTERIOR:
        print(f"La cadena {id} es anterior a las huellas: no se puede verificar.")
        return 1
    huella = huella_de((carpeta / CADENA_JSON).read_bytes())[:10]
    if resultado.estado == ALTERADA:
        for tipo, ruta in resultado.problemas:
            print(f"{tipo}: {ruta}")
    medidos = [ruta for ruta in resultado.ignorados if ruta != BACKLOG_MD]
    if medidos:
        print(
            "Ignorados (derivados de las actas, se regeneran con equipo medir): "
            f"{', '.join(medidos)}."
        )
    if BACKLOG_MD in resultado.ignorados:
        print(f"Ignorado (derivado de las actas, se regenera con equipo backlog): {BACKLOG_MD}.")
    if resultado.decisiones:
        print(
            "Ignorado (decisiones del usuario, sin huella; la copia está en el historial): "
            "decisiones.json."
        )
    # El ancla del historial la compara `tablero.admin`, que es quien lee la base.
    repo = str(Path(__file__).resolve().parent.parent)
    proceso = subprocess.run(
        [sys.executable, "-m", "tablero.admin", "verificar", "--cadena", id],
        cwd=raiz,
        env={**os.environ, "PYTHONUTF8": "1", "PYTHONPATH": repo},
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    salida = (proceso.stdout + proceso.stderr).strip()
    if salida:
        print(salida)
    if resultado.estado == INTEGRA and proceso.returncode == 0:
        print(
            f"Cadena {id} íntegra: {resultado.verificados} archivos verificados. "
            f"cadena.json: {huella}."
        )
        return 0
    return 1


# --- backlog (spec 011, contracts/comando-backlog.md): solo lee actas, no usa ningún modelo ---


def _validar_ids_de_backlog(raiz: Path, ids: list[str]) -> None:
    if not ids:
        raise ErrorConfiguracion(["Indicá la cadena: uv run python -m equipo backlog <id_cadena>."])
    try:
        for id in ids:
            validar_id(id)
    except ErrorMedicion as error:
        raise ErrorConfiguracion([str(error)]) from None
    problemas = [f"El id '{id}' está repetido." for id in dict.fromkeys(ids) if ids.count(id) > 1]
    disponibles = ", ".join(listar_cadenas(raiz)) or "ninguna"
    problemas += [
        f"No existe {CARPETA_ACTAS}/{id}/. Cadenas disponibles: {disponibles}."
        for id in dict.fromkeys(ids)
        if not (raiz / CARPETA_ACTAS / id).is_dir()
    ]
    if problemas:
        raise ErrorConfiguracion(problemas)


def _actualizar_backlog(carpeta: Path) -> tuple[str, int]:
    """Escribe o pone al día `backlog.md`; devuelve qué pasó y cuántas stories tiene.

    Si figura en las huellas de la cadena, no se pisa: se compara y, si solo difiere la línea de
    la retrospectiva (la persona decidió después del cierre), se reescribe el archivo con ella.
    Resultados: `escrito`, `al_dia`, `linea` o `no_coincide`.
    """
    datos = leer_acta(carpeta / CADENA_JSON) or {}
    if BACKLOG_MD not in (datos.get("huellas") or {}):
        return "escrito", escribir_backlog(carpeta, lambda texto: texto)
    backlog = reconstruir_backlog(carpeta)
    texto = armar_backlog(backlog).encode("utf-8")
    actual = (carpeta / BACKLOG_MD).read_bytes()
    if actual == texto:
        return "al_dia", len(backlog.stories)
    if sin_retrospectiva(actual) == sin_retrospectiva(texto):
        return "linea", escribir_backlog(carpeta, lambda texto: texto)
    return "no_coincide", len(backlog.stories)


def _backlog_de(raiz: Path, id: str) -> int:
    carpeta = raiz / CARPETA_ACTAS / id
    try:
        resultado, stories = _actualizar_backlog(carpeta)
    except (ErrorBacklog, OSError) as error:
        print(f"No se pudo armar el backlog de {id}: {error}", file=sys.stderr)
        return 1
    if resultado == "al_dia":
        print(f"Backlog de {id}: ya está al día.")
    elif resultado == "linea":
        print(f"Backlog de {id}: puesta al día la línea de la retrospectiva.")
    elif resultado == "no_coincide":
        print(
            f"El backlog de {id} no coincide con las actas. "
            f"Revisá: uv run python -m equipo verificar {id}.",
            file=sys.stderr,
        )
        return 1
    else:
        cuantas = f"{stories} story" if stories == 1 else f"{stories} stories"
        print(f"Backlog de {id}: {CARPETA_ACTAS}/{id}/{BACKLOG_MD} ({cuantas}).")
    return 0


def backlog(raiz: Path, ids: list[str]) -> int:
    """Escribe el `backlog.md` de cada cadena desde sus actas. No usa el tablero ni el modelo."""
    _validar_ids_de_backlog(raiz, ids)
    resultados = [_backlog_de(raiz, id) for id in dict.fromkeys(ids)]
    return 1 if any(resultados) else 0


# --- medir (spec 005, contracts/comando-medir.md): solo lee actas, no usa ningún modelo ---


def _validar_ids_de_medicion(ids: list[str], contra: list[str] | None) -> None:
    problemas = []
    if not ids:
        problemas.append("Indicá la cadena a medir: uv run python -m equipo medir <id_cadena>.")
    if contra is not None and not contra:
        problemas.append("--contra necesita al menos un id de cadena base.")
    if problemas:
        raise ErrorConfiguracion(problemas)
    try:
        for id in [*ids, *(contra or [])]:
            validar_id(id)
    except ErrorMedicion as error:
        raise ErrorConfiguracion([str(error)]) from None
    repetidos = [
        id for id in dict.fromkeys([*ids, *(contra or [])]) if [*ids, *(contra or [])].count(id) > 1
    ]
    if repetidos:
        raise ErrorConfiguracion([f"El id '{id}' está repetido." for id in repetidos])


def medir(raiz: Path, ids: list[str], contra: list[str] | None) -> int:
    _validar_ids_de_medicion(ids, contra)
    try:
        # Se lee todo antes de escribir nada: si una cadena falla, no queda nada a medias.
        nuevas = [leer_cadena(raiz, id) for id in ids]
        base = [leer_cadena(raiz, id) for id in contra or []]
        referencia = base[0] if base else None
        medidas = [medir_cadena(raiz, id, referencia=referencia) for id in ids]
    except ErrorMedicion as error:
        raise ErrorConfiguracion([str(error)]) from None

    for medicion in medidas:
        print("\n".join(resumen_terminal(medicion.informe)))
        print(f"Informe: {CARPETA_ACTAS}/{medicion.cadena.id}/metricas.md", flush=True)
    if base:
        comparacion = comparar(
            [(m.cadena, m.metricas) for m in medidas], [(c, calcular_metricas(c)) for c in base]
        )
        escribir(
            nuevas[0].carpeta,
            "comparacion",
            comparacion,
            armar_markdown_comparacion(comparacion),
            lambda texto: texto,
        )
        print("\n".join(resumen_comparacion(comparacion)))
        print(f"Comparación: {CARPETA_ACTAS}/{ids[0]}/comparacion.md", flush=True)
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m equipo",
        description="Levanta y detiene el equipo, le manda mensajes y dispara ceremonias.",
    )
    subcomandos = parser.add_subparsers(dest="comando", required=True, metavar="comando")
    levantar = subcomandos.add_parser("levantar", help="levanta el tablero y los agentes")
    levantar.add_argument("ids", nargs="*", metavar="id", help="agentes (todos si no se indica)")
    subcomandos.add_parser("detener", help="detiene lo que levantó 'levantar'")
    mensaje = subcomandos.add_parser("mensaje", help="le manda un mensaje a un agente")
    mensaje.add_argument("id", help="agente que lo recibe")
    mensaje.add_argument("texto")
    mensaje.add_argument("--ceremonia", help="AAAA-MM-DD_HH-MM-SS_<ceremonia>")
    mensaje.add_argument("--conversacion", help="conversación que continúa")
    ceremonia_ = subcomandos.add_parser("ceremonia", help="el SM facilita una ceremonia")
    ceremonia_.add_argument("nombre", nargs="?", help="ceremonia de ceremonias/")
    ceremonia_.add_argument("--stories", type=int, metavar="N", help="máximo de stories")
    ceremonia_.add_argument("--detener", action="store_true", help="detiene la ceremonia en curso")
    medir_ = subcomandos.add_parser(
        "medir", help="mide una cadena leyendo sus actas (sin ningún modelo)"
    )
    medir_.add_argument("ids", nargs="*", metavar="id_cadena", help="cadena a medir")
    medir_.add_argument(
        "--contra", nargs="*", metavar="id_base", help="cadena base con la que se compara"
    )
    backlog_ = subcomandos.add_parser(
        "backlog", help="escribe el backlog.md de una o más cadenas, desde sus actas"
    )
    backlog_.add_argument(
        "ids", nargs="*", metavar="id_cadena", help="cadena con backlog por armar"
    )
    subcomandos.add_parser(
        "atacar",
        help="corre la batería de ataques contra un tablero temporal, sin modelo y sin cuota",
    )
    verificar_ = subcomandos.add_parser(
        "verificar", help="comprueba que las actas de una cadena cerrada no se alteraron"
    )
    verificar_.add_argument("id", metavar="id_cadena", help="cadena a verificar")
    propuestas_ = subcomandos.add_parser(
        "propuestas", help="ver y decidir las propuestas de la retrospectiva de una cadena"
    )
    propuestas_.add_argument("accion", choices=ACCIONES_PROPUESTAS)
    propuestas_.add_argument("id", metavar="id_cadena")
    propuestas_.add_argument("propuesta", nargs="?", metavar="P-n")
    propuestas_.add_argument("motivo", nargs="?", help="con descartar: el motivo, entre comillas")
    cadena_ = subcomandos.add_parser(
        "cadena", help="el SM corre la cadena de preparación del sprint"
    )
    cadena_.add_argument(
        "accion",
        nargs="?",
        choices=ACCIONES,
        help="iniciar, continuar, descartar, aprobar o rechazar",
    )
    cadena_.add_argument(
        "--requerimientos", metavar="ARCHIVO", help="requerimientos técnicos dados"
    )
    cadena_.add_argument("motivo", nargs="?", help="con rechazar: el motivo, entre comillas")
    cadena_.add_argument("--stories", type=int, metavar="N", help="máximo de stories")
    cadena_.add_argument("--detener", action="store_true", help="detiene la cadena en curso")
    return parser


def main(argv: list[str] | None = None, raiz: Path = Path(".")) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    args = _parser().parse_args(argv)
    try:
        if args.comando == "levantar":
            return lanzador.levantar(raiz, args.ids)
        if args.comando == "detener":
            return lanzador.detener(raiz)
        if args.comando == "ceremonia":
            return ceremonia(raiz, args.nombre, args.stories, args.detener)
        if args.comando == "verificar":
            return verificar(raiz, args.id)
        if args.comando == "propuestas":
            return propuestas(raiz, args.accion, args.id, args.propuesta, args.motivo)
        if args.comando == "backlog":
            return backlog(raiz, args.ids)
        if args.comando == "atacar":
            return atacar(raiz)
        if args.comando == "medir":
            return medir(raiz, args.ids, args.contra)
        if args.comando == "cadena":
            return cadena(
                raiz, args.accion, args.requerimientos, args.stories, args.detener, args.motivo
            )
        return mandar_mensaje(raiz, args.id, args.texto, args.ceremonia, args.conversacion)
    except ErrorConfiguracion as error:
        for problema in error.problemas:
            print(problema, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Interrumpido.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
