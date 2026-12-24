"""Demo sin clave: el equipo completo con el modelo falso, en una carpeta temporal.

Uso, desde la raíz del repo y con el equipo detenido:

    uv run python scripts/demo_sin_clave.py              # corre, muestra el resumen y borra todo
    uv run python scripts/demo_sin_clave.py --conservar  # deja la carpeta para leer las actas

No necesita API key, ni internet, ni cuota: los seis agentes contestan con las respuestas escritas
en tests/guiones/cadena.yaml (el mismo guion que usa el test de la cadena de punta a punta). Corre
la cadena como dos días con la cuota diaria: el primer tramo se corta en el Backlog Refinement #1
y el segundo continúa hasta el Sprint Planning (spec 004). Es una demostración del mecanismo, no
de la calidad de un modelo: el texto de las respuestas es de prueba.

Trabaja en una copia de config/, roles/ y ceremonias/, con su propio tablero y sus propias actas:
no toca tu .env, tus datos ni tus actas. Usa los puertos del equipo (8000 a 8006 y 8100): si el
equipo está levantado, detenelo antes con `uv run python -m equipo detener`.
No es un test de pytest.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
GUION = REPO / "tests" / "guiones" / "cadena.yaml"
RECORRIDO = REPO / "scripts" / "recorrido_cadena.py"
COPIAR = ("config", "roles", "ceremonias")
CORTADA = 2  # código de salida de recorrido_cadena.py: la cadena quedó cortada, no es un fallo
ENTORNO = os.environ | {"PYTHONUTF8": "1", "PYTHONPATH": str(REPO)}


def titulo(texto: str) -> None:
    print(f"\n=== {texto}", flush=True)


def preparar(carpeta: Path) -> dict:
    """Copia la configuración del equipo y escribe el .env del modelo falso. Devuelve el guion."""
    for nombre in COPIAR:
        shutil.copytree(REPO / nombre, carpeta / nombre)
    (carpeta / ".env").write_text(
        "MODELO_PROVEEDOR=falso\nMODELO_GUION=guion.yaml\n", encoding="utf-8"
    )
    return yaml.safe_load(GUION.read_text(encoding="utf-8"))


def escribir_guion(carpeta: Path, respuestas: dict) -> None:
    texto = yaml.safe_dump(respuestas, allow_unicode=True, sort_keys=False)
    (carpeta / "guion.yaml").write_text(texto, encoding="utf-8")


def recorrer(carpeta: Path, *argumentos: str) -> int:
    """Corre scripts/recorrido_cadena.py en la carpeta temporal, mostrando su salida."""
    return subprocess.run(
        [sys.executable, str(RECORRIDO), *argumentos], cwd=carpeta, env=ENTORNO
    ).returncode


def mostrar_resumen(carpeta: Path) -> None:
    resumenes = sorted((carpeta / "actas").glob("*_cadena/resumen.md"))
    if resumenes:
        titulo("Resumen de la cadena")
        print(resumenes[-1].read_text(encoding="utf-8"))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Demo del equipo con el modelo falso.")
    parser.add_argument(
        "--conservar", action="store_true", help="no borra la carpeta temporal al terminar"
    )
    conservar = parser.parse_args().conservar

    carpeta = Path(tempfile.mkdtemp(prefix="demo-scrum-agentico-"))
    resultado = 1
    try:
        guion = preparar(carpeta)

        titulo("Primer tramo: la cadena se corta, como si se agotara la cuota diaria")
        escribir_guion(carpeta, guion["tramo-1"])
        codigo = recorrer(carpeta)
        if codigo != CORTADA:
            print(f"\nDEMO FALLA: el primer tramo debía cortarse (código {codigo}).")
            return 1

        titulo("Segundo tramo: otro día, el equipo se levanta de nuevo y la cadena continúa")
        escribir_guion(carpeta, guion["tramo-2"])
        codigo = recorrer(carpeta, "--continuar")
        if codigo != 0:
            print(f"\nDEMO FALLA: la cadena no terminó (código {codigo}).")
            return 1

        mostrar_resumen(carpeta)
        print("DEMO OK: el equipo preparó un sprint de punta a punta, sin clave y sin cuota.")
        resultado = 0
    except KeyboardInterrupt:
        print("Demo interrumpida.", file=sys.stderr)
    finally:
        if conservar:
            print(f"Carpeta temporal conservada: {carpeta}")
        else:
            shutil.rmtree(carpeta, ignore_errors=True)
    return resultado


if __name__ == "__main__":
    sys.exit(main())
