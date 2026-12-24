"""Procesa cada mensaje: modelo ↔ herramientas, límites y memoria (R5, R12, data-model.md)."""

import asyncio
import json
import traceback
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from agente.configuracion import ConfigAgente
from agente.entorno import Entorno
from agente.herramientas import Herramienta, Resultado
from agente.proveedores import ErrorModelo, Llamada, Proveedor
from agente.registro import Registro

REMITENTE_USUARIO = "usuario"
CARACTERES_POR_TOKEN = 3
AVISO_CONTEXTO = "los datos consultados no entran en el contexto del modelo."
HERRAMIENTA_CREAR = "crear_story"


@dataclass
class _Cuenta:
    """Las crear_story de un mensaje: las que se hicieron y las que se rechazaron por el máximo."""

    creadas: int = 0
    rechazadas: int = 0


@dataclass(frozen=True)
class Pedido:
    """Un mensaje recibido. El modelo no puede cambiar ninguno de estos datos."""

    texto: str
    conversacion: str
    remitente: str
    ceremonia: str | None
    profundidad: int
    facilitar: str | None = None  # nombre de una ceremonia (spec 003)
    stories: int | None = None
    detener_ceremonia: bool = False
    sin_consultas: bool = False  # ronda independiente: sin herramientas consultar_*
    max_stories_nuevas: int | None = None  # crear_story como mucho esta cantidad (spec 004)
    cadena: str | None = None  # iniciar, continuar, descartar, detener, aprobar o rechazar
    requerimientos: str | None = None  # solo con cadena=iniciar
    requerimientos_archivo: str | None = None
    motivo: str | None = None  # solo con cadena=rechazar (spec 009)


# --- contexto del modelo ---


def _caracteres(mensaje: dict) -> int:
    """`crudo`, si está, es lo que se le reenvía al proveedor en lugar de los demás campos."""
    contenido = mensaje.get("crudo") or {c: v for c, v in mensaje.items() if c != "crudo"}
    return len(json.dumps(contenido, ensure_ascii=False, default=str))


def estimar(instrucciones: str, herramientas: list[Herramienta], mensajes: list[dict]) -> int:
    """Tokens aproximados de un pedido al modelo."""
    caracteres = len(instrucciones) + sum(map(_caracteres, mensajes))
    for herramienta in herramientas:
        esquema = json.dumps(herramienta.esquema, ensure_ascii=False)
        caracteres += len(herramienta.nombre) + len(herramienta.descripcion) + len(esquema)
    return -(-caracteres // CARACTERES_POR_TOKEN)


def recortar(mensajes: list[dict], maximo: int) -> list[dict]:
    """Descarta intercambios completos, desde el más antiguo, hasta que entren en `maximo`.

    Si descarta algo, quita `crudo` de los que quedan: los bloques de razonamiento de Claude no
    valen si cambia lo que tenían antes (R8).
    """
    inicios = [posicion for posicion, m in enumerate(mensajes) if m["rol"] == "usuario"]
    for inicio in [*inicios, len(mensajes)]:
        quedan = mensajes[inicio:]
        if inicio > 0:
            quedan = [{c: v for c, v in m.items() if c != "crudo"} for m in quedan]
        if estimar("", [], quedan) <= maximo:
            return quedan
    return []


def _mensaje_resultados(llamadas: list[Llamada], resultados: list[Resultado]) -> dict:
    return {
        "rol": "herramientas",
        "resultados": [
            {
                "id": llamada.id,
                "nombre": llamada.nombre,
                "texto": resultado.texto,
                "error": resultado.error,
            }
            for llamada, resultado in zip(llamadas, resultados, strict=True)
        ],
    }


def _resumen(texto: str) -> str:
    """El `mensaje` de una respuesta del tablero, que es lo que se muestra en la terminal."""
    try:
        datos = json.loads(texto)
    except ValueError:
        return texto
    mensaje = datos.get("mensaje") if isinstance(datos, dict) else None
    return mensaje if isinstance(mensaje, str) else texto


# --- agente ---


def crear_agente(
    config: ConfigAgente,
    instrucciones: str,
    proveedor: Proveedor,
    herramientas: list[Herramienta],
    entorno: Entorno,
    registro: Registro,
) -> Callable[[Pedido], Awaitable[str]]:
    """Devuelve `procesar(pedido)`, con su propia memoria de conversaciones."""
    por_nombre = {herramienta.nombre: herramienta for herramienta in herramientas}

    def ofrecidas(pedido: Pedido) -> list[Herramienta]:
        """Con `sin_consultas`, el modelo no recibe las herramientas consultar_*."""
        if not pedido.sin_consultas:
            return herramientas
        return [herramienta for herramienta in herramientas if herramienta.consultado is None]

    def buscar(nombre: str, pedido: Pedido) -> Herramienta | None:
        herramienta = por_nombre.get(nombre)
        if herramienta is not None and pedido.sin_consultas and herramienta.consultado:
            return None
        return herramienta

    memoria: dict[str, list[dict]] = {}
    candados: dict[str, asyncio.Lock] = {}
    maximo = entorno.max_llamadas_herramientas
    aviso_llamadas = f"se alcanzó el máximo de {maximo} llamadas a herramientas por mensaje."
    aviso_tokens = f"se alcanzó el máximo de {entorno.max_tokens_respuesta} tokens por respuesta."

    def entra(mensajes: list[dict], pedido: Pedido) -> bool:
        return estimar(instrucciones, ofrecidas(pedido), mensajes) <= proveedor.contexto

    def preparar_historial(pedido: Pedido, mensaje: dict) -> list[dict]:
        """Historial que se puede mandar junto con el mensaje nuevo."""
        libre = proveedor.contexto - estimar(instrucciones, herramientas, [mensaje])
        if libre < 0:
            raise ErrorModelo("el mensaje es demasiado largo para el contexto del modelo.")
        previos = memoria.get(pedido.conversacion, [])
        historial = recortar(previos, min(proveedor.contexto // 2, libre))
        if len(historial) < len(previos):
            registro.evento(
                "aviso",
                "La conversación es larga: se dejaron afuera los mensajes más antiguos.",
                pedido,
            )
        return historial

    # --- herramientas ---

    def registrar_llamada(llamada: Llamada, pedido: Pedido) -> None:
        herramienta = buscar(llamada.nombre, pedido)
        if herramienta is not None and herramienta.consultado is not None:
            argumentos: Any = llamada.argumentos
            pregunta = argumentos.get("pregunta") if isinstance(argumentos, dict) else argumentos
            registro.evento("consulta", f"consulta a {herramienta.consultado}: {pregunta}", pedido)
        else:
            argumentos = json.dumps(llamada.argumentos, ensure_ascii=False, default=str)
            registro.evento("herramienta", f"{llamada.nombre} {argumentos}", pedido)

    def registrar_resultado(llamada: Llamada, resultado: Resultado, pedido: Pedido) -> None:
        herramienta = buscar(llamada.nombre, pedido)
        consultado = herramienta.consultado if herramienta is not None else None
        if resultado.error:
            texto = resultado.texto if consultado else f"rechazado: {resultado.texto}"
            registro.evento("resultado", texto, pedido, simbolo="  ✘")
        elif consultado is not None:
            registro.evento("resultado", f"{consultado}: {resultado.texto}", pedido, simbolo="  ◄")
        else:
            resumen = _resumen(resultado.texto)
            detalle = resultado.texto if resumen != resultado.texto else None
            registro.evento("resultado", f"aceptado: {resumen}", pedido, detalle, simbolo="  ✔")

    async def ejecutar(llamada: Llamada, pedido: Pedido) -> Resultado:
        herramienta = buscar(llamada.nombre, pedido)
        if herramienta is None:
            return Resultado(f"La herramienta {llamada.nombre} no está disponible para vos.", True)
        if not isinstance(llamada.argumentos, dict):
            return Resultado(f"Los argumentos de {llamada.nombre} no son válidos.", True)
        try:
            return await herramienta.ejecutar(llamada.argumentos, pedido)
        except Exception:
            mensaje = f"La herramienta {llamada.nombre} falló por un error interno."
            registro.evento("error", mensaje, pedido, traceback.format_exc())
            return Resultado(mensaje, True)

    async def ejecutar_todas(
        llamadas: list[Llamada], usadas: int, pedido: Pedido, cuenta: _Cuenta
    ) -> list[Resultado]:
        """De a una y en orden. Las que pasan el máximo no se ejecutan."""
        resultados = []
        tope = pedido.max_stories_nuevas
        for numero, llamada in enumerate(llamadas, start=usadas + 1):
            registrar_llamada(llamada, pedido)
            es_crear = llamada.nombre == HERRAMIENTA_CREAR
            if numero > maximo:
                resultado = Resultado(f"No se ejecutó: {aviso_llamadas}", True)
            elif es_crear and tope is not None and cuenta.creadas >= tope:
                cuenta.rechazadas += 1
                resultado = Resultado(
                    f"Se alcanzó el máximo de stories nuevas de esta ceremonia ({tope}).", True
                )
            else:
                resultado = await ejecutar(llamada, pedido)
                if es_crear and not resultado.error:
                    cuenta.creadas += 1
            registrar_resultado(llamada, resultado, pedido)
            resultados.append(resultado)
        return resultados

    def achicar(
        llamadas: list[Llamada], resultados: list[Resultado], mensajes: list[dict], pedido: Pedido
    ) -> list[Resultado]:
        """Reemplaza los resultados más largos por un error corto, hasta que el pedido entre.

        El modelo todavía no vio estos resultados, así que no se edita nada de lo ya enviado.
        """
        resultados = list(resultados)
        por_largo = sorted(range(len(resultados)), key=lambda i: -len(resultados[i].texto))
        for posicion in por_largo:
            if entra([*mensajes, _mensaje_resultados(llamadas, resultados)], pedido):
                break
            resultados[posicion] = Resultado(
                f"El resultado de {llamadas[posicion].nombre} no entra en el contexto del modelo. "
                "Respondé con lo que tenés.",
                True,
            )
        return resultados

    # --- conversación ---

    def terminar(
        pedido: Pedido,
        mensajes: list[dict],
        texto: str,
        avisos: list[str],
        cuenta: _Cuenta,
        crudo: Any = None,
    ) -> str:
        """Guarda el intercambio y devuelve la respuesta, con los avisos de corte si hubo.

        Con avisos se guarda sin `crudo`: así la memoria nunca tiene una respuesta vacía (R12).
        """
        for aviso in avisos:
            registro.evento("aviso", f"Respuesta cortada: {aviso}", pedido)
        partes = [texto.strip() if avisos else texto]
        partes += [f"[Respuesta cortada: {aviso}]" for aviso in avisos]
        if cuenta.rechazadas:
            partes.append(
                f"(Sistema: se rechazaron {cuenta.rechazadas} pedidos de {HERRAMIENTA_CREAR} "
                "por el máximo de stories nuevas.)"
            )
        respuesta = "\n\n".join(parte for parte in partes if parte)
        asistente = {
            "rol": "asistente",
            "texto": respuesta,
            "llamadas": [],
            "crudo": None if avisos else crudo,
        }
        memoria[pedido.conversacion] = [*mensajes, asistente]
        return respuesta

    async def conversar(pedido: Pedido, mensaje: dict) -> str:
        mensajes = [*preparar_historial(pedido, mensaje), mensaje]
        cuenta = _Cuenta()
        usadas = 0
        avisos: list[str] = []
        while not avisos:
            respuesta = await proveedor.responder(instrucciones, mensajes, ofrecidas(pedido), True)
            if respuesta.cortada:
                return terminar(pedido, mensajes, respuesta.texto, [aviso_tokens], cuenta)
            if not respuesta.llamadas:
                if not respuesta.texto.strip():
                    raise ErrorModelo("el modelo devolvió una respuesta vacía.")
                return terminar(pedido, mensajes, respuesta.texto, [], cuenta, respuesta.crudo)

            llamadas = respuesta.llamadas
            resultados = await ejecutar_todas(llamadas, usadas, pedido, cuenta)
            usadas += len(llamadas)
            mensajes = [
                *mensajes,
                {
                    "rol": "asistente",
                    "texto": respuesta.texto,
                    "llamadas": llamadas,
                    "crudo": respuesta.crudo,
                },
            ]
            if usadas > maximo:
                avisos.append(aviso_llamadas)
            if not entra([*mensajes, _mensaje_resultados(llamadas, resultados)], pedido):
                avisos.append(AVISO_CONTEXTO)
                resultados = achicar(llamadas, resultados, mensajes, pedido)
            mensajes = [*mensajes, _mensaje_resultados(llamadas, resultados)]

        # Cierre: una última llamada, sin herramientas, para que responda con lo que tiene.
        texto = ""
        if entra(mensajes, pedido):
            respuesta = await proveedor.responder(instrucciones, mensajes, ofrecidas(pedido), False)
            texto = respuesta.texto
            if respuesta.cortada:
                avisos.append(aviso_tokens)
        return terminar(pedido, mensajes, texto, avisos, cuenta)

    async def procesar(pedido: Pedido) -> str:
        if pedido.remitente == REMITENTE_USUARIO:
            quien, encabezado = "usuario", "[Mensaje del usuario]"
        else:
            quien = config.equipo[pedido.remitente].nombre
            encabezado = f"[Mensaje de {quien} ({pedido.remitente})]"
        registro.evento("recibido", f"{quien}: {pedido.texto}", pedido)
        mensaje = {"rol": "usuario", "texto": f"{encabezado}\n{pedido.texto}"}
        async with candados.setdefault(pedido.conversacion, asyncio.Lock()):
            texto = await conversar(pedido, mensaje)
        registro.evento("respuesta", texto, pedido)
        return texto

    return procesar
