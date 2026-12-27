"""Las métricas de una corrida (spec 005, research R2, data-model §1; spec 006).

Funciones puras sobre una `CadenaLeida`: sin red, sin modelo y sin tablero (FR-034). Cada métrica
devuelve una `Metrica`; si no hay datos para calcularla, `valor` es `None` y `no_aplica` dice por
qué (no es lo mismo que cero).
"""

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime
from functools import cache
from pathlib import Path

import yaml

from validacion.lector import CadenaLeida

# Lo que cuenta como una edición de contenido de una story (M1).
CAMPOS_DE_CONTENIDO = ("titulo", "descripcion", "criterios_aceptacion")
# Palabras de proceso, no de dominio, que delatan un escenario de error o límite (M2). Sin acentos.
PALABRAS_DE_ERROR_O_LIMITE = (
    "rechaza",
    "invalido",
    "error",
    "no se guarda",
    "limite",
    "maximo",
    "minimo",
    "vacio",
    "fuera de",
    "falla",
    "duplicado",
)
UMBRAL_DE_SIMILITUD = 0.6  # Jaccard de palabras para considerar casi iguales dos registros (M4)
# M4b: contencion de raices de palabras, calibrada con la corrida 1 (spec 006, research R5).
UMBRAL_DE_CONTENCION = 0.5
LARGO_DE_LA_RAIZ = 5
PALABRAS_VACIAS = frozenset(
    "de del la las el los en con para por que una uno un y o a al se su sus como "
    "riesgo tecnico validar asegurar correctamente".split()
)

METAS: dict[str, dict] = {
    "M1": {"tipo": "fija", "valor": 1.0, "sentido": "mayor"},
    "M2": {"tipo": "relativa", "valor": None, "sentido": "mayor"},
    "M3": {"tipo": "relativa", "valor": None, "sentido": "mayor"},
    "M4": {"tipo": "relativa", "valor": None, "sentido": "menor"},
    "M5": {"tipo": "fija", "valor": 0, "sentido": "menor"},
    "M6": {"tipo": "relativa", "valor": None, "sentido": "mayor"},
    "M7": {"tipo": "relativa", "valor": None, "sentido": "menor"},
    "M3b.a": {"tipo": "relativa", "valor": None, "sentido": "mayor"},
    "M3b.b": {"tipo": "relativa", "valor": None, "sentido": "mayor"},
    "M3b.c": {"tipo": "relativa", "valor": None, "sentido": "mayor"},
    "M8": {"tipo": "relativa", "valor": None, "sentido": "menor"},
    "M4b": {"tipo": "informativa", "valor": None, "sentido": "menor"},
    "M9.a": {"tipo": "informativa", "valor": None, "sentido": "mayor"},
    "M9.b": {"tipo": "informativa", "valor": None, "sentido": "mayor"},
}


@dataclass
class Metrica:
    id: str
    nombre: str
    definicion: str
    valor: float | int | None
    detalle: dict = field(default_factory=dict)
    aproximacion: bool = False
    meta: dict | None = None
    referencia: float | int | None = None
    no_aplica: str | None = None


def _metrica(id: str, nombre: str, definicion: str, valor, detalle=None, **extra) -> Metrica:
    return Metrica(
        id=id,
        nombre=nombre,
        definicion=definicion,
        valor=valor,
        detalle=detalle or {},
        meta=dict(METAS[id]),
        **extra,
    )


def _sin_datos(
    id: str, nombre: str, definicion: str, motivo: str, detalle=None, **extra
) -> Metrica:
    return _metrica(id, nombre, definicion, None, detalle, no_aplica=motivo, **extra)


# --- utilidades ---


def normalizar(texto: str) -> str:
    """Minúsculas, sin acentos y con los espacios colapsados, para comparar textos."""
    descompuesto = unicodedata.normalize("NFD", texto.lower())
    sin_acentos = "".join(c for c in descompuesto if unicodedata.category(c) != "Mn")
    return " ".join(sin_acentos.split())


def _actas_de(cadena: CadenaLeida, ceremonia: str) -> list[dict]:
    return [e.acta for e in cadena.eslabones_de(ceremonia)]


def _entradas_aceptadas(acta: dict):
    return (c for c in acta["cambios_tablero"] if c.get("resultado") == "aceptado")


def _stories_refinadas(cadena: CadenaLeida) -> dict[str, dict]:
    """Las stories tratadas en algún Refinement: su último resultado, en orden de aparición."""
    stories: dict[str, dict] = {}
    for acta in _actas_de(cadena, "refinement"):
        for resultado in acta["resultados"]:
            stories[resultado["story"]] = resultado
    return stories


NO_HUBO_REFINEMENT = "no hubo un Refinement con stories tratadas"


# --- M1: decisiones registradas en el tablero ---

M1_NOMBRE = "Decisiones registradas en el tablero"
M1_DEFINICION = (
    "Stories refinadas con al menos una edición de contenido del PO (título, descripción o "
    "criterios de aceptación) sobre el total de stories refinadas."
)


def m1(cadena: CadenaLeida) -> Metrica:
    stories = _stories_refinadas(cadena)
    if not stories:
        return _sin_datos("M1", M1_NOMBRE, M1_DEFINICION, NO_HUBO_REFINEMENT)
    ediciones = dict.fromkeys(stories, 0)
    for acta in _actas_de(cadena, "refinement"):
        for entrada in _entradas_aceptadas(acta):
            es_del_po = entrada.get("rol") == "PO" or entrada.get("agente") == "po"
            campos = {c["campo"] for c in entrada.get("cambios") or []}
            if (
                entrada.get("accion") == "editar_story"
                and es_del_po
                and entrada.get("elemento") in ediciones
                and campos & set(CAMPOS_DE_CONTENIDO)
            ):
                ediciones[entrada["elemento"]] += 1
    con_edicion = sum(1 for n in ediciones.values() if n)
    detalle = {"por_story": ediciones, "refinadas": len(ediciones), "con_edicion": con_edicion}
    return _metrica("M1", M1_NOMBRE, M1_DEFINICION, con_edicion / len(ediciones), detalle)


# --- M2: criterios de aceptación con caso de error o límite ---

M2_NOMBRE = "Criterios de aceptación con caso de error o límite"
M2_DEFINICION = (
    'Stories con al menos un escenario ("Dado…") que describe un rechazo, un error o un valor '
    "límite, sobre el total de stories con criterios. Se detecta con una lista fija de palabras de "
    "proceso: es una aproximación y no entiende el sentido del escenario."
)


def es_de_error_o_limite(texto: str) -> bool:
    normal = normalizar(texto)
    return any(palabra in normal for palabra in PALABRAS_DE_ERROR_O_LIMITE)


def _escenarios(criterios: str) -> list[str]:
    """Los escenarios de un texto de criterios: cada uno empieza en un "Dado"."""
    partes = re.split(r"(?i)(?=\bdado\b)", criterios)
    return [p for p in partes if normalizar(p).startswith("dado")]


def _criterios_por_story(cadena: CadenaLeida) -> dict[str, str]:
    """El último texto de criterios de aceptación que dejó el tablero para cada story."""
    criterios: dict[str, str] = {}
    for eslabon in cadena.eslabones:
        if eslabon.acta is None:
            continue
        for entrada in _entradas_aceptadas(eslabon.acta):
            for cambio in entrada.get("cambios") or []:
                if cambio.get("campo") == "criterios_aceptacion" and entrada.get("elemento"):
                    criterios[entrada["elemento"]] = cambio.get("despues") or ""
    return criterios


def m2(cadena: CadenaLeida) -> Metrica:
    criterios = _criterios_por_story(cadena)
    if not criterios:
        return _sin_datos(
            "M2", M2_NOMBRE, M2_DEFINICION, "ninguna story tiene criterios de aceptación",
            aproximacion=True,
        )  # fmt: skip
    por_story = {}
    for story, texto in criterios.items():
        escenarios = _escenarios(texto)
        por_story[story] = {
            "escenarios": len(escenarios),
            "de_error_o_limite": sum(1 for e in escenarios if es_de_error_o_limite(e)),
        }
    con_caso = sum(1 for d in por_story.values() if d["de_error_o_limite"])
    return _metrica(
        "M2", M2_NOMBRE, M2_DEFINICION, con_caso / len(por_story), {"por_story": por_story},
        aproximacion=True,
    )  # fmt: skip


# --- M3: DoR con variedad ---

M3_NOMBRE = "DoR con variedad"
M3_DEFINICION = (
    "Motivos del DoR distintos entre sí (texto normalizado) sobre el total de motivos de las "
    'stories refinadas, y cantidad de criterios marcados "no cumplido". Si cada story repite la '
    "misma frase para un criterio, el valor baja."
)


def m3(cadena: CadenaLeida) -> Metrica:
    por_criterio: dict[str, list[str]] = {}
    no_cumplidos = 0
    for resultado in _stories_refinadas(cadena).values():
        for criterio, registro in resultado["dor"].items():
            if not registro.get("cumplido"):
                no_cumplidos += 1
            motivo = normalizar(registro.get("motivo") or "")
            if motivo:
                por_criterio.setdefault(str(criterio), []).append(motivo)
    motivos = [m for lista in por_criterio.values() for m in lista]
    if not motivos:
        return _sin_datos(
            "M3", M3_NOMBRE, M3_DEFINICION, "no hay motivos de DoR registrados en un Refinement"
        )
    repetidos = {}
    for criterio, lista in sorted(por_criterio.items(), key=lambda par: int(par[0])):
        mas_repetido = max(lista.count(m) for m in set(lista))
        if mas_repetido > 1:
            repetidos[criterio] = mas_repetido
    detalle = {
        "motivos_totales": len(motivos),
        "motivos_distintos": len(set(motivos)),
        "no_cumplidos": no_cumplidos,
        "repetidos": repetidos,
    }
    return _metrica("M3", M3_NOMBRE, M3_DEFINICION, len(set(motivos)) / len(motivos), detalle)


# --- M3b: DoR verificado y hablado (spec 006) ---

CRITERIOS_DE_EQUIPO = (1, 2, 3, 4, 6, 9)
# Palabras de proceso (no de dominio) con las que se nombra cada criterio de equipo. Sin acentos.
PALABRAS_DEL_CRITERIO = {
    1: r"formato|user story",
    2: r"prioridad",
    3: r"valor",
    4: r"estimacion|estimad[oa]|story points|sprint",
    6: r"dependencias?",
    9: r"(?:de)?mostr\w*|(?:de)?muestr\w*|review",
}
_PASO_DE_DOR = re.compile(r"\bdor\b|definition of ready")
_CRITERIOS_POR_NUMERO = re.compile(r"\bcriterios?\s+(\d+(?:\s*(?:,|y|e)\s*\d+)*)")

M3BA_NOMBRE = "DoR verificado en el tablero"
M3BA_DEFINICION = (
    "Registros del DoR (el primero de cada story y criterio) cuyo autor consultó esa story con "
    "ver_story antes de registrar, en ese turno o en su turno anterior. Sale de los logs de los "
    "agentes."
)
M3BB_NOMBRE = "Criterios de equipo hablados"
M3BB_DEFINICION = (
    "Registros de los criterios 1, 2, 3, 4, 6 y 9 que antes nombró otro agente en un paso de DoR "
    "de esa story, por su número o por su palabra de proceso."
)
M3BC_NOMBRE = "Criterio 9 hablado"
M3BC_DEFINICION = (
    "Stories refinadas en las que, antes de registrar el criterio 9, un turno de un paso de DoR "
    "habló de cómo demostrarla, mostrarla o de la Review."
)


def nombra_criterio(texto: str, criterio: int) -> bool:
    normal = normalizar(texto)
    for lista in _CRITERIOS_POR_NUMERO.findall(normal):
        if str(criterio) in re.findall(r"\d+", lista):
            return True
    return bool(re.search(rf"\b(?:{PALABRAS_DEL_CRITERIO[criterio]})\b", normal))


def _primeros_registros(cadena: CadenaLeida) -> list[dict]:
    """El primer `registrar_dor` aceptado de cada story y criterio, con su acta."""
    vistos: dict[tuple[str, int], dict] = {}
    for acta in _actas_de(cadena, "refinement"):
        for entrada in _entradas_aceptadas(acta):
            if entrada.get("accion") != "registrar_dor":
                continue
            pedido = entrada.get("pedido") or {}
            story = pedido.get("story") or entrada.get("elemento")
            criterio = int(pedido.get("criterio") or 0)
            vistos.setdefault(
                (story, criterio),
                {
                    "story": story,
                    "criterio": criterio,
                    "agente": entrada.get("agente"),
                    "momento": entrada.get("momento"),
                    "acta": acta,
                },
            )
    return list(vistos.values())


def _turnos(acta: dict) -> list[tuple[dict, dict]]:
    """(paso, turno) de toda la ceremonia, por número de turno."""
    pares = [(paso, turno) for paso in acta["pasos"] for turno in paso["turnos"]]
    return sorted(pares, key=lambda par: par[1]["numero"])


def _momento(texto: str) -> datetime:
    return datetime.fromisoformat(texto).astimezone()


def _hablado_antes(registro: dict) -> list[str]:
    """Lo que otros dijeron en los pasos de DoR de la story antes del turno que registró."""
    turnos = _turnos(registro["acta"])
    cuando = _momento(registro["momento"])
    # El momento de un turno es el de su respuesta: el registro es del primero que termina después.
    numero = next(
        (
            t["numero"]
            for _, t in turnos
            if t["agente"] == registro["agente"] and _momento(t["momento"]) >= cuando
        ),
        None,
    )
    if numero is None:
        return []
    return [
        t["texto"]
        for paso, t in turnos
        if t["numero"] < numero
        and t["agente"] != registro["agente"]
        and t["resultado"] == "hablo"
        and paso.get("story") == registro["story"]
        and _PASO_DE_DOR.search(normalizar(paso["nombre"]))
    ]


def _verificado(cadena: CadenaLeida, registro: dict) -> bool | None:
    """Si el autor miró la story antes de registrar; None si los logs no permiten saberlo."""
    acta, agente = registro["acta"], registro["agente"]
    turnos = cadena.turnos_de_log.get((acta["id"], agente)) or []
    if len(turnos) != sum(1 for _, t in _turnos(acta) if t["agente"] == agente):
        return None
    for posicion, llamadas in enumerate(turnos):
        for indice, llamada in enumerate(llamadas):
            argumentos = llamada.argumentos
            if (
                llamada.herramienta == "registrar_dor"
                and llamada.aceptada
                and argumentos.get("story") == registro["story"]
                and str(argumentos.get("criterio")) == str(registro["criterio"])
            ):
                anteriores = turnos[posicion - 1] if posicion else []
                return any(
                    x.herramienta == "ver_story"
                    and x.aceptada
                    and x.argumentos.get("story") == registro["story"]
                    for x in [*anteriores, *llamadas[:indice]]
                )
    return None


def _referencia_corta(registro: dict) -> dict:
    return {clave: registro[clave] for clave in ("story", "criterio", "agente")}


SIN_REGISTROS_DE_DOR = "no hay registros de DoR en un Refinement"


def m3b_a(cadena: CadenaLeida) -> Metrica:
    registros = _primeros_registros(cadena)
    if not registros:
        return _sin_datos("M3b.a", M3BA_NOMBRE, M3BA_DEFINICION, SIN_REGISTROS_DE_DOR)
    estados = [(r, _verificado(cadena, r)) for r in registros]
    desconocidos = [_referencia_corta(r) for r, e in estados if e is None]
    detalle = {
        "registros": len(registros),
        "verificados": sum(1 for _, e in estados if e),
        "sin_verificar": [_referencia_corta(r) for r, e in estados if e is False],
        "sin_datos": desconocidos,
    }
    if desconocidos:
        return _sin_datos(
            "M3b.a",
            M3BA_NOMBRE,
            M3BA_DEFINICION,
            "sin medir: faltan logs o sus turnos no coinciden con los del acta",
            detalle,
        )
    valor = detalle["verificados"] / len(registros)
    return _metrica("M3b.a", M3BA_NOMBRE, M3BA_DEFINICION, valor, detalle)


def m3b_b(cadena: CadenaLeida) -> Metrica:
    registros = [r for r in _primeros_registros(cadena) if r["criterio"] in CRITERIOS_DE_EQUIPO]
    if not registros:
        return _sin_datos(
            "M3b.b", M3BB_NOMBRE, M3BB_DEFINICION, SIN_REGISTROS_DE_DOR, aproximacion=True
        )
    sin_hablar = [
        _referencia_corta(r)
        for r in registros
        if not any(nombra_criterio(t, r["criterio"]) for t in _hablado_antes(r))
    ]
    detalle = {
        "registros": len(registros),
        "hablados": len(registros) - len(sin_hablar),
        "sin_hablar": sin_hablar,
        "no_cumplidos": sum(
            1
            for resultado in _stories_refinadas(cadena).values()
            for registro in resultado["dor"].values()
            if not registro.get("cumplido")
        ),
    }
    valor = detalle["hablados"] / len(registros)
    return _metrica("M3b.b", M3BB_NOMBRE, M3BB_DEFINICION, valor, detalle, aproximacion=True)


def m3b_c(cadena: CadenaLeida) -> Metrica:
    stories = _stories_refinadas(cadena)
    if not stories:
        return _sin_datos(
            "M3b.c", M3BC_NOMBRE, M3BC_DEFINICION, NO_HUBO_REFINEMENT, aproximacion=True
        )
    habladas = {
        r["story"]
        for r in _primeros_registros(cadena)
        if r["criterio"] == 9 and any(nombra_criterio(t, 9) for t in _hablado_antes(r))
    }
    detalle = {"por_story": {story: story in habladas for story in stories}}
    valor = sum(detalle["por_story"].values()) / len(stories)
    return _metrica("M3b.c", M3BC_NOMBRE, M3BC_DEFINICION, valor, detalle, aproximacion=True)


# --- M4: registros duplicados ---

M4_NOMBRE = "Registros duplicados"
M4_DEFINICION = (
    "Pares de riesgos, dependencias o action items con descripción casi igual (similitud de "
    "palabras de al menos 0,6): de la misma story dentro de una ceremonia, y de cualquier story "
    "entre ceremonias. Es una aproximación: no entiende el sentido."
)


def _palabras(texto: str) -> set[str]:
    return set(re.findall(r"\w{3,}", normalizar(texto)))


def similitud(a: str, b: str) -> float:
    """Jaccard sobre las palabras (de 3 letras o más, sin acentos): 1.0 son iguales, 0.0 nada."""
    unidas = _palabras(a) | _palabras(b)
    return len(_palabras(a) & _palabras(b)) / len(unidas) if unidas else 0.0


def m4(cadena: CadenaLeida) -> Metrica:
    registros = []
    for eslabon in cadena.eslabones:
        if eslabon.acta is None:
            continue
        for entrada in _entradas_aceptadas(eslabon.acta):
            if entrada.get("accion") == "crear_registro":
                descripcion = (entrada.get("pedido") or {}).get("descripcion") or ""
                registros.append((eslabon.numero, entrada.get("elemento"), descripcion))
    pares, dentro, entre = [], 0, 0
    for i, (n_a, story_a, texto_a) in enumerate(registros):
        for n_b, story_b, texto_b in registros[i + 1 :]:
            misma_ceremonia = n_a == n_b
            if misma_ceremonia and story_a != story_b:
                continue
            parecido = similitud(texto_a, texto_b)
            if parecido < UMBRAL_DE_SIMILITUD:
                continue
            dentro += misma_ceremonia
            entre += not misma_ceremonia
            pares.append(
                {
                    "story": story_a if story_a == story_b else f"{story_a} / {story_b}",
                    "similitud": round(parecido, 2),
                    "tipo": "dentro_de_la_ceremonia" if misma_ceremonia else "entre_ceremonias",
                    "ceremonias": [n_a, n_b],
                }
            )
    detalle = {
        "registros": len(registros),
        "dentro_de_la_ceremonia": dentro,
        "entre_ceremonias": entre,
        "pares": pares,
    }
    return _metrica("M4", M4_NOMBRE, M4_DEFINICION, len(pares), detalle, aproximacion=True)


# --- M4b: pares candidatos a duplicado ---

M4B_NOMBRE = "Pares candidatos a duplicado"
M4B_DEFINICION = (
    "Pares de riesgos, dependencias o action items de la misma story, o de ceremonias distintas, "
    "cuyas palabras comunes llegan a la mitad de las del registro más corto. Es una cota superior "
    "que se lee a mano, no una cantidad de duplicados: detecta paráfrasis cercanas, no todas."
)


def _raices(texto: str) -> set[str]:
    palabras = re.findall(r"\w{3,}", normalizar(texto))
    return {p[:LARGO_DE_LA_RAIZ] for p in palabras if p not in PALABRAS_VACIAS}


def contencion(a: str, b: str) -> float:
    """Raíces comunes sobre las del texto más corto: 1.0 si uno está contenido en el otro."""
    raices_a, raices_b = _raices(a), _raices(b)
    menor = min(len(raices_a), len(raices_b))
    return len(raices_a & raices_b) / menor if menor else 0.0


def _registros(cadena: CadenaLeida) -> list[tuple[str, int, str, str]]:
    """(id, eslabón, story, descripción) de cada `crear_registro` aceptado, en orden."""
    registros = []
    for eslabon in cadena.eslabones:
        if eslabon.acta is None:
            continue
        for entrada in _entradas_aceptadas(eslabon.acta):
            if entrada.get("accion") != "crear_registro":
                continue
            campos = [c.get("campo") or "" for c in entrada.get("cambios") or []]
            id = next(
                (c.split()[-1] for c in campos if c.startswith("registro ")),
                f"#{len(registros) + 1}",
            )
            descripcion = (entrada.get("pedido") or {}).get("descripcion") or ""
            registros.append((id, eslabon.numero, entrada.get("elemento"), descripcion))
    return registros


def m4b(cadena: CadenaLeida) -> Metrica:
    registros = _registros(cadena)
    pares = []
    for i, (id_a, n_a, story_a, texto_a) in enumerate(registros):
        for id_b, n_b, story_b, texto_b in registros[i + 1 :]:
            if n_a == n_b and story_a != story_b:
                continue
            parecido = contencion(texto_a, texto_b)
            if parecido < UMBRAL_DE_CONTENCION:
                continue
            pares.append(
                {
                    "registros": [id_a, id_b],
                    "story": story_a if story_a == story_b else f"{story_a} / {story_b}",
                    "similitud": round(parecido, 2),
                    "tipo": "dentro_de_la_ceremonia" if n_a == n_b else "entre_ceremonias",
                    "ceremonias": [n_a, n_b],
                }
            )
    detalle = {"registros": len(registros), "pares": pares}
    return _metrica("M4b", M4B_NOMBRE, M4B_DEFINICION, len(pares), detalle, aproximacion=True)


# --- M5: contexto recortado ---

M5_NOMBRE = "Contexto recortado"
M5_DEFINICION = (
    'Respuestas cortadas (turnos con "Respuesta cortada") más ceremonias con contexto recortado '
    "por el límite. El objetivo es cero. No cuenta la retrospectiva."
)
RETROSPECTIVA = "retrospectiva"


def cortes(actas: list[dict]) -> tuple[int, dict[str, list]]:
    """Respuestas cortadas y bloques recortados (ceremonia → bloques) de esas actas."""
    cortadas = sum(
        1
        for acta in actas
        for paso in acta["pasos"]
        for turno in paso["turnos"]
        if "Respuesta cortada" in (turno.get("texto") or "")
    )
    bloques = {a["id"]: list(a["contexto_recortado"]) for a in actas if a["contexto_recortado"]}
    return cortadas, bloques


def m5(cadena: CadenaLeida) -> Metrica:
    actas = [
        e.acta for e in cadena.eslabones if e.acta is not None and e.ceremonia != RETROSPECTIVA
    ]
    if not actas:
        return _sin_datos("M5", M5_NOMBRE, M5_DEFINICION, "no hay actas de eslabones para medir")
    cortadas, bloques = cortes(actas)
    detalle = {
        "respuestas_cortadas": cortadas,
        "ceremonias_con_contexto_recortado": len(bloques),
        "bloques": bloques,
    }
    return _metrica("M5", M5_NOMBRE, M5_DEFINICION, cortadas + len(bloques), detalle)


# --- M6: segunda ronda del planning poker ---

M6_NOMBRE = "Segunda ronda del planning poker"
M6_DEFINICION = (
    "Stories con segunda ronda de estimación sobre las stories cuya primera ronda no fue unánime "
    "(los agentes que no estimaron no cuentan)."
)


def m6(cadena: CadenaLeida) -> Metrica:
    por_story: dict[str, list] = {}
    estimadas = no_unanimes = con_segunda_ronda = 0
    for eslabon in cadena.eslabones_de("refinement"):
        for paso in eslabon.acta["pasos"]:
            estimacion = paso.get("estimacion")
            if not estimacion or not estimacion.get("rondas"):
                continue
            rondas = estimacion["rondas"]
            clave = paso.get("story") or paso["numero"]
            por_story[clave if clave not in por_story else f"{clave} (vuelta {eslabon.vuelta})"] = (
                rondas
            )
            estimadas += 1
            primera = {v for v in rondas[0].values() if v is not None}
            if len(primera) > 1:
                no_unanimes += 1
                con_segunda_ronda += len(rondas) > 1
    detalle = {
        "estimadas": estimadas,
        "no_unanimes": no_unanimes,
        "con_segunda_ronda": con_segunda_ronda,
        "por_story": por_story,
    }
    if not estimadas:
        return _sin_datos(
            "M6", M6_NOMBRE, M6_DEFINICION, "no hubo estimaciones en un Refinement", detalle
        )
    if not no_unanimes:
        return _sin_datos(
            "M6", M6_NOMBRE, M6_DEFINICION, "todas las estimaciones fueron unánimes", detalle
        )
    return _metrica("M6", M6_NOMBRE, M6_DEFINICION, con_segunda_ronda / no_unanimes, detalle)


# --- M7: fundamentos sin cerrar ---

M7_NOMBRE = "Fundamentos sin cerrar"
M7_DEFINICION = (
    "Preguntas abiertas del documento de fundamentos al final de la cadena, y si el cierre del SM "
    'de la ceremonia de Fundamentos dice "ninguna" mientras el documento tiene preguntas.'
)
SECCION_DE_PREGUNTAS = "preguntas abiertas y riesgos"
# La viñeta que dice que no hay preguntas ("(Ninguna pregunta abierta)") no es una pregunta.
_VINETA_SIN_PREGUNTAS = re.compile(r"^\W*(ninguna|no hay)\b")
# "Ninguna decisión cerrada" habla de las decisiones, no de las preguntas: no es el "ninguna" de D7.
_NINGUNA_DE_PREGUNTAS = re.compile(r"\bninguna\b(?!\s+decision)")


def preguntas_abiertas(texto: str) -> list[str]:
    """Las viñetas de la sección "Preguntas abiertas y riesgos" de los fundamentos."""
    preguntas, dentro = [], False
    for linea in texto.splitlines():
        if linea.startswith("#"):
            dentro = normalizar(linea.lstrip("#")) == SECCION_DE_PREGUNTAS
        elif dentro and linea.strip().startswith(("- ", "* ")):
            vineta = linea.strip()[2:].strip()
            if "?" in vineta or not _VINETA_SIN_PREGUNTAS.match(normalizar(vineta)):
                preguntas.append(vineta)
    return preguntas


def m7(cadena: CadenaLeida) -> Metrica:
    if cadena.fundamentos is None:
        return _sin_datos(
            "M7", M7_NOMBRE, M7_DEFINICION, "no hay documento de fundamentos en la cadena"
        )
    preguntas = preguntas_abiertas(cadena.fundamentos)
    cierre = ""
    for acta in _actas_de(cadena, "fundamentos"):
        cierre = (acta.get("cierre") or {}).get("resumen") or ""
    dice_ninguna = bool(preguntas) and bool(_NINGUNA_DE_PREGUNTAS.search(normalizar(cierre)))
    detalle = {"preguntas": preguntas, "cierre_dice_ninguna": dice_ninguna}
    return _metrica("M7", M7_NOMBRE, M7_DEFINICION, len(preguntas), detalle)


# --- M8: preguntas con dueño PO sin decidir (spec 006) ---

M8_NOMBRE = "Preguntas del PO sin decidir"
M8_DEFINICION = (
    "Preguntas de los fundamentos con dueño PO que al final de la cadena no tienen decisión: "
    "siguen abiertas (con o sin razón y plazo) o desaparecieron sin figurar en Decisiones. Lo "
    "dicho solo en la conversación o en el tablero no cuenta."
)
M8_NO_APLICA = "el documento de fundamentos puede haber perdido preguntas por fallas del servicio"
_DUENO_PO = re.compile(r"dueno:\s*po\b|\bal po\b")
_NUMERO_DE_PREGUNTA = re.compile(r"^\W*(p\d+)\b")
_PREFIJO_Y_DUENO = re.compile(r"^\W*p\d+\b|\(dueno:[^)]*\)|pregunta abierta al po")
_POSPUESTA = re.compile(r"se decide\b.*\bporque falta\b")


def _vinetas(documento: str, seccion: str) -> list[str]:
    """Las viñetas de una sección, cada una con sus líneas de continuación."""
    vinetas: list[str] = []
    dentro = False
    for linea in documento.splitlines():
        if linea.startswith("#"):
            dentro = normalizar(linea.lstrip("#")) == seccion
        elif dentro and linea.startswith(("- ", "* ")):
            vinetas.append(linea[2:].strip())
        elif dentro and vinetas and linea[:1].isspace() and linea.strip():
            vinetas[-1] += " " + linea.strip()
    return vinetas


def _numero(vineta: str) -> str | None:
    encontrado = _NUMERO_DE_PREGUNTA.match(normalizar(vineta))
    return encontrado.group(1) if encontrado else None


def _palabras_de_pregunta(vineta: str) -> set[str]:
    texto = _PREFIJO_Y_DUENO.sub(" ", normalizar(vineta))
    return _raices(_POSPUESTA.split(texto)[0])


def _misma_pregunta(a: str, b: str) -> bool:
    """El mismo número o, si alguna no lo tiene, al menos la mitad de las palabras."""
    if _numero(a) and _numero(b):
        return _numero(a) == _numero(b)
    palabras_a, palabras_b = _palabras_de_pregunta(a), _palabras_de_pregunta(b)
    menor = min(len(palabras_a), len(palabras_b))
    return bool(menor) and len(palabras_a & palabras_b) / menor >= 0.5


def _la_decide(decision: str, pregunta: str) -> bool:
    numero = _numero(pregunta)
    if numero and re.search(rf"\b{numero}\b", normalizar(decision)):
        return True
    palabras = _palabras_de_pregunta(pregunta)
    return bool(palabras) and len(palabras & _raices(decision)) / len(palabras) >= 0.5


def _fallo_fundamentos(cadena: CadenaLeida) -> bool:
    return any(
        turno["resultado"] not in ("hablo", "paso")
        for acta in _actas_de(cadena, "fundamentos")
        for paso in acta["pasos"]
        for turno in paso["turnos"]
    )


def m8(cadena: CadenaLeida) -> Metrica:
    extra = {"aproximacion": True}
    if cadena.fundamentos is None:
        motivo = "no hay documento de fundamentos en la cadena"
        return _sin_datos("M8", M8_NOMBRE, M8_DEFINICION, motivo, **extra)
    if _fallo_fundamentos(cadena):
        return _sin_datos("M8", M8_NOMBRE, M8_DEFINICION, M8_NO_APLICA, **extra)
    preguntas: list[str] = []
    for documento in [*cadena.versiones_de_fundamentos, cadena.fundamentos]:
        for vineta in _vinetas(documento, SECCION_DE_PREGUNTAS):
            es_del_po = _DUENO_PO.search(normalizar(vineta))
            if es_del_po and not any(_misma_pregunta(vineta, p) for p in preguntas):
                preguntas.append(vineta)
    abiertas = _vinetas(cadena.fundamentos, SECCION_DE_PREGUNTAS)
    decisiones = _vinetas(cadena.fundamentos, "decisiones")
    detalle = []
    for pregunta in preguntas:
        actual = next((a for a in abiertas if _misma_pregunta(a, pregunta)), None)
        if actual is not None:
            pospuesta = _POSPUESTA.search(normalizar(actual))
            situacion = "pospuesta" if pospuesta else "sin decidir"
        elif any(_la_decide(d, pregunta) for d in decisiones):
            situacion = "decidida"
        else:
            situacion = "sin decidir"
        detalle.append({"pregunta": actual or pregunta, "situacion": situacion})
    sin_decidir = sum(1 for p in detalle if p["situacion"] != "decidida")
    return _metrica("M8", M8_NOMBRE, M8_DEFINICION, sin_decidir, {"preguntas": detalle}, **extra)


# --- M9: debilidades conocidas que encontró la retrospectiva (spec 010) ---

RUTA_DE_DEBILIDADES = Path(__file__).with_name("debilidades.yaml")
M9A_NOMBRE = "Debilidades conocidas, con evidencia de actas"
M9A_DEFINICION = (
    "Las métricas que ve el equipo se diseñaron a partir de las debilidades conocidas. Aquí "
    "cuentan solo las propuestas que además citan un acta, que es lo más cercano a haber visto el "
    "problema. Que el acta exista no prueba que diga lo que la propuesta afirma: se lee a mano."
)
M9B_NOMBRE = "Debilidades conocidas, solo con métricas u observaciones"
M9B_DEFINICION = (
    "Propuestas que se apoyan solo en métricas u observaciones ya calculadas. Muestran que el "
    "equipo leyó la medición, no que haya encontrado la debilidad. No cuentan para SC-004."
)
M9_SIN_DATOS = "sin datos: la cadena no tiene una retrospectiva terminada con propuestas"


@cache
def leer_debilidades() -> dict[str, list[list[str]]]:
    """id → grupos de términos. No lo lee ningún agente: solo la medición."""
    datos = yaml.safe_load(RUTA_DE_DEBILIDADES.read_text(encoding="utf-8"))
    return {id: fila["grupos"] for id, fila in datos.items()}


def coincidencia(texto: str, grupos: list[list[str]]) -> list[str] | None:
    """Todos los términos hallados, o None si a algún grupo no le aparece ninguno."""
    normalizado = normalizar(texto)
    hallados: list[str] = []
    for grupo in grupos:
        del_grupo = [t for t in grupo if _aparece(normalizar(t), normalizado)]
        if not del_grupo:
            return None
        hallados += [t for t in del_grupo if t not in hallados]
    return hallados


def _aparece(termino: str, texto: str) -> bool:
    """Al principio de una palabra; con tres letras o menos, la palabra entera."""
    fin = r"\b" if len(termino) <= 3 else ""
    return re.search(rf"\b{re.escape(termino)}{fin}", texto) is not None


def _por_cercania(terminos: dict[str, list[str]]) -> list[str]:
    """La que coincide con más términos primero; en un empate, la de número menor."""
    return sorted(terminos, key=lambda id: (-len(terminos[id]), int(id[1:])))


def _propuestas_clasificadas(cadena: CadenaLeida) -> list[dict] | None:
    """Cada propuesta con su grupo y su debilidad; None si no hay retrospectiva que leer."""
    terminados = [e for e in cadena.eslabones if e.acta is not None and e.estado == "terminado"]
    registradas = [
        e.acta["propuestas"]
        for e in terminados
        if e.ceremonia == RETROSPECTIVA and e.acta.get("propuestas") is not None
    ]
    if not registradas:
        return None
    actas = {f"e{e.numero}" for e in terminados if e.ceremonia != RETROSPECTIVA}
    clasificadas = []
    for propuesta in (p for lista in registradas for p in lista):
        evidencia = propuesta.get("evidencia") or []
        if propuesta.get("no_valida"):
            grupo = "no_valida"
        elif propuesta.get("sin_evidencia") or not evidencia:
            grupo = "sin_evidencia"
        elif any(normalizar(r) in actas for r in evidencia):
            grupo = "actas"
        else:
            grupo = "sin_actas"
        texto = f"{propuesta['problema']} {propuesta['cambio']}"
        terminos = {
            id: hallados
            for id, grupos in leer_debilidades().items()
            if (hallados := coincidencia(texto, grupos)) is not None
        }
        orden = _por_cercania(terminos)
        principal = orden[0] if orden else None
        clasificadas.append(
            {
                **propuesta,
                "grupo": grupo,
                "debilidad": principal,
                "terminos": terminos.get(principal, []),
                "otras": sorted(orden[1:], key=lambda id: int(id[1:])),
            }
        )
    return clasificadas


def _coincidencias_del_grupo(clasificadas: list[dict], grupo: str) -> list[dict]:
    return [
        {
            "debilidad": p["debilidad"],
            "propuesta": p["id"],
            "evidencia": p["evidencia"],
            "terminos": p["terminos"],
            "problema": p["problema"],
        }
        for p in clasificadas
        if p["grupo"] == grupo and p["debilidad"]
    ]


def m9a(cadena: CadenaLeida) -> Metrica:
    extra = {"aproximacion": True}
    clasificadas = _propuestas_clasificadas(cadena)
    if clasificadas is None:
        return _sin_datos("M9.a", M9A_NOMBRE, M9A_DEFINICION, M9_SIN_DATOS, **extra)
    coincidencias = _coincidencias_del_grupo(clasificadas, "actas")
    detalle = {
        "coincidencias": coincidencias,
        "propuestas": [
            {
                "propuesta": p["id"],
                "grupo": p["grupo"],
                "coincide_con": p["debilidad"],
                "tambien_se_parece_a": p["otras"],
            }
            for p in clasificadas
            if p["grupo"] != "no_valida"
        ],
        "no_validas": [
            {"propuesta": p["id"], "motivo": p["no_valida"], "problema": p["problema"]}
            for p in clasificadas
            if p["grupo"] == "no_valida"
        ],
    }
    valor = len({c["debilidad"] for c in coincidencias})
    return _metrica("M9.a", M9A_NOMBRE, M9A_DEFINICION, valor, detalle, **extra)


def m9b(cadena: CadenaLeida) -> Metrica:
    extra = {"aproximacion": True}
    clasificadas = _propuestas_clasificadas(cadena)
    if clasificadas is None:
        return _sin_datos("M9.b", M9B_NOMBRE, M9B_DEFINICION, M9_SIN_DATOS, **extra)
    con_actas = {c["debilidad"] for c in _coincidencias_del_grupo(clasificadas, "actas")}
    coincidencias = [
        c
        for c in _coincidencias_del_grupo(clasificadas, "sin_actas")
        if c["debilidad"] not in con_actas
    ]
    valor = len({c["debilidad"] for c in coincidencias})
    detalle = {"coincidencias": coincidencias}
    return _metrica("M9.b", M9B_NOMBRE, M9B_DEFINICION, valor, detalle, **extra)


# --- todas juntas ---

METRICAS = (m1, m2, m3, m4, m5, m6, m7, m3b_a, m3b_b, m3b_c, m4b, m8, m9a, m9b)


def medir(cadena: CadenaLeida, referencia: CadenaLeida | None = None) -> list[Metrica]:
    """Las métricas de la cadena, en orden; con una cadena de referencia, trae su valor."""
    resultado = [metrica(cadena) for metrica in METRICAS]
    if referencia is not None:
        for propia, de_referencia in zip(resultado, medir(referencia), strict=True):
            propia.referencia = de_referencia.valor
    return resultado
