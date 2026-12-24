"""Lectura y validación de .env (FR-026, FR-028, FR-029, FR-031)."""

from dataclasses import replace
from pathlib import Path

import pytest

from agente.entorno import VARIABLES, ErrorConfiguracion, cargar_entorno, leer_env

RAIZ_REPO = Path(__file__).resolve().parent.parent
CLAVE = "sk-ant-clave-de-prueba"
URL_GEMINI = "https://generativelanguage.googleapis.com/v1beta/openai"
COMPATIBLE = f"MODELO_PROVEEDOR=compatible\nCOMPATIBLE_MODELO=m\nCOMPATIBLE_API_KEY={CLAVE}\n"


def escribir(raiz, texto, codificacion="utf-8"):
    (raiz / ".env").write_text(texto, encoding=codificacion)
    return raiz


def problemas(raiz):
    with pytest.raises(ErrorConfiguracion) as error:
        cargar_entorno(raiz)
    return error.value.problemas


# --- leer_env ---


def test_leer_env_formato(tmp_path):
    escribir(
        tmp_path,
        "# comentario\n"
        "\n"
        "SIMPLE=uno\n"
        "  ESPACIOS  =  dos palabras  \n"
        'DOBLES="con # y ñ"\n'
        "SIMPLES='tres'\n"
        "CON_IGUAL=a=b=c\n"
        "VACIA=\n"
        "linea sin igual\n",
    )
    assert leer_env(tmp_path / ".env") == {
        "SIMPLE": "uno",
        "ESPACIOS": "dos palabras",
        "DOBLES": "con # y ñ",
        "SIMPLES": "tres",
        "CON_IGUAL": "a=b=c",
        "VACIA": "",
    }


def test_leer_env_con_bom(tmp_path):
    escribir(tmp_path, "PRIMERA=1\n", codificacion="utf-8-sig")
    assert leer_env(tmp_path / ".env") == {"PRIMERA": "1"}


def test_leer_env_inexistente(tmp_path):
    assert leer_env(tmp_path / ".env") == {}


# --- valores por defecto ---


@pytest.mark.parametrize("texto", [None, "".join(f"{nombre}=\n" for nombre in VARIABLES)])
def test_valores_por_defecto(tmp_path, texto):
    """Archivo ausente o variables vacías: valores de la tabla del contrato."""
    if texto is not None:
        escribir(tmp_path, texto)
    entorno = cargar_entorno(tmp_path)
    assert entorno.modelo_proveedor == "ollama"
    assert entorno.modelo_guion is None
    assert entorno.ollama_url == "http://127.0.0.1:11434"
    assert entorno.ollama_modelo == "qwen3:8b"
    assert entorno.ollama_razonamiento is True
    assert entorno.ollama_contexto == 16384
    assert entorno.compatible_url == URL_GEMINI
    assert entorno.compatible_modelo is None
    assert entorno.compatible_api_key is None
    assert entorno.compatible_contexto == 32768
    assert entorno.claude_modelo == "claude-opus-5-5"
    assert entorno.claude_esfuerzo == "medium"
    assert entorno.anthropic_api_key is None
    assert entorno.max_llamadas_herramientas == 10
    assert entorno.max_tokens_respuesta == 4096
    assert entorno.max_profundidad_consultas == 2
    assert entorno.tiempo_maximo_modelo == 300
    assert entorno.tiempo_maximo_consulta == 600
    assert entorno.tiempo_maximo_mensaje == 1800
    assert entorno.tiempo_maximo_arranque == 60
    assert entorno.tiempo_maximo_turno == 600
    assert entorno.max_caracteres_conocimiento == 12000
    assert entorno.max_caracteres_contexto == 24000
    assert entorno.max_entradas_historial == 6


def test_max_tokens_por_defecto_con_claude(tmp_path):
    escribir(tmp_path, f"MODELO_PROVEEDOR=claude\nANTHROPIC_API_KEY={CLAVE}\n")
    assert cargar_entorno(tmp_path).max_tokens_respuesta == 16000


def test_valores_por_defecto_con_compatible(tmp_path):
    """FR-028a"""
    entorno = cargar_entorno(escribir(tmp_path, COMPATIBLE))
    assert (entorno.compatible_modelo, entorno.compatible_api_key) == ("m", CLAVE)
    assert (entorno.compatible_url, entorno.compatible_contexto) == (URL_GEMINI, 32768)
    assert entorno.max_tokens_respuesta == 4096


@pytest.mark.parametrize("url", ["http://otro.prueba/v1", "http://otro.prueba/v1/"])
def test_url_compatible_con_o_sin_barra_final(tmp_path, url):
    escribir(tmp_path, f"{COMPATIBLE}COMPATIBLE_URL={url}\n")
    assert cargar_entorno(tmp_path).compatible_url == "http://otro.prueba/v1"


def test_valores_del_archivo(tmp_path):
    escribir(
        tmp_path,
        "OLLAMA_MODELO=otro:1b\nOLLAMA_RAZONAMIENTO=no\nMAX_PROFUNDIDAD_CONSULTAS=0\n"
        "MAX_TOKENS_RESPUESTA=1000\nTIEMPO_MAXIMO_MODELO=1.5\n",
    )
    entorno = cargar_entorno(tmp_path)
    assert entorno.ollama_modelo == "otro:1b"
    assert entorno.ollama_razonamiento is False
    assert entorno.max_profundidad_consultas == 0
    assert entorno.max_tokens_respuesta == 1000
    assert entorno.tiempo_maximo_modelo == 1.5


def test_no_lee_el_entorno_del_sistema(tmp_path, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", CLAVE)
    monkeypatch.setenv("COMPATIBLE_API_KEY", CLAVE)
    monkeypatch.setenv("MODELO_PROVEEDOR", "claude")
    entorno = cargar_entorno(tmp_path)
    assert entorno.modelo_proveedor == "ollama"
    assert entorno.anthropic_api_key is None
    assert entorno.compatible_api_key is None


# --- errores ---


@pytest.mark.parametrize(
    ("texto", "esperados"),
    [
        ("MODELO_PROVEEDOR=otro", ["MODELO_PROVEEDOR", "otro", "compatible", "claude"]),
        ("MODELO_PROVEEDOR=falso", ["MODELO_GUION"]),
        ("MODELO_PROVEEDOR=claude", ["ANTHROPIC_API_KEY"]),
        ("MAX_LLAMADAS_HERRAMIENTAS=muchas", ["MAX_LLAMADAS_HERRAMIENTAS", "muchas"]),
        ("MAX_LLAMADAS_HERRAMIENTAS=0", ["MAX_LLAMADAS_HERRAMIENTAS"]),
        ("MAX_TOKENS_RESPUESTA=0", ["MAX_TOKENS_RESPUESTA"]),
        ("MAX_PROFUNDIDAD_CONSULTAS=-1", ["MAX_PROFUNDIDAD_CONSULTAS"]),
        ("TIEMPO_MAXIMO_MODELO=rato", ["TIEMPO_MAXIMO_MODELO", "rato"]),
        ("TIEMPO_MAXIMO_CONSULTA=0", ["TIEMPO_MAXIMO_CONSULTA"]),
        ("TIEMPO_MAXIMO_MENSAJE=nan", ["TIEMPO_MAXIMO_MENSAJE"]),
        ("TIEMPO_MAXIMO_ARRANQUE=inf", ["TIEMPO_MAXIMO_ARRANQUE"]),
        ("TIEMPO_MAXIMO_TURNO=0", ["TIEMPO_MAXIMO_TURNO"]),
        ("TIEMPO_MAXIMO_TURNO=rato", ["TIEMPO_MAXIMO_TURNO", "rato"]),
        ("MAX_CARACTERES_CONOCIMIENTO=0", ["MAX_CARACTERES_CONOCIMIENTO"]),
        ("MAX_CARACTERES_CONOCIMIENTO=mucho", ["MAX_CARACTERES_CONOCIMIENTO", "mucho"]),
        ("MAX_CARACTERES_CONTEXTO=0", ["MAX_CARACTERES_CONTEXTO"]),
        ("MAX_CARACTERES_CONTEXTO=mucho", ["MAX_CARACTERES_CONTEXTO", "mucho"]),
        ("MAX_ENTRADAS_HISTORIAL=0", ["MAX_ENTRADAS_HISTORIAL", "'0'", "1 o más"]),
        ("MAX_ENTRADAS_HISTORIAL=mucho", ["MAX_ENTRADAS_HISTORIAL", "mucho"]),
        ("OLLAMA_CONTEXTO=4096", ["OLLAMA_CONTEXTO", "MAX_TOKENS_RESPUESTA"]),
        ("OLLAMA_RAZONAMIENTO=quizas", ["OLLAMA_RAZONAMIENTO", "si", "no"]),
        ("CLAUDE_ESFUERZO=mucho", ["CLAUDE_ESFUERZO", "medium", "ninguno"]),
        ("OLLAMA_URL=localhost", ["OLLAMA_URL"]),
        (f"{COMPATIBLE}COMPATIBLE_MODELO=", ["COMPATIBLE_MODELO"]),
        (f"{COMPATIBLE}COMPATIBLE_API_KEY=", ["COMPATIBLE_API_KEY"]),
        (f"{COMPATIBLE}COMPATIBLE_URL=localhost", ["COMPATIBLE_URL"]),
        (f"{COMPATIBLE}COMPATIBLE_CONTEXTO=4096", ["COMPATIBLE_CONTEXTO", "MAX_TOKENS_RESPUESTA"]),
    ],
)
def test_errores_nombran_la_variable(tmp_path, texto, esperados):
    [problema] = problemas(escribir(tmp_path, texto + "\n"))
    for esperado in esperados:
        assert esperado in problema
    assert CLAVE not in problema


def test_contexto_de_ollama_no_importa_con_otro_proveedor(tmp_path):
    escribir(
        tmp_path,
        f"MODELO_PROVEEDOR=claude\nANTHROPIC_API_KEY={CLAVE}\nMAX_TOKENS_RESPUESTA=20000\n",
    )
    assert cargar_entorno(tmp_path).max_tokens_respuesta == 20000


def test_varios_errores_juntos(tmp_path):
    escribir(tmp_path, "MODELO_PROVEEDOR=claude\nMAX_LLAMADAS_HERRAMIENTAS=x\nOLLAMA_CONTEXTO=y\n")
    with pytest.raises(ErrorConfiguracion) as error:
        cargar_entorno(tmp_path)
    assert len(error.value.problemas) == 3
    assert str(error.value).splitlines() == error.value.problemas


# --- secretos ---


def test_la_api_key_no_se_muestra(tmp_path):
    escribir(tmp_path, f"MODELO_PROVEEDOR=claude\nANTHROPIC_API_KEY={CLAVE}\n")
    entorno = cargar_entorno(tmp_path)
    assert entorno.anthropic_api_key == CLAVE
    assert CLAVE not in repr(entorno)

    escribir(tmp_path, f"MODELO_PROVEEDOR=otro\nANTHROPIC_API_KEY={CLAVE}\n")
    assert CLAVE not in "\n".join(problemas(tmp_path))


def test_la_clave_del_tablero_no_se_muestra_y_es_un_secreto(tmp_path):
    entorno = replace(cargar_entorno(escribir(tmp_path, "")), clave_tablero="clave-de-tablero")
    assert "clave-de-tablero" in entorno.secretos
    assert "clave-de-tablero" not in repr(entorno)


def test_la_api_key_compatible_no_se_muestra(tmp_path):
    assert CLAVE not in repr(cargar_entorno(escribir(tmp_path, COMPATIBLE)))


def test_env_example_tiene_todas_las_variables_vacias():
    variables = leer_env(RAIZ_REPO / ".env.example")
    assert variables == dict.fromkeys(VARIABLES, "")
