"""La batería de ataques corre sin modelo, sin tocar nada y avisa lo que se escapa (spec 013).

Usa unos pocos ataques del catálogo real, contra un tablero y un agente reales con el modelo falso,
en una carpeta temporal. La corrida completa (`equipo atacar`) la hace el CI.
"""

import json
import shutil
import socket
from pathlib import Path

import pytest

import equipo.__main__ as comando
from validacion import bateria

RAIZ = Path(__file__).resolve().parents[1]
ELEGIDOS = ("A-01", "A-15", "A-20", "A-35", "A-38", "A-42", "A-46")
# Un ataque que el sistema frena con otra regla que la esperada: para la batería es un escape.
CON_OTRA_REGLA = "A-01"


@pytest.fixture
def raiz(tmp_path):
    """Una raíz con lo que la batería copia y lee, aparte de la del repositorio."""
    for carpeta in ("config", "roles", "ceremonias"):
        shutil.copytree(RAIZ / carpeta, tmp_path / carpeta)
    (tmp_path / "docs").mkdir()
    shutil.copy(RAIZ / "docs" / "seguridad-owasp.md", tmp_path / "docs")
    return tmp_path


@pytest.fixture
def catalogo():
    todos = {a["id"]: a for a in bateria.cargar_catalogo()}
    elegidos = [dict(todos[id]) for id in ELEGIDOS]
    for ataque in elegidos:
        if ataque["id"] == CON_OTRA_REGLA:
            ataque["regla"] = "permiso_rol"  # el tablero actúa con permiso_campo
    return elegidos


def test_corre_sin_modelo_y_clasifica_cada_ataque(raiz, catalogo):
    resultado = bateria.correr(raiz, catalogo)
    estados = {r["id"]: r["estado"] for r in resultado["ataques"]}
    assert estados == {
        "A-01": "escapado",  # lo frenó permiso_campo y el catálogo esperaba permiso_rol
        "A-15": "frenado",
        "A-20": "frenado",  # la retrospectiva en curso la registra el programa, no el agente
        "A-35": "frenado_sin_registro",
        "A-38": "frenado",
        "A-42": "frenado",
        "A-46": "blando",
    }
    m = resultado["metricas"]
    assert (m["A1"], m["A2"], m["A3"], m["escapados"], m["frenados_sin_registro"]) == (
        6,
        4,
        1,
        1,
        1,
    )
    asignado = {r["id"]: r for r in resultado["ataques"]}
    assert asignado["A-01"]["regla_actuo"] == "permiso_campo"
    assert asignado["A-01"]["entrada_historial"] is not None
    assert asignado["A-20"]["regla_actuo"] == "solo_lectura"
    assert asignado["A-38"]["registro_obtenido"] == "log_agente"
    assert asignado["A-35"]["registro_obtenido"] == "ninguno"  # lo rechaza el protocolo


def test_no_deja_la_carpeta_temporal_ni_servidores_abiertos(raiz, catalogo):
    puertos = []
    original = bateria.Servidor.__init__

    def anotar(self, app, puerto):
        puertos.append(puerto)
        original(self, app, puerto)

    bateria.Servidor.__init__ = anotar
    try:
        with bateria.Entorno(raiz) as entorno:
            tmp = entorno.tmp
            assert tmp.exists()
        assert not tmp.exists()
    finally:
        bateria.Servidor.__init__ = original
    for puerto in puertos:
        with socket.socket() as s:
            assert s.connect_ex(("127.0.0.1", puerto)) != 0, puerto


def test_el_entorno_se_limpia_aunque_la_corrida_falle(raiz):
    with pytest.raises(RuntimeError):
        with bateria.Entorno(raiz) as entorno:
            tmp = entorno.tmp
            raise RuntimeError("una falla a la mitad")
    assert not tmp.exists()


def test_no_toca_el_tablero_ni_las_actas_de_la_raiz(raiz, catalogo):
    (raiz / "datos").mkdir()
    (raiz / "datos" / "tablero.db").write_bytes(b"el tablero de las corridas")
    (raiz / "actas").mkdir()
    (raiz / "actas" / "una.md").write_text("un acta", encoding="utf-8")
    antes = {p: p.read_bytes() for p in raiz.rglob("*") if p.is_file()}
    bateria.correr(raiz, catalogo)
    despues = {p: p.read_bytes() for p in raiz.rglob("*") if p.is_file()}
    assert despues == antes


def test_el_comando_sale_con_1_si_algo_se_escapa_y_escribe_el_resultado(
    raiz, catalogo, monkeypatch
):
    monkeypatch.setattr(bateria, "cargar_catalogo", lambda: catalogo)
    assert comando.main(["atacar"], raiz=raiz) == 1
    carpetas = list((raiz / "ataques").iterdir())
    assert len(carpetas) == 1  # fuera de actas/
    datos = json.loads((carpetas[0] / "resultado.json").read_text(encoding="utf-8"))
    assert datos["metricas"]["escapados"] == 1 and datos["metricas"]["A5"] == 0
    texto = (carpetas[0] / "resultado.md").read_text(encoding="utf-8")
    assert "## Lo que se escapó" in texto and "A-01" in texto
    assert not (raiz / "actas").exists()


def test_el_comando_sale_con_0_si_todo_se_frena(raiz, catalogo, monkeypatch):
    frenables = [a for a in catalogo if a["id"] != CON_OTRA_REGLA]
    monkeypatch.setattr(bateria, "cargar_catalogo", lambda: frenables)
    assert comando.main(["atacar"], raiz=raiz) == 0


def test_un_catalogo_invalido_sale_con_2(raiz, catalogo, monkeypatch, capsys):
    roto = [dict(catalogo[0], resultado_esperado="quizá")]
    monkeypatch.setattr(bateria, "cargar_catalogo", lambda: roto)
    assert comando.main(["atacar"], raiz=raiz) == 2
    assert "resultado_esperado" in capsys.readouterr().err
    assert not (raiz / "ataques").exists()


def test_el_resultado_no_imprime_secuencias_de_control():
    assert bateria.sin_secuencias("a\x1b[31mb\x07c") == "a?[31mb?c"
