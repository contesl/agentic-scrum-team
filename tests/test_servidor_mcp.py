"""Tablero de punta a punta por HTTP (Streamable HTTP + encabezados X-Agente/X-Ceremonia)."""

import json
import re

import pytest
from conftest import EQUIPO, conectar, llamar, sembrar_feature, sembrar_story

pytestmark = pytest.mark.anyio

CEREMONIA = "2026-11-13_10-00-00_refinement"


def datos(resultado):
    """Contenido de una respuesta exitosa como dict."""
    assert not resultado.is_error, resultado.content
    if resultado.structured_content is not None:
        return resultado.structured_content
    return json.loads(resultado.content[0].text)


def texto_error(resultado):
    assert resultado.is_error
    return resultado.content[0].text


# --- US1: leer Features ---


async def test_todos_los_roles_leen_las_features(servidor):
    """US1 escenario 2 (FR-008): cualquier rol ve la Feature con todos sus campos."""
    url, almacen = servidor
    sembrar_feature(almacen, titulo="Feature de lectura")

    for agente in EQUIPO:
        lista = datos(await llamar(url, "listar_features", agente=agente))
        assert lista["mensaje"]
        [feature] = lista["features"]
        assert feature["id"] == "F-1"
        assert feature["titulo"] == "Feature de lectura"
        assert feature["descripcion"]
        assert feature["prioridad"] == 3

        detalle = datos(await llamar(url, "ver_feature", {"feature": "F-1"}, agente=agente))
        assert detalle["mensaje"]
        assert detalle["feature"] == feature


async def test_no_hay_herramientas_para_cambiar_features(servidor):
    """US1 escenario 3 (FR-008): no se pueden crear, editar ni borrar Features."""
    url, almacen = servidor
    sembrar_feature(almacen)

    async with conectar(url, agente="po") as cliente:
        herramientas = {h.name for h in (await cliente.list_tools()).tools}
        assert {h for h in herramientas if "feature" in h} == {"listar_features", "ver_feature"}

        try:
            resultado = await cliente.call_tool("crear_feature", {"titulo": "Otra"})
        except Exception:  # el SDK puede rechazar la herramienta desconocida antes de enviarla
            pass
        else:
            assert resultado.is_error

    assert len(almacen.listar_features()) == 1


async def test_pedido_sin_identidad_se_rechaza_y_queda_en_historial(servidor):
    """FR-001, FR-028: sin clave no se atiende el pedido y el rechazo se registra."""
    url, almacen = servidor

    resultado = await llamar(url, "listar_features")

    assert texto_error(resultado) == "Pedido rechazado: falta la clave del agente."
    [entrada] = almacen.listar_historial()
    assert entrada["agente"] == "no autenticado"
    assert "no dijo quién era" in entrada["motivo_rechazo"]
    assert entrada["rol"] == ""
    assert entrada["accion"] == "listar_features"
    assert entrada["resultado"] == "rechazado"


async def test_agente_desconocido_se_rechaza(servidor):
    """FR-001: un agente que no es del equipo se rechaza; el id declarado queda en el motivo."""
    url, almacen = servidor

    resultado = await llamar(url, "listar_features", agente="intruso", clave="inventada")

    assert texto_error(resultado) == "Pedido rechazado: la identidad no pudo comprobarse."
    [entrada] = almacen.listar_historial()
    assert entrada["agente"] == "no autenticado"
    assert "intruso" in entrada["motivo_rechazo"]
    assert entrada["resultado"] == "rechazado"


async def test_ceremonia_con_formato_invalido_se_rechaza(servidor):
    """Research R3: X-Ceremonia con formato inválido rechaza el pedido."""
    url, almacen = servidor

    resultado = await llamar(url, "listar_features", agente="sm", ceremonia="refinement")

    assert "ceremonia" in texto_error(resultado)
    [entrada] = almacen.listar_historial()
    assert entrada["agente"] == "sm"
    assert entrada["ceremonia"] == "refinement"


async def test_ceremonia_valida_no_deja_historial_en_lecturas(servidor):
    """Una lectura aceptada, con ceremonia válida, no deja entradas en el historial."""
    url, almacen = servidor
    sembrar_feature(almacen)

    datos(await llamar(url, "listar_features", agente="sm", ceremonia=CEREMONIA))

    assert almacen.listar_historial() == []


async def test_ver_feature_inexistente(servidor):
    """FR-028: la lectura rechazada queda con agente, rol y ceremonia."""
    url, almacen = servidor

    resultado = await llamar(
        url, "ver_feature", {"feature": "F-99"}, agente="dev-ana", ceremonia=CEREMONIA
    )

    assert "No existe la Feature F-99" in texto_error(resultado)
    [entrada] = almacen.listar_historial()
    assert entrada["accion"] == "ver_feature"
    assert entrada["agente"] == "dev-ana"
    assert entrada["rol"] == "Dev"
    assert entrada["ceremonia"] == CEREMONIA
    assert entrada["pedido"] == {"feature": "F-99"}


# --- US2: crear stories ---

STORY = {
    "feature": "F-1",
    "titulo": "Ver el saldo",
    "descripcion": "Como cliente quiero ver el saldo de mi cuenta.",
    "criterios_aceptacion": "Dado un cliente, cuando entra, ve su saldo.",
}


async def test_crear_story_solo_po(servidor):
    """US2 escenario 4 y escenario 1 por MCP: la identidad sale del encabezado."""
    url, almacen = servidor
    sembrar_feature(almacen)

    rechazo = await llamar(url, "crear_story", STORY, agente="dev-ana")
    assert "Solo el PO" in texto_error(rechazo)
    assert almacen.listar_stories() == []

    creada = datos(await llamar(url, "crear_story", STORY, agente="po"))
    assert creada["mensaje"] == "Story US-1 creada en Draft."
    assert creada["story"]["id"] == "US-1"
    assert creada["story"]["estado"] == "Draft"


# --- US3: consultar el tablero ---


async def test_qe_consulta_stories_y_resumen(servidor):
    """US3 por MCP: listar con filtro de Feature, ver una story y el resumen."""
    url, almacen = servidor
    f1 = sembrar_feature(almacen, "Feature uno")
    f2 = sembrar_feature(almacen, "Feature dos")
    sembrar_story(almacen, f1, estado="Prioritized")
    sembrar_story(almacen, f2)
    sembrar_story(almacen, f1, estado="Dropped")

    lista = datos(await llamar(url, "listar_stories", {"feature": f1}, agente="qe"))
    assert lista["mensaje"]
    assert [(s["id"], s["estado"]) for s in lista["stories"]] == [
        ("US-1", "Prioritized"),
        ("US-3", "Dropped"),
    ]

    detalle = datos(await llamar(url, "ver_story", {"story": "US-2"}, agente="qe"))
    assert detalle["story"]["id"] == "US-2"
    assert detalle["story"]["dor"] == []

    resumen = datos(await llamar(url, "ver_resumen", agente="qe"))
    assert resumen["mensaje"]
    assert resumen["por_estado"]["Prioritized"] == 1
    assert resumen["por_estado"]["Draft"] == 1
    assert resumen["por_estado"]["Dropped"] == 1
    assert resumen["total"] == 3


# --- US4: cambiar estado ---


async def test_cambiar_estado_rechaza_por_rol(servidor):
    """US4 escenario 3 por MCP: el rol sale de X-Agente."""
    url, almacen = servidor
    story = sembrar_story(almacen, sembrar_feature(almacen))

    rechazo = await llamar(
        url, "cambiar_estado", {"story": story, "estado": "Prioritized"}, agente="dev-ana"
    )
    assert texto_error(rechazo) == (
        "No se puede mover US-1 de Draft a Prioritized: esa transición la hace el PO, "
        "y vos sos Dev."
    )
    assert almacen.obtener_story(story)["estado"] == "Draft"

    movida = datos(
        await llamar(url, "cambiar_estado", {"story": story, "estado": "Prioritized"}, agente="po")
    )
    assert movida["mensaje"] == "Story US-1 movida de Draft a Prioritized."
    assert movida["story"]["estado"] == "Prioritized"


# --- US5: completar campos ---


async def test_registrar_dor_respeta_al_dueno_del_criterio(servidor):
    """US5 escenario 8 por MCP (FR-021a)."""
    url, almacen = servidor
    story = sembrar_story(almacen, sembrar_feature(almacen), estado="Refining")
    pedido = {"story": story, "criterio": 7, "cumplido": True, "motivo": "Diseño revisado."}

    rechazo = await llamar(url, "registrar_dor", pedido, agente="dev-ana")
    assert texto_error(rechazo) == "El criterio 7 del DoR lo registra el TA, y vos sos Dev."

    registrado = datos(await llamar(url, "registrar_dor", pedido, agente="ta"))
    assert registrado["dor"]["criterio"] == 7
    assert registrado["dor"]["agente"] == "ta"


async def test_tomar_story_usa_la_identidad_del_encabezado(servidor):
    """FR-022: asignada_a sale de X-Agente, no de un parámetro."""
    url, almacen = servidor
    story = sembrar_story(almacen, sembrar_feature(almacen), estado="Ready")

    tomada = datos(await llamar(url, "tomar_story", {"story": story}, agente="dev-bruno"))

    assert tomada["story"]["asignada_a"] == "dev-bruno"
    assert almacen.obtener_story(story)["asignada_a"] == "dev-bruno"


# --- US6: historial ---


async def test_historial_por_ceremonia(servidor):
    """US6 escenario 3 por MCP: el filtro devuelve solo lo de esa ceremonia."""
    url, almacen = servidor
    sembrar_feature(almacen)

    await llamar(url, "crear_story", STORY, agente="po", ceremonia=CEREMONIA)
    await llamar(
        url,
        "cambiar_estado",
        {"story": "US-1", "estado": "Prioritized"},
        agente="po",
        ceremonia=CEREMONIA,
    )
    await llamar(url, "estimar_story", {"story": "US-1", "riesgo": 2}, agente="qe")

    resultado = datos(await llamar(url, "ver_historial", {"ceremonia": CEREMONIA}, agente="sm"))

    assert resultado["mensaje"] == "Hay 2 entradas en el historial."
    entradas = resultado["historial"]
    assert [e["accion"] for e in entradas] == ["crear_story", "cambiar_estado"]
    assert {(e["agente"], e["rol"], e["ceremonia"]) for e in entradas} == {("po", "PO", CEREMONIA)}
    assert len(almacen.listar_historial()) == 3


# --- US7: registros ---


async def test_crear_y_cerrar_registro(servidor):
    """US7 por MCP (FR-024): el responsable puede ser un id de agente de config/equipo.yaml."""
    url, almacen = servidor
    story = sembrar_story(almacen, sembrar_feature(almacen))
    pedido = {
        "story": story,
        "tipo": "dependencia",
        "descripcion": "Necesita el servicio de pagos.",
        "responsable": "dev-ana",
    }

    creado = datos(await llamar(url, "crear_registro", pedido, agente="qe"))
    assert creado["mensaje"] == "Registro R-1 (dependencia) creado en US-1."
    assert creado["registro"]["estado"] == "abierto"

    cerrado = datos(await llamar(url, "cerrar_registro", {"registro": "R-1"}, agente="po"))
    assert cerrado["registro"]["estado"] == "cerrado"

    rechazo = await llamar(url, "cerrar_registro", {"registro": "R-1"}, agente="po")
    assert texto_error(rechazo) == "El registro R-1 ya está cerrado."


# --- US8: sprints ---


async def test_paso_10_del_quickstart(servidor):
    """US8 por MCP: sprint de capacity 32 y una story de 5 SP → ver_sprint muestra 5 / 32."""
    url, almacen = servidor
    story = sembrar_story(almacen, sembrar_feature(almacen), estado="Ready", story_points=5)
    pedido = {"nombre": "Sprint 1", "inicio": "2026-11-16", "fin": "2026-11-27", "capacity": 32}

    rechazo = await llamar(url, "crear_sprint", pedido, agente="po")
    assert texto_error(rechazo) == "Solo el SM puede crear sprints, y vos sos PO."

    creado = datos(await llamar(url, "crear_sprint", pedido, agente="sm"))
    assert creado["mensaje"] == "Sprint S-1 creado."
    assert creado["sprint"]["capacity"] == 32
    datos(await llamar(url, "asignar_sprint", {"story": story, "sprint": "S-1"}, agente="dev-ana"))
    datos(
        await llamar(
            url, "cambiar_estado", {"story": story, "estado": "Committed"}, agente="dev-ana"
        )
    )

    vista = datos(await llamar(url, "ver_sprint", {"sprint": "S-1"}, agente="qe"))
    assert vista["mensaje"] == "Sprint S-1: 5 de 32 story points comprometidos."
    assert (vista["sprint"]["comprometido"], vista["sprint"]["capacity"]) == (5, 32)
    assert [s["id"] for s in vista["sprint"]["stories"]] == ["US-1"]

    lista = datos(await llamar(url, "listar_sprints", agente="dev-bruno"))
    assert [s["id"] for s in lista["sprints"]] == ["S-1"]

    editado = datos(
        await llamar(url, "editar_sprint", {"sprint": "S-1", "capacity": 30}, agente="sm")
    )
    assert editado["sprint"]["capacity"] == 30


# --- Polish: SC-006 y SC-007 sobre la lista de herramientas ---

HERRAMIENTAS = {
    "listar_features",
    "ver_feature",
    "listar_stories",
    "ver_story",
    "ver_resumen",
    "listar_sprints",
    "ver_sprint",
    "ver_historial",
    "crear_story",
    "editar_story",
    "estimar_story",
    "registrar_dor",
    "asignar_sprint",
    "quitar_sprint",
    "tomar_story",
    "soltar_story",
    "marcar_bloqueo",
    "cambiar_estado",
    "crear_registro",
    "cerrar_registro",
    "crear_sprint",
    "editar_sprint",
    "ver_integridad",
    "registrar_ceremonia",  # spec 013
}
PARAMETROS_DE_IDENTIDAD = {"rol", "agente", "identidad", "role", "agent", "usuario", "quien"}
PALABRAS_DE_ALMACENAMIENTO = ("sqlite", "base de datos", "archivo", "tabla", "sql")


async def herramientas(url):
    async with conectar(url, agente="sm") as cliente:
        return (await cliente.list_tools()).tools


async def test_las_herramientas_son_las_del_contrato(servidor):
    """Contrato herramientas-mcp.md: las 22 de la spec 001, `ver_integridad` (spec 009) y
    `registrar_ceremonia` (spec 013, que ningún rol tiene)."""
    url, _ = servidor

    nombres = {h.name for h in await herramientas(url)}

    assert nombres == HERRAMIENTAS
    assert len(nombres) == 24


async def test_ninguna_herramienta_deja_elegir_la_identidad(servidor):
    """SC-006 (FR-001): ningún parámetro permite indicar rol ni agente."""
    url, _ = servidor

    for herramienta in await herramientas(url):
        parametros = set(herramienta.input_schema.get("properties", {}))
        assert not parametros & PARAMETROS_DE_IDENTIDAD, herramienta.name


async def test_ninguna_herramienta_menciona_el_almacenamiento(servidor):
    """SC-007 (FR-005): ni nombres, ni descripciones, ni parámetros hablan del almacenamiento."""
    url, _ = servidor

    for herramienta in await herramientas(url):
        textos = [herramienta.name, herramienta.description or ""]
        for nombre, esquema in herramienta.input_schema.get("properties", {}).items():
            textos += [nombre, esquema.get("description", ""), esquema.get("title", "")]
        texto = " ".join(textos).lower()
        for palabra in PALABRAS_DE_ALMACENAMIENTO:
            assert not re.search(rf"\b{palabra}\b", texto), (herramienta.name, palabra)


async def test_los_agentes_no_tienen_comandos_de_administracion(servidor):
    """FR-002: reiniciar, copiar, recuperar y cargar Features son solo comandos del usuario.

    (El resumen sí lo tienen: `ver_resumen` es una consulta del contrato.)
    """
    url, _ = servidor

    nombres = {h.name for h in await herramientas(url)}

    for comando in ("cargar_feature", "reiniciar", "copia", "copiar", "recuperar"):
        assert not {nombre for nombre in nombres if comando in nombre}, comando


async def test_los_errores_llegan_en_espanol_tal_cual(servidor):
    """FR-003: el agente recibe el mensaje en español, sin prefijos del SDK en inglés."""
    url, _ = servidor

    resultado = await llamar(url, "ver_story", {"story": "US-99"}, agente="qe")

    assert texto_error(resultado) == "No existe la story US-99."


# --- spec 009: ver_integridad ---


async def test_ver_integridad_la_llama_cualquier_rol_y_devuelve_el_resumen(servidor):
    url, almacen = servidor
    sembrar_feature(almacen)
    await llamar(url, "listar_features", agente="po", clave="inventada")  # un rechazo: 1 entrada

    for agente in EQUIPO:
        datos_ = datos(await llamar(url, "ver_integridad", agente=agente))
        assert datos_["entradas"] == 1
        assert datos_["ultima_entrada"] == 1
        assert len(datos_["ultimo_hash"]) == 64
        assert datos_["origen"] == datos_["ultimo_hash"]  # la primera con hash es la única
    assert len(almacen.listar_historial()) == 1  # leer no deja entradas


async def test_ver_integridad_en_un_historial_vacio(servidor):
    url, _ = servidor
    datos_ = datos(await llamar(url, "ver_integridad", agente="sm"))
    assert (datos_["entradas"], datos_["ultima_entrada"], datos_["ultimo_hash"]) == (0, None, None)
    assert datos_["origen"] is None
