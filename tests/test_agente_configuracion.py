"""Configuración de roles y agentes, y validación al arrancar (US1)."""

import ast
import os
import shutil
import socket
from pathlib import Path

import pytest
from conftest import CLAVES, EQUIPO, editar_yaml, escribir_env, usar_tablero

from agente.__main__ import main
from agente.configuracion import cargar_agente, validar_herramientas
from agente.entorno import ErrorConfiguracion
from agente.herramientas import listar_herramientas_tablero

RAIZ_REPO = Path(__file__).resolve().parent.parent
CONSULTA = [
    "listar_features",
    "ver_feature",
    "listar_stories",
    "ver_story",
    "ver_resumen",
    "listar_sprints",
    "ver_sprint",
    "ver_historial",
]
TODOS = [*CONSULTA, "crear_registro", "cerrar_registro", "cambiar_estado"]
SM_Y_DEV_TEAM = ["registrar_dor", "asignar_sprint", "quitar_sprint", "marcar_bloqueo"]
DEV_TEAM = [*SM_Y_DEV_TEAM, "estimar_story", "tomar_story", "soltar_story"]
# Tabla de contracts/configuracion.md, escrita a mano.
HERRAMIENTAS_POR_ROL = {
    "SM": {*TODOS, *SM_Y_DEV_TEAM, "crear_sprint", "editar_sprint"},
    "PO": {*TODOS, "crear_story", "editar_story"},
    "TA": {*TODOS, *DEV_TEAM},
    "QE": {*TODOS, *DEV_TEAM},
    "Dev": {*TODOS, *DEV_TEAM},
}


def equipo_yaml(raiz):
    return raiz / "config" / "equipo.yaml"


def sistema_yaml(raiz):
    return raiz / "config" / "sistema.yaml"


def agente_yaml(raiz, rol="po"):
    return raiz / "roles" / rol / "agente.yaml"


def problemas(raiz, id="po"):
    with pytest.raises(ErrorConfiguracion) as error:
        cargar_agente(raiz, id)
    return error.value.problemas


# --- configuración válida ---


@pytest.mark.parametrize("id", EQUIPO)
def test_los_seis_agentes_cargan(proyecto, id):
    config = cargar_agente(proyecto, id)
    assert config.identidad == EQUIPO[id]
    assert config.url == f"http://127.0.0.1:{config.puerto}/"
    assert config.url_tablero.endswith("/mcp")
    assert config.descripcion and config.skills and config.herramientas
    assert EQUIPO[id].nombre in config.sistema


def test_ana_y_bruno_comparten_rol_y_difieren_en_personalidad(proyecto):
    ana, bruno = cargar_agente(proyecto, "dev-ana"), cargar_agente(proyecto, "dev-bruno")
    assert ana.herramientas == bruno.herramientas
    assert ana.skills == bruno.skills
    assert ana.puerto != bruno.puerto
    for config in (ana, bruno):
        assert "Instrucciones de prueba del rol dev." in config.sistema
    assert "Personalidad de prueba de Dev Ana." in ana.sistema
    assert "Personalidad de prueba de Dev Bruno." not in ana.sistema
    assert "Personalidad de prueba de Dev Bruno." in bruno.sistema


def test_orden_de_las_instrucciones(proyecto):
    conocimiento = proyecto / "roles" / "dev" / "conocimiento"
    (conocimiento / "b.txt").write_text("Texto bé.", encoding="utf-8")
    (conocimiento / "a.md").write_text("Texto a.", encoding="utf-8")
    (conocimiento / ".gitkeep").write_text("", encoding="utf-8")
    ajeno = proyecto / "roles" / "po" / "conocimiento" / "ajeno.md"
    ajeno.write_text("Conocimiento ajeno.", encoding="utf-8")

    sistema = cargar_agente(proyecto, "dev-ana").sistema

    partes = [
        "Sos Dev Ana",
        "Product Owner",
        "Instrucciones de prueba del rol dev.",
        "Personalidad de prueba de Dev Ana.",
        "a.md",
        "Texto a.",
        "b.txt",
        "Texto bé.",
    ]
    posiciones = [sistema.index(parte) for parte in partes]
    assert posiciones == sorted(posiciones)
    assert "Conocimiento ajeno." not in sistema
    assert ".gitkeep" not in sistema


def test_los_cambios_se_toman_al_volver_a_cargar(proyecto):
    carpeta = proyecto / "roles" / "dev"
    (carpeta / "instrucciones.md").write_text("Instrucciones nuevas.", encoding="utf-8")
    (carpeta / "conocimiento" / "nuevo.md").write_text("Conocimiento nuevo.", encoding="utf-8")

    def cambio(datos):
        for agente in datos["agentes"]:
            agente["personalidad"] = "Personalidad nueva."

    editar_yaml(equipo_yaml(proyecto), cambio)
    sistema = cargar_agente(proyecto, "dev-ana").sistema
    for texto in ("Instrucciones nuevas.", "Conocimiento nuevo.", "Personalidad nueva."):
        assert texto in sistema


def test_consultas_todos_menos_el_propio(proyecto):
    consultables = cargar_agente(proyecto, "dev-ana").consultables
    assert [c.id for c in consultables] == ["sm", "po", "ta", "qe", "dev-bruno"]
    po = consultables[1]
    assert (po.nombre, po.rol) == ("Product Owner", "PO")
    assert po.cuando_consultarlo == "Dudas de prueba sobre po."
    assert po.url == cargar_agente(proyecto, "po").url


def test_consultas_por_lista_descarta_el_propio_id(proyecto):
    editar_yaml(
        agente_yaml(proyecto, "dev"), lambda d: d.update(consultas=["dev-ana", "dev-bruno", "po"])
    )
    assert [c.id for c in cargar_agente(proyecto, "dev-ana").consultables] == ["dev-bruno", "po"]
    assert [c.id for c in cargar_agente(proyecto, "dev-bruno").consultables] == ["dev-ana", "po"]


def test_consultas_vacias_son_validas(proyecto):
    editar_yaml(agente_yaml(proyecto), lambda d: d.update(consultas=[]))
    assert cargar_agente(proyecto, "po").consultables == ()


def test_septimo_agente_solo_con_configuracion(proyecto):
    """SC-001: un agente nuevo con un rol existente no requiere código."""
    editar_yaml(
        equipo_yaml(proyecto),
        lambda d: d["agentes"].append({"id": "dev-caro", "nombre": "Dev Caro", "rol": "Dev"}),
    )
    editar_yaml(
        sistema_yaml(proyecto), lambda d: d["agentes"]["puertos"].update({"dev-caro": 1999})
    )
    caro = cargar_agente(proyecto, "dev-caro")
    assert caro.puerto == 1999
    assert caro.herramientas == cargar_agente(proyecto, "dev-ana").herramientas
    assert "dev-caro" in [c.id for c in cargar_agente(proyecto, "po").consultables]


def test_conocimiento_puede_faltar(proyecto):
    shutil.rmtree(proyecto / "roles" / "po" / "conocimiento")
    assert cargar_agente(proyecto, "po").sistema


# --- errores ---


def test_id_desconocido_lista_los_validos(proyecto):
    [problema] = problemas(proyecto, "nadie")
    assert "nadie" in problema and "config/equipo.yaml" in problema
    assert all(id in problema for id in EQUIPO)


def test_falta_la_carpeta_del_rol(proyecto):
    shutil.rmtree(proyecto / "roles" / "po")
    assert any("roles/po" in problema for problema in problemas(proyecto))


@pytest.mark.parametrize("archivo", ["instrucciones.md", "agente.yaml"])
@pytest.mark.parametrize("contenido", [None, "", "  \n"])
def test_archivo_obligatorio_faltante_o_vacio(proyecto, archivo, contenido):
    ruta = proyecto / "roles" / "po" / archivo
    if contenido is None:
        ruta.unlink()
    else:
        ruta.write_text(contenido, encoding="utf-8")
    [problema] = problemas(proyecto)
    assert f"roles/po/{archivo}" in problema


@pytest.mark.parametrize("archivo", ["roles/po/agente.yaml", "config/equipo.yaml"])
def test_yaml_mal_formado(proyecto, archivo):
    (proyecto / archivo).write_text("a: [", encoding="utf-8")
    assert any(archivo in problema for problema in problemas(proyecto))


@pytest.mark.parametrize("archivo", ["equipo.yaml", "sistema.yaml"])
def test_falta_un_archivo_de_config(proyecto, archivo):
    (proyecto / "config" / archivo).unlink()
    assert any(f"config/{archivo}" in problema for problema in problemas(proyecto))


@pytest.mark.parametrize(
    "dato", ["descripcion", "cuando_consultarlo", "skills", "herramientas", "consultas"]
)
def test_dato_faltante_en_agente_yaml(proyecto, dato):
    editar_yaml(agente_yaml(proyecto), lambda d: d.pop(dato))
    [problema] = problemas(proyecto)
    assert "roles/po/agente.yaml" in problema and dato in problema


@pytest.mark.parametrize("dato", ["id", "nombre", "descripcion", "etiquetas"])
def test_dato_faltante_en_una_skill(proyecto, dato):
    editar_yaml(agente_yaml(proyecto), lambda d: d["skills"][0].pop(dato))
    [problema] = problemas(proyecto)
    assert "roles/po/agente.yaml" in problema and "skill" in problema and dato in problema


@pytest.mark.parametrize(
    ("cambio", "esperado"),
    [
        ({"herramientas": ["ver_story", "ver_story"]}, "ver_story"),
        ({"herramientas": "ver_story"}, "herramientas"),
        ({"consultas": ["nadie"]}, "nadie"),
        ({"consultas": [["po"]]}, "consultas"),
        ({"consultas": "algunos"}, "consultas"),
        ({"skills": []}, "skills"),
        ({"descripcion": "  "}, "descripcion"),
    ],
)
def test_dato_invalido_en_agente_yaml(proyecto, cambio, esperado):
    editar_yaml(agente_yaml(proyecto), lambda d: d.update(cambio))
    [problema] = problemas(proyecto)
    assert "roles/po/agente.yaml" in problema and esperado in problema


def test_agente_yaml_invalido_en_el_rol_de_un_consultable(proyecto):
    editar_yaml(agente_yaml(proyecto, "qe"), lambda d: d.pop("cuando_consultarlo"))
    [problema] = problemas(proyecto)
    assert "roles/qe/agente.yaml" in problema and "cuando_consultarlo" in problema


def test_personalidad_vacia(proyecto):
    editar_yaml(equipo_yaml(proyecto), lambda d: d["agentes"][4].update(personalidad=" "))
    [problema] = problemas(proyecto, "dev-ana")
    assert "personalidad" in problema and "dev-ana" in problema
    assert "config/equipo.yaml" in problema


def test_conocimiento_de_otro_tipo(proyecto):
    (proyecto / "roles" / "po" / "conocimiento" / "guia.pdf").write_bytes(b"%PDF")
    [problema] = problemas(proyecto)
    assert "roles/po/conocimiento/guia.pdf" in problema and ".md" in problema


@pytest.mark.parametrize("puerto", [None, "8002", 80, 70000, True])
def test_puerto_de_agente_invalido(proyecto, puerto):
    def cambio(datos):
        if puerto is None:
            del datos["agentes"]["puertos"]["po"]
        else:
            datos["agentes"]["puertos"]["po"] = puerto

    editar_yaml(sistema_yaml(proyecto), cambio)
    [problema] = problemas(proyecto)
    assert "config/sistema.yaml" in problema and "'po'" in problema


@pytest.mark.parametrize("seccion", ["agentes", "lanzador"])
def test_falta_una_seccion_de_sistema_yaml(proyecto, seccion):
    editar_yaml(sistema_yaml(proyecto), lambda d: d.pop(seccion))
    assert any(seccion in p and "config/sistema.yaml" in p for p in problemas(proyecto))


@pytest.mark.parametrize("otro", ["sm", "tablero", "lanzador"])
def test_puerto_repetido(proyecto, otro):
    def cambio(datos):
        puerto = datos["agentes"]["puertos"]["po"]
        if otro == "sm":
            datos["agentes"]["puertos"]["sm"] = puerto
        else:
            datos[otro]["puerto"] = puerto

    editar_yaml(sistema_yaml(proyecto), cambio)
    [problema] = problemas(proyecto)
    assert "'po'" in problema and f"'{otro}'" in problema and "config/sistema.yaml" in problema


def test_varios_problemas_juntos(proyecto):
    (proyecto / "roles" / "po" / "instrucciones.md").unlink()
    editar_yaml(agente_yaml(proyecto), lambda d: d.update(consultas=["nadie"], descripcion=""))
    editar_yaml(sistema_yaml(proyecto), lambda d: d["agentes"]["puertos"].update(po=1))
    assert len(problemas(proyecto)) == 4


def test_validar_herramientas(proyecto):
    editar_yaml(agente_yaml(proyecto), lambda d: d["herramientas"].extend(["volar", "nadar"]))
    config = cargar_agente(proyecto, "po")
    assert validar_herramientas(config, set(config.herramientas)) == []
    encontrados = validar_herramientas(config, {"listar_features", "crear_story", "cambiar_estado"})
    assert len(encontrados) == 2
    assert "volar" in encontrados[0] and "nadar" in encontrados[1]
    assert all("roles/po/agente.yaml" in problema for problema in encontrados)


# --- configuración real del repo ---


@pytest.mark.parametrize("id", EQUIPO)
def test_configuracion_real(id):
    config = cargar_agente(RAIZ_REPO, id)
    assert set(config.herramientas) == HERRAMIENTAS_POR_ROL[config.identidad.rol]
    assert len(config.consultables) == 5
    assert "Respondé siempre en español" in config.sistema  # FR-011
    assert (config.personalidad is not None) == (config.identidad.rol == "Dev")


@pytest.mark.anyio
async def test_las_herramientas_reales_existen_en_el_tablero(servidor):
    url, _ = servidor
    disponibles = await listar_herramientas_tablero(url, "po", CLAVES["po"])
    for id in EQUIPO:
        assert validar_herramientas(cargar_agente(RAIZ_REPO, id), disponibles) == []


def test_sala_limpia():
    """Principio IV: nada del producto en la configuración de los roles."""
    archivos = [ruta for ruta in (RAIZ_REPO / "roles").rglob("*") if ruta.is_file()]
    assert archivos
    for ruta in [*archivos, equipo_yaml(RAIZ_REPO)]:
        texto = ruta.read_text(encoding="utf-8").lower()
        for palabra in ("psicocms", "psicólog", "psicolog", "paciente"):
            assert palabra not in texto, f"{ruta} menciona {palabra}"


# Del tablero, los agentes y el lanzador solo importan la configuración y las claves (spec 008:
# nombres de las variables de entorno y generación de las claves de cada levantada).
PERMITIDOS_DEL_TABLERO = {"tablero.configuracion", "tablero.claves"}


def test_el_modulo_de_claves_no_depende_del_resto_del_tablero():
    """Por eso se puede importar desde los agentes sin tocar el almacén (principio I)."""
    arbol = ast.parse((RAIZ_REPO / "tablero" / "claves.py").read_text(encoding="utf-8"))
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            modulos = [alias.name for alias in nodo.names]
        elif isinstance(nodo, ast.ImportFrom):
            modulos = [nodo.module or ""]
        else:
            continue
        assert all(modulo.split(".")[0] != "tablero" for modulo in modulos)


def test_los_agentes_no_acceden_al_almacen_del_tablero():
    """Principio I: del tablero solo se importa la lectura de configuración y las claves."""
    for ruta in [*(RAIZ_REPO / "agente").glob("*.py"), *(RAIZ_REPO / "equipo").glob("*.py")]:
        for nodo in ast.walk(ast.parse(ruta.read_text(encoding="utf-8"))):
            if isinstance(nodo, ast.Import):
                modulos = [alias.name for alias in nodo.names]
            elif isinstance(nodo, ast.ImportFrom) and nodo.module == "tablero":
                modulos = [f"tablero.{alias.name}" for alias in nodo.names]
            elif isinstance(nodo, ast.ImportFrom):
                modulos = [nodo.module or ""]
            else:
                continue
            for modulo in modulos:
                if modulo.split(".")[0] == "tablero":
                    assert modulo in PERMITIDOS_DEL_TABLERO, f"{ruta} importa {modulo}"


# --- arranque: python -m agente --agente <id> ---


@pytest.fixture(autouse=True)
def clave_del_lanzador(monkeypatch):
    """El lanzador le entrega a cada agente su clave y la de A2A en el entorno (specs 008 y 012)."""
    monkeypatch.setenv("AGENTE_CLAVE", CLAVES["po"])
    monkeypatch.setenv("A2A_CLAVE", "clave-a2a-de-prueba")


def no_servir(*_):
    raise AssertionError("No tenía que arrancar.")


def test_arranque_con_error_de_configuracion(proyecto, capsys):
    (proyecto / "roles" / "po" / "instrucciones.md").unlink()
    assert main(["--agente", "po"], raiz=proyecto, servir=no_servir) == 1
    assert "roles/po/instrucciones.md" in capsys.readouterr().err


def test_arranque_junta_errores_de_env_y_de_roles(proyecto, capsys):
    (proyecto / "roles" / "po" / "instrucciones.md").unlink()
    escribir_env(proyecto, MODELO_PROVEEDOR="otro")
    assert main(["--agente", "po"], raiz=proyecto, servir=no_servir) == 1
    error = capsys.readouterr().err
    assert "roles/po/instrucciones.md" in error and "MODELO_PROVEEDOR" in error


def test_arranque_con_guion_invalido(proyecto, capsys):
    (proyecto / "guion.yaml").unlink()
    assert main(["--agente", "po"], raiz=proyecto, servir=no_servir) == 1
    assert "guion.yaml" in capsys.readouterr().err


def test_arranque_sin_tablero(proyecto, capsys):
    assert main(["--agente", "po"], raiz=proyecto, servir=no_servir) == 1
    assert "uv run python -m equipo levantar" in capsys.readouterr().err


def test_arranque_con_herramienta_inexistente(proyecto, servidor, capsys):
    usar_tablero(proyecto, servidor[0])
    editar_yaml(agente_yaml(proyecto), lambda d: d["herramientas"].append("volar"))
    assert main(["--agente", "po"], raiz=proyecto, servir=no_servir) == 1
    assert "volar" in capsys.readouterr().err


def test_arranque_con_puerto_ocupado(proyecto, capsys):
    with socket.socket() as ocupado:
        ocupado.bind(("127.0.0.1", cargar_agente(proyecto, "po").puerto))
        ocupado.listen()
        assert main(["--agente", "po"], raiz=proyecto, servir=no_servir) == 1
    error = capsys.readouterr().err
    assert "puerto" in error and "ocupado" in error


def test_arranque_sin_agente(proyecto):
    with pytest.raises(SystemExit) as salida:
        main([], raiz=proyecto, servir=no_servir)
    assert salida.value.code == 2


def test_arranque_correcto(proyecto, servidor, capsys):
    usar_tablero(proyecto, servidor[0])
    servidos = []
    assert main(["--agente", "po"], raiz=proyecto, servir=lambda *a: servidos.append(a)) == 0
    assert len(servidos) == 1
    salida = capsys.readouterr().out
    config = cargar_agente(proyecto, "po")
    for texto in ("Product Owner", config.url, "falso", "guion.yaml"):
        assert texto in salida


def test_arranque_sin_clave_del_lanzador(proyecto, servidor, monkeypatch, capsys):
    """Spec 008: sin AGENTE_CLAVE el agente no arranca (un agente caído vuelve al levantar el
    equipo de nuevo, con claves nuevas)."""
    usar_tablero(proyecto, servidor[0])
    monkeypatch.delenv("AGENTE_CLAVE")
    assert main(["--agente", "po"], raiz=proyecto, servir=no_servir) == 1
    error = capsys.readouterr().err
    assert "AGENTE_CLAVE" in error and "equipo levantar" in error


def test_arranque_toma_la_clave_y_la_saca_del_entorno(proyecto, servidor):
    usar_tablero(proyecto, servidor[0])
    servidos = []
    assert main(["--agente", "po"], raiz=proyecto, servir=lambda *a: servidos.append(a)) == 0
    config, entorno, *_ = servidos[0]
    assert config.clave_tablero == CLAVES["po"]
    assert CLAVES["po"] in entorno.secretos  # el registro la oculta
    assert CLAVES["po"] not in repr(config) + repr(entorno)
    assert "AGENTE_CLAVE" not in os.environ
    # la clave de A2A (spec 012) se toma igual: la usa el servidor, el registro la oculta
    assert config.clave_a2a == "clave-a2a-de-prueba"
    assert "clave-a2a-de-prueba" in entorno.secretos
    assert "clave-a2a-de-prueba" not in repr(config) + repr(entorno)
    assert "A2A_CLAVE" not in os.environ


def test_cargar_agente_no_lee_el_entorno(proyecto):
    assert cargar_agente(proyecto, "po").clave_tablero == ""


# --- facilita (spec 003, T022) ---


def test_facilita_es_opcional(proyecto):
    assert cargar_agente(proyecto, "po").facilita == ()
    assert cargar_agente(proyecto, "sm").facilita == ("prueba",)


@pytest.mark.parametrize(
    ("valor", "esperado"),
    [
        (["retro"], "la ceremonia 'retro' de 'facilita' no existe en ceremonias/"),
        ("prueba", "'facilita' tiene que ser una lista de nombres de ceremonias"),
        ([""], "'facilita' tiene que ser una lista de nombres de ceremonias"),
    ],
)
def test_facilita_invalido(proyecto, valor, esperado):
    editar_yaml(agente_yaml(proyecto, "sm"), lambda d: d.update(facilita=valor))
    assert f"roles/sm/agente.yaml: {esperado}." in problemas(proyecto, "sm")


def test_agenda_invalida_impide_arrancar(proyecto, capsys):
    editar_yaml(proyecto / "ceremonias" / "prueba.yaml", lambda d: d.pop("objetivo"))
    assert main(["--agente", "sm"], raiz=proyecto, servir=no_servir) == 1
    assert "ceremonias/prueba.yaml: falta 'objetivo'." in capsys.readouterr().err


def test_agenda_invalida_se_informa_junto_con_lo_demas(proyecto, capsys):
    editar_yaml(proyecto / "ceremonias" / "prueba.yaml", lambda d: d.pop("objetivo"))
    escribir_env(proyecto, MODELO_PROVEEDOR="otro")
    assert main(["--agente", "sm"], raiz=proyecto, servir=no_servir) == 1
    error = capsys.readouterr().err
    assert "falta 'objetivo'" in error and "MODELO_PROVEEDOR" in error


def test_solo_el_sm_facilita_en_el_repo_real():
    facilitan = {id: cargar_agente(RAIZ_REPO, id).facilita for id in EQUIPO}
    del_sm = (
        "refinement",
        "fundamentos",
        "story-writing",
        "prioritization",
        "planning",
        "retrospectiva",
        "cadena",
    )
    assert facilitan == {id: (del_sm if id == "sm" else ()) for id in EQUIPO}


# --- tamaño del conocimiento (spec 003, US7, FR-030) ---


def test_el_conocimiento_no_puede_superar_el_limite(proyecto, capsys):
    (proyecto / "roles" / "po" / "conocimiento" / "proceso.md").write_text(
        "x" * 120, encoding="utf-8"
    )
    escribir_env(
        proyecto,
        MODELO_PROVEEDOR="falso",
        MODELO_GUION="guion.yaml",
        MAX_CARACTERES_CONOCIMIENTO=100,
    )
    assert main(["--agente", "po"], raiz=proyecto, servir=no_servir) == 1
    assert (
        "roles/po/conocimiento/ tiene 120 caracteres; el máximo es 100 "
        "(MAX_CARACTERES_CONOCIMIENTO)." in capsys.readouterr().err
    )


def test_el_conocimiento_en_el_limite_arranca(proyecto, servidor, capsys):
    usar_tablero(proyecto, servidor[0])
    (proyecto / "roles" / "po" / "conocimiento" / "proceso.md").write_text(
        "x" * 100, encoding="utf-8"
    )
    escribir_env(
        proyecto,
        MODELO_PROVEEDOR="falso",
        MODELO_GUION="guion.yaml",
        MAX_CARACTERES_CONOCIMIENTO=100,
    )
    assert main(["--agente", "po"], raiz=proyecto, servir=lambda *a: None) == 0


def test_sin_a2a_clave_el_agente_no_arranca(proyecto, monkeypatch, capsys):
    """Spec 012: sin la clave de A2A de la levantada el agente no atiende, así que no arranca."""
    monkeypatch.delenv("A2A_CLAVE")
    assert main(["--agente", "po"], raiz=proyecto, servir=no_servir) == 1
    error = capsys.readouterr().err
    assert "A2A_CLAVE" in error and "equipo levantar" in error

