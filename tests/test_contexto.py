"""Contexto de los turnos: bloques que arma el código (research R4, contracts/a2a-cadena.md §2)."""

from ceremonia.contexto import DatosContexto, armar_contexto

FEATURE = {
    "id": "F-1",
    "titulo": "Lista de tareas",
    "prioridad": 2,
    "descripcion": "Texto de la feature de prueba.",
}
STORY = {
    "id": "US-1",
    "titulo": "Crear tarea",
    "estado": "Refining",
    "prioridad": 2,
    "story_points": 3,
}


def datos(**campos):
    base = {
        "features": [FEATURE],
        "requerimientos": "Python y SQLite.",
        "fundamentos": "Principio: simple.",
        "ruta_cadena": "actas/2026-12-07_10-00-00_cadena",
        "stories": [STORY],
        "dor_faltante": [],
        "compuerta": None,
        "sprint": None,
    }
    return DatosContexto(**(base | campos))


def armar(bloques, primer_turno=True, limite=8000, **campos):
    return armar_contexto(tuple(bloques), datos(**campos), primer_turno, limite)


def test_secciones_en_el_orden_de_la_agenda():
    texto, recortados = armar(["backlog", "features", "requerimientos", "fundamentos"])
    assert recortados == []
    titulos = [linea for linea in texto.splitlines() if linea.startswith("## ")]
    assert titulos == [
        "## Backlog",
        "## Features",
        "## Requerimientos técnicos dados",
        "## Fundamentos técnicos",
    ]
    assert texto.startswith("Contexto de la ceremonia:\n")


def test_contenido_de_features_y_backlog():
    texto, _ = armar(["features", "backlog"])
    assert "F-1 — Lista de tareas (prioridad 2-High)\nTexto de la feature de prueba." in texto
    assert "- US-1 — Crear tarea: Refining, prioridad 2, 3 story points" in texto
    sin_puntos = {**STORY, "story_points": None}
    texto, _ = armar(["backlog"], stories=[sin_puntos])
    assert "Refining, prioridad 2, sin story points" in texto


def test_bloques_estaticos_solo_en_el_primer_turno():
    estaticos = ["features", "requerimientos", "fundamentos", "dor_faltante"]
    dor = [
        {
            "story": "US-1",
            "titulo": "Crear tarea",
            "criterios": [
                {"criterio": 5, "estado": "no cumplido", "motivo": "Falta claridad."},
                {"criterio": 8, "estado": "sin registrar", "motivo": None},
            ],
            "pendiente": "Falta estimar.",
        }
    ]
    texto, _ = armar([*estaticos, "backlog"], primer_turno=True, dor_faltante=dor)
    assert "## Lo que les falta (DoR)" in texto
    assert (
        "- US-1 — Crear tarea: criterio 5 (no cumplido: Falta claridad.), criterio 8 "
        "(sin registrar). Pendiente del Refinement: Falta estimar." in texto
    )
    texto, _ = armar([*estaticos, "backlog"], primer_turno=False, dor_faltante=dor)
    assert [linea for linea in texto.splitlines() if linea.startswith("## ")] == ["## Backlog"]


def test_compuerta_y_sprint_van_en_todos_los_turnos():
    compuerta = {
        "candidatas": 4,
        "listas": 3,
        "porcentaje": 75.0,
        "umbral": 90,
        "cumplida": False,
        "faltan": [
            {
                "story": "US-4",
                "titulo": "Otra",
                "estado": "Refining",
                "criterios_faltantes": [5, 8],
            }
        ],
    }
    a_crear = {"nombre": "Sprint 1", "inicio": "2026-12-07", "fin": "2026-12-20", "capacity": 24}
    for primer in (True, False):
        texto, _ = armar(
            ["compuerta", "sprint"],
            primer_turno=primer,
            compuerta=compuerta,
            sprint={"a_crear": a_crear, "actual": None},
        )
        assert (
            "3 de 4 candidatas en Ready (75 %): no se cumplió "
            "(umbral: más del 90 %).\nFaltan: US-4 — Otra (Refining; criterios 5, 8)." in texto
        )
        assert "A crear: Sprint 1, del 2026-12-07 al 2026-12-20, capacity 24." in texto
    actual = {
        "id": "S-1",
        "nombre": "Sprint 1",
        "capacity": 24,
        "comprometido": 8,
        "disponible": 16,
        "stories": [
            {"id": "US-1", "story_points": 5, "estado": "Committed"},
            {"id": "US-2", "story_points": 3, "estado": "Committed"},
        ],
    }
    texto, _ = armar(["sprint"], sprint={"a_crear": a_crear, "actual": actual})
    assert (
        "S-1 Sprint 1: capacity 24, comprometido 8, disponible 16. Stories: US-1 (5), US-2 (3)."
        in texto
    )
    assert "A crear" not in texto


def test_un_bloque_sin_datos_no_aparece():
    texto, _ = armar(
        ["features", "requerimientos", "fundamentos", "backlog"],
        requerimientos=None,
        fundamentos="  ",
        stories=[],
    )
    assert [linea for linea in texto.splitlines() if linea.startswith("## ")] == ["## Features"]
    assert "\n\n" not in texto


def test_sin_ningun_dato_no_hay_contexto():
    texto, recortados = armar(
        ["features", "requerimientos", "backlog"],
        features=[],
        requerimientos=None,
        stories=[],
    )
    assert (texto, recortados) == ("", [])


def test_sin_bloques_devuelve_vacio():
    assert armar([]) == ("", [])


def test_recorta_primero_features_despues_requerimientos_y_al_final_fundamentos():
    largo = "x" * 400
    bloques = ["features", "requerimientos", "fundamentos"]
    features = [{**FEATURE, "descripcion": largo}]
    completo, _ = armar(bloques, features=features)
    texto, recortados = armar(bloques, features=features, limite=len(completo) - 100)
    assert recortados == ["features"]
    assert "(recortado por el límite de contexto; leelo con ver_feature)" in texto
    assert "Python y SQLite." in texto and "Principio: simple." in texto  # lo demás no se tocó
    assert "actas/" not in texto  # sin ruta de archivo
    assert len(texto) <= len(completo) - 100

    texto, recortados = armar(
        bloques, features=features, requerimientos=largo, limite=len(largo) + 120
    )
    assert recortados[:2] == ["features", "requerimientos"]
    assert "Principio: simple." in texto
    assert "(recortado por el límite de contexto)" in texto
    assert "actas/" not in texto

    texto, recortados = armar(
        bloques,
        fundamentos=largo,
        requerimientos=largo,
        features=features,
        limite=150,
    )
    assert recortados == ["features", "requerimientos", "fundamentos"]
    assert texto.count("(recortado por el límite de contexto)") == 2


CERRADAS = [
    {
        "story": "US-1",
        "titulo": "Crear tarea",
        "estado": "Ready",
        "story_points": 5,
        "criterios_faltantes": [],
    },
    {
        "story": "US-2",
        "titulo": "Borrar tarea",
        "estado": "Refining",
        "story_points": 5,
        "criterios_faltantes": [5, 8],
    },
]


def test_bloque_cerradas_una_linea_por_story():
    texto, _ = armar(["cerradas"], cerradas=CERRADAS)
    assert "## Stories ya cerradas en esta ceremonia" in texto
    assert "- US-1 — Crear tarea: Ready, 5 story points\n" in texto
    esperada = "- US-2 — Borrar tarea: Refining, 5 story points; faltan los criterios del DoR 5 y 8"
    assert esperada in texto


def test_bloque_cerradas_va_en_todos_los_turnos_y_sin_datos_no_aparece():
    texto, _ = armar(["cerradas"], primer_turno=False, cerradas=CERRADAS)
    assert "Stories ya cerradas" in texto
    texto, _ = armar(["cerradas"], cerradas=[])
    assert texto == ""


def test_sin_pasar_el_limite_no_recorta():
    texto, recortados = armar(["features", "fundamentos"], limite=100000)
    assert recortados == []
    assert "recortado" not in texto


# --- lectura de los datos (crear_lector) ---

import anyio  # noqa: E402
from conftest import feature_simulada, story_simulada, tablero_simulado  # noqa: E402

from ceremonia.contexto import crear_lector  # noqa: E402


def test_el_lector_lee_solo_lo_que_piden_los_bloques(tmp_path):
    (tmp_path / "requerimientos.md").write_text("Python y SQLite.", encoding="utf-8")
    (tmp_path / "fundamentos.md").write_text("Principio: simple.", encoding="utf-8")
    dor = [
        {"criterio": 1, "cumplido": True, "motivo": "ok"},
        {"criterio": 2, "cumplido": False, "motivo": "Falta claridad."},
    ]
    tablero = tablero_simulado(
        stories=[
            story_simulada("US-1", estado="Refining", dor=dor),
            story_simulada("US-2", estado="Draft"),
        ],
        features=[feature_simulada()],
    )
    leer = crear_lector(
        ("features", "requerimientos", "fundamentos", "backlog", "dor_faltante"),
        tablero,
        tmp_path,
        "actas/c",
        {"US-1": "Falta estimar."},
    )

    async def correr():
        return await leer()

    datos = anyio.run(correr)
    assert [f["id"] for f in datos.features] == ["F-1"]
    assert datos.requerimientos == "Python y SQLite."
    assert datos.fundamentos == "Principio: simple."
    assert datos.ruta_cadena == "actas/c"
    assert [s["id"] for s in datos.stories] == ["US-1", "US-2"]
    [falta] = datos.dor_faltante
    assert falta["story"] == "US-1"
    assert falta["criterios"][0] == {
        "criterio": 2,
        "estado": "no cumplido",
        "motivo": "Falta claridad.",
    }
    assert {c["criterio"] for c in falta["criterios"]} == {2, 3, 4, 5, 6, 7, 8, 9, 10}
    assert falta["pendiente"] == "Falta estimar."

    solo_features = crear_lector(("features",), tablero)
    vacio = anyio.run(lambda: solo_features())
    assert vacio.stories == [] and vacio.requerimientos is None and vacio.dor_faltante == []


def test_el_lector_sin_carpeta_de_cadena_no_tiene_requerimientos():
    leer = crear_lector(("requerimientos", "fundamentos"), tablero_simulado())
    datos = anyio.run(lambda: leer())
    assert datos.requerimientos is None and datos.fundamentos is None


# --- spec 010: bloques de la retrospectiva (T005) ---

BLOQUES_RETRO = ["resumen", "metricas", "observaciones", "archivos"]
TEXTOS_RETRO = {
    "resumen": "E0 Fundamentos: completa",
    "metricas": "M2 — Casos: 3",
    "observaciones": "O1 — algo no cuadra",
    "archivos": "roles/po/instrucciones.md: Título",
}


def test_los_bloques_de_la_retrospectiva_tienen_titulo_y_son_estaticos():
    texto, recortados = armar(BLOQUES_RETRO, **TEXTOS_RETRO)
    assert recortados == []
    assert [linea for linea in texto.splitlines() if linea.startswith("## ")] == [
        "## Resumen de la cadena",
        "## Métricas",
        "## Observaciones del resultado",
        "## Archivos que se pueden proponer cambiar",
    ]
    assert armar(BLOQUES_RETRO, primer_turno=False, **TEXTOS_RETRO)[0] == ""


def test_el_limite_recorta_el_resumen_antes_que_los_archivos():
    largos = {"resumen": "r" * 500, "archivos": "a" * 500, "metricas": "M2: 3"}
    texto, recortados = armar(["resumen", "metricas", "archivos"], limite=800, **largos)
    assert recortados == ["resumen"]
    assert "a" * 500 in texto and "M2: 3" in texto
    _, recortados = armar(["resumen", "metricas", "archivos"], limite=200, **largos)
    assert recortados == ["resumen", "archivos"]
