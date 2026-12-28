"""Claves de los agentes (spec 008): generar, leer del entorno y comprobar. Claves de prueba."""

import json

import pytest

from tablero import claves as modulo
from tablero.claves import (
    borrar_clave_a2a,
    clave_a2a_valida,
    generar_clave_a2a,
    generar_claves,
    guardar_clave_a2a,
    identificar,
    leer_clave_a2a,
    leer_claves,
)

IDS = ["sm", "po", "dev-ana"]


def test_generar_da_una_clave_distinta_por_agente():
    generadas = generar_claves(IDS)
    assert set(generadas) == set(IDS)
    assert len(set(generadas.values())) == len(IDS)
    assert all(len(clave) >= 32 for clave in generadas.values())


def test_generar_da_claves_nuevas_en_cada_llamada():
    primera, segunda = generar_claves(IDS), generar_claves(IDS)
    assert not set(primera.values()) & set(segunda.values())


def entorno(valor):
    return {} if valor is None else {"TABLERO_CLAVES": valor}


def test_leer_devuelve_el_mapa():
    mapa = {"sm": "clave-sm", "po": "clave-po"}
    assert leer_claves(entorno(json.dumps(mapa)), IDS) == mapa


@pytest.mark.parametrize(
    ("valor", "texto"),
    [
        (None, "Falta la variable de entorno TABLERO_CLAVES"),
        ("   ", "Falta la variable de entorno TABLERO_CLAVES"),
        ("{no es json", "no tiene el formato esperado"),
        ('["sm"]', "está vacía"),
        ("{}", "está vacía"),
        ('{"intruso": "x"}', "no son del equipo: intruso"),
        ('{"sm": ""}', "claves vacías para: sm"),
        ('{"sm": 7}', "claves vacías para: sm"),
    ],
)
def test_leer_rechaza_lo_que_no_sirve(valor, texto):
    with pytest.raises(ValueError, match=texto):
        leer_claves(entorno(valor), IDS)


MAPA = {"sm": "clave-sm", "po": "clave-po", "dev-ana": "clave-ana"}


def test_identificar_devuelve_el_dueno():
    assert identificar(MAPA, "clave-po") == "po"
    assert identificar(MAPA, "clave-ana") == "dev-ana"


@pytest.mark.parametrize("recibida", ["", "inventada", "clave-po ", "clave-pp", "CLAVE-PO"])
def test_identificar_no_acepta_lo_que_no_coincide(recibida):
    assert identificar(MAPA, recibida) is None


def test_identificar_compara_todas_las_claves_en_tiempo_constante(monkeypatch):
    llamadas = []
    original = modulo.hmac.compare_digest

    def espia(a, b):
        llamadas.append((a, b))
        return original(a, b)

    monkeypatch.setattr(modulo.hmac, "compare_digest", espia)
    assert identificar(MAPA, "clave-sm") == "sm"  # la primera del mapa: igual mira las tres
    assert len(llamadas) == len(MAPA)


# --- clave de A2A de la levantada (spec 012) ---


def test_la_clave_de_a2a_se_guarda_se_lee_y_se_borra(tmp_path):
    assert leer_clave_a2a(tmp_path) is None
    clave = generar_clave_a2a()
    guardar_clave_a2a(tmp_path, clave)
    assert leer_clave_a2a(tmp_path) == clave
    nueva = generar_clave_a2a()
    guardar_clave_a2a(tmp_path, nueva)  # una levantada nueva reemplaza la anterior
    assert leer_clave_a2a(tmp_path) == nueva != clave
    borrar_clave_a2a(tmp_path)
    assert leer_clave_a2a(tmp_path) is None
    borrar_clave_a2a(tmp_path)  # borrar de nuevo no es un error


def test_comprobar_la_clave_de_a2a():
    assert clave_a2a_valida("abc", "abc")
    assert not clave_a2a_valida("abc", "abd")
    assert not clave_a2a_valida("abc", "")
    assert not clave_a2a_valida("", "")  # sin clave configurada nada vale
