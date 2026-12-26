"""Comandos `tablero.admin verificar` y `equipo verificar` (spec 009, contracts/comandos.md)."""

import json
import sqlite3

import actas_sinteticas
import pytest
import yaml
from conftest import editar_yaml, escribir_yaml, sembrar_feature
from test_cadena_punta_a_punta import GUION, levantar_todos, preparar
from test_integridad_historial import HISTORIAL_ANTERIOR, entrada

import equipo.__main__ as comando
from ceremonia.acta_cadena import escribir_acta_cadena
from ceremonia.cadena import ConfigCadena, Eslabon, crear_estado
from ceremonia.compuerta import Parametros
from ceremonia.huellas import calcular_huellas
from tablero import admin
from tablero.almacen_sqlite import AlmacenSqlite

CORRIDA = "2026-12-24_10-05-00_fundamentos"


@pytest.fixture
def raiz(tmp_path, monkeypatch):
    (tmp_path / "config").mkdir()
    escribir_yaml(
        tmp_path / "config" / "sistema.yaml",
        {
            "tablero": {
                "host": "127.0.0.1",
                "puerto": 8100,
                "base_datos": "datos/tablero.db",
                "copias": "datos/copias",
            }
        },
    )
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def almacen(raiz):
    almacen = AlmacenSqlite(raiz / "datos" / "tablero.db")
    for n in (1, 2, 3):
        almacen.agregar_historial(entrada(n))
    return almacen


def sistema(raiz):
    return {"tablero": {"base_datos": str(raiz / "datos" / "tablero.db")}}


def sql(raiz, texto, *parametros):
    con = sqlite3.connect(raiz / "datos" / "tablero.db")
    con.execute(texto, parametros)
    con.commit()
    con.close()


def cerrar_cadena(raiz, id, almacen=None, estado="terminada", huellas=True, ancla=None):
    """Una cadena con sus actas, cerrada como la deja el runner."""
    carpeta = raiz / "actas" / id
    (carpeta / CORRIDA).mkdir(parents=True)
    (carpeta / "requerimientos.md").write_text("Requerimientos", encoding="utf-8")
    (carpeta / "fundamentos.md").write_text("Fundamentos", encoding="utf-8")
    (carpeta / CORRIDA / "acta.json").write_text('{"a": 1}', encoding="utf-8")
    (carpeta / CORRIDA / "acta.md").write_text("# Acta", encoding="utf-8")
    config = ConfigCadena(
        "Objetivo.", Parametros(), (Eslabon(0, "fundamentos"),), {"fundamentos": "F"}
    )
    cadena = crear_estado(id, config, "req.md", [], "falso", "guion.yaml")
    cadena.estado = estado
    if huellas:
        cadena.huellas = calcular_huellas(carpeta)
    cadena.historial = ancla or (almacen.resumen_integridad() if almacen else None)
    escribir_acta_cadena(carpeta, cadena, lambda texto: texto)
    return carpeta


def verificar_admin(raiz, capsys, *argumentos):
    codigo = admin.main(["verificar", *argumentos], sistema=sistema(raiz))
    return codigo, capsys.readouterr().out


# --- tablero.admin verificar ---


def test_un_historial_sin_alteraciones_esta_integro(raiz, almacen, capsys):
    codigo, salida = verificar_admin(raiz, capsys)
    assert codigo == 0
    assert "Historial íntegro: 3 entradas verificadas (0 anteriores sin hash)." in salida


def test_una_entrada_alterada_se_senala(raiz, almacen, capsys):
    sql(raiz, "UPDATE historial SET accion = 'otra' WHERE id = 2")
    codigo, salida = verificar_admin(raiz, capsys)
    assert codigo == 1
    assert "Historial alterado: la entrada 2 no coincide con su hash." in salida


def test_una_entrada_borrada_rompe_la_cadena_en_la_siguiente(raiz, almacen, capsys):
    sql(raiz, "DELETE FROM historial WHERE id = 2")
    codigo, salida = verificar_admin(raiz, capsys)
    assert codigo == 1
    assert "la cadena se rompe en la entrada 3" in salida


def test_una_entrada_que_perdio_su_hash(raiz, almacen, capsys):
    sql(raiz, "UPDATE historial SET hash = NULL WHERE id = 3")
    codigo, salida = verificar_admin(raiz, capsys)
    assert codigo == 1 and "la entrada 3 perdió su hash" in salida


def test_el_recorte_del_final_lo_detecta_el_ancla_de_la_cadena(raiz, almacen, capsys):
    cerrar_cadena(raiz, "c1", almacen)
    sql(raiz, "DELETE FROM historial WHERE id = 3")
    codigo, salida = verificar_admin(raiz, capsys)
    assert codigo == 1
    assert "Historial recortado o reescrito: la cadena c1 anotó la entrada 3" in salida


def test_lo_escrito_despues_del_cierre_no_es_un_recorte(raiz, almacen, capsys):
    cerrar_cadena(raiz, "c1", almacen)
    almacen.agregar_historial(entrada(4))
    codigo, salida = verificar_admin(raiz, capsys)
    assert codigo == 0 and "4 entradas verificadas" in salida


def test_una_cadena_de_otra_epoca_avisa_y_no_falla(raiz, almacen, capsys):
    ancla = almacen.resumen_integridad() | {"origen": "otro"}
    cerrar_cadena(raiz, "c1", ancla=ancla)
    codigo, salida = verificar_admin(raiz, capsys)
    assert codigo == 0
    assert "La cadena c1 es de otra época del tablero: su ancla no es comparable." in salida


def test_una_cadena_sin_ancla_avisa_y_no_falla(raiz, almacen, capsys):
    cerrar_cadena(raiz, "c1")
    codigo, salida = verificar_admin(raiz, capsys)
    assert codigo == 0 and "Cadenas sin ancla del historial: c1." in salida
    codigo, salida = verificar_admin(raiz, capsys, "--cadena", "c1")
    assert codigo == 0 and "La cadena c1 no tiene ancla del historial." in salida


def test_con_cadena_compara_solo_el_ancla_de_esa_cadena(raiz, almacen, capsys):
    cerrar_cadena(raiz, "c1", almacen)
    sql(raiz, "DELETE FROM historial WHERE id = 3")
    cerrar_cadena(raiz, "c2", almacen)  # ancla tomada después del recorte
    assert verificar_admin(raiz, capsys, "--cadena", "c2")[0] == 0
    assert verificar_admin(raiz, capsys, "--cadena", "c1")[0] == 1
    assert verificar_admin(raiz, capsys)[0] == 1
    codigo, salida = verificar_admin(raiz, capsys, "--cadena", "nada")
    assert (codigo, salida.strip()) == (1, "No existe la cadena nada.")


def test_verificar_no_modifica_la_base_ni_migra_una_anterior(raiz, capsys):
    ruta = raiz / "datos" / "tablero.db"
    ruta.parent.mkdir()
    con = sqlite3.connect(ruta)
    con.executescript(HISTORIAL_ANTERIOR)
    con.execute(
        "INSERT INTO historial (momento, agente, rol, accion, cambios, pedido, resultado) "
        "VALUES ('2026-12-01T10:00:00-03:00', 'po', 'PO', 'x', '[]', '{}', 'aceptado')"
    )
    con.commit()
    con.close()
    antes = ruta.read_bytes()

    codigo, salida = verificar_admin(raiz, capsys)

    assert codigo == 0
    assert "Historial íntegro: 0 entradas verificadas (1 anteriores sin hash)." in salida
    assert ruta.read_bytes() == antes


def test_sin_base_del_tablero(raiz, capsys):
    codigo, salida = verificar_admin(raiz, capsys)
    assert codigo == 1 and "No existe la base del tablero" in salida


# --- equipo verificar ---


def verificar_equipo(raiz, capsys, id):
    codigo = comando.main(["verificar", id], raiz=raiz)
    return codigo, capsys.readouterr().out


def test_una_cadena_integra(raiz, almacen, capsys):
    cerrar_cadena(raiz, "c1", almacen)
    codigo, salida = verificar_equipo(raiz, capsys, "c1")
    assert codigo == 0
    assert "Cadena c1 íntegra: 5 archivos verificados. cadena.json: " in salida
    assert "Historial íntegro" in salida


@pytest.mark.parametrize(
    ("alterar", "esperado"),
    [
        (lambda c: (c / "fundamentos.md").write_text("alterado", encoding="utf-8"),
         "modificado: fundamentos.md"),
        (lambda c: (c / "resumen.md").write_text("alterado", encoding="utf-8"),
         "modificado: resumen.md"),
        (lambda c: (c / CORRIDA / "acta.md").unlink(), f"falta: {CORRIDA}/acta.md"),
        (lambda c: (c / "intruso.md").write_text("x", encoding="utf-8"), "agregado: intruso.md"),
    ],
)  # fmt: skip
def test_un_archivo_alterado_se_senala(raiz, almacen, capsys, alterar, esperado):
    carpeta = cerrar_cadena(raiz, "c1", almacen)
    alterar(carpeta)
    codigo, salida = verificar_equipo(raiz, capsys, "c1")
    assert codigo == 1
    assert esperado in salida
    assert "íntegra" not in salida


def test_el_recorte_del_historial_tambien_falla_aunque_las_actas_esten_bien(raiz, almacen, capsys):
    cerrar_cadena(raiz, "c1", almacen)
    sql(raiz, "DELETE FROM historial WHERE id = 3")
    codigo, salida = verificar_equipo(raiz, capsys, "c1")
    assert codigo == 1
    assert "anotó la entrada 3" in salida


def test_ancla_de_otra_epoca_avisa_y_la_cadena_sigue_integra(raiz, almacen, capsys):
    cerrar_cadena(raiz, "c1", ancla=almacen.resumen_integridad() | {"origen": "otro"})
    codigo, salida = verificar_equipo(raiz, capsys, "c1")
    assert codigo == 0
    assert "otra época" in salida and "Cadena c1 íntegra" in salida


@pytest.mark.parametrize("estado", ["en_curso", "cortada", "esperando_aprobacion"])
def test_una_cadena_no_cerrada(raiz, almacen, capsys, estado):
    cerrar_cadena(raiz, "c1", almacen, estado=estado, huellas=False)
    codigo, salida = verificar_equipo(raiz, capsys, "c1")
    assert codigo == 1
    assert salida.strip() == "La cadena c1 todavía no está cerrada: no hay nada que verificar."


def test_una_cadena_anterior_a_las_huellas(raiz, almacen, capsys):
    cerrar_cadena(raiz, "c1", huellas=False)
    codigo, salida = verificar_equipo(raiz, capsys, "c1")
    assert codigo == 1
    assert salida.strip() == "La cadena c1 es anterior a las huellas: no se puede verificar."


def test_una_cadena_inexistente(raiz, almacen, capsys):
    codigo, salida = verificar_equipo(raiz, capsys, "nada")
    assert (codigo, salida.strip()) == (1, "No existe la cadena nada.")


def test_medir_despues_del_cierre_no_altera_la_cadena(raiz, almacen, capsys):
    carpeta = actas_sinteticas.corrida_1_sintetica(raiz)
    id = carpeta.name
    datos = json.loads((carpeta / "cadena.json").read_text(encoding="utf-8"))
    datos["huellas"] = calcular_huellas(carpeta)
    datos["historial"] = almacen.resumen_integridad()
    (carpeta / "cadena.json").write_text(json.dumps(datos), encoding="utf-8")
    assert "Ignorados" not in verificar_equipo(raiz, capsys, id)[1]

    assert comando.main(["medir", id], raiz=raiz) == 0
    capsys.readouterr()
    codigo, salida = verificar_equipo(raiz, capsys, id)

    assert codigo == 0
    assert f"Cadena {id} íntegra" in salida
    assert (
        "Ignorados (derivados de las actas, se regeneran con equipo medir): "
        "metricas.json, metricas.md." in salida.splitlines()
    )


def test_medir_contra_otra_cadena_despues_del_cierre_no_la_altera(raiz, almacen, capsys):
    base = actas_sinteticas.corrida_1_sintetica(raiz, id="2026-12-06_10-00-00_cadena").name
    carpeta = actas_sinteticas.corrida_1_sintetica(raiz, id="2026-12-07_10-00-00_cadena")
    datos = json.loads((carpeta / "cadena.json").read_text(encoding="utf-8"))
    datos["huellas"] = calcular_huellas(carpeta)
    datos["historial"] = almacen.resumen_integridad()
    (carpeta / "cadena.json").write_text(json.dumps(datos), encoding="utf-8")

    assert comando.main(["medir", carpeta.name, "--contra", base], raiz=raiz) == 0
    capsys.readouterr()
    codigo, salida = verificar_equipo(raiz, capsys, carpeta.name)

    assert codigo == 0
    assert f"Cadena {carpeta.name} íntegra" in salida
    assert (
        "Ignorados (derivados de las actas, se regeneran con equipo medir): "
        "metricas.json, metricas.md, comparacion.json, comparacion.md." in salida.splitlines()
    )


def test_los_derivados_con_huella_guardada_tampoco_se_comparan(raiz, almacen, capsys):
    carpeta = cerrar_cadena(raiz, "c1", almacen)
    datos = json.loads((carpeta / "cadena.json").read_text(encoding="utf-8"))
    datos["huellas"]["metricas.json"] = "0" * 64  # medida antes de cerrarse
    (carpeta / "cadena.json").write_text(json.dumps(datos), encoding="utf-8")
    codigo, salida = verificar_equipo(raiz, capsys, "c1")
    assert codigo == 0 and "5 archivos verificados" in salida


def test_un_derivado_fuera_de_la_raiz_de_la_cadena_si_se_informa(raiz, almacen, capsys):
    carpeta = cerrar_cadena(raiz, "c1", almacen)
    (carpeta / CORRIDA / "metricas.json").write_text("{}", encoding="utf-8")
    (carpeta / CORRIDA / "comparacion.md").write_text("x", encoding="utf-8")
    codigo, salida = verificar_equipo(raiz, capsys, "c1")
    assert codigo == 1 and f"agregado: {CORRIDA}/metricas.json" in salida
    assert f"agregado: {CORRIDA}/comparacion.md" in salida


# --- de punta a punta con la cadena del modelo falso (SC-001) ---


def test_cadena_real_integra_y_cada_alteracion_se_detecta(
    proyecto, levantar_agente, servidor, tmp_path_factory, monkeypatch, capsys
):
    preparar(proyecto)
    _, almacen = servidor
    sembrar_feature(almacen)
    guion = yaml.safe_load(GUION.read_text(encoding="utf-8"))
    monkeypatch.setattr(comando, "ESPERA_AVANCE", 0.05)
    requerimientos = proyecto / "requerimientos.md"
    requerimientos.write_text("Python y SQLite.\n", encoding="utf-8")
    editar_yaml(
        proyecto / "config" / "sistema.yaml", lambda d: d["tablero"].update(base_datos="tablero.db")
    )
    monkeypatch.chdir(proyecto)

    primeros = levantar_todos(levantar_agente, guion["tramo-1"])
    comando.main(
        ["cadena", "iniciar", "--requerimientos", str(requerimientos), "--stories", "2"],
        raiz=proyecto,
    )
    for agente in primeros.values():
        agente.detener()
    levantar_todos(levantar_agente, guion["tramo-2"])
    # La aprobación viene activada: espera antes del Planning (3) y se aprueba con el comando.
    assert comando.main(["cadena", "continuar"], raiz=proyecto) == 3
    assert comando.main(["cadena", "aprobar"], raiz=proyecto) == 0
    capsys.readouterr()

    [carpeta] = [c for c in (proyecto / "actas").iterdir() if (c / "cadena.json").is_file()]
    id = carpeta.name
    datos = yaml.safe_load((carpeta / "cadena.json").read_text(encoding="utf-8"))
    assert datos["huellas"] and datos["historial"]["entradas"] > 0
    assert "resumen.md" in datos["huellas"]

    sistema_ = {"tablero": {"base_datos": str(proyecto / "tablero.db")}}
    assert verificar_equipo(proyecto, capsys, id)[0] == 0
    assert admin.main(["verificar"], sistema=sistema_) == 0
    capsys.readouterr()

    # una entrada alterada
    con = sqlite3.connect(proyecto / "tablero.db")
    original = con.execute("SELECT accion FROM historial WHERE id = 1").fetchone()[0]
    con.execute("UPDATE historial SET accion = 'otra' WHERE id = 1")
    con.commit()
    assert admin.main(["verificar"], sistema=sistema_) == 1
    assert "la entrada 1 no coincide con su hash" in capsys.readouterr().out
    con.execute("UPDATE historial SET accion = ? WHERE id = 1", (original,))
    con.commit()

    # el final recortado
    ultima = con.execute("SELECT * FROM historial ORDER BY id DESC LIMIT 1").fetchone()
    con.execute("DELETE FROM historial WHERE id = ?", (ultima[0],))
    con.commit()
    assert admin.main(["verificar"], sistema=sistema_) == 1
    assert f"la cadena {id} anotó la entrada {ultima[0]}" in capsys.readouterr().out
    con.execute(f"INSERT INTO historial VALUES ({','.join('?' * len(ultima))})", tuple(ultima))
    con.commit()
    con.close()

    # un acta alterada
    acta = next(carpeta.glob("*/acta.md"))
    original = acta.read_bytes()  # con bytes: sin la traducción de saltos de línea de Windows
    acta.write_bytes(original + b"\nalterada")
    codigo, salida = verificar_equipo(proyecto, capsys, id)
    assert codigo == 1 and f"modificado: {acta.relative_to(carpeta).as_posix()}" in salida
    acta.write_bytes(original)
    assert verificar_equipo(proyecto, capsys, id)[0] == 0


def test_las_decisiones_sobre_propuestas_se_informan_aparte(raiz, almacen, capsys):
    carpeta = cerrar_cadena(raiz, "c1", almacen)
    (carpeta / "decisiones.json").write_text("{}", encoding="utf-8")
    codigo, salida = verificar_equipo(raiz, capsys, "c1")
    assert codigo == 0 and "Cadena c1 íntegra: 5 archivos verificados." in salida
    assert (
        "Ignorado (decisiones del usuario, sin huella; la copia está en el historial): "
        "decisiones.json."
    ) in salida
