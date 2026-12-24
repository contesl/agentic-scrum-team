"""La cadena se detiene antes del eslabón que pide aprobación (spec 009, Historia 3, runner)."""

from dataclasses import replace

import pytest
from conftest import ceremonia_simulada, feature_simulada, story_simulada, tablero_simulado
from test_cadena import ID, Cadena, config_de_prueba

from ceremonia.cadena import buscar_esperando, buscar_pendiente, crear_estado, leer_estado, reanudar

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


def cadena_que_pide_aprobacion(tmp_path):
    cadena = Cadena(
        tmp_path,
        tablero_simulado(
            stories=[
                story_simulada("US-1", "Ready", feature="F-1"),
                story_simulada("US-2", "Refining", feature="F-1"),
                story_simulada("US-3", "Dropped"),
            ],
            features=[feature_simulada()],
        ),
    )
    config = config_de_prueba()
    ultimo = replace(config.eslabones[-1], requiere_aprobacion=True)
    cadena.config = replace(config, eslabones=(*config.eslabones[:-1], ultimo))
    cadena.estado = crear_estado(
        ID, cadena.config, "requerimientos.md", [feature_simulada()], "falso", "guion.yaml"
    )
    return cadena


def aprobar(cadena):
    """Lo que hace el SM al recibir `aprobar`."""
    eslabon = cadena.estado.eslabones[cadena.estado.aprobacion_pendiente["eslabon"]]
    eslabon.aprobacion = {**eslabon.aprobacion, "estado": "aprobada", "motivo": None}
    cadena.estado.aprobacion_pendiente = None
    reanudar(cadena.estado, "falso", "guion.yaml")


def rechazar(cadena, motivo="Faltan criterios"):
    """Lo que hace el SM al recibir `rechazar`."""
    eslabon = cadena.estado.eslabones[cadena.estado.aprobacion_pendiente["eslabon"]]
    eslabon.aprobacion = {**eslabon.aprobacion, "estado": "rechazada", "motivo": motivo}
    cadena.estado.aprobacion_pendiente = None
    cadena.estado.estado = "cortada"
    cadena.estado.tramos[-1].motivo_fin = f"aprobación rechazada: {motivo}"


async def test_se_detiene_antes_del_eslabon_marcado_sin_correrlo(tmp_path):
    cadena = cadena_que_pide_aprobacion(tmp_path)
    correr = ceremonia_simulada()
    await cadena.correr(correr)

    assert [e.ceremonia for e, _ in correr.llamadas][-1] == "refinement"
    assert len(correr.llamadas) == 7  # el Planning no corrió: tampoco usó el modelo
    estado = cadena.estado
    assert estado.estado == "esperando_aprobacion"
    assert cadena.estados() == ["terminado"] * 7 + ["pendiente"]
    assert estado.eslabones[7].aprobacion == {
        "estado": "pendiente",
        "espera": 1,
        "momento": None,
        "motivo": None,
    }
    pedido = estado.aprobacion_pendiente
    assert (pedido["eslabon"], pedido["espera"]) == (7, 1)
    assert [c["story"] for c in pedido["candidatas"]] == ["US-1", "US-2"]  # sin la Dropped
    assert (pedido["compuerta"]["candidatas"], pedido["compuerta"]["listas"]) == (2, 1)
    assert pedido["compuerta"]["cumplida"] is False
    assert (estado.tramos[0].motivo_fin, estado.tramos[0].fin is not None) == (
        "esperando aprobación",
        True,
    )
    assert estado.huellas is None and estado.historial is None  # no está cerrada


async def test_el_resumen_dice_que_hay_que_aprobar_y_como(tmp_path):
    cadena = cadena_que_pide_aprobacion(tmp_path)
    await cadena.correr(ceremonia_simulada())
    resumen = (cadena.carpeta / "resumen.md").read_text(encoding="utf-8")
    assert "- **Estado**: esperando aprobación antes del eslabón 7" in resumen
    assert "## Aprobación" in resumen
    assert (
        "La cadena espera la aprobación de una persona antes del eslabón 7: Sprint Planning"
        in resumen
    )
    assert "`uv run python -m equipo cadena aprobar`" in resumen
    assert '`uv run python -m equipo cadena rechazar "<motivo>"`' in resumen
    assert "- US-1 — Story de prueba US-1 (Ready)" in resumen
    assert "Candidatas (2):" in resumen
    assert cadena.json()["estado"] == "esperando_aprobacion"


async def test_aprobar_la_reanuda_en_un_tramo_nuevo_y_no_vuelve_a_pedir(tmp_path):
    cadena = cadena_que_pide_aprobacion(tmp_path)
    await cadena.correr(ceremonia_simulada())
    aprobar(cadena)
    segunda = ceremonia_simulada()
    await cadena.correr(segunda)

    assert [e.ceremonia for e, _ in segunda.llamadas] == ["planning"]
    assert cadena.estado.estado == "terminada"
    assert cadena.estados() == ["terminado"] * 8
    assert [t.numero for t in cadena.estado.tramos] == [1, 2]
    assert cadena.estado.tramos[1].eslabones == [7]
    assert cadena.estado.eslabones[7].aprobacion["estado"] == "aprobada"
    assert cadena.estado.aprobacion_pendiente is None
    resumen = (cadena.carpeta / "resumen.md").read_text(encoding="utf-8")
    assert "aprobada por el usuario" in resumen and "espera 1" in resumen
    assert cadena.estado.huellas  # ahora sí está cerrada


async def test_rechazar_la_deja_cortada_y_continuar_abre_una_espera_nueva(tmp_path):
    cadena = cadena_que_pide_aprobacion(tmp_path)
    await cadena.correr(ceremonia_simulada())
    rechazar(cadena)
    assert cadena.estado.estado == "cortada"
    assert cadena.estado.tramos[0].motivo_fin == "aprobación rechazada: Faltan criterios"
    reanudar(cadena.estado, "falso", "guion.yaml")  # `continuar`
    otra = ceremonia_simulada()
    await cadena.correr(otra)

    assert otra.llamadas == []  # vuelve a pedir la aprobación, sin correr nada
    assert cadena.estado.estado == "esperando_aprobacion"
    assert cadena.estado.aprobacion_pendiente["espera"] == 2
    assert cadena.estado.eslabones[7].aprobacion["espera"] == 2
    assert len(cadena.estado.tramos) == 2


async def test_sin_eslabones_marcados_la_cadena_no_pide_nada(tmp_path):
    cadena = Cadena(tmp_path)
    await cadena.correr(ceremonia_simulada())
    assert cadena.estado.estado == "terminada"
    assert all(e.aprobacion is None for e in cadena.estado.eslabones)
    assert cadena.estado.aprobacion_pendiente is None


async def test_el_tablero_que_no_responde_no_impide_esperar(tmp_path):
    cadena = cadena_que_pide_aprobacion(tmp_path)
    cadena.tablero = object()  # sin ninguna lectura
    await cadena.correr(ceremonia_simulada())
    assert cadena.estado.estado == "esperando_aprobacion"
    assert cadena.estado.aprobacion_pendiente["candidatas"] == []
    assert cadena.estado.aprobacion_pendiente["compuerta"] is None


async def test_la_espera_se_lee_del_disco_y_cuenta_como_cadena_sin_terminar(tmp_path):
    cadena = cadena_que_pide_aprobacion(tmp_path)
    await cadena.correr(ceremonia_simulada())

    leida = leer_estado(cadena.carpeta)
    assert leida.estado == "esperando_aprobacion"
    assert leida.aprobacion_pendiente == cadena.estado.aprobacion_pendiente
    assert buscar_pendiente(tmp_path)[1].id == ID
    assert buscar_esperando(tmp_path)[1].id == ID


async def test_una_cadena_cortada_no_esta_esperando(tmp_path):
    cadena = cadena_que_pide_aprobacion(tmp_path)
    await cadena.correr(ceremonia_simulada())
    rechazar(cadena)
    cadena.al_cambiar(cadena.estado)
    assert buscar_pendiente(tmp_path) is not None
    assert buscar_esperando(tmp_path) is None
