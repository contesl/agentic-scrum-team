"""Actas sintéticas para probar las métricas (spec 005). Textos genéricos de una lista de tareas.

Arman en una carpeta temporal una cadena válida (`actas/<id>/cadena.json` y el `acta.json` de cada
eslabón) con las mismas dataclasses que usa el sistema, así la estructura es la real. No llevan
nada del dominio de la Feature del experimento (principio IV) ni secretos.

`corrida_1_sintetica` reproduce los valores de referencia de la corrida 1 con otros textos:

| Métrica | Valor esperado                                                         |
| ------- | ---------------------------------------------------------------------- |
| M1      | 0 de 3 stories refinadas con una edición del PO (`0.0`)                |
| M2      | 0 de 3 stories con un escenario de error o límite (`0.0`)              |
| M3      | 28 motivos distintos de 30 (el criterio 9 se repite); 0 "no cumplido"  |
| M4      | 4 pares casi iguales entre ceremonias, 0 dentro de una ceremonia       |
| M5      | 3 respuestas cortadas + 1 ceremonia con contexto recortado (`4`)       |
| M6      | 3 stories con la primera ronda no unánime, 0 con segunda ronda         |
| M7      | 2 preguntas abiertas y el cierre del SM dice "ninguna"                 |
"""

import json
from datetime import datetime
from pathlib import Path

from ceremonia.acta import Cierre, Corrida, a_dict
from ceremonia.acta_cadena import CorridaCadena, EslabonCorrido, Tramo
from ceremonia.acta_cadena import a_dict as a_dict_cadena

ID = "2026-12-06_10-00-00_cadena"
MOMENTO = datetime.fromisoformat("2026-12-06T10:00:00-03:00")
NOMBRES = {
    "po": "Product Owner",
    "sm": "Scrum Master",
    "ta": "Tech Architect",
    "qe": "Quality Engineer",
    "dev-ana": "Dev Ana",
    "dev-bruno": "Dev Bruno",
}
TITULOS = {
    "fundamentos": "Fundamentos técnicos",
    "story-writing": "Story Writing",
    "prioritization": "Prioritization",
    "refinement": "Backlog Refinement",
    "planning": "Sprint Planning",
    "retrospectiva": "Retrospectiva de la preparación",
}
CAMPOS_DE_LA_SPEC_004 = (
    "cadena",
    "vuelta",
    "contexto_recortado",
    "documento",
    "compuerta",
    "sprint",
    "rechazos_motor",
)
CORTE = "el modelo dejó de responder (posible límite de uso del proveedor)"
FUNDAMENTOS_CON_PREGUNTAS = """# Fundamentos técnicos

## Principios técnicos
- Lo más simple que funcione.

## Decisiones
- Base de datos local.

## Preguntas abiertas y riesgos
- ¿Cómo se ordenan las tareas sin fecha?
- ¿Qué pasa si la base no está disponible al arrancar?
"""
FUNDAMENTOS_SIN_PREGUNTAS = """# Fundamentos técnicos

## Principios técnicos
- Lo más simple que funcione.

## Preguntas abiertas y riesgos
"""


# --- piezas de un acta ---


def turno(numero, agente, texto, resultado="hablo", tipo="turno"):
    return {
        "numero": numero,
        "agente": agente,
        "tipo": tipo,
        "resultado": resultado,
        "texto": texto,
        "momento": MOMENTO.isoformat(timespec="seconds"),
    }


def estimacion(rondas, final=None):
    """`rondas`: lista de diccionarios agente → valor, una por ronda."""
    return {
        "rondas": rondas,
        "divergente": False,
        "final": final,
        "diferencia_anotada": None,
        "registrado_por": None,
    }


def paso(numero, nombre, tipo="discusion", turnos=(), story=None, con_estimacion=None):
    return {
        "numero": numero,
        "nombre": nombre,
        "tipo": tipo,
        "story": story,
        "termino_por": "completo",
        "turnos": list(turnos),
        "estimacion": con_estimacion,
    }


def resultado(story, titulo=None, estado="Ready", puntos=5, dor=None, **extra):
    """`dor`: criterio → motivo (cumplido) o criterio → (motivo, cumplido)."""
    registros = {}
    for criterio, valor in (dor or {}).items():
        motivo, cumplido = valor if isinstance(valor, tuple) else (valor, True)
        registros[criterio] = {"cumplido": cumplido, "motivo": motivo, "registrado_por": "dev-ana"}
    faltan = [c for c in range(1, 11) if not registros.get(c, {}).get("cumplido")]
    return {
        "story": story,
        "titulo": titulo or f"Story de prueba {story}",
        "estado_final": estado,
        "story_points": puntos,
        "dor": registros,
        "criterios_faltantes": faltan,
        "pendiente": None,
        "prioridad": 3,
        "motivo_dropped": None,
        **extra,
    }


def cambio(
    accion,
    elemento,
    agente="po",
    campos=None,
    pedido=None,
    resultado="aceptado",
    id=None,
    ceremonia="2026-12-06_10-00-00_prueba",
):
    """Una entrada del historial del tablero. `campos`: nombre → (antes, después).

    `id`: el del historial (si se pasa, la entrada lo lleva). `ceremonia`: el id de la corrida.
    """
    return {
        **({"id": id} if id is not None else {}),
        "momento": MOMENTO.isoformat(timespec="seconds"),
        "agente": agente,
        "rol": agente.upper(),
        "ceremonia": ceremonia,
        "elemento": elemento,
        "accion": accion,
        "cambios": [
            {"campo": campo, "antes": antes, "despues": despues}
            for campo, (antes, despues) in (campos or {}).items()
        ],
        "pedido": pedido or {},
        "resultado": resultado,
        "motivo_rechazo": None if resultado == "aceptado" else "Rechazo de prueba.",
        "intervencion_humana": False,
    }


def registro(descripcion, story, tipo="riesgo", agente="ta"):
    """Un `crear_registro` aceptado."""
    pedido = {"story": story, "tipo": tipo, "descripcion": descripcion, "responsable": "TA"}
    return cambio("crear_registro", story, agente, pedido=pedido)


def criterios(story, texto):
    """Un `crear_story` o `editar_story` que deja `texto` como criterios de aceptación."""
    return cambio("crear_story", story, "po", {"criterios_aceptacion": (None, texto)})


def acta(
    ceremonia,
    id_corrida,
    *,
    vuelta=1,
    como_termino="completa",
    pasos=(),
    resultados=(),
    cambios=(),
    contexto_recortado=(),
    cierre=None,
    documento=None,
    propuestas=None,
    cadena=ID,
):
    """El `acta.json` de una corrida, con la estructura real (spec 003 más los campos de la 004)."""
    corrida = Corrida(
        id=id_corrida,
        ceremonia=ceremonia,
        objetivo="Objetivo de prueba.",
        participantes=NOMBRES,
        inicio=MOMENTO,
        fin=MOMENTO,
        proveedor="compatible",
        modelo="modelo-de-prueba",
        limites={"max_turnos": 60, "max_stories": 3},
        como_termino=como_termino,
        cadena=cadena,
        vuelta=vuelta,
        contexto_recortado=list(contexto_recortado),
        documento=documento,
        cierre=Cierre(disponible=cierre is not None, resumen=cierre),
    )
    datos = a_dict(corrida)
    datos["pasos"] = list(pasos)
    datos["resultados"] = list(resultados)
    datos["cambios_tablero"] = list(cambios)
    datos["propuestas"] = None if propuestas is None else list(propuestas)
    datos["turnos_usados"] = sum(len(p["turnos"]) for p in datos["pasos"])
    return datos


# --- una cadena en disco ---


def eslabon(
    ceremonia,
    vuelta=1,
    como_termino="completa",
    estado="terminado",
    motivo=None,
    previas=(),
    danada=None,
    **acta_,
):
    """La descripción de un eslabón para `escribir_cadena`; `acta_` son los de `acta(...)`.

    `previas`: los `acta(...)` de corridas anteriores del mismo eslabón (cadena cortada y
    continuada); la última corrida es la que describe `acta_`. `danada`: "ilegible" deja el
    `acta.json` de la última corrida cortado a la mitad; "ausente" lo borra.
    """
    return {
        "ceremonia": ceremonia,
        "vuelta": vuelta,
        "como_termino": como_termino,
        "estado": estado,
        "motivo": motivo,
        "acta": acta_,
        "previas": list(previas),
        "danada": danada,
    }


def id_de_corrida(numero, ceremonia, previa=None):
    """El id de la corrida de un eslabón: la última, o la `previa` número `previa` (desde 1)."""
    segundos = 0 if previa is None else previa
    return f"2026-12-06_10-{numero:02d}-{segundos:02d}_{ceremonia}"


def _titulo(descripcion, todos):
    ceremonia = descripcion["ceremonia"]
    titulo = TITULOS[ceremonia]
    repetida = sum(1 for e in todos if e["ceremonia"] == ceremonia) > 1
    return f"{titulo} #{descripcion['vuelta']}" if repetida else titulo


def escribir_cadena(
    raiz,
    eslabones,
    id=ID,
    estado="terminada",
    fundamentos=None,
    codigo=None,
    como_spec_003=False,
):
    """Escribe `<raiz>/actas/<id>/` con `cadena.json`, un `acta.json` por eslabón y, si se pasa,
    `fundamentos.md`. `como_spec_003` saca de cada acta los campos que agregó la spec 004."""
    carpeta = Path(raiz) / "actas" / id
    carpeta.mkdir(parents=True, exist_ok=True)
    corridos = []
    for numero, e in enumerate(eslabones):
        corridas = []
        if e["estado"] != "pendiente":
            previas = e.get("previas") or []
            descripciones = [*previas, e["acta"]]
            for k, acta_ in enumerate(descripciones):
                es_la_ultima = k == len(previas)
                id_corrida = id_de_corrida(numero, e["ceremonia"], None if es_la_ultima else k + 1)
                datos = acta(
                    e["ceremonia"],
                    id_corrida,
                    vuelta=e["vuelta"],
                    como_termino=e["como_termino"],
                    cadena=id,
                    **acta_,
                )
                if como_spec_003:
                    for campo in CAMPOS_DE_LA_SPEC_004:
                        datos.pop(campo)
                    for r in datos["resultados"]:
                        r.pop("prioridad", None)
                        r.pop("motivo_dropped", None)
                texto = json.dumps(datos, ensure_ascii=False, indent=2)
                danada = e.get("danada") if es_la_ultima else None
                if danada == "ilegible":
                    texto = texto[: len(texto) // 2]
                (carpeta / id_corrida).mkdir(exist_ok=True)
                if danada != "ausente":
                    (carpeta / id_corrida / "acta.json").write_text(texto, encoding="utf-8")
                corridas.append(id_corrida)
        corridos.append(
            EslabonCorrido(
                numero=numero,
                ceremonia=e["ceremonia"],
                vuelta=e["vuelta"],
                titulo=_titulo(e, eslabones),
                estado=e["estado"],
                corridas=corridas,
                como_termino=e["como_termino"] if corridas else None,
                motivo=e["motivo"],
            )
        )
    cadena = CorridaCadena(
        id=id,
        estado=estado,
        config={"parametros": {}, "eslabones": []},
        requerimientos="requerimientos-de-prueba.md",
        features=[{"id": "F-1", "titulo": "Lista de tareas", "prioridad": 2}],
        eslabones=corridos,
        tramos=[
            Tramo(
                numero=1,
                inicio=MOMENTO,
                fin=MOMENTO,
                motivo_fin="terminada",
                proveedor="compatible",
                modelo="modelo-de-prueba",
                eslabones=list(range(len(eslabones))),
            )
        ],
    )
    datos_cadena = a_dict_cadena(cadena)
    # El bloque `codigo` lo agrega la spec 005 (T051): hasta entonces solo existe en el JSON.
    if codigo is not None and not como_spec_003:
        datos_cadena["codigo"] = codigo
    (carpeta / "cadena.json").write_text(
        json.dumps(datos_cadena, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if fundamentos is not None:
        (carpeta / "fundamentos.md").write_text(fundamentos, encoding="utf-8")
    return carpeta


# --- escenarios ---

ESCENARIO_SIMPLE = "Dado que abro la lista, cuando {accion}, entonces {resultado}."
HISTORIAS = {
    "US-1": ("Crear una tarea", "creo una tarea con título", "aparece en la lista"),
    "US-2": ("Marcar una tarea como hecha", "marco una tarea", "queda tachada"),
    "US-3": ("Ver las tareas pendientes", "pido las pendientes", "veo solo las que faltan"),
}
RIESGOS = (
    ("US-1", "riesgo", "Con muchas tareas la lista puede tardar en cargar."),
    ("US-1", "dependencia", "La lista depende de la base de datos local."),
    ("US-2", "riesgo", "Marcar una tarea dos veces podría duplicar el cambio."),
    ("US-3", "action item", "Definir cómo se ordenan las tareas pendientes."),
)
RONDAS = {  # primera ronda de cada story: ninguna es unánime y ninguna tuvo segunda ronda
    "US-1": {"dev-ana": 5, "dev-bruno": 8, "qe": 5, "ta": 5},
    "US-2": {"dev-ana": 3, "dev-bruno": 5, "qe": 3, "ta": 3},
    "US-3": {"dev-ana": 8, "dev-bruno": 8, "qe": 5, "ta": 8},
}


def _dor_de(story):
    """Diez criterios: el 9 repite la misma frase en todas las stories; el resto es propio."""
    motivos = {c: f"Criterio {c} revisado en {story}." for c in range(1, 11)}
    motivos[9] = "El equipo entiende cómo demostrarla en la Review."
    return motivos


def _refinement(con_estimaciones=True, con_cortes=True):
    pasos, cambios, resultados = [], [], []
    for story in HISTORIAS:
        pasos.append(
            paso(
                "3.2",
                "Estimación (planning poker)",
                "ronda_independiente",
                story=story,
                con_estimacion=estimacion([RONDAS[story]], final=5) if con_estimaciones else None,
            )
        )
        resultados.append(resultado(story, HISTORIAS[story][0], dor=_dor_de(story)))
        cambios.append(cambio("cambiar_estado", story, "po", pedido={"estado": "Refining"}))
        cambios.append(cambio("estimar_story", story, "dev-ana", {"story_points": (None, 5)}))
        for criterio, motivo in _dor_de(story).items():
            cambios.append(
                cambio(
                    "registrar_dor",
                    story,
                    "dev-ana",
                    pedido={"story": story, "criterio": criterio, "motivo": motivo},
                )
            )
        cambios.append(cambio("cambiar_estado", story, "sm", pedido={"estado": "Ready"}))
    for story, tipo, texto in RIESGOS:
        cambios.append(registro(texto, story, tipo))
    cortadas = [
        turno(
            n, "sm", "Pasé la story a Ready.\n[Respuesta cortada: los datos consultados no entran]"
        )
        for n in (1, 2, 3)
    ]
    pasos.append(paso("3.5", "Ready", "exposicion", turnos=cortadas))
    return {
        "pasos": pasos,
        "cambios": cambios,
        "resultados": resultados,
        "contexto_recortado": ["fundamentos"] if con_cortes else [],
    }


def corrida_1_sintetica(raiz, id=ID):
    """Cadena terminada con los valores de referencia de la corrida 1 (tabla del módulo)."""
    stories = [
        criterios(story, ESCENARIO_SIMPLE.format(accion=accion, resultado=resultado_))
        for story, (_, accion, resultado_) in HISTORIAS.items()
    ]
    planning = [
        cambio("crear_sprint", "S-1", "sm"),
        *(cambio("asignar_sprint", story, "dev-ana") for story in HISTORIAS),
        *(
            registro(texto, story, tipo) for story, tipo, texto in RIESGOS
        ),  # repite lo del Refinement
    ]
    return escribir_cadena(
        raiz,
        [
            eslabon(
                "fundamentos",
                documento="fundamentos.md",
                cierre="Decisiones: base simple.\nPendiente: ninguna pregunta abierta.",
            ),
            eslabon("story-writing", cambios=stories),
            eslabon("prioritization"),
            eslabon("refinement", **_refinement()),
            eslabon("story-writing", vuelta=2, como_termino="sin_candidatas"),
            eslabon("prioritization", vuelta=2, como_termino="sin_candidatas"),
            eslabon("refinement", vuelta=2, como_termino="sin_candidatas"),
            eslabon("planning", cambios=planning),
        ],
        id=id,
        fundamentos=FUNDAMENTOS_CON_PREGUNTAS,
        codigo={"commit": "ec80634", "cambios_sin_commitear": False},
    )


def cadena_cortada(raiz, id=ID):
    """Cortada en el Refinement #1 por turnos fallidos seguidos; el resto, pendiente."""
    pendiente = {"estado": "pendiente", "como_termino": None}
    return escribir_cadena(
        raiz,
        [
            eslabon("fundamentos", documento="fundamentos.md", cierre="Decisiones: ninguna."),
            eslabon("story-writing"),
            eslabon("prioritization"),
            eslabon(
                "refinement",
                como_termino="interrumpida",
                estado="interrumpido",
                motivo=CORTE,
                contexto_recortado=[],
            ),
            *(
                eslabon(c, **pendiente)
                for c in ("story-writing", "prioritization", "refinement", "planning")
            ),
        ],
        id=id,
        estado="cortada",
        fundamentos=FUNDAMENTOS_SIN_PREGUNTAS,
    )


def sin_refinement(raiz, id=ID):
    """Solo los tres primeros eslabones terminados: no hubo ningún Refinement."""
    pendiente = {"estado": "pendiente", "como_termino": None}
    resto = ("refinement", "story-writing", "prioritization", "refinement", "planning")
    return escribir_cadena(
        raiz,
        [
            eslabon("fundamentos"),
            eslabon("story-writing"),
            eslabon("prioritization"),
            *(eslabon(c, **pendiente) for c in resto),
        ],
        id=id,
        estado="cortada",
    )


def sin_estimaciones(raiz, id=ID):
    """Un Refinement terminado cuyos pasos no tienen estimaciones."""
    return escribir_cadena(
        raiz,
        [
            eslabon("fundamentos"),
            eslabon("story-writing"),
            eslabon("prioritization"),
            eslabon("refinement", **_refinement(con_estimaciones=False)),
        ],
        id=id,
        estado="cortada",
    )


def acta_de_la_spec_003(raiz, id=ID):
    """Una cadena cuyas actas no tienen ninguno de los campos que agregó la spec 004."""
    return escribir_cadena(
        raiz,
        [eslabon("fundamentos"), eslabon("refinement", **_refinement())],
        id=id,
        estado="cortada",
        como_spec_003=True,
    )


# --- la retrospectiva (spec 010) ---


def propuesta(id, problema, cambio_, evidencia=()):
    """Una propuesta como la guarda el acta de la retrospectiva."""
    return {
        "id": id,
        "problema": problema,
        "evidencia": list(evidencia),
        "cambio": cambio_,
        "archivo": "ceremonias/refinement.yaml",
        "seccion": "Aclaración",
        "duenio": "sm",
        "sin_evidencia": not evidencia,
        "no_valida": None,
        "detalles": {},
    }


# Los cuatro casos de M9 (contracts/metrica-m9.md): con acta, solo con métrica, sin evidencia y
# con evidencia pero sin coincidencia.
CUATRO_CASOS = (
    propuesta("P1", "El DoR se aprueba en bloque.", "Verificar antes de registrar.", ["E3"]),
    propuesta(
        "P2", "Estimaciones distintas sin segunda ronda.", "Abrir la segunda ronda.", ["M6"]
    ),
    propuesta("P3", "El contexto llega recortado.", "Resumir lo ya cerrado."),
    propuesta("P4", "Las ceremonias tardan en empezar.", "Avisar antes de cada una.", ["E0"]),
)


def cadena_con_retrospectiva(raiz, propuestas=CUATRO_CASOS, id=ID, **retrospectiva):
    """Cadena terminada cuyo último eslabón dejó `propuestas`. E3 es el Refinement."""
    return escribir_cadena(
        raiz,
        [
            eslabon("fundamentos"),
            eslabon("story-writing"),
            eslabon("prioritization"),
            eslabon("refinement", **_refinement(con_cortes=False)),
            eslabon("planning"),
            eslabon("retrospectiva", propuestas=propuestas, **retrospectiva),
        ],
        id=id,
        fundamentos=FUNDAMENTOS_SIN_PREGUNTAS,
    )
