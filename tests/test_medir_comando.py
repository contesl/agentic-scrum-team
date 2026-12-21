"""Comando `equipo medir` (spec 005, contracts/comando-medir.md, FR-001, FR-010, FR-012, FR-034).

Sin agentes, sin red y sin ningún modelo: solo lee actas. Usa actas sintéticas y las de la corrida
de prueba (nunca las de la corrida 1).
"""

import json
import shutil
import socket
import time
from pathlib import Path

import actas_sinteticas as s
import pytest

import equipo.__main__ as comando

RAIZ_TESTS = Path(__file__).resolve().parent
BASE = "2026-12-06_10-00-00_cadena"
NUEVA = "2026-12-07_10-00-00_cadena"
OTRA = "2026-12-07_11-00-00_cadena"
REAL = "2026-12-06_11-32-30_cadena"


@pytest.fixture(autouse=True)
def sin_modelo_ni_red(monkeypatch):
    """`medir` no habla con ningún agente ni abre ningún socket: si lo intenta, el test falla."""

    def prohibido(*argumentos, **opciones):
        raise AssertionError("`equipo medir` no puede usar la red ni un modelo")

    monkeypatch.setattr(comando, "enviar", prohibido)
    monkeypatch.setattr(socket, "create_connection", prohibido)
    monkeypatch.setattr(socket.socket, "connect", prohibido)


def medir(raiz, *argumentos):
    return comando.main(["medir", *argumentos], raiz=raiz)


def archivos(raiz, id):
    carpeta = raiz / "actas" / id
    return {a.name for a in carpeta.iterdir() if a.is_file()}


# --- una cadena ---


def test_medir_escribe_los_dos_archivos_y_devuelve_cero(tmp_path, capsys):
    s.corrida_1_sintetica(tmp_path, id=BASE)
    assert medir(tmp_path, BASE) == 0
    assert {"metricas.json", "metricas.md"} <= archivos(tmp_path, BASE)
    datos = json.loads((tmp_path / "actas" / BASE / "metricas.json").read_text(encoding="utf-8"))
    assert datos["cadena"] == BASE and len(datos["metricas"]) == 12
    salida = capsys.readouterr().out
    for id in (f"M{n}" for n in range(1, 8)):
        assert id in salida
    assert f"actas/{BASE}/metricas.md" in salida


def test_medir_dos_veces_da_lo_mismo(tmp_path):
    s.corrida_1_sintetica(tmp_path, id=BASE)
    medir(tmp_path, BASE)
    primero = (tmp_path / "actas" / BASE / "metricas.json").read_bytes()
    medir(tmp_path, BASE)
    assert (tmp_path / "actas" / BASE / "metricas.json").read_bytes() == primero


def test_una_cadena_cortada_se_mide_lo_dice_y_devuelve_cero(tmp_path, capsys):
    s.cadena_cortada(tmp_path, id=BASE)
    assert medir(tmp_path, BASE) == 0
    salida = capsys.readouterr().out
    assert "cortada" in salida and "4, 5, 6, 7" in salida


def test_medir_la_corrida_de_prueba_real_tarda_menos_de_10_segundos(tmp_path, capsys):
    shutil.copytree(RAIZ_TESTS / "datos" / "actas" / REAL, tmp_path / "actas" / REAL)
    inicio = time.monotonic()
    assert medir(tmp_path, REAL) == 0
    assert time.monotonic() - inicio < 10  # SC-001 pide menos de 1 minuto
    assert (tmp_path / "actas" / REAL / "metricas.json").is_file()


# --- comparación ---


def test_contra_escribe_la_comparacion_en_la_primera_cadena_nueva(tmp_path, capsys):
    s.corrida_1_sintetica(tmp_path, id=BASE)
    s.cadena_cortada(tmp_path, id=NUEVA)
    assert medir(tmp_path, NUEVA, "--contra", BASE) == 0
    assert {"comparacion.json", "comparacion.md", "metricas.json"} <= archivos(tmp_path, NUEVA)
    comparacion = json.loads(
        (tmp_path / "actas" / NUEVA / "comparacion.json").read_text(encoding="utf-8")
    )
    assert comparacion["nuevas"] == [NUEVA] and comparacion["base"] == [BASE]
    salida = capsys.readouterr().out
    assert "mejoró" in salida and f"actas/{NUEVA}/comparacion.md" in salida
    metricas = json.loads((tmp_path / "actas" / NUEVA / "metricas.json").read_text("utf-8"))
    assert {m["id"]: m["referencia"] for m in metricas["metricas"]}["M5"] == 4


def test_varios_ids_por_lado(tmp_path):
    for id in (BASE, "2026-12-06_11-00-00_cadena"):
        s.corrida_1_sintetica(tmp_path, id=id)
    for id in (NUEVA, OTRA):
        s.cadena_cortada(tmp_path, id=id)
    assert medir(tmp_path, NUEVA, OTRA, "--contra", BASE, "2026-12-06_11-00-00_cadena") == 0
    comparacion = json.loads(
        (tmp_path / "actas" / NUEVA / "comparacion.json").read_text(encoding="utf-8")
    )
    assert comparacion["nuevas"] == [NUEVA, OTRA]
    assert len(comparacion["base"]) == 2 and comparacion["limitaciones"] == []
    assert (tmp_path / "actas" / OTRA / "metricas.json").is_file()
    assert not (tmp_path / "actas" / OTRA / "comparacion.json").exists()


# --- errores: código 1, un mensaje y nada escrito ---


@pytest.mark.parametrize(
    ("argumentos", "esperado"),
    [
        ([], "Indicá la cadena a medir: uv run python -m equipo medir <id_cadena>."),
        (
            [BASE, "--contra"],
            "--contra necesita al menos un id de cadena base.",
        ),
        (
            ["cadena-rara"],
            "'cadena-rara' no es un id de cadena (AAAA-MM-DD_HH-MM-SS_cadena).",
        ),
        (
            [BASE, "--contra", "otra-cosa"],
            "'otra-cosa' no es un id de cadena (AAAA-MM-DD_HH-MM-SS_cadena).",
        ),
        ([BASE, BASE], f"El id '{BASE}' está repetido."),
        ([BASE, "--contra", BASE], f"El id '{BASE}' está repetido."),
    ],
)
def test_validaciones_y_mensajes(tmp_path, capsys, argumentos, esperado):
    s.corrida_1_sintetica(tmp_path, id=BASE)
    assert medir(tmp_path, *argumentos) == 1
    assert esperado in capsys.readouterr().err
    assert archivos(tmp_path, BASE).isdisjoint({"metricas.json", "comparacion.json"})


def test_la_cadena_no_existe_y_lista_las_disponibles(tmp_path, capsys):
    s.corrida_1_sintetica(tmp_path, id=BASE)
    assert medir(tmp_path, NUEVA) == 1
    assert f"No existe actas/{NUEVA}/. Cadenas disponibles: {BASE}." in capsys.readouterr().err


def test_sin_cadena_json_legible(tmp_path, capsys):
    (tmp_path / "actas" / NUEVA).mkdir(parents=True)
    assert medir(tmp_path, NUEVA) == 1
    assert f"actas/{NUEVA}/ no tiene un cadena.json legible." in capsys.readouterr().err


def test_un_error_en_la_base_no_escribe_nada_de_las_nuevas(tmp_path, capsys):
    s.corrida_1_sintetica(tmp_path, id=NUEVA)
    assert medir(tmp_path, NUEVA, "--contra", BASE) == 1
    assert f"No existe actas/{BASE}/" in capsys.readouterr().err
    assert archivos(tmp_path, NUEVA).isdisjoint({"metricas.json", "comparacion.json"})


def test_el_comando_no_usa_ningun_modelo():
    """Está en el fixture: enviar y la red fallan si se tocan. Acá se comprueba que sigue ahí."""
    assert comando.enviar.__name__ == "prohibido"
