"""Reglas del proceso: constantes de estados, roles y valores válidos (funciones puras)."""

import re
from datetime import date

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
ESTADOS_FINALES = {"Done", "Dropped"}
ESTADOS_COMPROMETIDOS = {
    "Committed",
    "Building",
    "To Test",
    "Testing",
    "Verified",
    "Done",
}

ROLES = ("PO", "SM", "TA", "QE", "Dev")
DEV_TEAM = {"TA", "QE", "Dev"}

PRIORIDADES = {1: "1-Critical", 2: "2-High", 3: "3-Medium", 4: "4-Low", 5: "5-Very Low"}
PRIORIDAD_POR_DEFECTO = 3
STORY_POINTS = (1, 2, 3, 5, 8, 13, 21)
RIESGOS = {1: "1-High", 2: "2-Medium", 3: "3-Low"}
TIPOS_STORY = ("Business", "Enabler")
TIPOS_REGISTRO = ("riesgo", "dependencia", "action item")

CRITERIOS_DOR = range(1, 11)
DUENOS_DOR = {criterio: ({"SM"} | DEV_TEAM) for criterio in (1, 2, 3, 4, 6, 9)} | {
    5: {"QE"},
    7: {"TA"},
    8: {"QE"},
    10: {"SM"},
}

MOTIVO_FINAL = {
    "Dropped": "Recuperarla requiere una intervención humana.",
    "Done": "Ya no se puede cambiar.",
}


# --- textos de los mensajes ---


def unir(partes: list[str], conector: str = "o") -> str:
    """ "a", "a o b", "a, b o c"."""
    if len(partes) <= 1:
        return "".join(partes)
    return f"{', '.join(partes[:-1])} {conector} {partes[-1]}"


def _ordenar_roles(roles: set[str]) -> list[str]:
    return [rol for rol in ROLES if rol in roles]


def nombrar_roles(roles: set[str]) -> str:
    """ "el PO", "el SM, el TA, el QE o el Dev"."""
    return unir([f"el {rol}" for rol in _ordenar_roles(roles)])


# --- valores válidos ---


def validar_estado(estado: str) -> str | None:
    if estado in ESTADOS:
        return None
    return f"Estado inválido: {estado}. Valores válidos: {', '.join(ESTADOS)}."


def validar_tipo_story(tipo: str | None) -> str | None:
    if tipo is None or tipo in TIPOS_STORY:
        return None
    return f"Tipo inválido: {tipo}. Valores válidos: {', '.join(TIPOS_STORY)}."


def _numero_valido(valor, validos) -> bool:
    return isinstance(valor, int) and not isinstance(valor, bool) and valor in validos


def _invalido(nombre: str, valor, validos) -> str:
    return f"{nombre}: {valor}. Valores válidos: {', '.join(str(v) for v in validos)}."


def validar_prioridad(prioridad) -> str | None:
    if _numero_valido(prioridad, PRIORIDADES):
        return None
    return _invalido("Prioridad inválida", prioridad, PRIORIDADES)


def validar_story_points(story_points) -> str | None:
    if _numero_valido(story_points, STORY_POINTS):
        return None
    return _invalido("Story points inválidos", story_points, STORY_POINTS)


def validar_riesgo(riesgo) -> str | None:
    if _numero_valido(riesgo, RIESGOS):
        return None
    return _invalido("Riesgo inválido", riesgo, RIESGOS)


def validar_tipo_registro(tipo: str | None) -> str | None:
    validos = ", ".join(TIPOS_REGISTRO)
    if not (tipo or "").strip():
        return f"Falta el tipo del registro. Valores válidos: {validos}."
    if tipo not in TIPOS_REGISTRO:
        return f"Tipo de registro inválido: {tipo}. Valores válidos: {validos}."
    return None


def validar_responsable(responsable: str | None, ids_agentes: set[str]) -> str | None:
    """Un rol (PO…) o un id de agente del equipo."""
    roles = ", ".join(ROLES)
    if not (responsable or "").strip():
        return f"Falta el responsable del registro: un rol ({roles}) o un agente del equipo."
    if responsable.strip() in ROLES or responsable.strip() in ids_agentes:
        return None
    return (
        f"Responsable desconocido: {responsable}. Tiene que ser un rol ({roles}) o un agente "
        f"del equipo ({', '.join(sorted(ids_agentes))})."
    )


def validar_capacity(capacity) -> str | None:
    if isinstance(capacity, int) and not isinstance(capacity, bool) and capacity > 0:
        return None
    return (
        "La capacity tiene que ser un número entero de story points mayor que 0, "
        f"y vino {capacity}."
    )


def validar_fechas_sprint(inicio: str, fin: str) -> str | None:
    """Fechas `AAAA-MM-DD` válidas y fin no anterior a inicio."""
    fechas = {}
    for nombre, valor in (("inicio", inicio), ("fin", fin)):
        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", valor or ""):
                raise ValueError
            fechas[nombre] = date.fromisoformat(valor)
        except ValueError:
            return f"Fecha de {nombre} inválida: {valor}. Usá el formato AAAA-MM-DD."
    if fechas["fin"] < fechas["inicio"]:
        return f"La fecha de fin ({fin}) es anterior a la de inicio ({inicio})."
    return None


def validar_criterio_dor(criterio) -> str | None:
    if _numero_valido(criterio, CRITERIOS_DOR):
        return None
    return _invalido("Criterio del DoR inválido", criterio, CRITERIOS_DOR)


# --- permisos por campo y dueños del DoR (US5) ---

PERMISOS_CAMPOS: dict[str, frozenset[str]] = {
    "titulo": frozenset({"PO"}),
    "descripcion": frozenset({"PO"}),
    "criterios_aceptacion": frozenset({"PO"}),
    "tipo": frozenset({"PO"}),
    "informacion_sensible": frozenset({"PO"}),
    "prioridad": frozenset({"PO"}),
    "story_points": frozenset(DEV_TEAM),
    "riesgo": frozenset(DEV_TEAM),
    "sprint": frozenset({"SM"} | DEV_TEAM),
    "asignada_a": frozenset(DEV_TEAM),
    "bloqueada": frozenset({"SM"} | DEV_TEAM),
}

NOMBRES_CAMPOS = {
    "titulo": "el título",
    "descripcion": "la descripción",
    "criterios_aceptacion": "los criterios de aceptación",
    "tipo": "el tipo",
    "informacion_sensible": "la información sensible",
    "prioridad": "la prioridad",
    "story_points": "los story points",
    "riesgo": "el riesgo",
    "sprint": "el sprint",
    "asignada_a": "la asignación",
    "bloqueada": "el bloqueo",
}

_TEXTOS_VACIOS = {
    "titulo": "El título no puede quedar vacío.",
    "descripcion": "La descripción no puede quedar vacía.",
    "criterios_aceptacion": "Los criterios de aceptación no pueden quedar vacíos.",
}


# Largo máximo de los textos que escribe un agente (spec 012, H4). Generoso: las stories de las
# actas publicadas miden unos cientos de caracteres (los criterios, hasta 1875).
LARGOS_MAXIMOS = {
    "titulo": 200,
    "descripcion": 4000,
    "criterios_aceptacion": 10000,
    "motivo": 2000,
    "sprint_goal": 1000,
}
_NOMBRES_TEXTOS = {
    "titulo": "El título",
    "descripcion": "La descripción",
    "criterios_aceptacion": "Los criterios de aceptación",
    "motivo": "El motivo",
    "sprint_goal": "El sprint goal",
}


def validar_largo(campo: str, valor) -> str | None:
    """None si el texto entra en el largo máximo de su campo; lo vacío lo trata otra regla."""
    if not isinstance(valor, str) or len(valor) <= LARGOS_MAXIMOS[campo]:
        return None
    return (
        f"{_NOMBRES_TEXTOS[campo]} es demasiado largo: tiene {len(valor)} caracteres y el máximo "
        f"es {LARGOS_MAXIMOS[campo]}."
    )


def validar_sin_control(valor) -> str | None:
    """None si el texto no tiene caracteres de control; se permiten el salto de línea y el
    tabulador. Los demás (como ESC, que abre las secuencias de una terminal) los rechaza."""
    if not isinstance(valor, str):
        return None
    for caracter in valor:
        if caracter in "\n\t":
            continue
        codigo = ord(caracter)
        if codigo < 0x20 or 0x7F <= codigo <= 0x9F:
            return (
                f"El texto tiene un carácter de control (U+{codigo:04X}), que no se permite: "
                "solo se admiten el salto de línea y el tabulador."
            )
    return None


def validar_permiso_campo(campo: str, rol: str) -> str | None:
    roles = PERMISOS_CAMPOS[campo]
    if rol in roles:
        return None
    return f"Solo {nombrar_roles(roles)} puede cambiar {NOMBRES_CAMPOS[campo]}, y vos sos {rol}."


def validar_dueno_dor(criterio: int, rol: str) -> str | None:
    roles = DUENOS_DOR[criterio]
    if rol in roles:
        return None
    verbo = "lo registra" if len(roles) == 1 else "lo puede registrar"
    return f"El criterio {criterio} del DoR {verbo} {nombrar_roles(roles)}, y vos sos {rol}."


def validar_valor(campo: str, valor) -> str | None:
    """Valida el valor nuevo de un campo editable de la story (None si es válido)."""
    if campo in _TEXTOS_VACIOS:
        if not isinstance(valor, str) or not valor.strip():
            return _TEXTOS_VACIOS[campo]
        return validar_largo(campo, valor)
    validadores = {
        "tipo": validar_tipo_story,
        "prioridad": validar_prioridad,
        "story_points": validar_story_points,
        "riesgo": validar_riesgo,
    }
    validador = validadores.get(campo)
    return validador(valor) if validador else None


def bloqueo_por_compromiso(campo: str, estado: str, valor=None) -> str | None:
    """Lo que ya no se puede cambiar desde Committed (FR-023b, FR-023c).

    Para `sprint`, solo se bloquea vaciarlo (`valor` None): pasarla a otro sprint se permite.
    """
    if estado not in ESTADOS_COMPROMETIDOS:
        return None
    if campo in ("descripcion", "criterios_aceptacion"):
        return (
            f"No se puede cambiar {NOMBRES_CAMPOS[campo]}: la story ya está comprometida en un "
            f"sprint (está en {estado})."
        )
    if campo == "story_points":
        return (
            "No se pueden cambiar los story points: la estimación quedó fijada al comprometerla "
            f"en el sprint (está en {estado})."
        )
    if campo == "sprint" and valor is None:
        return (
            "No se puede dejar la story sin sprint: ya está comprometida (está en "
            f"{estado}). Solo se puede pasar a otro sprint."
        )
    return None


# --- transiciones de estado (US4) ---

EXCEPCION_DOR = ("Refining", "Committed")

TRANSICIONES: dict[tuple[str, str], frozenset[str]] = {
    ("Draft", "Prioritized"): frozenset({"PO"}),
    ("Prioritized", "Refining"): frozenset({"PO"}),
    ("Refining", "Ready"): frozenset({"SM"} | DEV_TEAM),
    ("Ready", "Committed"): frozenset(DEV_TEAM),
    EXCEPCION_DOR: frozenset(DEV_TEAM),
    ("Committed", "Building"): frozenset({"Dev"}),
    ("Building", "To Test"): frozenset({"Dev"}),
    ("To Test", "Testing"): frozenset({"QE"}),
    ("Testing", "Verified"): frozenset({"QE"}),
    ("Testing", "Building"): frozenset({"QE"}),
    ("Verified", "Done"): frozenset({"PO"}),
} | {(estado, "Dropped"): frozenset({"PO"}) for estado in ESTADOS if estado not in ESTADOS_FINALES}


def validar_transicion(desde: str, hacia: str, rol: str) -> str | None:
    """None si `rol` puede mover de `desde` a `hacia`; si no, el motivo (sin la story)."""
    if desde in ESTADOS_FINALES:
        return f"{desde} es un estado final para los agentes. {MOTIVO_FINAL[desde]}"
    roles = TRANSICIONES.get((desde, hacia))
    if roles is None:
        destinos = [
            f"a {destino} ({unir(_ordenar_roles(TRANSICIONES[(desde, destino)]))})"
            for destino in ESTADOS
            if (desde, destino) in TRANSICIONES
        ]
        return f"esa transición no está permitida. Desde {desde} solo se puede ir {unir(destinos)}."
    if rol not in roles:
        verbo = "la hace" if len(roles) == 1 else "la puede hacer"
        return f"esa transición {verbo} {nombrar_roles(roles)}, y vos sos {rol}."
    return None


def condiciones_faltantes(
    story: dict, dor: list[dict], hacia: str, motivo_excepcion: str | None
) -> list[str]:
    """Todas las condiciones que le faltan a la story para pasar a `hacia` (vacía si ninguna)."""
    transicion = (story["estado"], hacia)
    faltan = []
    if transicion == ("Refining", "Ready"):
        cumplidos = {resultado["criterio"] for resultado in dor if resultado["cumplido"]}
        pendientes = [str(criterio) for criterio in CRITERIOS_DOR if criterio not in cumplidos]
        if len(pendientes) == 1:
            faltan.append(f"falta el criterio del DoR {pendientes[0]}")
        elif pendientes:
            faltan.append(f"faltan los criterios del DoR {unir(pendientes, 'y')}")
    if transicion == EXCEPCION_DOR and not (motivo_excepcion or "").strip():
        faltan.append("falta el motivo de la excepción DoR")
    if transicion in {
        ("Refining", "Ready"),
        ("Ready", "Committed"),
        EXCEPCION_DOR,
    }:
        if story["story_points"] is None:
            faltan.append("la story no tiene story points")
    if transicion in {("Ready", "Committed"), EXCEPCION_DOR}:
        if story["sprint"] is None:
            faltan.append("falta asignarla a un sprint")
    return faltan
