"""Configuración (config/*.yaml), resolución de identidad y formato de ceremonia (FR-001)."""

import pytest

from tablero.configuracion import (
    Identidad,
    cargar_equipo,
    cargar_sistema,
    resolver_identidad,
    validar_ceremonia,
)

SISTEMA_VALIDO = """\
tablero:
  host: 127.0.0.1
  puerto: 8100
  base_datos: datos/tablero.db
  copias: datos/copias
"""

EQUIPO_VALIDO = """\
agentes:
  - id: sm
    nombre: Scrum Master
    rol: SM
  - id: dev-ana
    nombre: Dev Ana
    rol: Dev
"""


def escribir(tmp_path, nombre, texto):
    ruta = tmp_path / nombre
    ruta.write_text(texto, encoding="utf-8")
    return ruta


# --- sistema.yaml ---


def test_sistema_valido(tmp_path):
    sistema = cargar_sistema(escribir(tmp_path, "sistema.yaml", SISTEMA_VALIDO))
    assert sistema["tablero"]["host"] == "127.0.0.1"
    assert sistema["tablero"]["puerto"] == 8100
    assert sistema["tablero"]["base_datos"] == "datos/tablero.db"


@pytest.mark.parametrize("campo", ["host", "puerto"])
def test_sistema_sin_campo_obligatorio_dice_que_falta(tmp_path, campo):
    texto = "\n".join(linea for linea in SISTEMA_VALIDO.splitlines() if campo not in linea)
    with pytest.raises(ValueError, match=campo):
        cargar_sistema(escribir(tmp_path, "sistema.yaml", texto))


@pytest.mark.parametrize("puerto", ["ochenta", "80", "70000", "8100.5"])
def test_sistema_puerto_invalido(tmp_path, puerto):
    texto = SISTEMA_VALIDO.replace("8100", puerto)
    with pytest.raises(ValueError, match="puerto"):
        cargar_sistema(escribir(tmp_path, "sistema.yaml", texto))


# --- equipo.yaml ---


def test_equipo_valido(tmp_path):
    equipo = cargar_equipo(escribir(tmp_path, "equipo.yaml", EQUIPO_VALIDO))
    assert equipo["dev-ana"] == Identidad("dev-ana", "Dev Ana", "Dev")
    assert set(equipo) == {"sm", "dev-ana"}


def test_equipo_id_repetido(tmp_path):
    texto = EQUIPO_VALIDO + "  - id: sm\n    nombre: Otro\n    rol: SM\n"
    with pytest.raises(ValueError, match="sm"):
        cargar_equipo(escribir(tmp_path, "equipo.yaml", texto))


def test_equipo_rol_invalido(tmp_path):
    texto = EQUIPO_VALIDO.replace("rol: Dev", "rol: Jefe")
    with pytest.raises(ValueError, match="Jefe"):
        cargar_equipo(escribir(tmp_path, "equipo.yaml", texto))


def test_equipo_id_usuario_reservado(tmp_path):
    texto = EQUIPO_VALIDO.replace("id: dev-ana", "id: usuario")
    with pytest.raises(ValueError, match="usuario"):
        cargar_equipo(escribir(tmp_path, "equipo.yaml", texto))


# --- resolver_identidad (FR-001) ---


@pytest.fixture
def equipo_chico():
    return {
        "sm": Identidad("sm", "Scrum Master", "SM"),
        "dev-ana": Identidad("dev-ana", "Dev Ana", "Dev"),
    }


CLAVES_CHICAS = {"sm": "clave-de-prueba-sm", "dev-ana": "clave-de-prueba-dev-ana"}


def pedido(agente, clave):
    return {"X-Agente": agente, "Authorization": f"Bearer {clave}"}


def test_resolver_identidad_valida(equipo_chico):
    identidad = resolver_identidad(
        pedido("dev-ana", CLAVES_CHICAS["dev-ana"]), equipo_chico, CLAVES_CHICAS
    )
    assert identidad == Identidad("dev-ana", "Dev Ana", "Dev")


@pytest.mark.parametrize(
    "encabezados",
    [
        {},
        {"X-Agente": "sm"},
        {"X-Agente": "sm", "Authorization": ""},
        {"X-Agente": "sm", "Authorization": "Bearer"},
        {"X-Agente": "sm", "Authorization": "Bearer   "},
        {"X-Agente": "sm", "Authorization": "clave-de-prueba-sm"},
        {"X-Agente": "sm", "Authorization": "Basic clave-de-prueba-sm"},
    ],
)
def test_resolver_identidad_sin_clave(equipo_chico, encabezados):
    motivo = resolver_identidad(encabezados, equipo_chico, CLAVES_CHICAS)
    assert motivo == "Pedido rechazado: falta la clave del agente."


@pytest.mark.parametrize(
    "encabezados",
    [
        pedido("sm", "inventada"),
        pedido("sm", CLAVES_CHICAS["dev-ana"]),  # la clave de otro agente
        pedido("intruso", "inventada"),
        {"Authorization": f"Bearer {CLAVES_CHICAS['sm']}"},  # sin decir quién es
    ],
)
def test_resolver_identidad_no_comprobada_da_siempre_el_mismo_mensaje(equipo_chico, encabezados):
    motivo = resolver_identidad(encabezados, equipo_chico, CLAVES_CHICAS)
    assert motivo == "Pedido rechazado: la identidad no pudo comprobarse."


def test_resolver_identidad_clave_de_un_agente_que_no_es_del_equipo(equipo_chico):
    claves = CLAVES_CHICAS | {"fantasma": "clave-de-prueba-fantasma"}
    motivo = resolver_identidad(pedido("fantasma", claves["fantasma"]), equipo_chico, claves)
    assert motivo == "Pedido rechazado: la identidad no pudo comprobarse."


@pytest.mark.parametrize(
    ("agente", "autorizacion"),
    [
        ("x-agente", "authorization"),
        ("X-AGENTE", "AUTHORIZATION"),
        ("X-Agente", "Authorization"),
    ],
)
def test_resolver_identidad_encabezados_sin_distinguir_mayusculas(
    equipo_chico, agente, autorizacion
):
    encabezados = {agente: "sm", autorizacion: "bearer clave-de-prueba-sm"}
    assert resolver_identidad(encabezados, equipo_chico, CLAVES_CHICAS).rol == "SM"


# --- validar_ceremonia ---


def test_ceremonia_valida():
    assert validar_ceremonia("2026-11-13_10-00-00_refinement") is None
    assert validar_ceremonia("2026-11-13_10-00-00_sprint-planning") is None
    assert validar_ceremonia(None) is None


@pytest.mark.parametrize(
    "valor",
    ["refinement", "2026-11-13_refinement", "2026-11-13_10-00-00_Refinement", ""],
)
def test_ceremonia_invalida(valor):
    motivo = validar_ceremonia(valor)
    assert isinstance(motivo, str)
    assert "ceremonia" in motivo.lower()
