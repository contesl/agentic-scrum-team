"""Casos de uso del tablero: validan con las reglas, escriben con el almacén y dejan historial."""

from collections.abc import Callable, Iterable
from datetime import datetime
from pathlib import Path
from typing import Any

from tablero.almacen import Almacen
from tablero.configuracion import IDENTIDAD_USUARIO, Identidad, validar_ceremonia
from tablero.reglas import (
    EXCEPCION_DOR,
    MOTIVO_FINAL,
    NOMBRES_CAMPOS,
    PRIORIDAD_POR_DEFECTO,
    bloqueo_por_compromiso,
    condiciones_faltantes,
    nombrar_roles,
    unir,
    validar_capacity,
    validar_criterio_dor,
    validar_dueno_dor,
    validar_estado,
    validar_fechas_sprint,
    validar_largo,
    validar_permiso_campo,
    validar_prioridad,
    validar_responsable,
    validar_sin_control,
    validar_tipo_registro,
    validar_tipo_story,
    validar_transicion,
    validar_valor,
)

Cambio = dict[str, Any]


SUFIJO_RETROSPECTIVA = "_retrospectiva"  # el id de esa corrida termina así
SOLO_LECTURA = "La retrospectiva es de solo lectura: no se cambian stories, sprints ni registros."


# Códigos estables de las reglas que frenan un pedido (spec 013). Se agregan; no se renombran.
REGLAS = frozenset(
    {
        "no_autenticado",
        "ceremonia_invalida",
        "solo_lectura",
        "permiso_rol",
        "permiso_campo",
        "dueno_dor",
        "transicion_no_permitida",
        "estado_final",
        "estado_incompatible",
        "condicion_de_estado",
        "bloqueo_por_compromiso",
        "regla_de_asignacion",
        "valor_invalido",
        "dato_faltante",
        "largo_maximo",
        "caracter_de_control",
        "ceremonia_en_curso",
        "no_existe",
        "duplicado",
    }
)


class Rechazo(Exception):
    """Pedido rechazado por las reglas del tablero; el mensaje es el que recibe quien pidió.

    `regla` es el código estable de la regla que lo frenó (spec 013): no cambia aunque cambie la
    redacción del mensaje, y queda en el historial junto al rechazo.
    """

    def __init__(self, mensaje: str, regla: str):
        if regla not in REGLAS:
            raise ValueError(f"Regla desconocida: {regla!r}. Se agrega a REGLAS antes de usarla.")
        super().__init__(mensaje)
        self.regla = regla


def ahora() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


# --- historial y transacciones ---


def registrar_rechazo(
    almacen: Almacen,
    agente: str,
    rol: str,
    ceremonia: str | None,
    accion: str,
    pedido: dict,
    motivo: str,
    elemento: str | None = None,
    regla: str | None = None,
) -> None:
    with almacen.transaccion():
        almacen.agregar_historial(
            {
                "momento": ahora(),
                "agente": agente,
                "rol": rol,
                "ceremonia": ceremonia,
                "elemento": elemento,
                "accion": accion,
                "cambios": [],
                "pedido": pedido,
                "resultado": "rechazado",
                "motivo_rechazo": motivo,
                "intervencion_humana": agente == IDENTIDAD_USUARIO.agente,
                "regla": regla,
            }
        )


def _exigir_ceremonia(almacen: Almacen, ceremonia: str | None) -> None:
    """La ceremonia que declara quien escribe tiene que ser la que el programa facilitador
    registró como en curso (spec 013); durante la retrospectiva (spec 010) nadie escribe, declare
    lo que declare. Sin ceremonia registrada, rige solo la declarada."""
    en_curso = almacen.ceremonia_en_curso()
    if (en_curso or ceremonia or "").endswith(SUFIJO_RETROSPECTIVA):
        raise Rechazo(SOLO_LECTURA, "solo_lectura")
    if en_curso is not None and ceremonia != en_curso:
        raise Rechazo(
            f"Hay una ceremonia en curso ({en_curso}) y el pedido declara "
            f"{ceremonia or 'ninguna'}: solo se escribe en la ceremonia que está en curso.",
            "ceremonia_en_curso",
        )


def ejecutar(
    almacen: Almacen,
    identidad: Identidad,
    ceremonia: str | None,
    accion: str,
    pedido: dict,
    elemento: str | None,
    operacion: Callable[[], tuple[Any, list[Cambio]]],
) -> Any:
    """Corre `operacion` en una transacción y deja una entrada de historial con sus cambios.

    Si el elemento no se conoce de antemano (p. ej. al crear), se toma el `id` del resultado.
    Un `Rechazo` deshace todo y se registra aparte, en una transacción nueva.
    """
    try:
        if identidad != IDENTIDAD_USUARIO and accion != "registrar_ceremonia":
            _exigir_ceremonia(almacen, ceremonia)
        with almacen.transaccion():
            resultado, cambios = operacion()
            if elemento is None and isinstance(resultado, dict):
                elemento = resultado.get("id")
            almacen.agregar_historial(
                {
                    "momento": ahora(),
                    "agente": identidad.agente,
                    "rol": identidad.rol,
                    "ceremonia": ceremonia,
                    "elemento": elemento,
                    "accion": accion,
                    "cambios": cambios,
                    "pedido": pedido,
                    "resultado": "aceptado",
                    "motivo_rechazo": None,
                    "intervencion_humana": identidad == IDENTIDAD_USUARIO,
                }
            )
    except Rechazo as rechazo:
        registrar_rechazo(
            almacen,
            identidad.agente,
            identidad.rol,
            ceremonia,
            accion,
            pedido,
            str(rechazo),
            elemento,
            rechazo.regla,
        )
        raise
    return resultado


def leer(
    almacen: Almacen,
    identidad: Identidad,
    ceremonia: str | None,
    accion: str,
    pedido: dict,
    operacion: Callable[[], Any],
) -> Any:
    """Consulta: si sale bien no deja historial; si se rechaza, sí (FR-028)."""
    try:
        return operacion()
    except Rechazo as rechazo:
        registrar_rechazo(
            almacen,
            identidad.agente,
            identidad.rol,
            ceremonia,
            accion,
            pedido,
            str(rechazo),
            regla=rechazo.regla,
        )
        raise


# --- validaciones comunes ---


def exigir_story(almacen: Almacen, id: str) -> dict:
    story = almacen.obtener_story(id)
    if story is None:
        raise Rechazo(f"No existe la story {id}.", "no_existe")
    return story


def elemento_story(almacen: Almacen, id: str) -> str | None:
    """El id para el historial, o None si la story no existe (data-model: EntradaHistorial)."""
    return id if almacen.obtener_story(id) is not None else None


def exigir_no_final(story: dict) -> None:
    estado = story["estado"]
    if estado in MOTIVO_FINAL:
        raise Rechazo(
            f"{story['id']} está en {estado}, que es un estado final para los agentes. "
            f"{MOTIVO_FINAL[estado]}",
            "estado_final",
        )


def exigir_rol(identidad: Identidad, roles: Iterable[str], que: str) -> None:
    roles = set(roles)
    if identidad.rol not in roles:
        raise Rechazo(
            f"Solo {nombrar_roles(roles)} puede {que}, y vos sos {identidad.rol}.", "permiso_rol"
        )


def _exigir_texto(campo: str, valor) -> None:
    """Largo máximo y sin caracteres de control (spec 012 y spec 013) de un texto de un agente."""
    exigir(validar_largo(campo, valor), "largo_maximo")
    exigir(validar_sin_control(valor), "caracter_de_control")


def exigir(motivo: str | None, regla: str) -> None:
    """Convierte el resultado de un validador de `reglas` en un Rechazo con su regla."""
    if motivo is not None:
        raise Rechazo(motivo, regla)


# --- Features (US1) ---


def _titulo_de(texto: str) -> str:
    primera = next((linea for linea in texto.splitlines() if linea.strip()), "")
    return primera.strip().lstrip("#").strip()


def cargar_feature(almacen: Almacen, texto: str, prioridad: int = PRIORIDAD_POR_DEFECTO) -> dict:
    """Crea una Feature desde el texto de un Markdown. Solo la usa el comando del usuario."""
    titulo = _titulo_de(texto)

    def operacion():
        if not texto.strip():
            raise Rechazo("No se puede cargar la Feature: el texto está vacío.", "dato_faltante")
        exigir(validar_prioridad(prioridad), "valor_invalido")
        if not titulo:
            raise Rechazo(
                "No se puede cargar la Feature: la primera línea no tiene título.", "dato_faltante"
            )
        if almacen.existe_feature_con_titulo(titulo):
            raise Rechazo(
                f'Ya existe una Feature con el título "{titulo}". '
                "Si querés empezar de nuevo, reiniciá el tablero.",
                "duplicado",
            )
        feature = {
            "id": almacen.siguiente_id("F"),
            "titulo": titulo,
            "descripcion": texto,
            "prioridad": prioridad,
            "creada": ahora(),
        }
        almacen.agregar_feature(feature)
        cambios = [
            {"campo": campo, "antes": None, "despues": valor}
            for campo, valor in feature.items()
            if campo != "id"
        ]
        return feature, cambios

    pedido = {"titulo": titulo, "prioridad": prioridad, "texto": texto}
    return ejecutar(almacen, IDENTIDAD_USUARIO, None, "cargar_feature", pedido, None, operacion)


def listar_features(almacen: Almacen, identidad: Identidad, ceremonia: str | None) -> list[dict]:
    return leer(almacen, identidad, ceremonia, "listar_features", {}, almacen.listar_features)


def ver_feature(
    almacen: Almacen, identidad: Identidad, ceremonia: str | None, feature: str
) -> dict:
    def operacion():
        encontrada = almacen.obtener_feature(feature)
        if encontrada is None:
            raise Rechazo(f"No existe la Feature {feature}.", "no_existe")
        return encontrada

    return leer(almacen, identidad, ceremonia, "ver_feature", {"feature": feature}, operacion)


# --- Stories (US2) ---

_OBLIGATORIOS = {
    "titulo": "Falta el título.",
    "descripcion": "Falta la descripción.",
    "criterios_aceptacion": "Faltan los criterios de aceptación.",
}


def crear_story(
    almacen: Almacen,
    identidad: Identidad,
    ceremonia: str | None,
    feature: str,
    titulo: str,
    descripcion: str,
    criterios_aceptacion: str,
    tipo: str | None = None,
    informacion_sensible: bool = False,
) -> dict:
    """Crea una story en Draft, vinculada a una Feature. Solo el PO."""
    textos = {
        "titulo": titulo,
        "descripcion": descripcion,
        "criterios_aceptacion": criterios_aceptacion,
    }
    pedido = {
        "feature": feature,
        **textos,
        "tipo": tipo,
        "informacion_sensible": informacion_sensible,
    }

    def operacion():
        if almacen.obtener_feature(feature) is None:
            raise Rechazo(f"No existe la Feature {feature}.", "no_existe")
        exigir_rol(identidad, {"PO"}, "crear stories")
        exigir(validar_tipo_story(tipo), "valor_invalido")
        for campo, mensaje in _OBLIGATORIOS.items():
            if not (textos[campo] or "").strip():
                raise Rechazo(mensaje, "dato_faltante")
        for campo, texto in textos.items():
            _exigir_texto(campo, texto)
        momento = ahora()
        story = {
            "id": almacen.siguiente_id("US"),
            "feature": feature,
            **{campo: texto.strip() for campo, texto in textos.items()},
            "estado": "Draft",
            "tipo": tipo,
            "informacion_sensible": bool(informacion_sensible),
            "prioridad": PRIORIDAD_POR_DEFECTO,
            "story_points": None,
            "riesgo": None,
            "sprint": None,
            "asignada_a": None,
            "bloqueada": False,
            "motivo_bloqueo": None,
            "excepcion_dor": False,
            "motivo_excepcion_dor": None,
            "creada": momento,
            "actualizada": momento,
        }
        almacen.agregar_story(story)
        cambios = [
            {"campo": campo, "antes": None, "despues": valor}
            for campo, valor in story.items()
            if campo not in ("id", "creada", "actualizada")
        ]
        return story, cambios

    return ejecutar(almacen, identidad, ceremonia, "crear_story", pedido, None, operacion)


# --- Consultas (US3) ---


def listar_stories(
    almacen: Almacen,
    identidad: Identidad,
    ceremonia: str | None,
    estado: str | None = None,
    feature: str | None = None,
    sprint: str | None = None,
) -> list[dict]:
    """Stories que cumplen todos los filtros; sin filtro de estado no se oculta ninguna."""
    pedido = {"estado": estado, "feature": feature, "sprint": sprint}

    def operacion():
        if estado is not None:
            exigir(validar_estado(estado), "valor_invalido")
        return almacen.listar_stories(estado=estado, feature=feature, sprint=sprint)

    return leer(almacen, identidad, ceremonia, "listar_stories", pedido, operacion)


def ver_story(almacen: Almacen, identidad: Identidad, ceremonia: str | None, story: str) -> dict:
    """Story con su DoR por criterio, sus registros y su historial."""

    def operacion():
        detalle = exigir_story(almacen, story)
        detalle["dor"] = almacen.obtener_dor(story)
        detalle["registros"] = almacen.listar_registros(story)
        detalle["historial"] = almacen.listar_historial(story=story)
        return detalle

    return leer(almacen, identidad, ceremonia, "ver_story", {"story": story}, operacion)


def ver_integridad(almacen: Almacen, identidad: Identidad, ceremonia: str | None) -> dict:
    """Cantidad de entradas del historial, la última con hash y el origen de la cadena de hashes."""

    def operacion():
        return almacen.resumen_integridad()

    return leer(almacen, identidad, ceremonia, "ver_integridad", {}, operacion)


def ver_resumen(almacen: Almacen, identidad: Identidad, ceremonia: str | None) -> dict:
    """Cantidad de stories por estado (los 11, en el orden de ESTADOS) y el total."""

    def operacion():
        por_estado = almacen.contar_por_estado()
        return {"por_estado": por_estado, "total": sum(por_estado.values())}

    return leer(almacen, identidad, ceremonia, "ver_resumen", {}, operacion)


# --- Estados (US4) ---


def cambiar_estado(
    almacen: Almacen,
    identidad: Identidad,
    ceremonia: str | None,
    story: str,
    estado: str,
    motivo_excepcion_dor: str | None = None,
) -> dict:
    """Mueve la story si la tabla de transiciones lo permite para el rol y se cumplen las
    condiciones. El destino se valida antes que el rol: sin destino válido no hay transición
    de la que saber quién la hace."""
    pedido = {"story": story, "estado": estado, "motivo_excepcion_dor": motivo_excepcion_dor}

    def operacion():
        actual = exigir_story(almacen, story)
        exigir_no_final(actual)
        exigir(validar_estado(estado), "valor_invalido")
        _exigir_texto("motivo", motivo_excepcion_dor)
        desde = actual["estado"]
        motivo = validar_transicion(desde, estado, identidad.rol)
        if motivo is not None:
            raise Rechazo(
                f"No se puede mover {story} de {desde} a {estado}: {motivo}",
                "transicion_no_permitida",
            )
        faltan = condiciones_faltantes(
            actual, almacen.obtener_dor(story), estado, motivo_excepcion_dor
        )
        if faltan:
            raise Rechazo(
                f"No se puede mover {story} a {estado}: {unir(faltan, 'y')}.", "condicion_de_estado"
            )
        nuevos = {"estado": estado}
        if (desde, estado) == EXCEPCION_DOR:
            nuevos["excepcion_dor"] = True
            nuevos["motivo_excepcion_dor"] = motivo_excepcion_dor.strip()
        cambios = [
            {"campo": campo, "antes": actual[campo], "despues": valor}
            for campo, valor in nuevos.items()
        ]
        almacen.actualizar_story(story, nuevos | {"actualizada": ahora()})
        resultado = {
            "mensaje": f"Story {story} movida de {desde} a {estado}.",
            "story": almacen.obtener_story(story),
        }
        return resultado, cambios

    elemento = elemento_story(almacen, story)
    return ejecutar(almacen, identidad, ceremonia, "cambiar_estado", pedido, elemento, operacion)


# --- Campos (US5) ---


def _modificar_story(
    almacen: Almacen,
    identidad: Identidad,
    ceremonia: str | None,
    accion: str,
    story: str,
    pedido: dict,
    aplicar: Callable[[dict], tuple[dict, list[Cambio], str]],
) -> dict:
    """Esqueleto de los cambios de campos: story existente → estado final → `aplicar`.

    `aplicar(actual)` valida (rol, valores, condiciones) y devuelve los campos nuevos, cambios
    extra para el historial y el mensaje. Todo queda en una sola entrada de historial.
    """

    def operacion():
        actual = exigir_story(almacen, story)
        exigir_no_final(actual)
        nuevos, extra, mensaje = aplicar(actual)
        cambios = [
            {"campo": campo, "antes": actual[campo], "despues": valor}
            for campo, valor in nuevos.items()
        ] + extra
        almacen.actualizar_story(story, nuevos | {"actualizada": ahora()})
        return {"mensaje": mensaje, "story": almacen.obtener_story(story)}, cambios

    elemento = elemento_story(almacen, story)
    return ejecutar(almacen, identidad, ceremonia, accion, pedido, elemento, operacion)


_CAMPOS_DE_TEXTO = ("titulo", "descripcion", "criterios_aceptacion")


def _validar_campos(identidad: Identidad, actual: dict, campos: dict) -> None:
    """Rol, valores y bloqueo por compromiso de cada campo, en ese orden (data-model)."""
    for campo in campos:
        exigir(validar_permiso_campo(campo, identidad.rol), "permiso_campo")
    for campo, valor in campos.items():
        if campo in _CAMPOS_DE_TEXTO:
            if not isinstance(valor, str) or not valor.strip():
                exigir(validar_valor(campo, ""), "dato_faltante")
            _exigir_texto(campo, valor)
        else:
            exigir(validar_valor(campo, valor), "valor_invalido")
    for campo, valor in campos.items():
        exigir(bloqueo_por_compromiso(campo, actual["estado"], valor), "bloqueo_por_compromiso")


def _limpiar(valor: Any) -> Any:
    return valor.strip() if isinstance(valor, str) else valor


def editar_story(
    almacen: Almacen,
    identidad: Identidad,
    ceremonia: str | None,
    story: str,
    titulo: str | None = None,
    descripcion: str | None = None,
    criterios_aceptacion: str | None = None,
    tipo: str | None = None,
    informacion_sensible: bool | None = None,
    prioridad: int | None = None,
) -> dict:
    """Campos del PO; todo o nada. En Ready, cambiar la descripción o los
    criterios la vuelve a Refining y borra su DoR, en la misma entrada (FR-023a)."""
    pedido = {
        "story": story,
        "titulo": titulo,
        "descripcion": descripcion,
        "criterios_aceptacion": criterios_aceptacion,
        "tipo": tipo,
        "informacion_sensible": informacion_sensible,
        "prioridad": prioridad,
    }
    campos = {campo: valor for campo, valor in pedido.items() if campo != "story"}
    campos = {campo: valor for campo, valor in campos.items() if valor is not None}

    def aplicar(actual):
        if not campos:
            raise Rechazo(
                "No se indicó ningún campo para cambiar. Se pueden editar: título, descripción, "
                "criterios de aceptación, tipo, información sensible y prioridad.",
                "dato_faltante",
            )
        _validar_campos(identidad, actual, campos)
        nuevos = {campo: _limpiar(valor) for campo, valor in campos.items()}
        mensaje = f"Story {story} actualizada: {unir([NOMBRES_CAMPOS[c] for c in nuevos], 'y')}."
        extra = []
        revisado_cambia = any(
            campo in nuevos and nuevos[campo] != actual[campo]
            for campo in ("descripcion", "criterios_aceptacion")
        )
        if actual["estado"] == "Ready" and revisado_cambia:
            nuevos["estado"] = "Refining"
            extra.append({"campo": "dor", "antes": almacen.obtener_dor(story), "despues": []})
            almacen.borrar_dor(story)
            mensaje += (
                " Volvió a Refining y se borró su DoR, porque cambió lo que el equipo "
                "había revisado."
            )
        return nuevos, extra, mensaje

    return _modificar_story(almacen, identidad, ceremonia, "editar_story", story, pedido, aplicar)


def estimar_story(
    almacen: Almacen,
    identidad: Identidad,
    ceremonia: str | None,
    story: str,
    story_points: int | None = None,
    riesgo: int | None = None,
) -> dict:
    """Story points y riesgo (Dev Team). Los story points quedan fijos desde Committed."""
    pedido = {"story": story, "story_points": story_points, "riesgo": riesgo}
    campos = {
        campo: valor
        for campo, valor in (("story_points", story_points), ("riesgo", riesgo))
        if valor is not None
    }

    def aplicar(actual):
        if not campos:
            raise Rechazo(
                "No se indicó qué estimar: story_points, riesgo o los dos.", "dato_faltante"
            )
        _validar_campos(identidad, actual, campos)
        etiquetas = {"story_points": "story points", "riesgo": "riesgo"}
        partes = [f"{etiquetas[campo]} {valor}" for campo, valor in campos.items()]
        return dict(campos), [], f"Story {story} estimada: {unir(partes, 'y')}."

    return _modificar_story(almacen, identidad, ceremonia, "estimar_story", story, pedido, aplicar)


def _resumen_dor(resultado: dict | None) -> dict | None:
    if resultado is None:
        return None
    return {campo: resultado[campo] for campo in ("cumplido", "motivo", "agente", "rol")}


def registrar_dor(
    almacen: Almacen,
    identidad: Identidad,
    ceremonia: str | None,
    story: str,
    criterio: int,
    cumplido: bool,
    motivo: str,
) -> dict:
    """Resultado de un criterio del DoR. Reemplaza el anterior; no cambia el estado.

    El criterio se valida antes que el dueño: sin un criterio válido no hay dueño que nombrar.
    """
    pedido = {"story": story, "criterio": criterio, "cumplido": cumplido, "motivo": motivo}

    def operacion():
        actual = exigir_story(almacen, story)
        exigir_no_final(actual)
        exigir(validar_criterio_dor(criterio), "valor_invalido")
        exigir(validar_dueno_dor(criterio, identidad.rol), "dueno_dor")
        if not (motivo or "").strip():
            raise Rechazo(
                "Falta el motivo: es obligatorio tanto si el criterio se cumple como si no.",
                "dato_faltante",
            )
        _exigir_texto("motivo", motivo)
        anterior = next((r for r in almacen.obtener_dor(story) if r["criterio"] == criterio), None)
        resultado = {
            "story": story,
            "criterio": criterio,
            "cumplido": bool(cumplido),
            "motivo": motivo.strip(),
            "agente": identidad.agente,
            "rol": identidad.rol,
            "registrado": ahora(),
        }
        almacen.guardar_dor(resultado)
        almacen.actualizar_story(story, {"actualizada": resultado["registrado"]})
        cambios = [
            {
                "campo": f"dor criterio {criterio}",
                "antes": _resumen_dor(anterior),
                "despues": _resumen_dor(resultado),
            }
        ]
        como = "cumplido" if cumplido else "no cumplido"
        mensaje = f"Criterio {criterio} del DoR de {story} registrado como {como}."
        return {"mensaje": mensaje, "dor": resultado}, cambios

    elemento = elemento_story(almacen, story)
    return ejecutar(almacen, identidad, ceremonia, "registrar_dor", pedido, elemento, operacion)


def asignar_sprint(
    almacen: Almacen, identidad: Identidad, ceremonia: str | None, story: str, sprint: str
) -> dict:
    """Pone la story en un sprint existente; desde Committed, solo a otro sprint."""
    pedido = {"story": story, "sprint": sprint}

    def aplicar(actual):
        if almacen.obtener_sprint(sprint) is None:
            raise Rechazo(f"No existe el sprint {sprint}.", "no_existe")
        _validar_campos(identidad, actual, {"sprint": sprint})
        return {"sprint": sprint}, [], f"Story {story} asignada al sprint {sprint}."

    return _modificar_story(almacen, identidad, ceremonia, "asignar_sprint", story, pedido, aplicar)


def quitar_sprint(
    almacen: Almacen, identidad: Identidad, ceremonia: str | None, story: str
) -> dict:
    """Deja la story sin sprint. Desde Committed no se puede (FR-023c)."""

    def aplicar(actual):
        _validar_campos(identidad, actual, {"sprint": None})
        if actual["sprint"] is None:
            raise Rechazo(f"{story} no está asignada a ningún sprint.", "regla_de_asignacion")
        return {"sprint": None}, [], f"Story {story} quitada del sprint {actual['sprint']}."

    pedido = {"story": story}
    return _modificar_story(almacen, identidad, ceremonia, "quitar_sprint", story, pedido, aplicar)


def tomar_story(almacen: Almacen, identidad: Identidad, ceremonia: str | None, story: str) -> dict:
    """El agente del Dev Team que llama se asigna la story a sí mismo (FR-022)."""

    def aplicar(actual):
        exigir(validar_permiso_campo("asignada_a", identidad.rol), "permiso_campo")
        asignada = actual["asignada_a"]
        if asignada == identidad.agente:
            raise Rechazo(f"{story} ya está asignada a vos.", "regla_de_asignacion")
        if asignada is not None:
            raise Rechazo(
                f"{story} ya está asignada a {asignada}. Tiene que soltarla antes de que la tome "
                "otro agente.",
                "regla_de_asignacion",
            )
        mensaje = f"Story {story} asignada a {identidad.agente}."
        return {"asignada_a": identidad.agente}, [], mensaje

    pedido = {"story": story}
    return _modificar_story(almacen, identidad, ceremonia, "tomar_story", story, pedido, aplicar)


def soltar_story(almacen: Almacen, identidad: Identidad, ceremonia: str | None, story: str) -> dict:
    """Deja la story sin asignar; solo si la tiene asignada el que llama."""

    def aplicar(actual):
        exigir(validar_permiso_campo("asignada_a", identidad.rol), "permiso_campo")
        asignada = actual["asignada_a"]
        if asignada is None:
            raise Rechazo(f"{story} no está asignada a nadie.", "regla_de_asignacion")
        if asignada != identidad.agente:
            raise Rechazo(
                f"No podés soltar {story}: está asignada a {asignada}, no a vos.",
                "regla_de_asignacion",
            )
        return {"asignada_a": None}, [], f"Story {story} ya no está asignada a nadie."

    pedido = {"story": story}
    return _modificar_story(almacen, identidad, ceremonia, "soltar_story", story, pedido, aplicar)


def marcar_bloqueo(
    almacen: Almacen,
    identidad: Identidad,
    ceremonia: str | None,
    story: str,
    bloqueada: bool,
    motivo: str | None = None,
) -> dict:
    """Bloquea (con motivo obligatorio) o desbloquea (vacía el motivo) la story (FR-023)."""
    pedido = {"story": story, "bloqueada": bloqueada, "motivo": motivo}

    def aplicar(actual):
        exigir(validar_permiso_campo("bloqueada", identidad.rol), "permiso_campo")
        if not bloqueada:
            nuevos = {"bloqueada": False, "motivo_bloqueo": None}
            return nuevos, [], f"Story {story} desbloqueada."
        if not (motivo or "").strip():
            raise Rechazo("Para bloquear una story hace falta un motivo.", "dato_faltante")
        _exigir_texto("motivo", motivo)
        nuevos = {"bloqueada": True, "motivo_bloqueo": motivo.strip()}
        return nuevos, [], f"Story {story} bloqueada."

    return _modificar_story(almacen, identidad, ceremonia, "marcar_bloqueo", story, pedido, aplicar)


# --- Historial (US6) ---


def ver_historial(
    almacen: Almacen,
    identidad: Identidad,
    ceremonia_pedido: str | None,
    story: str | None = None,
    ceremonia: str | None = None,
) -> list[dict]:
    """Entradas aceptadas y rechazadas en orden, filtradas por story y/o ceremonia.

    `ceremonia_pedido` es la del encabezado X-Ceremonia; `ceremonia` es el filtro.
    """
    pedido = {"story": story, "ceremonia": ceremonia}

    def operacion():
        if story is not None:
            exigir_story(almacen, story)
        exigir(validar_ceremonia(ceremonia), "valor_invalido")
        return almacen.listar_historial(story=story, ceremonia=ceremonia)

    return leer(almacen, identidad, ceremonia_pedido, "ver_historial", pedido, operacion)


# --- Registros: riesgos, dependencias y action items (US7) ---
# Un registro no es un campo de la story: se puede crear y cerrar también en Done y Dropped.
# El elemento del historial es la story, así su detalle muestra todo el ciclo del registro.


def crear_registro(
    almacen: Almacen,
    identidad: Identidad,
    ceremonia: str | None,
    story: str,
    tipo: str,
    descripcion: str,
    responsable: str,
    ids_agentes: set[str],
) -> dict:
    """Crea un registro abierto vinculado a la story. Cualquier rol."""
    pedido = {
        "story": story,
        "tipo": tipo,
        "descripcion": descripcion,
        "responsable": responsable,
    }

    def operacion():
        exigir_story(almacen, story)
        exigir(validar_tipo_registro(tipo), "valor_invalido")
        if not (descripcion or "").strip():
            raise Rechazo("Falta la descripción del registro.", "dato_faltante")
        _exigir_texto("descripcion", descripcion)
        exigir(validar_responsable(responsable, ids_agentes), "valor_invalido")
        registro = {
            "id": almacen.siguiente_id("R"),
            "story": story,
            "tipo": tipo,
            "descripcion": descripcion.strip(),
            "responsable": responsable.strip(),
            "estado": "abierto",
            "creado": ahora(),
            "cerrado": None,
        }
        almacen.agregar_registro(registro)
        despues = {
            campo: registro[campo] for campo in ("tipo", "descripcion", "responsable", "estado")
        }
        cambios = [{"campo": f"registro {registro['id']}", "antes": None, "despues": despues}]
        mensaje = f"Registro {registro['id']} ({tipo}) creado en {story}."
        return {"mensaje": mensaje, "registro": registro}, cambios

    elemento = elemento_story(almacen, story)
    return ejecutar(almacen, identidad, ceremonia, "crear_registro", pedido, elemento, operacion)


def cerrar_registro(
    almacen: Almacen, identidad: Identidad, ceremonia: str | None, registro: str
) -> dict:
    """Cierra un registro abierto. Cualquier rol."""

    def operacion():
        actual = almacen.obtener_registro(registro)
        if actual is None:
            raise Rechazo(f"No existe el registro {registro}.", "no_existe")
        if actual["estado"] == "cerrado":
            raise Rechazo(f"El registro {registro} ya está cerrado.", "estado_incompatible")
        almacen.actualizar_registro(registro, {"estado": "cerrado", "cerrado": ahora()})
        cambios = [{"campo": f"registro {registro}", "antes": "abierto", "despues": "cerrado"}]
        resultado = {
            "mensaje": f"Registro {registro} cerrado.",
            "registro": almacen.obtener_registro(registro),
        }
        return resultado, cambios

    existente = almacen.obtener_registro(registro)
    elemento = existente["story"] if existente else None
    pedido = {"registro": registro}
    return ejecutar(almacen, identidad, ceremonia, "cerrar_registro", pedido, elemento, operacion)


# --- Sprints (US8) ---


def crear_sprint(
    almacen: Almacen,
    identidad: Identidad,
    ceremonia: str | None,
    nombre: str,
    inicio: str,
    fin: str,
    capacity: int,
    sprint_goal: str | None = None,
) -> dict:
    """Crea un sprint. Solo el SM. Fechas AAAA-MM-DD, fin >= inicio, capacity entera > 0."""
    pedido = {
        "nombre": nombre,
        "inicio": inicio,
        "fin": fin,
        "capacity": capacity,
        "sprint_goal": sprint_goal,
    }

    def operacion():
        exigir_rol(identidad, {"SM"}, "crear sprints")
        if not (nombre or "").strip():
            raise Rechazo("Falta el nombre del sprint.", "dato_faltante")
        exigir(validar_sin_control(nombre), "caracter_de_control")
        exigir(validar_fechas_sprint(inicio, fin), "valor_invalido")
        exigir(validar_capacity(capacity), "valor_invalido")
        _exigir_texto("sprint_goal", sprint_goal)
        sprint = {
            "id": almacen.siguiente_id("S"),
            "nombre": nombre.strip(),
            "inicio": inicio,
            "fin": fin,
            "capacity": capacity,
            "sprint_goal": (sprint_goal or "").strip() or None,
        }
        almacen.agregar_sprint(sprint)
        cambios = [
            {"campo": campo, "antes": None, "despues": valor}
            for campo, valor in sprint.items()
            if campo != "id"
        ]
        return sprint, cambios

    return ejecutar(almacen, identidad, ceremonia, "crear_sprint", pedido, None, operacion)


def editar_sprint(
    almacen: Almacen,
    identidad: Identidad,
    ceremonia: str | None,
    sprint: str,
    capacity: int | None = None,
    sprint_goal: str | None = None,
) -> dict:
    """Cambia la capacity y/o el Sprint Goal. Solo el SM. Un Sprint Goal vacío lo borra."""
    pedido = {"sprint": sprint, "capacity": capacity, "sprint_goal": sprint_goal}

    def operacion():
        actual = almacen.obtener_sprint(sprint)
        if actual is None:
            raise Rechazo(f"No existe el sprint {sprint}.", "no_existe")
        exigir_rol(identidad, {"SM"}, "editar sprints")
        if capacity is None and sprint_goal is None:
            raise Rechazo(
                "No se indicó qué cambiar del sprint: capacity, sprint_goal o los dos.",
                "dato_faltante",
            )
        nuevos = {}
        if capacity is not None:
            exigir(validar_capacity(capacity), "valor_invalido")
            nuevos["capacity"] = capacity
        if sprint_goal is not None:
            _exigir_texto("sprint_goal", sprint_goal)
            nuevos["sprint_goal"] = sprint_goal.strip() or None
        almacen.actualizar_sprint(sprint, nuevos)
        cambios = [
            {"campo": campo, "antes": actual[campo], "despues": valor}
            for campo, valor in nuevos.items()
        ]
        return almacen.obtener_sprint(sprint), cambios

    elemento = sprint if almacen.obtener_sprint(sprint) is not None else None
    return ejecutar(almacen, identidad, ceremonia, "editar_sprint", pedido, elemento, operacion)


def listar_sprints(almacen: Almacen, identidad: Identidad, ceremonia: str | None) -> list[dict]:
    return leer(almacen, identidad, ceremonia, "listar_sprints", {}, almacen.listar_sprints)


def ver_sprint(almacen: Almacen, identidad: Identidad, ceremonia: str | None, sprint: str) -> dict:
    """Sprint, sus stories y lo comprometido (story points, sin las Dropped) contra la capacity.

    El tablero no impide superar la capacity: `disponible` puede ser negativo (FR-026).
    """

    def operacion():
        datos = almacen.obtener_sprint(sprint)
        if datos is None:
            raise Rechazo(f"No existe el sprint {sprint}.", "no_existe")
        stories = almacen.listar_stories(sprint=sprint)
        comprometido = sum(
            story["story_points"] or 0 for story in stories if story["estado"] != "Dropped"
        )
        return {
            **datos,
            "stories": stories,
            "comprometido": comprometido,
            "disponible": datos["capacity"] - comprometido,
        }

    return leer(almacen, identidad, ceremonia, "ver_sprint", {"sprint": sprint}, operacion)


# --- Administración (US9): solo los comandos del usuario humano ---


def registrar_ceremonia(
    almacen: Almacen, identidad: Identidad, ceremonia_pedido: str | None, ceremonia: str | None
) -> dict:
    """Registra la ceremonia en curso (o la cierra con `None`). Solo la usa el programa que
    facilita las ceremonias, con la credencial del Scrum Master: no es una herramienta de ningún
    rol (spec 013)."""
    pedido = {"ceremonia": ceremonia}

    def operacion():
        exigir_rol(identidad, {"SM"}, "registrar la ceremonia en curso")
        if ceremonia is not None:
            exigir(validar_ceremonia(ceremonia), "ceremonia_invalida")
        antes = almacen.ceremonia_en_curso()
        almacen.guardar_ceremonia_en_curso(ceremonia, ahora())
        mensaje = (
            f"Ceremonia en curso: {ceremonia}."
            if ceremonia
            else "No hay ninguna ceremonia en curso."
        )
        cambios = [{"campo": "ceremonia en curso", "antes": antes, "despues": ceremonia}]
        return {"mensaje": mensaje, "ceremonia": ceremonia}, cambios

    return ejecutar(
        almacen, identidad, ceremonia_pedido, "registrar_ceremonia", pedido, None, operacion
    )


def cerrar_ceremonia_en_curso(almacen: Almacen) -> str | None:
    """Lo que hace la persona si un cierre a la fuerza dejó una ceremonia en curso: la cierra.
    Devuelve la que estaba en curso."""
    antes = almacen.ceremonia_en_curso()

    def operacion():
        almacen.guardar_ceremonia_en_curso(None, ahora())
        return {"ceremonia": antes}, [
            {"campo": "ceremonia en curso", "antes": antes, "despues": None}
        ]

    ejecutar(almacen, IDENTIDAD_USUARIO, None, "cerrar_ceremonia", {}, None, operacion)
    return antes


def registrar_decision_humana(
    almacen: Almacen,
    decision: str,
    cadena: str,
    eslabon: int,
    espera: int,
    motivo: str | None = None,
) -> tuple[str, str | None]:
    """Registra la aprobación o el rechazo del usuario de una espera de la cadena (spec 009).

    Es idempotente: la búsqueda de una decisión previa y la escritura van en la misma transacción.
    Devuelve `("escrita", None)`, `("ya_registrada", decision)` si esa espera ya tenía la misma
    decisión (no escribe otra) o `("contraria", previa)` si tenía la opuesta (no escribe nada).
    """
    acciones = {"aprobar": "aprobar_cadena", "rechazar": "rechazar_cadena"}
    with almacen.transaccion():
        for entrada in almacen.listar_historial(story=cadena):
            pedido = entrada["pedido"] or {}
            previa = next((d for d, a in acciones.items() if a == entrada["accion"]), None)
            if previa and (pedido.get("eslabon"), pedido.get("espera")) == (eslabon, espera):
                return ("ya_registrada" if previa == decision else "contraria"), previa
        almacen.agregar_historial(
            {
                "momento": ahora(),
                "agente": IDENTIDAD_USUARIO.agente,
                "rol": IDENTIDAD_USUARIO.rol,
                "ceremonia": None,
                "elemento": cadena,
                "accion": acciones[decision],
                "cambios": [],
                "pedido": {
                    "cadena": cadena,
                    "eslabon": eslabon,
                    "espera": espera,
                    "motivo": motivo,
                },
                "resultado": "aceptado",
                "motivo_rechazo": None,
                "intervencion_humana": True,
            }
        )
    return "escrita", None


def registrar_decision_propuesta(
    almacen: Almacen,
    decision: str,
    cadena: str,
    corrida: str,
    propuesta: str,
    motivo: str | None = None,
) -> tuple[str, dict]:
    """Registra que el usuario aprobó o descartó una propuesta de la retrospectiva (spec 010).

    Igual que `registrar_decision_humana`, con una decisión por `(corrida, propuesta)`. Devuelve el
    resultado (`"escrita"`, `"ya_registrada"` o `"contraria"`) y la entrada del historial que vale.
    """
    acciones = {"aprobar": "aprobar_propuesta", "descartar": "descartar_propuesta"}
    with almacen.transaccion():
        for entrada in almacen.listar_historial(story=cadena):
            pedido = entrada["pedido"] or {}
            previa = next((d for d, a in acciones.items() if a == entrada["accion"]), None)
            if previa and (pedido.get("corrida"), pedido.get("propuesta")) == (corrida, propuesta):
                return ("ya_registrada" if previa == decision else "contraria"), entrada
        nueva = {
            "momento": ahora(),
            "agente": IDENTIDAD_USUARIO.agente,
            "rol": IDENTIDAD_USUARIO.rol,
            "ceremonia": None,
            "elemento": cadena,
            "accion": acciones[decision],
            "cambios": [],
            "pedido": {
                "cadena": cadena,
                "corrida": corrida,
                "propuesta": propuesta,
                "motivo": motivo,
            },
            "resultado": "aceptado",
            "motivo_rechazo": None,
            "intervencion_humana": True,
        }
        almacen.agregar_historial(nueva)
    return "escrita", nueva


def reiniciar(almacen: Almacen) -> None:
    # Sin entrada de historial: el reinicio lo borra entero (US9 escenario 2).
    almacen.vaciar()


def copiar(almacen: Almacen, carpeta: Path) -> Path:
    # Sin entrada de historial: la copia no cambia datos.
    momento = datetime.now().astimezone().strftime("%Y-%m-%d_%H-%M-%S")
    destino = Path(carpeta) / f"tablero_{momento}.db"
    almacen.copiar(destino)
    return destino


def recuperar_story(almacen: Almacen, story: str, estado: str) -> dict:
    """Saca una story de Dropped al estado indicado (FR-034). No toca otros campos ni el DoR."""
    pedido = {"story": story, "estado": estado}

    def operacion():
        actual = exigir_story(almacen, story)
        if actual["estado"] != "Dropped":
            raise Rechazo(
                f"No se puede recuperar {story}: está en {actual['estado']} y solo se recuperan "
                "stories en Dropped.",
                "estado_incompatible",
            )
        exigir(validar_estado(estado), "valor_invalido")
        if estado == "Dropped":
            raise Rechazo(
                f"No se puede recuperar {story} a Dropped: elegí otro estado.", "valor_invalido"
            )
        almacen.actualizar_story(story, {"estado": estado, "actualizada": ahora()})
        cambios = [{"campo": "estado", "antes": "Dropped", "despues": estado}]
        return almacen.obtener_story(story), cambios

    elemento = elemento_story(almacen, story)
    return ejecutar(
        almacen, IDENTIDAD_USUARIO, None, "recuperar_story", pedido, elemento, operacion
    )
