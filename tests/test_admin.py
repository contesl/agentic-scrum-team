"""Comandos de administración: cargar-feature (US1, FR-007) y US9 (FR-030 a FR-034)."""

import re

import pytest
from conftest import sembrar_dor_completo, sembrar_feature, sembrar_sprint, sembrar_story

from tablero import admin
from tablero.almacen_sqlite import AlmacenSqlite

TEXTO_FEATURE = (
    "Agenda de turnos para la biblioteca\n"
    "\n"
    "Los socios quieren reservar una sala de lectura desde su casa.\n"
    "- Ver los horarios libres.\n"
    "- Cancelar una reserva.\n"
)


@pytest.fixture
def sistema(tmp_path):
    return {
        "tablero": {
            "host": "127.0.0.1",
            "puerto": 8100,
            "base_datos": str(tmp_path / "datos" / "tablero.db"),
            "copias": str(tmp_path / "datos" / "copias"),
        }
    }


@pytest.fixture
def tablero(sistema):
    """Abre el mismo tablero que usan los comandos, para verificar qué quedó."""
    return lambda: AlmacenSqlite(sistema["tablero"]["base_datos"])


def escribir(tmp_path, texto, nombre="feature.md"):
    ruta = tmp_path / nombre
    ruta.write_text(texto, encoding="utf-8")
    return ruta


def cargar(sistema, archivo, *opciones):
    return admin.main(["cargar-feature", str(archivo), *opciones], sistema=sistema)


def test_cargar_feature_valida(tmp_path, sistema, tablero, capsys):
    """US1 escenario 1 (FR-007): título = primera línea, descripción = texto completo."""
    codigo = cargar(sistema, escribir(tmp_path, TEXTO_FEATURE))

    assert codigo == 0
    salida = capsys.readouterr().out
    assert salida == 'Feature F-1 cargada: "Agenda de turnos para la biblioteca" (prioridad 3).\n'
    [feature] = tablero().listar_features()
    assert feature["id"] == "F-1"
    assert feature["titulo"] == "Agenda de turnos para la biblioteca"
    assert feature["descripcion"] == TEXTO_FEATURE
    assert feature["prioridad"] == 3


def test_cargar_feature_titulo_con_numeral(tmp_path, sistema, tablero):
    """Edge case: la primera línea `# Título` se guarda sin `#` ni espacios."""
    assert cargar(sistema, escribir(tmp_path, "#  Título con numeral  \n\nTexto.\n")) == 0
    [feature] = tablero().listar_features()
    assert feature["titulo"] == "Título con numeral"


def test_cargar_feature_con_prioridad(tmp_path, sistema, tablero, capsys):
    assert cargar(sistema, escribir(tmp_path, TEXTO_FEATURE), "--prioridad", "2") == 0
    assert "(prioridad 2)" in capsys.readouterr().out
    assert tablero().listar_features()[0]["prioridad"] == 2


def test_cargar_feature_prioridad_invalida(tmp_path, sistema, tablero):
    assert cargar(sistema, escribir(tmp_path, TEXTO_FEATURE), "--prioridad", "7") != 0
    assert tablero().listar_features() == []


def test_cargar_feature_archivo_inexistente(tmp_path, sistema, tablero, capsys):
    """US1 escenario 4: el comando falla, explica el problema y el tablero no cambia."""
    assert cargar(sistema, tmp_path / "no-esta.md") == 1
    error = capsys.readouterr().err
    assert "no-esta.md" in error
    assert "no existe" in error
    assert tablero().listar_features() == []


@pytest.mark.parametrize("texto", ["", "   \n\n  \n"])
def test_cargar_feature_archivo_vacio(tmp_path, sistema, tablero, capsys, texto):
    """US1 escenario 4."""
    assert cargar(sistema, escribir(tmp_path, texto)) == 1
    assert "vacío" in capsys.readouterr().err
    assert tablero().listar_features() == []


def test_cargar_feature_archivo_no_utf8(tmp_path, sistema, tablero, capsys):
    """US1 escenario 4."""
    ruta = tmp_path / "latin1.md"
    ruta.write_bytes("Título en latin-1\n".encode("latin-1"))
    assert cargar(sistema, ruta) == 1
    assert "UTF-8" in capsys.readouterr().err
    assert tablero().listar_features() == []


def test_cargar_feature_titulo_repetido(tmp_path, sistema, tablero, capsys):
    """US1 escenario 5 (FR-007): se rechaza, sugiere reiniciar y queda una sola Feature."""
    assert cargar(sistema, escribir(tmp_path, TEXTO_FEATURE)) == 0
    capsys.readouterr()

    otra = escribir(tmp_path, TEXTO_FEATURE + "\nOtro párrafo.\n", "copia.md")
    assert cargar(sistema, otra) == 1
    error = capsys.readouterr().err
    assert "Ya existe una Feature con el título" in error
    assert "reiniciá el tablero" in error
    assert len(tablero().listar_features()) == 1


def test_cargar_segunda_feature_con_otro_titulo(tmp_path, sistema, tablero, capsys):
    """Edge case: una segunda Feature con otro título se carga como F-2."""
    assert cargar(sistema, escribir(tmp_path, TEXTO_FEATURE)) == 0
    assert cargar(sistema, escribir(tmp_path, "Otra Feature\n\nTexto.\n", "otra.md")) == 0
    assert 'Feature F-2 cargada: "Otra Feature"' in capsys.readouterr().out
    assert [f["id"] for f in tablero().listar_features()] == ["F-1", "F-2"]


def test_cargar_feature_queda_en_historial(tmp_path, sistema, tablero):
    """La carga queda en el historial como intervención humana (FR-027)."""
    cargar(sistema, escribir(tmp_path, TEXTO_FEATURE))
    [entrada] = tablero().listar_historial()
    assert entrada["accion"] == "cargar_feature"
    assert entrada["elemento"] == "F-1"
    assert entrada["agente"] == "usuario"
    assert entrada["rol"] == "Usuario"
    assert entrada["resultado"] == "aceptado"
    assert entrada["intervencion_humana"] is True


def test_cargar_feature_rechazada_queda_en_historial(tmp_path, sistema, tablero):
    """Un título repetido es un rechazo: queda registrado (FR-028)."""
    archivo = escribir(tmp_path, TEXTO_FEATURE)
    cargar(sistema, archivo)
    cargar(sistema, archivo)
    entradas = tablero().listar_historial()
    assert [e["resultado"] for e in entradas] == ["aceptado", "rechazado"]
    assert "Ya existe una Feature" in entradas[1]["motivo_rechazo"]


# --- US9: preparar y guardar el tablero ---


@pytest.fixture
def con_datos(tablero):
    """Tablero con una Feature, un sprint, dos stories, un registro y una entrada de historial."""
    almacen = tablero()
    with almacen.transaccion():  # una sola escritura a disco: el sembrado es rápido
        feature = sembrar_feature(almacen)
        sprint = sembrar_sprint(almacen)
        sembrar_story(almacen, feature, estado="Prioritized", sprint=sprint)
        removida = sembrar_story(almacen, feature, estado="Dropped", story_points=3, riesgo=2)
        sembrar_dor_completo(almacen, removida)
        almacen.agregar_registro(
            {
                "id": almacen.siguiente_id("R"),
                "story": "US-1",
                "tipo": "riesgo",
                "descripcion": "Riesgo de prueba.",
                "responsable": "SM",
                "estado": "abierto",
                "creado": "2026-01-01T10:00:00-03:00",
                "cerrado": None,
            }
        )
        almacen.agregar_historial(
            {
                "momento": "2026-01-01T10:00:00-03:00",
                "agente": "po",
                "rol": "PO",
                "ceremonia": None,
                "elemento": "US-1",
                "accion": "crear_story",
                "cambios": [],
                "pedido": {},
                "resultado": "aceptado",
                "motivo_rechazo": None,
                "intervencion_humana": False,
            }
        )
    return almacen


def test_copia_guarda_todo_con_fecha_y_hora(sistema, con_datos, capsys):
    """US9 escenario 1 (FR-031)."""
    codigo = admin.main(["copia"], sistema=sistema)

    assert codigo == 0
    salida = capsys.readouterr().out.strip()
    ruta = re.search(r"(\S+tablero_\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}\.db)$", salida).group(1)
    assert salida == f"Copia guardada en {ruta}"
    copia = AlmacenSqlite(ruta)
    assert copia.listar_features() == con_datos.listar_features()
    assert copia.listar_stories() == con_datos.listar_stories()
    assert copia.listar_sprints() == con_datos.listar_sprints()
    assert copia.listar_registros("US-1") == con_datos.listar_registros("US-1")
    assert copia.listar_historial() == con_datos.listar_historial()
    assert copia.obtener_dor("US-2") == con_datos.obtener_dor("US-2")


def assert_tablero_vacio(almacen):
    assert almacen.listar_features() == []
    assert almacen.listar_stories() == []
    assert almacen.listar_sprints() == []
    assert almacen.listar_registros("US-1") == []
    assert almacen.listar_historial() == []
    assert almacen.siguiente_id("US") == "US-1"
    assert almacen.siguiente_id("F") == "F-1"


def test_reiniciar_con_si_vacia_el_tablero(sistema, con_datos, tablero, capsys):
    """US9 escenario 2 (FR-030, FR-012): vacío y la numeración vuelve a 1."""
    codigo = admin.main(["reiniciar", "--si"], sistema=sistema)

    assert codigo == 0
    assert capsys.readouterr().out.strip() == "Tablero vacío."
    assert_tablero_vacio(tablero())


def test_reiniciar_pide_confirmacion(sistema, con_datos, tablero, monkeypatch, capsys):
    preguntas = []
    monkeypatch.setattr("builtins.input", lambda pregunta: preguntas.append(pregunta) or " si ")

    assert admin.main(["reiniciar"], sistema=sistema) == 0

    assert preguntas == ["¿Seguro que querés vaciar el tablero? Escribí si para confirmar: "]
    assert_tablero_vacio(tablero())


@pytest.mark.parametrize("respuesta", ["no", "", "sí claro"])
def test_reiniciar_sin_confirmar_no_cambia_nada(
    sistema, con_datos, tablero, monkeypatch, capsys, respuesta
):
    monkeypatch.setattr("builtins.input", lambda pregunta: respuesta)

    assert admin.main(["reiniciar"], sistema=sistema) == 1

    assert "No se vació el tablero" in capsys.readouterr().err
    almacen = tablero()
    assert len(almacen.listar_stories()) == 2
    assert len(almacen.listar_historial()) == 1


def test_resumen(sistema, con_datos, capsys):
    """US9 escenario 3 (FR-032): los 11 estados alineados y el total."""
    assert admin.main(["resumen"], sistema=sistema) == 0

    lineas = capsys.readouterr().out.splitlines()
    assert lineas == [
        "Draft                  0",
        "Prioritized            1",
        "Refining               0",
        "Ready                  0",
        "Committed              0",
        "Building               0",
        "To Test                0",
        "Testing                0",
        "Verified               0",
        "Done                   0",
        "Dropped                1",
        "Total                  2",
    ]


def test_recuperar_una_story_dropped(sistema, con_datos, tablero, capsys):
    """US9 escenario 4 (FR-034): campos y DoR intactos, intervención humana en el historial."""
    antes = con_datos.obtener_story("US-2")

    codigo = admin.main(["recuperar", "US-2", "Prioritized"], sistema=sistema)

    assert codigo == 0
    assert capsys.readouterr().out.strip() == "Story US-2 recuperada: de Dropped a Prioritized."
    almacen = tablero()
    despues = almacen.obtener_story("US-2")
    assert despues["estado"] == "Prioritized"
    for campo in ("titulo", "descripcion", "story_points", "riesgo", "sprint", "prioridad"):
        assert despues[campo] == antes[campo]
    assert len(almacen.obtener_dor("US-2")) == 10
    entrada = almacen.listar_historial(story="US-2")[-1]
    assert entrada["accion"] == "recuperar_story"
    assert (entrada["agente"], entrada["rol"]) == ("usuario", "Usuario")
    assert entrada["intervencion_humana"] is True
    assert entrada["cambios"] == [{"campo": "estado", "antes": "Dropped", "despues": "Prioritized"}]


@pytest.mark.parametrize(
    ("argumentos", "mensaje"),
    [
        (
            ["US-1", "Draft"],
            "No se puede recuperar US-1: está en Prioritized y solo se "
            "recuperan stories en Dropped.",
        ),
        (["US-99", "Draft"], "No existe la story US-99."),
        (["US-2", "Archived"], "Estado inválido: Archived."),
        (["US-2", "Dropped"], "No se puede recuperar US-2 a Dropped: elegí otro estado."),
    ],
)
def test_recuperar_con_errores(sistema, con_datos, tablero, capsys, argumentos, mensaje):
    """US9 escenario 5: código 1, mensaje claro y nada cambia."""
    stories_antes = con_datos.listar_stories()

    assert admin.main(["recuperar", *argumentos], sistema=sistema) == 1

    assert capsys.readouterr().err.startswith(mensaje)
    assert tablero().listar_stories() == stories_antes


def test_los_datos_persisten_en_el_archivo(sistema, tablero):
    """FR-033: lo escrito con un almacén se lee con otro objeto sobre el mismo archivo."""
    primero = tablero()
    sembrar_story(primero, sembrar_feature(primero), estado="Prioritized")

    segundo = tablero()

    assert segundo.obtener_story("US-1")["estado"] == "Prioritized"
    assert segundo.obtener_feature("F-1")["titulo"] == "Feature de prueba"
