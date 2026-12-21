"""Reglas del proceso: matriz completa de transiciones (SC-001) y sus mensajes.

La tabla esperada está escrita a mano acá, a partir de la spec (US4), y no se importa de
`reglas.py`: así un error en la tabla del código no se confirma a sí mismo.
"""

import pytest

from tablero import reglas
from tablero.reglas import condiciones_faltantes, validar_transicion

ESTADOS = (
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
)
ROLES = ("PO", "SM", "TA", "QE", "Dev")

PERMITIDAS = {
    ("Draft", "Prioritized"): {"PO"},
    ("Prioritized", "Refining"): {"PO"},
    ("Refining", "Ready"): {"SM", "TA", "QE", "Dev"},
    ("Ready", "Committed"): {"TA", "QE", "Dev"},
    ("Refining", "Committed"): {"TA", "QE", "Dev"},
    ("Committed", "Building"): {"Dev"},
    ("Building", "To Test"): {"Dev"},
    ("To Test", "Testing"): {"QE"},
    ("Testing", "Verified"): {"QE"},
    ("Testing", "Building"): {"QE"},
    ("Verified", "Done"): {"PO"},
    ("Draft", "Dropped"): {"PO"},
    ("Prioritized", "Dropped"): {"PO"},
    ("Refining", "Dropped"): {"PO"},
    ("Ready", "Dropped"): {"PO"},
    ("Committed", "Dropped"): {"PO"},
    ("Building", "Dropped"): {"PO"},
    ("To Test", "Dropped"): {"PO"},
    ("Testing", "Dropped"): {"PO"},
    ("Verified", "Dropped"): {"PO"},
}


def test_constantes_coinciden_con_la_spec():
    """FR-004: los estados se llaman exactamente como en la spec."""
    assert reglas.ESTADOS == ESTADOS
    assert reglas.ROLES == ROLES


@pytest.mark.parametrize("rol", ROLES)
@pytest.mark.parametrize("hacia", ESTADOS)
@pytest.mark.parametrize("desde", ESTADOS)
def test_matriz_de_transiciones(desde, hacia, rol):
    """FR-016, SC-001: 11 × 11 × 5 = 605 casos; solo pasan los de la tabla."""
    permitida = rol in PERMITIDAS.get((desde, hacia), set())

    motivo = validar_transicion(desde, hacia, rol)

    if permitida:
        assert motivo is None
    else:
        assert isinstance(motivo, str) and motivo


# --- mensajes ---


def test_rol_no_autorizado_nombra_al_que_puede():
    assert validar_transicion("Draft", "Prioritized", "Dev") == (
        "esa transición la hace el PO, y vos sos Dev."
    )


def test_rol_no_autorizado_con_varios_roles():
    assert validar_transicion("Refining", "Ready", "PO") == (
        "esa transición la puede hacer el SM, el TA, el QE o el Dev, y vos sos PO."
    )


def test_transicion_inexistente_lista_los_destinos():
    assert validar_transicion("Draft", "Ready", "PO") == (
        "esa transición no está permitida. "
        "Desde Draft solo se puede ir a Prioritized (PO) o a Dropped (PO)."
    )


def test_transicion_inexistente_con_varios_destinos():
    assert validar_transicion("Testing", "Done", "QE") == (
        "esa transición no está permitida. Desde Testing solo se puede ir a "
        "Building (QE), a Verified (QE) o a Dropped (PO)."
    )


@pytest.mark.parametrize(
    ("desde", "fin"),
    [
        ("Dropped", "Recuperarla requiere una intervención humana."),
        ("Done", "Ya no se puede cambiar."),
    ],
)
def test_desde_estado_final(desde, fin):
    assert validar_transicion(desde, "Draft", "PO") == (
        f"{desde} es un estado final para los agentes. {fin}"
    )


# --- condiciones ---


def story(estado, story_points=None, sprint=None):
    return {"id": "US-1", "estado": estado, "story_points": story_points, "sprint": sprint}


def dor(cumplidos=range(1, 11), no_cumplidos=()):
    resultados = [{"criterio": c, "cumplido": True} for c in cumplidos]
    return resultados + [{"criterio": c, "cumplido": False} for c in no_cumplidos]


def test_ready_lista_criterios_y_story_points():
    faltan = condiciones_faltantes(
        story("Refining"),
        dor(cumplidos=(1, 2, 3, 4, 6, 9, 10), no_cumplidos=(7,)),
        "Ready",
        None,
    )

    assert faltan == ["faltan los criterios del DoR 5, 7 y 8", "la story no tiene story points"]


def test_ready_un_solo_criterio():
    faltan = condiciones_faltantes(
        story("Refining", story_points=3),
        dor(cumplidos=(1, 2, 3, 4, 5, 6, 7, 8, 9)),
        "Ready",
        None,
    )

    assert faltan == ["falta el criterio del DoR 10"]


def test_ready_completa():
    assert condiciones_faltantes(story("Refining", story_points=3), dor(), "Ready", None) == []


def test_committed_desde_ready():
    assert condiciones_faltantes(story("Ready"), [], "Committed", None) == [
        "la story no tiene story points",
        "falta asignarla a un sprint",
    ]
    assert (
        condiciones_faltantes(story("Ready", story_points=5, sprint="S-1"), [], "Committed", None)
        == []
    )


def test_excepcion_dor_pide_motivo_story_points_y_sprint():
    assert condiciones_faltantes(story("Refining"), [], "Committed", "  ") == [
        "falta el motivo de la excepción DoR",
        "la story no tiene story points",
        "falta asignarla a un sprint",
    ]
    assert (
        condiciones_faltantes(
            story("Refining", story_points=5, sprint="S-1"), [], "Committed", "Motivo."
        )
        == []
    )


def test_transiciones_sin_condiciones():
    assert condiciones_faltantes(story("Draft"), [], "Prioritized", None) == []


# --- US5: permisos por campo (SC-002) ---

PERMISOS_CAMPOS = {
    "titulo": {"PO"},
    "descripcion": {"PO"},
    "criterios_aceptacion": {"PO"},
    "tipo": {"PO"},
    "informacion_sensible": {"PO"},
    "prioridad": {"PO"},
    "story_points": {"TA", "QE", "Dev"},
    "riesgo": {"TA", "QE", "Dev"},
    "sprint": {"SM", "TA", "QE", "Dev"},
    "asignada_a": {"TA", "QE", "Dev"},
    "bloqueada": {"SM", "TA", "QE", "Dev"},
}


@pytest.mark.parametrize("rol", ROLES)
@pytest.mark.parametrize("campo", PERMISOS_CAMPOS)
def test_permisos_por_campo(campo, rol):
    """FR-019: solo el rol de la tabla de US5 cambia cada campo."""
    motivo = reglas.validar_permiso_campo(campo, rol)

    if rol in PERMISOS_CAMPOS[campo]:
        assert motivo is None
    else:
        assert motivo.endswith(f"y vos sos {rol}.")


def test_mensaje_de_permiso_nombra_a_quien_puede():
    assert reglas.validar_permiso_campo("titulo", "Dev") == (
        "Solo el PO puede cambiar el título, y vos sos Dev."
    )
    assert reglas.validar_permiso_campo("story_points", "PO") == (
        "Solo el TA, el QE o el Dev puede cambiar los story points, y vos sos PO."
    )


# --- US5: dueños del DoR (FR-021a) ---

DUENOS_DOR = {5: {"QE"}, 7: {"TA"}, 8: {"QE"}, 10: {"SM"}} | {
    criterio: {"SM", "TA", "QE", "Dev"} for criterio in (1, 2, 3, 4, 6, 9)
}


@pytest.mark.parametrize("rol", ROLES)
@pytest.mark.parametrize("criterio", range(1, 11))
def test_duenos_del_dor(criterio, rol):
    motivo = reglas.validar_dueno_dor(criterio, rol)

    if rol in DUENOS_DOR[criterio]:
        assert motivo is None
    else:
        assert motivo.startswith(f"El criterio {criterio} del DoR lo")
        assert motivo.endswith(f"y vos sos {rol}.")


def test_mensaje_de_dueno_del_dor():
    assert (
        reglas.validar_dueno_dor(7, "Dev")
        == "El criterio 7 del DoR lo registra el TA, y vos sos Dev."
    )
    assert reglas.validar_dueno_dor(1, "PO") == (
        "El criterio 1 del DoR lo puede registrar el SM, el TA, el QE o el Dev, y vos sos PO."
    )


# --- US5: valores válidos (FR-020) ---


@pytest.mark.parametrize(
    ("validador", "valor", "mensaje"),
    [
        (
            reglas.validar_story_points,
            4,
            "Story points inválidos: 4. Valores válidos: 1, 2, 3, 5, 8, 13, 21.",
        ),
        (reglas.validar_prioridad, 7, "Prioridad inválida: 7. Valores válidos: 1, 2, 3, 4, 5."),
        (reglas.validar_prioridad, 0, "Prioridad inválida: 0. Valores válidos: 1, 2, 3, 4, 5."),
        (reglas.validar_riesgo, 4, "Riesgo inválido: 4. Valores válidos: 1, 2, 3."),
        (
            reglas.validar_criterio_dor,
            0,
            "Criterio del DoR inválido: 0. Valores válidos: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10.",
        ),
        (
            reglas.validar_criterio_dor,
            11,
            "Criterio del DoR inválido: 11. Valores válidos: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10.",
        ),
        (
            reglas.validar_tipo_story,
            "Bug",
            "Tipo inválido: Bug. Valores válidos: Business, Enabler.",
        ),
    ],
)
def test_valores_invalidos_listan_los_validos(validador, valor, mensaje):
    assert validador(valor) == mensaje


@pytest.mark.parametrize(
    ("validador", "validos"),
    [
        (reglas.validar_story_points, (1, 2, 3, 5, 8, 13, 21)),
        (reglas.validar_prioridad, (1, 2, 3, 4, 5)),
        (reglas.validar_riesgo, (1, 2, 3)),
        (reglas.validar_criterio_dor, range(1, 11)),
        (reglas.validar_tipo_story, ("Business", "Enabler", None)),
    ],
)
def test_valores_validos(validador, validos):
    for valor in validos:
        assert validador(valor) is None


def test_un_booleano_no_pasa_por_numero():
    assert reglas.validar_story_points(True) is not None


# --- US5: bloqueo por compromiso (FR-023b, FR-023c) ---

COMPROMETIDOS = (
    "Committed",
    "Building",
    "To Test",
    "Testing",
    "Verified",
    "Done",
)
NO_COMPROMETIDOS = ("Draft", "Prioritized", "Refining", "Ready")


@pytest.mark.parametrize("estado", COMPROMETIDOS)
def test_comprometida_bloquea_descripcion_criterios_y_story_points(estado):
    for campo in ("descripcion", "criterios_aceptacion"):
        assert "comprometida en un sprint" in reglas.bloqueo_por_compromiso(campo, estado, "x")
    motivo = reglas.bloqueo_por_compromiso("story_points", estado, 5)
    assert "quedó fijada al comprometerla" in motivo
    assert "sin sprint" in reglas.bloqueo_por_compromiso("sprint", estado, None)
    assert reglas.bloqueo_por_compromiso("sprint", estado, "S-2") is None
    for campo in ("titulo", "prioridad", "riesgo", "asignada_a", "bloqueada"):
        assert reglas.bloqueo_por_compromiso(campo, estado, 1) is None


@pytest.mark.parametrize("estado", NO_COMPROMETIDOS)
def test_antes_de_comprometerla_no_hay_bloqueo(estado):
    for campo in ("descripcion", "criterios_aceptacion", "story_points", "sprint"):
        assert reglas.bloqueo_por_compromiso(campo, estado, None) is None
