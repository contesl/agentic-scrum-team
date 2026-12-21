"""El script del experimento: ayuda, armado de comandos y archivos de entrada (spec 005, T050).

El script nunca se ejecuta contra un modelo: solo `--help` y sus funciones sin efectos.
"""

import subprocess
import sys

from test_sala_limpia import RAIZ_REPO

sys.path.insert(0, str(RAIZ_REPO / "scripts"))

import correr_experimento as experimento  # noqa: E402


def test_la_ayuda_funciona():
    proceso = subprocess.run(
        [sys.executable, str(RAIZ_REPO / "scripts" / "correr_experimento.py"), "--help"],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    assert proceso.returncode == 0
    assert "--continuar" in proceso.stdout and "--contra" in proceso.stdout


def test_la_cadena_nueva_no_limita_las_stories():
    assert experimento.comando_cadena(continuar=False) == [
        "cadena",
        "iniciar",
        "--requerimientos",
        "experimento/requerimientos-tecnicos.md",
    ]
    assert experimento.comando_cadena(continuar=True) == ["cadena", "continuar"]


def test_medir_con_y_sin_base():
    assert experimento.comando_medir("a", []) == ["medir", "a"]
    assert experimento.comando_medir("a", ["b", "c"]) == ["medir", "a", "--contra", "b", "c"]


def test_los_archivos_de_entrada_existen():
    assert experimento.FEATURE == "experimento/spec-001-entrada.md"
    assert experimento.REQUERIMIENTOS == "experimento/requerimientos-tecnicos.md"
    assert (RAIZ_REPO / experimento.FEATURE).is_file()
    assert (RAIZ_REPO / experimento.REQUERIMIENTOS).is_file()


def test_continuar_no_toca_el_tablero(monkeypatch):
    llamadas = []
    monkeypatch.setattr(experimento, "admin", lambda *a: llamadas.append(a) or "copia.db")
    assert experimento.preparar_tablero(continuar=True) is None
    assert llamadas == []
    experimento.preparar_tablero(continuar=False)
    assert [a[0] for a in llamadas] == ["copia", "reiniciar", "cargar-feature"]
