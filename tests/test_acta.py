"""Acta de una corrida: modelo de datos y escritura (FR-021 a FR-025, contracts/acta.md)."""

import json
import os
import threading
import time
from datetime import datetime

import pytest

from ceremonia import acta
from ceremonia.acta import (
    ESPERAS_REEMPLAZO,
    Cierre,
    Compuerta,
    Corrida,
    Estimacion,
    Propuesta,
    RechazoMotor,
    RegistroPaso,
    ResultadoStory,
    SprintPlanning,
    Turno,
    a_dict,
    armar_markdown,
    cerrar_actas_en_curso,
    escribir_acta,
    escribir_documento,
    leer_acta,
)

CLAVES_CORRIDA = [
    "version",
    "id",
    "ceremonia",
    "objetivo",
    "participantes",
    "inicio",
    "fin",
    "proveedor",
    "modelo",
    "limites",
    "como_termino",
    "motivo",
    "turnos_usados",
    "candidatas",
    "no_tratadas",
    "pasos",
    "resultados",
    "cierre",
    "cambios_tablero",
    "cadena",
    "vuelta",
    "contexto_recortado",
    "documento",
    "compuerta",
    "sprint",
    "rechazos_motor",
    "propuestas",
    "propuestas_fuera",
    "faltantes_revision",
]
ID = "2026-12-05_10-30-00_prueba"
NOMBRES = {
    "po": "Product Owner",
    "sm": "Scrum Master",
    "qe": "Quality Engineer",
    "dev-ana": "Dev Ana",
}


def nueva_corrida(**cambios):
    datos = {
        "id": ID,
        "ceremonia": "prueba",
        "objetivo": "Objetivo de prueba.",
        "participantes": NOMBRES,
        "inicio": datetime.fromisoformat("2026-12-05T10:30:00-03:00"),
        "proveedor": "falso",
        "modelo": "guion.yaml",
        "limites": {"max_turnos": 10, "max_stories": 1},
    }
    return Corrida(**(datos | cambios))


# --- modelo de datos (T006) ---


def test_corrida_nueva_tiene_las_claves_del_contrato():
    datos = a_dict(nueva_corrida())
    assert list(datos) == CLAVES_CORRIDA
    assert datos["version"] == 1
    assert datos["fin"] is None
    assert datos["como_termino"] == "en_curso"
    assert datos["motivo"] is None
    assert datos["turnos_usados"] == 0
    assert datos["pasos"] == datos["resultados"] == datos["cambios_tablero"] == []
    assert datos["cierre"] == {"disponible": False, "resumen": None}
    assert datos["inicio"] == "2026-12-05T10:30:00-03:00"


def test_pasos_y_resultados_se_serializan_como_en_el_contrato():
    momento = datetime.fromisoformat("2026-12-05T10:41:03-03:00")
    corrida = nueva_corrida()
    corrida.pasos.append(
        RegistroPaso(
            numero="3.2",
            nombre="Estimación",
            tipo="ronda_independiente",
            story="US-2",
            turnos=[
                Turno(numero=12, agente="dev-ana", resultado="hablo", texto="5", momento=momento)
            ],
            estimacion=Estimacion(rondas=[{"dev-ana": 5, "qe": None}], final=5),
        )
    )
    corrida.resultados.append(
        ResultadoStory(
            story="US-2",
            titulo="Story de prueba",
            estado_final="Ready",
            story_points=5,
            dor={5: {"cumplido": True, "motivo": "Claros.", "registrado_por": "qe"}},
            criterios_faltantes=[],
        )
    )
    corrida.cierre = Cierre(disponible=True, resumen="Decisiones: ninguna.")
    datos = a_dict(corrida)

    [paso] = datos["pasos"]
    assert list(paso) == [
        "numero",
        "nombre",
        "tipo",
        "story",
        "termino_por",
        "turnos",
        "estimacion",
    ]
    assert paso["turnos"] == [
        {
            "numero": 12,
            "agente": "dev-ana",
            "tipo": "turno",
            "resultado": "hablo",
            "texto": "5",
            "momento": "2026-12-05T10:41:03-03:00",
        }
    ]
    assert paso["estimacion"] == {
        "rondas": [{"dev-ana": 5, "qe": None}],
        "divergente": False,
        "final": 5,
        "diferencia_anotada": None,
        "registrado_por": None,
    }
    [resultado] = datos["resultados"]
    assert list(resultado) == [
        "story",
        "titulo",
        "estado_final",
        "story_points",
        "dor",
        "criterios_faltantes",
        "pendiente",
        "prioridad",
        "motivo_dropped",
    ]
    assert resultado["dor"] == {
        "5": {"cumplido": True, "motivo": "Claros.", "registrado_por": "qe"}
    }
    assert datos["cierre"] == {"disponible": True, "resumen": "Decisiones: ninguna."}
    json.dumps(datos, ensure_ascii=False)


def test_turno_nuevo_tiene_momento_con_zona_horaria():
    turno = Turno(numero=1, agente="po", resultado="paso", texto="")
    assert turno.momento.tzinfo is not None
    assert turno.tipo == "turno"


# --- escritura (T017) ---

CLAVE = "AIza-clave-secreta-de-prueba"
SECCIONES = [
    f"# Acta: prueba — {ID}",
    "## Datos de la corrida",
    "## Resultado por story",
    "## Decisiones y pendiente",
    "## Conversación",
    "## DoR por story",
    "## Cambios en el tablero",
]


def ocultar(texto):
    return texto.replace(CLAVE, "***")


def momento(minuto):
    return datetime.fromisoformat(f"2026-12-05T10:{minuto:02d}:00-03:00")


def corrida_completa():
    corrida = nueva_corrida(
        fin=momento(50),
        como_termino="completa",
        turnos_usados=7,
        candidatas=["US-1", "US-2"],
        no_tratadas=["US-2"],
        limites={
            "max_turnos": 10,
            "max_stories": 1,
            "por_story_max_turnos": 5,
            "pasos": {"Aclaración": {"max_vueltas": 2}},
        },
    )
    corrida.pasos = [
        RegistroPaso(
            numero="1.1",
            nombre="Aclaración",
            tipo="discusion",
            story="US-1",
            termino_por="sin_aportes",
            turnos=[
                Turno(
                    numero=1, agente="po", resultado="hablo", texto="Aclaro.", momento=momento(31)
                ),
                Turno(numero=2, agente="qe", resultado="paso", texto="Paso.", momento=momento(32)),
                Turno(
                    numero=3,
                    agente="dev-ana",
                    resultado="sin_respuesta",
                    texto="No hubo respuesta en 600 segundos.",
                    momento=momento(33),
                ),
                Turno(
                    numero=4,
                    agente="sm",
                    resultado="falla",
                    texto=f"El modelo falló con la key {CLAVE}.",
                    momento=momento(34),
                ),
            ],
        ),
        RegistroPaso(
            numero="1.2",
            nombre="Estimación",
            tipo="ronda_independiente",
            story="US-1",
            turnos=[
                Turno(numero=5, agente="dev-ana", resultado="hablo", texto="Estimación: 2"),
                Turno(numero=6, agente="qe", resultado="hablo", texto="Estimación: 8"),
            ],
            estimacion=Estimacion(
                rondas=[{"dev-ana": 2, "qe": 8}, {"dev-ana": 3, "qe": 5}],
                divergente=False,
                final=5,
                registrado_por="dev-ana",
            ),
        ),
    ]
    corrida.resultados = [
        ResultadoStory(
            story="US-1",
            titulo="Story de prueba",
            estado_final="Refining",
            story_points=5,
            dor={
                5: {"cumplido": False, "motivo": "Falta un criterio.", "registrado_por": "qe"},
                10: {"cumplido": True, "motivo": "Hay gente.", "registrado_por": "sm"},
            },
            criterios_faltantes=[1, 2, 3, 4, 5, 6, 7, 8, 9],
            pendiente="Se alcanzó el máximo; quedó sin hacer: Ready.",
        )
    ]
    corrida.cierre = Cierre(disponible=True, resumen=f"Decisiones: ninguna. {CLAVE}")
    corrida.cambios_tablero = [
        {
            "momento": "2026-12-05T10:40:00-03:00",
            "agente": "dev-ana",
            "rol": "Dev",
            "elemento": "US-1",
            "accion": "estimar_story",
            "cambios": [{"campo": "story_points", "antes": None, "despues": 5}],
            "pedido": {"story": "US-1", "story_points": 5},
            "resultado": "aceptado",
            "motivo_rechazo": None,
        },
        {
            "momento": "2026-12-05T10:41:00-03:00",
            "agente": "dev-bruno",
            "rol": "Dev",
            "elemento": "US-1",
            "accion": "cambiar_estado",
            "cambios": [],
            "pedido": {"story": "US-1", "estado": "Ready", "nota": CLAVE},
            "resultado": "rechazado",
            "motivo_rechazo": "Faltan criterios del DoR.",
        },
    ]
    return corrida


def test_escribe_json_y_markdown(tmp_path):
    corrida = corrida_completa()
    escribir_acta(tmp_path, corrida, ocultar)
    datos = json.loads((tmp_path / "acta.json").read_text(encoding="utf-8"))
    assert datos == json.loads(ocultar(json.dumps(a_dict(corrida), ensure_ascii=False)))
    md = (tmp_path / "acta.md").read_text(encoding="utf-8")
    posiciones = [md.index(seccion) for seccion in SECCIONES]
    assert posiciones == sorted(posiciones)
    assert not list(tmp_path.glob("*.tmp"))


def test_contenido_del_markdown():
    md = armar_markdown(a_dict(corrida_completa()))
    datos, resultado, decisiones, conversacion, dor, cambios = (
        md.split(seccion)[1].split("\n## ")[0] for seccion in SECCIONES[1:]
    )
    assert "Objetivo de prueba." in datos
    assert "completa" in datos
    assert "7 de 10" in datos
    assert "falso" in datos and "guion.yaml" in datos
    assert "| US-1 | Story de prueba | Refining | 5 | 1, 2, 3, 4, 5, 6, 7, 8, 9 |" in resultado
    assert "US-2" in resultado and "no tratadas" in resultado.lower()
    assert "quedó sin hacer: Ready." in resultado
    assert "Decisiones: ninguna." in decisiones
    assert "### Paso 1.1 — Aclaración — US-1" in conversacion
    assert "**#1 Product Owner**: Aclaro." in conversacion
    assert "**#2 Quality Engineer**: _(pasó)_" in conversacion
    assert "**#3 Dev Ana**: _(no respondió: No hubo respuesta en 600 segundos.)_" in conversacion
    assert "**#4 Scrum Master**: _(falla: El modelo falló con la key" in conversacion
    assert "| Dev Ana | 2 | 3 |" in conversacion
    assert "| Quality Engineer | 8 | 5 |" in conversacion
    assert "Valor final: 5 story points (registrado por Dev Ana)." in conversacion
    assert "| 5 | no | Falta un criterio. | Quality Engineer |" in dor
    assert "| 10 | sí | Hay gente. | Scrum Master |" in dor
    assert "| Dev Ana | estimar_story | US-1 |" in cambios
    assert "aceptado" in cambios
    assert "rechazado: Faltan criterios del DoR." in cambios


# --- spec 009: marca de contenido generado por IA ---


def test_el_acta_empieza_con_la_marca_de_contenido_generado_por_ia():
    md = armar_markdown(a_dict(corrida_completa()))
    assert md.splitlines()[0] == (
        "> Contenido generado por IA (proveedor: falso, modelo: guion.yaml). "
        "Revisalo antes de usarlo."
    )
    assert md.splitlines()[2].startswith("# Acta: ")


def test_la_marca_va_en_el_markdown_y_no_en_el_json(tmp_path):
    escribir_acta(tmp_path, corrida_completa(), ocultar)
    assert (tmp_path / "acta.md").read_text(encoding="utf-8").startswith("> Contenido generado")
    datos = json.loads((tmp_path / "acta.json").read_text(encoding="utf-8"))
    assert "Contenido generado" not in json.dumps(datos, ensure_ascii=False)


@pytest.mark.parametrize(
    ("pares", "esperada"),
    [
        ([("a", "x")], "(proveedor: a, modelo: x)"),
        ([("a", "x"), ("a", "x")], "(proveedor: a, modelo: x)"),
        ([("a", "x"), ("b", "y")], "(proveedores y modelos: a, x → b, y)"),
        ([], "(proveedor: desconocido, modelo: desconocido)"),
    ],
)
def test_marca_ia_con_uno_o_varios_proveedores(pares, esperada):
    assert (
        acta.marca_ia(pares) == f"> Contenido generado por IA {esperada}. Revisalo antes de usarlo."
    )


def test_resumen_no_disponible():
    corrida = corrida_completa()
    corrida.cierre = Cierre(disponible=False, resumen=None)
    md = armar_markdown(a_dict(corrida))
    assert (
        "Resumen no disponible: el Scrum Master no respondió. El resultado de arriba sale del "
        "tablero." in md
    )


def test_acta_en_curso():
    md = armar_markdown(a_dict(nueva_corrida()))
    assert "en curso" in md


def test_acta_sin_candidatas():
    corrida = nueva_corrida(fin=momento(31), como_termino="sin_candidatas")
    md = armar_markdown(a_dict(corrida))
    assert SECCIONES[0] in md and SECCIONES[1] in md
    for seccion in SECCIONES[2:]:
        assert seccion not in md
    assert "No hubo stories en Prioritized ni Refining: no se discutió ninguna." in md


def test_sin_secretos(tmp_path):
    escribir_acta(tmp_path, corrida_completa(), ocultar)
    for nombre in ("acta.json", "acta.md"):
        texto = (tmp_path / nombre).read_text(encoding="utf-8")
        assert CLAVE not in texto
        assert "***" in texto


@pytest.fixture
def esperas(monkeypatch):
    """Las esperas entre intentos, sin esperar de verdad."""
    registradas = []
    monkeypatch.setattr(acta.time, "sleep", registradas.append)
    return registradas


def test_reintenta_si_el_archivo_esta_bloqueado(tmp_path, monkeypatch, esperas):
    original = os.replace
    fallas = []

    def replace(origen, destino):
        if len(fallas) < 2:
            fallas.append(destino)
            raise PermissionError("bloqueado")
        return original(origen, destino)

    monkeypatch.setattr(os, "replace", replace)
    escribir_acta(tmp_path, corrida_completa(), ocultar)
    assert len(fallas) == 2
    assert (tmp_path / "acta.json").is_file() and (tmp_path / "acta.md").is_file()


def test_falla_si_sigue_bloqueado(tmp_path, monkeypatch, esperas):
    def replace(origen, destino):
        raise PermissionError("bloqueado")

    monkeypatch.setattr(os, "replace", replace)
    with pytest.raises(PermissionError):
        escribir_acta(tmp_path, corrida_completa(), ocultar)
    assert esperas == list(ESPERAS_REEMPLAZO)


def test_las_esperas_crecen_hasta_unos_segundos():
    assert list(ESPERAS_REEMPLAZO) == sorted(ESPERAS_REEMPLAZO)
    assert len(set(ESPERAS_REEMPLAZO)) == len(ESPERAS_REEMPLAZO)
    assert 3 <= sum(ESPERAS_REEMPLAZO) <= 6


def test_un_bloqueo_largo_se_espera_con_esperas_crecientes(tmp_path, monkeypatch, esperas):
    """Como el WinError 5 de T044: el lector tiene el archivo abierto varios intentos seguidos."""
    original = os.replace
    fallas = 0

    def replace(origen, destino):
        nonlocal fallas
        if fallas < 5:
            fallas += 1
            raise PermissionError(5, "Acceso denegado")
        return original(origen, destino)

    monkeypatch.setattr(os, "replace", replace)
    escribir_acta(tmp_path, corrida_completa(), ocultar)
    assert esperas == list(ESPERAS_REEMPLAZO[:5])
    assert json.loads((tmp_path / "acta.json").read_text(encoding="utf-8"))["id"] == ID


def test_escribir_mientras_otro_hilo_lee_no_falla(tmp_path):
    """Escritor y lector a la vez, como el SM y el comando que muestra el avance.

    El comando lee una vez por segundo; acá cada 10 ms, cien veces más seguido. Un lector sin
    ninguna pausa tendría el archivo abierto casi todo el tiempo y no es un caso real.
    """
    corrida = corrida_completa()
    escribir_acta(tmp_path, corrida, ocultar)
    terminar = threading.Event()
    leidas = []

    def leer():
        while not terminar.is_set():
            datos = leer_acta(tmp_path / "acta.json")
            if datos is not None:
                leidas.append(datos["turnos_usados"])
            time.sleep(0.01)

    lector = threading.Thread(target=leer)
    lector.start()
    try:
        for numero in range(200):
            corrida.turnos_usados = numero
            escribir_acta(tmp_path, corrida, ocultar)
    finally:
        terminar.set()
        lector.join()
    assert leidas
    assert json.loads((tmp_path / "acta.json").read_text(encoding="utf-8"))["turnos_usados"] == 199


# --- lectura mientras se escribe (T044: WinError 5 en Windows) ---


def test_leer_acta(tmp_path):
    escribir_acta(tmp_path, corrida_completa(), ocultar)
    assert leer_acta(tmp_path / "acta.json")["id"] == ID


@pytest.mark.parametrize(
    "contenido",
    [b'{"id": "2026-12-05', b"", b"\xff\xfe no es utf-8", b"[1, 2]", b"null"],
)
def test_leer_acta_a_medio_escribir_o_invalida(tmp_path, contenido):
    (tmp_path / "acta.json").write_bytes(contenido)
    assert leer_acta(tmp_path / "acta.json") is None


def test_leer_acta_inexistente(tmp_path):
    assert leer_acta(tmp_path / "acta.json") is None


def test_leer_no_deja_el_archivo_abierto(tmp_path):
    """Después de leer se puede reemplazar enseguida (en Windows falla si quedó abierto)."""
    escribir_acta(tmp_path, corrida_completa(), ocultar)
    assert leer_acta(tmp_path / "acta.json") is not None
    nuevo = tmp_path / "nuevo.json"
    nuevo.write_text('{"id": "otro"}', encoding="utf-8")
    os.replace(nuevo, tmp_path / "acta.json")
    assert leer_acta(tmp_path / "acta.json") == {"id": "otro"}


# --- campos nuevos de la spec 004 (data-model.md §3) ---


def test_corrida_nueva_tiene_los_valores_por_defecto_de_la_cadena():
    datos = a_dict(nueva_corrida())
    assert datos["cadena"] is None
    assert datos["vuelta"] == 1
    assert datos["contexto_recortado"] == []
    assert datos["documento"] is None
    assert datos["compuerta"] is None
    assert datos["sprint"] is None
    assert datos["rechazos_motor"] == []


def test_compuerta_sprint_y_rechazos_se_serializan():
    corrida = nueva_corrida(cadena="2026-12-05_10-00-00_cadena", vuelta=2)
    corrida.compuerta = Compuerta(
        candidatas=4,
        listas=3,
        porcentaje=75.0,
        umbral=90,
        cumplida=False,
        faltan=[{"story": "US-4", "titulo": "T", "estado": "Refining", "criterios_faltantes": [5]}],
    )
    corrida.sprint = SprintPlanning(
        a_crear={"nombre": "Sprint 1", "inicio": "2026-12-07", "fin": "2026-12-20", "capacity": 24},
        id="S-1",
        capacity=24,
        comprometido=8,
        sprint_goal="Goal de prueba.",
        stories=[
            {
                "story": "US-1",
                "titulo": "T",
                "story_points": 8,
                "excepcion_dor": False,
                "motivo_excepcion_dor": None,
            }
        ],
        tomas=[{"agente": "dev-ana", "story": "US-1", "aceptada": True, "motivo": None}],
        capacity_superada=False,
        incumplimientos=[],
    )
    corrida.rechazos_motor.append(
        RechazoMotor(turno=7, agente="qe", pedido="Tomo: US-9", motivo="no existe")
    )
    datos = a_dict(corrida)
    assert datos["cadena"] == "2026-12-05_10-00-00_cadena"
    assert datos["vuelta"] == 2
    assert list(datos["compuerta"]) == [
        "candidatas",
        "listas",
        "porcentaje",
        "umbral",
        "cumplida",
        "faltan",
    ]
    assert list(datos["sprint"]) == [
        "a_crear",
        "id",
        "capacity",
        "comprometido",
        "sprint_goal",
        "stories",
        "tomas",
        "capacity_superada",
        "incumplimientos",
    ]
    assert datos["rechazos_motor"] == [
        {"turno": 7, "agente": "qe", "pedido": "Tomo: US-9", "motivo": "no existe"}
    ]
    json.dumps(datos, ensure_ascii=False)


def test_un_acta_de_la_spec_003_sigue_armando_el_markdown():
    datos = a_dict(nueva_corrida())
    for clave in (
        "cadena",
        "vuelta",
        "contexto_recortado",
        "documento",
        "compuerta",
        "sprint",
        "rechazos_motor",
    ):
        del datos[clave]
    datos["resultados"] = [
        {
            "story": "US-1",
            "titulo": "T",
            "estado_final": "Prioritized",
            "story_points": None,
            "dor": {},
            "criterios_faltantes": [1],
            "pendiente": None,
        }
    ]
    texto = armar_markdown(datos)
    assert "US-1" in texto
    assert "## Resultado por story" in texto


def test_cerrar_actas_en_curso_encuentra_las_de_una_cadena(tmp_path):
    cadena = tmp_path / "2026-12-05_10-00-00_cadena"
    escribir_acta(cadena / ID, nueva_corrida(), lambda texto: texto)
    suelta = tmp_path / "2026-12-05_09-00-00_prueba"
    escribir_acta(suelta, nueva_corrida(id="2026-12-05_09-00-00_prueba"), lambda texto: texto)
    marcadas = cerrar_actas_en_curso(tmp_path, lambda texto: texto)
    assert sorted(marcadas) == sorted([ID, "2026-12-05_09-00-00_prueba"])
    assert leer_acta(cadena / ID / "acta.json")["como_termino"] == "interrumpida"


def test_escribir_documento_es_atomico_y_sin_secretos(tmp_path):
    ocultar = lambda texto: texto.replace("CLAVE-SECRETA-123", "***")  # noqa: E731
    carpeta = tmp_path / "acta"
    texto = "# Fundamentos\nclave CLAVE-SECRETA-123 ñ"
    escribir_documento(carpeta, "fundamentos.md", texto, ocultar)
    leido = (carpeta / "fundamentos.md").read_text(encoding="utf-8")
    assert "CLAVE-SECRETA-123" not in leido
    assert leido.startswith("# Fundamentos") and "ñ" in leido
    assert not list(carpeta.glob("*.tmp"))


def test_markdown_con_prioridad_y_motivo_de_dropped():
    corrida = nueva_corrida(como_termino="completa")
    corrida.resultados += [
        ResultadoStory(
            story="US-1",
            titulo="Una",
            estado_final="Prioritized",
            story_points=None,
            prioridad=1,
        ),
        ResultadoStory(
            story="US-2",
            titulo="Dos",
            estado_final="Dropped",
            story_points=None,
            prioridad=3,
            motivo_dropped="Fuera del alcance.",
        ),
        ResultadoStory(
            story="US-3", titulo="Tres", estado_final="Dropped", story_points=None, prioridad=4
        ),
    ]
    texto = armar_markdown(a_dict(corrida))
    assert "| Story | Título | Estado final | Prioridad | Story points |" in texto
    assert "| US-1 | Una | Prioritized | 1 | — |" in texto
    assert "- US-2: Fuera del alcance." in texto
    assert "- US-3: motivo no indicado" in texto


def test_markdown_de_compuerta_sprint_y_documento():
    corrida = nueva_corrida(como_termino="completa")
    corrida.pasos.append(RegistroPaso(numero="1", nombre="Doc", tipo="documento"))
    corrida.documento = "fundamentos.md"
    corrida.compuerta = Compuerta(
        candidatas=4,
        listas=3,
        porcentaje=75.0,
        umbral=90,
        cumplida=False,
        faltan=[{"story": "US-4", "titulo": "T", "estado": "Refining", "criterios_faltantes": [5]}],
    )
    corrida.sprint = SprintPlanning(
        a_crear={"nombre": "Sprint 1", "inicio": "2026-12-07", "fin": "2026-12-20", "capacity": 24},
        id="S-1",
        capacity=24,
        comprometido=8,
        sprint_goal="Goal de prueba.",
        stories=[
            {
                "story": "US-1",
                "titulo": "Una",
                "story_points": 8,
                "excepcion_dor": True,
                "motivo_excepcion_dor": "Se aclara en el sprint.",
            }
        ],
        tomas=[
            {"agente": "dev-ana", "story": "US-1", "aceptada": True, "motivo": None},
            {"agente": "qe", "story": "US-9", "aceptada": False, "motivo": "no existe"},
        ],
        incumplimientos=["el sprint no tiene sprint goal"],
    )
    texto = armar_markdown(a_dict(corrida))
    assert "## Compuerta" in texto
    assert "3 de 4 candidatas en Ready (75 %): no se cumplió (umbral: más del 90 %)." in texto
    assert "Faltan: US-4 — T (Refining; criterios 5)." in texto
    assert "## Sprint" in texto
    assert "- **Sprint goal**: Goal de prueba." in texto
    assert "- **Comprometido**: 8" in texto
    assert "| US-1 | Una | 8 | sí: Se aclara en el sprint. |" in texto
    assert "| Dev Ana | US-1 | aceptada | — |" in texto
    assert "| Quality Engineer | US-9 | rechazada | no existe |" in texto
    assert "- el sprint no tiene sprint goal" in texto
    assert "## Documento" in texto and "fundamentos.md" in texto
    sin = a_dict(nueva_corrida(como_termino="completa"))
    sin["pasos"] = [{**p, "tipo": "documento"} for p in a_dict(corrida)["pasos"]]
    assert "No se produjo el documento." in armar_markdown(sin)


# --- spec 010: las propuestas de la retrospectiva (T023) ---


def propuesta(**cambios):
    campos = {
        "id": "P1",
        "problema": "Se repite\nla consulta.",
        "evidencia": ["E3"],
        "cambio": "Aclararlo.",
        "archivo": "roles/po/instrucciones.md",
        "seccion": "Rol",
        "duenio": "po",
    } | cambios
    return Propuesta(**campos)


def markdown_con(propuestas, **cambios):
    corrida = nueva_corrida(propuestas=propuestas, **cambios)
    return armar_markdown(a_dict(corrida))


def test_el_acta_muestra_cada_propuesta_pendiente():
    texto = markdown_con(
        [
            propuesta(),
            propuesta(id="P2", evidencia=[], sin_evidencia=True, no_valida="dueño no admitido: x"),
        ],
        propuestas_fuera=1,
        faltantes_revision=["métricas (x)"],
    )
    assert "## Propuestas" in texto
    assert (
        "### P1 — pendiente\n\n- **Problema**: Se repite la consulta.\n- **Evidencia**: E3\n"
        "- **Cambio**: Aclararlo.\n- **Archivo**: roles/po/instrucciones.md, sección «Rol»\n"
        "- **Dueño**: po"
    ) in texto
    assert "- **Evidencia**: —\n" in texto
    assert "- **Marcas**: sin evidencia; no válida (dueño no admitido: x)" in texto
    assert "Quedaron fuera por el máximo: 1." in texto
    assert "Faltó al armar la revisión: métricas (x)." in texto


def test_sin_propuestas_dice_por_que():
    respondio = RegistroPaso(
        numero="4",
        nombre="Acciones",
        tipo="propuestas",
        turnos=[Turno(numero=1, agente="sm", resultado="paso", texto="Paso.")],
    )
    assert "El equipo no propuso cambios." in markdown_con([], pasos=[respondio])
    assert "No se llegaron a registrar propuestas." in markdown_con([])
    rechazo = RechazoMotor(turno=1, agente="sm", pedido="Mejorar.", motivo="falta Cambio")
    texto = markdown_con([], pasos=[respondio], rechazos_motor=[rechazo])
    assert "- Turno #1: falta Cambio" in texto and "no propuso cambios" not in texto


def test_las_demas_ceremonias_no_tienen_seccion_de_propuestas():
    datos = a_dict(nueva_corrida())
    assert datos["propuestas"] is None
    assert "## Propuestas" not in armar_markdown(datos)


def test_el_acta_dice_a_que_se_refiere_cada_codigo():
    detalles = {"E3": "eslabón 3 de la cadena, Refinement: acta c3/acta.md", "O1": "observación: x"}
    texto = markdown_con([propuesta(evidencia=["E3", "O1"], detalles=detalles)])
    assert (
        "- **Evidencia**: E3 (eslabón 3 de la cadena, Refinement: acta c3/acta.md); "
        "O1 (observación: x)\n"
    ) in texto
