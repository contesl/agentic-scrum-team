"""Servicio: crear user stories (US2) y consultar el tablero (US3)."""

import pytest
from conftest import (
    EQUIPO,
    historial,
    sembrar_dor_completo,
    sembrar_feature,
    sembrar_sprint,
    sembrar_story,
)

from tablero import servicio
from tablero.servicio import Rechazo

TEXTOS = {
    "titulo": "Consultar el saldo de la cuenta",
    "descripcion": "Como cliente quiero ver el saldo de mi cuenta para saber cuánto puedo gastar.",
    "criterios_aceptacion": "Dado un cliente con cuenta, cuando entra al inicio, ve su saldo.",
}


def crear(almacen, identidad, feature="F-1", **campos):
    return servicio.crear_story(almacen, identidad, None, feature=feature, **(TEXTOS | campos))


def rechazo_sin_cambios(almacen, funcion):
    """Corre `funcion`, verifica que se rechaza sin crear stories y que el rechazo quedó."""
    entradas_antes = len(historial(almacen))
    with pytest.raises(Rechazo) as error:
        funcion()
    assert almacen.listar_stories() == []
    entradas = historial(almacen)
    assert len(entradas) == entradas_antes + 1
    ultima = entradas[-1]
    assert ultima["resultado"] == "rechazado"
    assert ultima["motivo_rechazo"] == str(error.value)
    assert ultima["cambios"] == []
    return str(error.value)


# --- US2: crear stories ---


def test_po_crea_story_en_new_con_prioridad_3(almacen, po):
    """US2 escenario 1 (FR-009, FR-012): queda en Draft, vinculada, prioridad 3, US-1 y US-2."""
    sembrar_feature(almacen)

    primera = crear(almacen, po)
    segunda = crear(almacen, po, titulo="Otra story")

    assert primera["id"] == "US-1"
    assert segunda["id"] == "US-2"
    guardada = almacen.obtener_story("US-1")
    assert guardada == primera
    assert guardada["estado"] == "Draft"
    assert guardada["feature"] == "F-1"
    assert guardada["prioridad"] == 3
    assert guardada["titulo"] == TEXTOS["titulo"]
    assert guardada["descripcion"] == TEXTOS["descripcion"]
    assert guardada["criterios_aceptacion"] == TEXTOS["criterios_aceptacion"]
    assert guardada["tipo"] is None
    assert guardada["informacion_sensible"] is False
    for campo in ("story_points", "riesgo", "sprint", "asignada_a", "motivo_bloqueo"):
        assert guardada[campo] is None
    assert guardada["bloqueada"] is False
    assert guardada["excepcion_dor"] is False

    entrada = historial(almacen, "US-1")[0]
    assert entrada["accion"] == "crear_story"
    assert entrada["resultado"] == "aceptado"
    assert entrada["agente"] == "po"
    assert entrada["rol"] == "PO"
    assert {"campo": "estado", "antes": None, "despues": "Draft"} in entrada["cambios"]


def test_po_crea_story_con_tipo_e_informacion_sensible(almacen, po):
    """US2 escenario 2 (FR-011)."""
    sembrar_feature(almacen)

    crear(almacen, po, tipo="Enabler", informacion_sensible=True)

    guardada = almacen.obtener_story("US-1")
    assert guardada["tipo"] == "Enabler"
    assert guardada["informacion_sensible"] is True


def test_tipo_invalido_lista_los_validos(almacen, po):
    """FR-011: el tipo solo puede ser Business o Enabler."""
    sembrar_feature(almacen)

    mensaje = rechazo_sin_cambios(almacen, lambda: crear(almacen, po, tipo="Otro"))

    assert mensaje == "Tipo inválido: Otro. Valores válidos: Business, Enabler."


@pytest.mark.parametrize(
    ("campo", "mensaje"),
    [
        ("titulo", "Falta el título."),
        ("descripcion", "Falta la descripción."),
        ("criterios_aceptacion", "Faltan los criterios de aceptación."),
    ],
)
@pytest.mark.parametrize("valor", ["", "   "])
def test_falta_un_campo_obligatorio(almacen, po, campo, mensaje, valor):
    """US2 escenario 3 (FR-010): no se crea nada y el error nombra el campo."""
    sembrar_feature(almacen)

    assert rechazo_sin_cambios(almacen, lambda: crear(almacen, po, **{campo: valor})) == mensaje


@pytest.mark.parametrize("agente", ["sm", "ta", "qe", "dev-ana"])
def test_solo_el_po_crea_stories(almacen, agente):
    """US2 escenario 4."""
    sembrar_feature(almacen)
    identidad = EQUIPO[agente]

    mensaje = rechazo_sin_cambios(almacen, lambda: crear(almacen, identidad))

    assert mensaje == f"Solo el PO puede crear stories, y vos sos {identidad.rol}."
    assert historial(almacen)[-1]["agente"] == agente


def test_feature_inexistente(almacen, po):
    """US2 escenario 5."""
    sembrar_feature(almacen)

    mensaje = rechazo_sin_cambios(almacen, lambda: crear(almacen, po, feature="F-99"))

    assert mensaje == "No existe la Feature F-99."


def test_dropped_no_libera_su_numero(almacen, po):
    """FR-012: los números no se reutilizan."""
    sembrar_feature(almacen)
    crear(almacen, po)
    crear(almacen, po)
    almacen.actualizar_story("US-2", {"estado": "Dropped"})

    assert crear(almacen, po)["id"] == "US-3"


def test_un_rechazo_no_consume_numero(almacen, po, dev_ana):
    """FR-006, FR-012: un pedido rechazado no deja huecos en la numeración."""
    sembrar_feature(almacen)
    with pytest.raises(Rechazo):
        crear(almacen, dev_ana)

    assert crear(almacen, po)["id"] == "US-1"


# --- US3: consultar el tablero ---

CAMPOS_STORY = {
    "id",
    "feature",
    "titulo",
    "descripcion",
    "criterios_aceptacion",
    "estado",
    "tipo",
    "informacion_sensible",
    "prioridad",
    "story_points",
    "riesgo",
    "sprint",
    "asignada_a",
    "bloqueada",
    "motivo_bloqueo",
    "excepcion_dor",
    "motivo_excepcion_dor",
}


def ids(stories):
    return [story["id"] for story in stories]


def listar(almacen, identidad, **filtros):
    return servicio.listar_stories(almacen, identidad, None, **filtros)


def test_filtros_solos_y_combinados(almacen, qe):
    """US3 escenario 1 (FR-013): solo las que cumplen todos los filtros, por prioridad."""
    f1 = sembrar_feature(almacen, "Feature uno")
    f2 = sembrar_feature(almacen, "Feature dos")
    s1 = sembrar_sprint(almacen)
    sembrar_story(almacen, f1)  # US-1
    sembrar_story(almacen, f1, estado="Prioritized", sprint=s1)  # US-2
    sembrar_story(almacen, f2, estado="Prioritized", sprint=s1)  # US-3
    sembrar_story(almacen, f1, estado="Prioritized", prioridad=1)  # US-4

    assert ids(listar(almacen, qe, estado="Prioritized")) == ["US-4", "US-2", "US-3"]
    assert ids(listar(almacen, qe, feature=f1)) == ["US-4", "US-1", "US-2"]
    assert ids(listar(almacen, qe, sprint=s1)) == ["US-2", "US-3"]
    assert ids(listar(almacen, qe, estado="Prioritized", feature=f1)) == ["US-4", "US-2"]
    assert ids(listar(almacen, qe, estado="Prioritized", feature=f1, sprint=s1)) == ["US-2"]
    assert ids(listar(almacen, qe, estado="Done")) == []


def test_orden_por_prioridad_y_numero_de_id(almacen, sm):
    """FR-013: prioridad 1 primero; a igual prioridad, US-2 antes que US-10."""
    feature = sembrar_feature(almacen)
    for _ in range(10):
        sembrar_story(almacen, feature)  # US-1 … US-10
    sembrar_story(almacen, feature, prioridad=1)  # US-11

    esperado = ["US-11"] + [f"US-{n}" for n in range(1, 11)]
    assert ids(listar(almacen, sm)) == esperado


def test_sin_filtro_de_estado_no_oculta_dropped_ni_done(almacen, dev_ana):
    """US3 escenario 2 (FR-013a)."""
    feature = sembrar_feature(almacen)
    sembrar_story(almacen, feature, estado="Draft")
    sembrar_story(almacen, feature, estado="Dropped")
    sembrar_story(almacen, feature, estado="Done")

    stories = listar(almacen, dev_ana, feature=feature)

    assert [(s["id"], s["estado"]) for s in stories] == [
        ("US-1", "Draft"),
        ("US-2", "Dropped"),
        ("US-3", "Done"),
    ]


def test_ver_story_devuelve_campos_dor_registros_e_historial(almacen, po, ta):
    """US3 escenario 3 (FR-014)."""
    sembrar_feature(almacen)
    crear(almacen, po)
    for criterio in (7, 2):
        almacen.guardar_dor(
            {
                "story": "US-1",
                "criterio": criterio,
                "cumplido": True,
                "motivo": "Revisado.",
                "agente": "ta",
                "rol": "TA",
                "registrado": "2026-01-01T10:00:00-03:00",
            }
        )
    almacen.agregar_registro(
        {
            "id": almacen.siguiente_id("R"),
            "story": "US-1",
            "tipo": "riesgo",
            "descripcion": "Puede faltar acceso al entorno.",
            "responsable": "SM",
            "estado": "abierto",
            "creado": "2026-01-01T10:00:00-03:00",
            "cerrado": None,
        }
    )

    detalle = servicio.ver_story(almacen, ta, None, "US-1")

    assert CAMPOS_STORY <= detalle.keys()
    assert detalle["titulo"] == TEXTOS["titulo"]
    assert [r["criterio"] for r in detalle["dor"]] == [2, 7]
    assert detalle["dor"][0]["cumplido"] is True
    assert [r["id"] for r in detalle["registros"]] == ["R-1"]
    assert [e["accion"] for e in detalle["historial"]] == ["crear_story"]


def test_excepcion_dor_visible_en_listado_y_detalle(almacen, sm):
    """FR-018a: la marca de excepción DoR se ve al consultar."""
    feature = sembrar_feature(almacen)
    sembrar_story(
        almacen,
        feature,
        estado="Committed",
        excepcion_dor=True,
        motivo_excepcion_dor="El equipo confía en cerrar el DoD.",
    )

    [listada] = listar(almacen, sm)
    detalle = servicio.ver_story(almacen, sm, None, "US-1")

    for story in (listada, detalle):
        assert story["excepcion_dor"] is True
        assert story["motivo_excepcion_dor"] == "El equipo confía en cerrar el DoD."


def test_resumen_por_estado(almacen, qe):
    """US3 escenario 4 (FR-015): los 11 estados, con 0 donde no hay, y el total."""
    feature = sembrar_feature(almacen)
    for estado in ("Draft", "Draft", "Prioritized", "Dropped"):
        sembrar_story(almacen, feature, estado=estado)

    resumen = servicio.ver_resumen(almacen, qe, None)

    assert list(resumen["por_estado"]) == [
        "Draft",
        "Prioritized",
        "Refining",
        "Ready",
        "Committed",
        "Building",
        "To Test",
        "Testing",
        "Verified",
        "Done",
        "Dropped",
    ]
    assert resumen["por_estado"]["Draft"] == 2
    assert resumen["por_estado"]["Prioritized"] == 1
    assert resumen["por_estado"]["Dropped"] == 1
    assert resumen["por_estado"]["Done"] == 0
    assert resumen["total"] == 4


def test_ver_story_inexistente_queda_en_historial(almacen, dev_ana):
    """US3 escenario 5 (FR-028)."""
    with pytest.raises(Rechazo, match=r"^No existe la story US-99\.$"):
        servicio.ver_story(almacen, dev_ana, "2026-11-13_10-00-00_refinement", "US-99")

    [entrada] = historial(almacen)
    assert entrada["accion"] == "ver_story"
    assert entrada["resultado"] == "rechazado"
    assert entrada["agente"] == "dev-ana"
    assert entrada["ceremonia"] == "2026-11-13_10-00-00_refinement"


def test_filtro_de_estado_invalido(almacen, sm):
    """FR-013: un estado que no existe se rechaza listando los válidos."""
    with pytest.raises(Rechazo) as error:
        listar(almacen, sm, estado="Archived")

    assert str(error.value).startswith(
        "Estado inválido: Archived. Valores válidos: Draft, Prioritized,"
    )
    assert historial(almacen)[-1]["resultado"] == "rechazado"


def test_consultas_aceptadas_no_dejan_historial(almacen, sm):
    """FR-028: solo se registran las lecturas rechazadas."""
    feature = sembrar_feature(almacen)
    sembrar_story(almacen, feature)

    listar(almacen, sm)
    servicio.ver_story(almacen, sm, None, "US-1")
    servicio.ver_resumen(almacen, sm, None)

    assert historial(almacen) == []


# --- US5: completar campos según el rol ---


def rechazo_en_story(almacen, story, funcion):
    """Corre `funcion`, verifica que la story y su DoR no cambian y que el rechazo quedó."""
    antes = (almacen.obtener_story(story), almacen.obtener_dor(story))
    cantidad = len(historial(almacen))
    with pytest.raises(Rechazo) as error:
        funcion()
    assert (almacen.obtener_story(story), almacen.obtener_dor(story)) == antes
    entradas = historial(almacen)
    assert len(entradas) == cantidad + 1
    assert entradas[-1]["resultado"] == "rechazado"
    assert entradas[-1]["motivo_rechazo"] == str(error.value)
    assert entradas[-1]["cambios"] == []
    return str(error.value)


@pytest.fixture
def story(almacen):
    return sembrar_story(almacen, sembrar_feature(almacen), estado="Refining")


def test_rol_autorizado_cambia_campos_con_historial(almacen, story, po, ta):
    """US5 escenario 1 (FR-019): antes → después en el historial."""
    resultado = servicio.editar_story(
        almacen, po, None, story, titulo="  Nuevo título ", prioridad=1
    )
    servicio.estimar_story(almacen, ta, None, story, story_points=5, riesgo=2)

    assert resultado["mensaje"] == "Story US-1 actualizada: el título y la prioridad."
    guardada = almacen.obtener_story(story)
    assert guardada["titulo"] == "Nuevo título"
    assert (guardada["prioridad"], guardada["story_points"], guardada["riesgo"]) == (1, 5, 2)
    edicion, estimacion = historial(almacen, story)
    assert edicion["accion"] == "editar_story"
    assert edicion["cambios"] == [
        {"campo": "titulo", "antes": "Story de prueba US-1", "despues": "Nuevo título"},
        {"campo": "prioridad", "antes": 3, "despues": 1},
    ]
    assert estimacion["accion"] == "estimar_story"
    assert estimacion["rol"] == "TA"
    assert estimacion["cambios"] == [
        {"campo": "story_points", "antes": None, "despues": 5},
        {"campo": "riesgo", "antes": None, "despues": 2},
    ]


@pytest.mark.parametrize(
    ("agente", "pedir", "mensaje"),
    [
        (
            "dev-ana",
            lambda a, i, s: servicio.editar_story(a, i, None, s, titulo="Otro"),
            "Solo el PO puede cambiar el título, y vos sos Dev.",
        ),
        (
            "sm",
            lambda a, i, s: servicio.editar_story(a, i, None, s, prioridad=1),
            "Solo el PO puede cambiar la prioridad, y vos sos SM.",
        ),
        (
            "po",
            lambda a, i, s: servicio.estimar_story(a, i, None, s, story_points=3),
            "Solo el TA, el QE o el Dev puede cambiar los story points, y vos sos PO.",
        ),
        (
            "sm",
            lambda a, i, s: servicio.estimar_story(a, i, None, s, riesgo=1),
            "Solo el TA, el QE o el Dev puede cambiar el riesgo, y vos sos SM.",
        ),
        (
            "po",
            lambda a, i, s: servicio.asignar_sprint(a, i, None, s, "S-1"),
            "Solo el SM, el TA, el QE o el Dev puede cambiar el sprint, y vos sos PO.",
        ),
        (
            "sm",
            lambda a, i, s: servicio.tomar_story(a, i, None, s),
            "Solo el TA, el QE o el Dev puede cambiar la asignación, y vos sos SM.",
        ),
        (
            "po",
            lambda a, i, s: servicio.marcar_bloqueo(a, i, None, s, True, "Motivo."),
            "Solo el SM, el TA, el QE o el Dev puede cambiar el bloqueo, y vos sos PO.",
        ),
    ],
)
def test_rol_no_autorizado(almacen, story, agente, pedir, mensaje):
    """US5 escenario 2 (FR-019)."""
    sembrar_sprint(almacen)
    identidad = EQUIPO[agente]

    assert rechazo_en_story(almacen, story, lambda: pedir(almacen, identidad, story)) == mensaje


@pytest.mark.parametrize(
    ("agente", "pedir", "inicio"),
    [
        (
            "ta",
            lambda a, i, s: servicio.estimar_story(a, i, None, s, story_points=4),
            "Story points inválidos: 4.",
        ),
        (
            "qe",
            lambda a, i, s: servicio.estimar_story(a, i, None, s, riesgo=4),
            "Riesgo inválido: 4.",
        ),
        (
            "po",
            lambda a, i, s: servicio.editar_story(a, i, None, s, prioridad=7),
            "Prioridad inválida: 7.",
        ),
        (
            "po",
            lambda a, i, s: servicio.editar_story(a, i, None, s, tipo="Otro"),
            "Tipo inválido: Otro.",
        ),
        (
            "sm",
            lambda a, i, s: servicio.registrar_dor(a, i, None, s, 11, True, "Motivo."),
            "Criterio del DoR inválido: 11.",
        ),
        (
            "sm",
            lambda a, i, s: servicio.registrar_dor(a, i, None, s, 0, True, "Motivo."),
            "Criterio del DoR inválido: 0.",
        ),
    ],
)
def test_valores_fuera_de_rango(almacen, story, agente, pedir, inicio):
    """US5 escenario 3 (FR-020): el error lista los valores válidos."""
    identidad = EQUIPO[agente]

    mensaje = rechazo_en_story(almacen, story, lambda: pedir(almacen, identidad, story))

    assert mensaje.startswith(inicio)
    assert "Valores válidos:" in mensaje


def test_cada_dev_solo_se_asigna_a_si_mismo(almacen, story, dev_ana, dev_bruno):
    """US5 escenario 4 (FR-022): no hay parámetro para asignar a otro."""
    resultado = servicio.tomar_story(almacen, dev_ana, None, story)
    assert resultado["mensaje"] == "Story US-1 asignada a dev-ana."
    assert almacen.obtener_story(story)["asignada_a"] == "dev-ana"

    soltar = rechazo_en_story(
        almacen, story, lambda: servicio.soltar_story(almacen, dev_bruno, None, story)
    )
    assert soltar == "No podés soltar US-1: está asignada a dev-ana, no a vos."
    tomar = rechazo_en_story(
        almacen, story, lambda: servicio.tomar_story(almacen, dev_bruno, None, story)
    )
    assert "ya está asignada a dev-ana" in tomar

    servicio.soltar_story(almacen, dev_ana, None, story)
    assert almacen.obtener_story(story)["asignada_a"] is None


@pytest.mark.parametrize("motivo", [None, "", "   "])
def test_bloquear_sin_motivo(almacen, story, sm, motivo):
    """US5 escenario 5 (FR-023)."""
    mensaje = rechazo_en_story(
        almacen, story, lambda: servicio.marcar_bloqueo(almacen, sm, None, story, True, motivo)
    )

    assert mensaje == "Para bloquear una story hace falta un motivo."


def test_bloquear_y_desbloquear(almacen, story, dev_bruno):
    """FR-023: al desbloquear se vacía el motivo."""
    servicio.marcar_bloqueo(almacen, dev_bruno, None, story, True, "Falta el acceso al entorno.")
    guardada = almacen.obtener_story(story)
    assert guardada["bloqueada"] is True
    assert guardada["motivo_bloqueo"] == "Falta el acceso al entorno."

    servicio.marcar_bloqueo(almacen, dev_bruno, None, story, False)
    guardada = almacen.obtener_story(story)
    assert guardada["bloqueada"] is False
    assert guardada["motivo_bloqueo"] is None


@pytest.mark.parametrize("campo", ["descripcion", "criterios_aceptacion"])
def test_editar_lo_revisado_en_ready_vuelve_a_refinement(almacen, po, campo):
    """US5 escenario 6 (FR-023a): una sola entrada con el campo, el estado y el DoR."""
    story = sembrar_story(almacen, sembrar_feature(almacen), estado="Ready", story_points=5)
    sembrar_dor_completo(almacen, story)
    dor_anterior = almacen.obtener_dor(story)

    resultado = servicio.editar_story(almacen, po, None, story, **{campo: "Texto nuevo."})

    assert "Volvió a Refining" in resultado["mensaje"]
    guardada = almacen.obtener_story(story)
    assert guardada[campo] == "Texto nuevo."
    assert guardada["estado"] == "Refining"
    assert almacen.obtener_dor(story) == []
    [entrada] = historial(almacen, story)
    assert [cambio["campo"] for cambio in entrada["cambios"]] == [campo, "estado", "dor"]
    assert entrada["cambios"][1] == {
        "campo": "estado",
        "antes": "Ready",
        "despues": "Refining",
    }
    assert entrada["cambios"][2]["antes"] == dor_anterior
    assert entrada["cambios"][2]["despues"] == []


def test_editar_titulo_o_prioridad_en_ready_no_cambia_el_estado(almacen, po):
    """FR-023a: solo la descripción y los criterios reabren la story."""
    story = sembrar_story(almacen, sembrar_feature(almacen), estado="Ready")
    sembrar_dor_completo(almacen, story)

    servicio.editar_story(almacen, po, None, story, titulo="Título mejor", prioridad=2)

    assert almacen.obtener_story(story)["estado"] == "Ready"
    assert len(almacen.obtener_dor(story)) == 10


def test_misma_descripcion_en_ready_no_reabre(almacen, po):
    story = sembrar_story(almacen, sembrar_feature(almacen), estado="Ready")
    actual = almacen.obtener_story(story)["descripcion"]

    servicio.editar_story(almacen, po, None, story, descripcion=actual)

    assert almacen.obtener_story(story)["estado"] == "Ready"


@pytest.mark.parametrize(
    "estado",
    ["Committed", "Building", "To Test", "Testing", "Verified"],
)
@pytest.mark.parametrize("campo", ["descripcion", "criterios_aceptacion"])
def test_descripcion_y_criterios_fijos_desde_committed(almacen, po, estado, campo):
    """US5 escenario 7 (FR-023b)."""
    story = sembrar_story(almacen, sembrar_feature(almacen), estado=estado)

    mensaje = rechazo_en_story(
        almacen,
        story,
        lambda: servicio.editar_story(almacen, po, None, story, **{campo: "Otro."}),
    )

    assert "ya está comprometida en un sprint" in mensaje


def test_dor_criterio_del_ta(almacen, story, dev_ana, ta):
    """US5 escenario 8 (FR-021a)."""
    mensaje = rechazo_en_story(
        almacen,
        story,
        lambda: servicio.registrar_dor(almacen, dev_ana, None, story, 7, True, "Ok."),
    )
    assert mensaje == "El criterio 7 del DoR lo registra el TA, y vos sos Dev."

    resultado = servicio.registrar_dor(
        almacen, ta, None, story, 7, True, " Arquitectura revisada. "
    )

    assert resultado["mensaje"] == "Criterio 7 del DoR de US-1 registrado como cumplido."
    [registro] = almacen.obtener_dor(story)
    assert registro["criterio"] == 7
    assert registro["cumplido"] is True
    assert registro["motivo"] == "Arquitectura revisada."
    assert (registro["agente"], registro["rol"]) == ("ta", "TA")
    entrada = historial(almacen, story)[-1]
    assert entrada["accion"] == "registrar_dor"
    assert entrada["cambios"] == [
        {
            "campo": "dor criterio 7",
            "antes": None,
            "despues": {
                "cumplido": True,
                "motivo": "Arquitectura revisada.",
                "agente": "ta",
                "rol": "TA",
            },
        }
    ]


def test_desde_committed(almacen, dev_ana, sm, qe):
    """US5 escenario 9 (FR-023c)."""
    s1 = sembrar_sprint(almacen)
    s2 = sembrar_sprint(almacen, nombre="Sprint siguiente")
    story = sembrar_story(
        almacen, sembrar_feature(almacen), estado="Committed", story_points=5, sprint=s1
    )

    mensaje = rechazo_en_story(
        almacen,
        story,
        lambda: servicio.estimar_story(almacen, dev_ana, None, story, story_points=8),
    )
    assert "la estimación quedó fijada al comprometerla" in mensaje

    servicio.asignar_sprint(almacen, sm, None, story, s2)
    assert almacen.obtener_story(story)["sprint"] == "S-2"
    entrada = historial(almacen, story)[-1]
    assert entrada["accion"] == "asignar_sprint"
    assert entrada["cambios"] == [{"campo": "sprint", "antes": "S-1", "despues": "S-2"}]

    mensaje = rechazo_en_story(
        almacen, story, lambda: servicio.quitar_sprint(almacen, sm, None, story)
    )
    assert "sin sprint" in mensaje

    servicio.estimar_story(almacen, qe, None, story, riesgo=1)
    servicio.marcar_bloqueo(almacen, dev_ana, None, story, True, "Espera otra story.")
    servicio.tomar_story(almacen, dev_ana, None, story)
    guardada = almacen.obtener_story(story)
    assert guardada["riesgo"] == 1
    assert guardada["bloqueada"] is True
    assert guardada["asignada_a"] == "dev-ana"


# --- US5: casos borde ---


@pytest.mark.parametrize("cumplido", [True, False])
@pytest.mark.parametrize("motivo", ["", "  "])
def test_dor_sin_motivo(almacen, story, sm, cumplido, motivo):
    """FR-021: el motivo es obligatorio en ambos casos."""
    mensaje = rechazo_en_story(
        almacen,
        story,
        lambda: servicio.registrar_dor(almacen, sm, None, story, 1, cumplido, motivo),
    )

    assert mensaje.startswith("Falta el motivo")


def test_dor_en_ready_no_cambia_el_estado(almacen, qe):
    story = sembrar_story(almacen, sembrar_feature(almacen), estado="Ready")
    sembrar_dor_completo(almacen, story)

    servicio.registrar_dor(almacen, qe, None, story, 5, False, "Faltan casos de prueba.")

    assert almacen.obtener_story(story)["estado"] == "Ready"
    criterio_5 = almacen.obtener_dor(story)[4]
    assert criterio_5["cumplido"] is False
    assert criterio_5["motivo"] == "Faltan casos de prueba."


def test_registrar_un_criterio_otra_vez_lo_reemplaza(almacen, story, sm, dev_bruno):
    servicio.registrar_dor(almacen, sm, None, story, 3, False, "Falta definir el alcance.")
    servicio.registrar_dor(almacen, dev_bruno, None, story, 3, True, "Alcance acordado.")

    [registro] = almacen.obtener_dor(story)
    assert (registro["cumplido"], registro["agente"]) == (True, "dev-bruno")
    ultima = historial(almacen, story)[-1]
    assert ultima["cambios"][0]["antes"] == {
        "cumplido": False,
        "motivo": "Falta definir el alcance.",
        "agente": "sm",
        "rol": "SM",
    }


def test_sprint_inexistente(almacen, story, sm):
    mensaje = rechazo_en_story(
        almacen, story, lambda: servicio.asignar_sprint(almacen, sm, None, story, "S-99")
    )

    assert mensaje == "No existe el sprint S-99."


def test_quitar_sprint_antes_de_comprometerla(almacen, sm):
    sprint = sembrar_sprint(almacen)
    story = sembrar_story(almacen, sembrar_feature(almacen), estado="Refining", sprint=sprint)

    servicio.quitar_sprint(almacen, sm, None, story)

    assert almacen.obtener_story(story)["sprint"] is None


@pytest.mark.parametrize("estado", ["Done", "Dropped"])
@pytest.mark.parametrize(
    ("agente", "pedir"),
    [
        ("po", lambda a, i, s: servicio.editar_story(a, i, None, s, titulo="Otro")),
        ("ta", lambda a, i, s: servicio.estimar_story(a, i, None, s, riesgo=1)),
        ("sm", lambda a, i, s: servicio.registrar_dor(a, i, None, s, 1, True, "Ok.")),
        ("sm", lambda a, i, s: servicio.asignar_sprint(a, i, None, s, "S-1")),
        ("sm", lambda a, i, s: servicio.quitar_sprint(a, i, None, s)),
        ("dev-ana", lambda a, i, s: servicio.tomar_story(a, i, None, s)),
        ("dev-ana", lambda a, i, s: servicio.soltar_story(a, i, None, s)),
        ("sm", lambda a, i, s: servicio.marcar_bloqueo(a, i, None, s, True, "Motivo.")),
    ],
)
def test_en_estado_final_no_se_cambia_ningun_campo(almacen, estado, agente, pedir):
    """Edge case: en Done o Dropped los agentes no cambian ningún campo."""
    sembrar_sprint(almacen)
    story = sembrar_story(almacen, sembrar_feature(almacen), estado=estado, sprint="S-1")
    identidad = EQUIPO[agente]

    mensaje = rechazo_en_story(almacen, story, lambda: pedir(almacen, identidad, story))

    assert mensaje.startswith(f"US-1 está en {estado}, que es un estado final")


def test_editar_o_estimar_sin_campos(almacen, story, po, ta):
    editar = rechazo_en_story(
        almacen, story, lambda: servicio.editar_story(almacen, po, None, story)
    )
    assert editar.startswith("No se indicó ningún campo para cambiar.")
    estimar = rechazo_en_story(
        almacen, story, lambda: servicio.estimar_story(almacen, ta, None, story)
    )
    assert estimar == "No se indicó qué estimar: story_points, riesgo o los dos."


def test_editar_es_todo_o_nada(almacen, story, po):
    """Un campo inválido hace que no se aplique ninguno."""
    mensaje = rechazo_en_story(
        almacen,
        story,
        lambda: servicio.editar_story(almacen, po, None, story, titulo="Bueno", prioridad=7),
    )

    assert mensaje.startswith("Prioridad inválida: 7.")


@pytest.mark.parametrize(
    ("campo", "mensaje"),
    [
        ("titulo", "El título no puede quedar vacío."),
        ("descripcion", "La descripción no puede quedar vacía."),
        ("criterios_aceptacion", "Los criterios de aceptación no pueden quedar vacíos."),
    ],
)
def test_editar_texto_vacio(almacen, story, po, campo, mensaje):
    resultado = rechazo_en_story(
        almacen, story, lambda: servicio.editar_story(almacen, po, None, story, **{campo: "  "})
    )

    assert resultado == mensaje


def test_cambio_de_campo_en_story_inexistente(almacen, po):
    with pytest.raises(Rechazo, match=r"^No existe la story US-99\.$"):
        servicio.editar_story(almacen, po, None, "US-99", titulo="Otro")

    assert historial(almacen)[-1]["elemento"] is None
