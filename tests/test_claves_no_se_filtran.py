"""Ninguna clave de agente aparece en actas, logs, base ni salida (spec 008, SC-003).

Corre la cadena completa con el modelo falso, con claves de prueba propias (conftest.CLAVES), y
busca cada una en todos los archivos del proyecto de prueba y en lo que salió por terminal.
"""

from pathlib import Path

import yaml
from conftest import CLAVE_A2A, CLAVES, sembrar_feature
from test_cadena_punta_a_punta import GUION, levantar_todos, preparar

import equipo.__main__ as comando


def buscar_claves(raiz, claves, texto_extra=""):
    """Lo que contiene alguna clave: archivos (como bytes) y el texto de la terminal."""
    buscadas = [clave.encode("utf-8") for clave in claves]
    encontrados = [
        str(archivo.relative_to(raiz))
        for archivo in raiz.rglob("*")
        if archivo.is_file() and any(clave in archivo.read_bytes() for clave in buscadas)
    ]
    if any(clave in texto_extra for clave in claves):
        encontrados.append("(salida de la terminal)")
    return encontrados


def test_la_busqueda_encuentra_una_clave_puesta_a_proposito(tmp_path):
    """Para que la prueba de abajo no pase vacía."""
    (tmp_path / "logs").mkdir()
    (tmp_path / "logs" / "po.log").write_text(f"Bearer {CLAVES['po']}", encoding="utf-8")
    (tmp_path / "limpio.md").write_text("nada", encoding="utf-8")
    assert buscar_claves(tmp_path, CLAVES.values()) == [str(Path("logs") / "po.log")]
    assert "(salida de la terminal)" in buscar_claves(tmp_path, [], "") + buscar_claves(
        tmp_path, CLAVES.values(), f"salió {CLAVES['sm']}"
    )


def test_ninguna_clave_aparece_en_actas_logs_base_ni_salida(
    proyecto, levantar_agente, servidor, monkeypatch, capsys
):
    preparar(proyecto)
    _, almacen = servidor
    sembrar_feature(almacen)
    guion = yaml.safe_load(GUION.read_text(encoding="utf-8"))
    monkeypatch.setattr(comando, "ESPERA_AVANCE", 0.05)
    requerimientos = proyecto / "requerimientos.md"
    requerimientos.write_text("Python y SQLite.\n", encoding="utf-8")

    primeros = levantar_todos(levantar_agente, guion["tramo-1"])
    comando.main(
        ["cadena", "iniciar", "--requerimientos", str(requerimientos), "--stories", "2"],
        raiz=proyecto,
    )
    for agente in primeros.values():
        agente.detener()
    segundos = levantar_todos(levantar_agente, guion["tramo-2"])
    # La aprobación viene activada: espera antes del Planning (3) y se aprueba con el comando.
    assert comando.main(["cadena", "continuar"], raiz=proyecto) == 3
    assert comando.main(["cadena", "aprobar"], raiz=proyecto) == 0

    # La cadena corrió autenticada: hubo cambios aceptados y ningún rechazo de identidad.
    historial = almacen.listar_historial()
    assert any(e["resultado"] == "aceptado" for e in historial)
    assert all(e["agente"] != "no autenticado" for e in historial)

    terminal = capsys.readouterr()
    texto = terminal.out + terminal.err
    texto += "".join(a.salida.getvalue() for a in (*primeros.values(), *segundos.values()))
    assert len(texto) > 0
    assert buscar_claves(proyecto, CLAVES.values(), texto) == []
    # La clave de A2A (spec 012) tiene un único lugar permitido: el archivo que deja el lanzador
    # para los comandos `equipo`. En ninguna acta, log, base ni salida.
    assert buscar_claves(proyecto, [CLAVE_A2A], texto) == [str(Path("datos") / "clave-a2a")]
