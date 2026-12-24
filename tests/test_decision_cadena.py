"""`tablero.admin decision-cadena`: la decisión del usuario, una sola vez por espera (spec 009)."""

import threading

import pytest

from tablero import admin
from tablero.almacen_sqlite import AlmacenSqlite
from tablero.integridad import verificar_historial

CADENA = "2026-12-24_10-00-00_cadena"


@pytest.fixture
def sistema(tmp_path):
    return {"tablero": {"base_datos": str(tmp_path / "tablero.db")}}


def decidir(sistema, decision, eslabon=7, espera=1, motivo=None, cadena=CADENA):
    argumentos = ["decision-cadena", decision, cadena, "--eslabon", str(eslabon)]
    argumentos += ["--espera", str(espera)]
    if motivo is not None:
        argumentos += ["--motivo", motivo]
    return admin.main(argumentos, sistema=sistema)


def decisiones(sistema):
    almacen = AlmacenSqlite(sistema["tablero"]["base_datos"])
    return [e for e in almacen.listar_historial() if e["accion"].endswith("_cadena")]


def test_aprobar_escribe_la_decision_del_usuario(sistema, capsys):
    assert decidir(sistema, "aprobar") == 0
    assert "Decisión registrada: aprobar la cadena" in capsys.readouterr().out
    [entrada] = decisiones(sistema)
    assert (entrada["agente"], entrada["rol"], entrada["intervencion_humana"]) == (
        "usuario",
        "Usuario",
        True,
    )
    assert (entrada["accion"], entrada["elemento"], entrada["resultado"]) == (
        "aprobar_cadena",
        CADENA,
        "aceptado",
    )
    assert entrada["pedido"] == {"cadena": CADENA, "eslabon": 7, "espera": 1, "motivo": None}


def test_rechazar_escribe_el_motivo(sistema):
    assert decidir(sistema, "rechazar", motivo="Faltan criterios") == 0
    [entrada] = decisiones(sistema)
    assert entrada["accion"] == "rechazar_cadena"
    assert entrada["pedido"]["motivo"] == "Faltan criterios"


@pytest.mark.parametrize("motivo", [None, "", "   "])
def test_rechazar_sin_motivo_no_escribe_nada(sistema, capsys, motivo):
    assert decidir(sistema, "rechazar", motivo=motivo) == 1
    assert "Indicá el motivo del rechazo." in capsys.readouterr().err
    assert decisiones(sistema) == []


def test_la_misma_decision_no_se_escribe_dos_veces(sistema, capsys):
    assert decidir(sistema, "aprobar") == 0
    capsys.readouterr()
    assert decidir(sistema, "aprobar") == 10
    assert "Ya estaba registrada para esta espera: no se escribió otra." in capsys.readouterr().out
    assert len(decisiones(sistema)) == 1


def test_la_decision_contraria_no_se_escribe(sistema, capsys):
    decidir(sistema, "aprobar")
    capsys.readouterr()
    assert decidir(sistema, "rechazar", motivo="Ahora no") == 1
    assert "Esta espera ya tiene una aprobación registrada: no se puede cambiar." in (
        capsys.readouterr().err
    )
    assert [e["accion"] for e in decisiones(sistema)] == ["aprobar_cadena"]

    decidir(sistema, "rechazar", espera=2, motivo="Otra espera")
    capsys.readouterr()
    assert decidir(sistema, "aprobar", espera=2) == 1
    assert "Esta espera ya tiene un rechazo registrado: no se puede cambiar." in (
        capsys.readouterr().err
    )


def test_cada_espera_y_cada_eslabon_tienen_su_propia_decision(sistema):
    assert decidir(sistema, "rechazar", espera=1, motivo="Primera") == 0
    assert decidir(sistema, "aprobar", espera=2) == 0  # rechazar y continuar abre otra espera
    assert decidir(sistema, "aprobar", eslabon=3, espera=1) == 0
    assert decidir(sistema, "aprobar", cadena="otra-cadena") == 0
    assert len(decisiones(sistema)) == 4


def test_la_decision_queda_encadenada_en_el_historial(sistema):
    decidir(sistema, "aprobar")
    almacen = AlmacenSqlite(sistema["tablero"]["base_datos"])
    resultado = verificar_historial(almacen.listar_historial_con_hash())
    assert (resultado.integro, resultado.verificadas) == (True, 1)


def test_dos_decisiones_a_la_vez_escriben_una_sola(sistema):
    """La búsqueda y la escritura van en la misma transacción."""
    codigos = []

    def aprobar():
        codigos.append(decidir(sistema, "aprobar"))

    AlmacenSqlite(sistema["tablero"]["base_datos"])  # la base ya existe cuando corren los dos
    hilos = [threading.Thread(target=aprobar) for _ in range(2)]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join(60)
    assert sorted(codigos) == [0, 10]
    assert len(decisiones(sistema)) == 1
