"""M3b: el DoR se verifica y se habla (spec 006, FR-001). Actas y logs inventados."""

import json
from datetime import timedelta

import actas_sinteticas as s
import pytest

from validacion.lector import leer_cadena
from validacion.metricas import m3b_a, m3b_b, m3b_c

CORRIDA = "2026-12-06_10-00-00_refinement"


def momento(minutos, segundos=0):
    return (s.MOMENTO + timedelta(minutes=minutos, seconds=segundos)).isoformat()


def turno(numero, agente, texto="Paso.", resultado=None):
    resultado = resultado or ("paso" if texto == "Paso." else "hablo")
    return {**s.turno(numero, agente, texto, resultado), "momento": momento(numero)}


def registra(numero, agente, criterio, story="US-1", cumplido=True, resultado="aceptado"):
    """El `registrar_dor` hecho durante el turno `numero`."""
    pedido = {"story": story, "criterio": criterio, "motivo": "m", "cumplido": cumplido}
    entrada = s.cambio("registrar_dor", story, agente, pedido=pedido, resultado=resultado)
    return {**entrada, "momento": momento(numero, -5)}


def escribir(tmp_path, revision=(), registro=(), cambios=(), otros=(), dor=None):
    pasos = [
        *otros,
        s.paso("3.4", "Revisión del DoR", turnos=revision, story="US-1"),
        s.paso("3.6", "Registro del DoR", turnos=registro, story="US-1"),
    ]
    refinement = s.eslabon(
        "refinement",
        pasos=pasos,
        cambios=list(cambios),
        resultados=[s.resultado("US-1", dor=dor or {1: "m"})],
    )
    s.escribir_cadena(tmp_path, [refinement])


def ver(story="US-1"):
    return ("ver_story", {"story": story})


def dor(criterio, story="US-1"):
    return ("registrar_dor", {"story": story, "criterio": criterio})


def log(tmp_path, agente, *turnos, rechazadas=()):
    """`logs/<agente>.log` con el formato real; `turnos`: la lista de llamadas de cada turno."""
    conversacion = f"{CORRIDA}/{agente}"
    lineas = []

    def evento(tipo, contenido, conv=conversacion):
        lineas.append(f"{momento(0)} | {CORRIDA} | {conv} | {tipo} | {contenido}")

    for llamadas in turnos:
        evento("recibido", "Scrum Master: [Ceremonia: refinement]")
        lineas.append("    Paso: Registro | del DoR")
        for nombre, argumentos in llamadas:
            evento("herramienta", f"{nombre} {json.dumps(argumentos)}")
            evento("resultado", "rechazado: no" if nombre in rechazadas else "aceptado: listo")
        evento("respuesta", "Paso.")
    # Una consulta de otro agente usa otra conversación: no es un turno de la ceremonia.
    evento("recibido", "consulta", f"{conversacion}>qe")
    (tmp_path / "logs").mkdir(exist_ok=True)
    (tmp_path / "logs" / f"{agente}.log").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def medir(tmp_path, metrica):
    return metrica(leer_cadena(tmp_path, s.ID))


# --- M3b.a: verificado ---


def test_vale_ver_story_del_turno_actual_o_del_anterior(tmp_path):
    escribir(
        tmp_path,
        revision=[turno(1, "dev-ana")],
        registro=[turno(2, "dev-ana"), turno(3, "dev-bruno")],
        cambios=[
            registra(2, "dev-ana", 1),
            registra(3, "dev-bruno", 4),
        ],
    )
    log(tmp_path, "dev-ana", [ver()], [dor(1)])
    log(tmp_path, "dev-bruno", [ver(), dor(4)])
    m = medir(tmp_path, m3b_a)
    assert (m.id, m.valor, m.no_aplica) == ("M3b.a", 1.0, None)


def test_no_vale_otra_story_ni_dos_turnos_antes_ni_despues_del_registro(tmp_path):
    escribir(
        tmp_path,
        revision=[turno(1, "dev-ana"), turno(2, "dev-bruno"), turno(3, "qe")],
        registro=[turno(4, "dev-ana"), turno(5, "dev-bruno"), turno(6, "qe")],
        cambios=[registra(4, "dev-ana", 1), registra(5, "dev-bruno", 4), registra(6, "qe", 5)],
        otros=[s.paso("3.1", "Aclaración", turnos=[turno(0, "dev-ana")], story="US-1")],
    )
    log(tmp_path, "dev-ana", [ver()], [], [dor(1)])  # dos turnos antes
    log(tmp_path, "dev-bruno", [ver("US-2")], [dor(4)])  # otra story
    log(tmp_path, "qe", [], [dor(5), ver()])  # después de registrar
    m = medir(tmp_path, m3b_a)
    assert m.valor == 0.0
    assert [r["criterio"] for r in m.detalle["sin_verificar"]] == [1, 4, 5]


def test_un_ver_story_rechazado_no_verifica(tmp_path):
    escribir(tmp_path, registro=[turno(1, "dev-ana")], cambios=[registra(1, "dev-ana", 1)])
    log(tmp_path, "dev-ana", [ver(), dor(1)], rechazadas=("ver_story",))
    assert medir(tmp_path, m3b_a).valor == 0.0


def test_vale_el_primer_registro_aceptado(tmp_path):
    escribir(
        tmp_path,
        registro=[turno(1, "dev-ana"), turno(2, "dev-bruno")],
        cambios=[
            registra(1, "dev-ana", 2, resultado="rechazado"),
            registra(1, "dev-ana", 1),
            registra(2, "dev-bruno", 1),  # corrige despues: no cambia nada
        ],
    )
    log(tmp_path, "dev-ana", [dor(2), dor(1)])
    log(tmp_path, "dev-bruno", [ver(), dor(1)])
    m = medir(tmp_path, m3b_a)
    assert m.detalle["registros"] == 1 and m.valor == 0.0


@pytest.mark.parametrize("turnos", [None, [[("ver_story", {"story": "US-1"})]] * 3])
def test_sin_logs_o_con_otra_cantidad_de_turnos_queda_sin_medir(tmp_path, turnos):
    escribir(tmp_path, registro=[turno(1, "dev-ana")], cambios=[registra(1, "dev-ana", 1)])
    if turnos:
        log(tmp_path, "dev-ana", *turnos)
    m = medir(tmp_path, m3b_a)
    assert m.valor is None and "sin medir" in m.no_aplica


# --- M3b.b: hablado ---


def test_cuenta_si_otro_agente_nombra_el_criterio_antes_en_un_paso_de_dor(tmp_path):
    escribir(
        tmp_path,
        revision=[
            turno(1, "dev-bruno", "El criterio 1 y 2 se cumplen."),
            turno(2, "dev-ana", "La dependencia está identificada."),
        ],
        registro=[turno(3, "dev-ana"), turno(4, "dev-bruno")],
        cambios=[
            registra(3, "dev-ana", 1),
            registra(3, "dev-ana", 2),
            registra(3, "dev-ana", 3),  # nadie lo nombro
            registra(3, "dev-ana", 5),  # no es de equipo
            registra(4, "dev-bruno", 6),  # lo nombro Ana con su palabra
        ],
    )
    m = medir(tmp_path, m3b_b)
    assert (m.id, m.valor) == ("M3b.b", 3 / 4)
    assert m.aproximacion is True


@pytest.mark.parametrize(
    ("dicho", "paso"),
    [
        (turno(1, "dev-ana", "El criterio 1 se cumple."), "Revisión del DoR"),  # el mismo
        (turno(1, "dev-bruno", "criterio 1", resultado="paso"), "Revisión del DoR"),
        (turno(1, "dev-bruno", "El criterio 1 se cumple."), "Aclaración"),
        (turno(3, "dev-bruno", "El criterio 1 se cumple."), "Revisión del DoR"),  # tarde
    ],
)
def test_no_cuenta_lo_propio_un_paso_otro_paso_ni_lo_dicho_despues(tmp_path, dicho, paso):
    escribir(
        tmp_path,
        registro=[turno(2, "dev-ana")],
        cambios=[registra(2, "dev-ana", 1)],
        otros=[s.paso("3.1", paso, turnos=[dicho], story="US-1")],
    )
    assert medir(tmp_path, m3b_b).valor == 0.0


def test_informa_los_no_cumplidos(tmp_path):
    escribir(
        tmp_path,
        registro=[turno(1, "dev-ana")],
        cambios=[registra(1, "dev-ana", 1, cumplido=False)],
        dor={1: ("falta el rol", False)},
    )
    assert medir(tmp_path, m3b_b).detalle["no_cumplidos"] == 1


# --- M3b.c: criterio 9 hablado ---


@pytest.mark.parametrize(
    ("texto", "valor"),
    [("En la Review la mostramos con datos de ejemplo.", 1.0), ("La story está clara.", 0.0)],
)
def test_criterio_9_mencionado_antes_de_registrarlo(tmp_path, texto, valor):
    escribir(
        tmp_path,
        revision=[turno(1, "po", texto)],
        registro=[turno(2, "dev-bruno")],
        cambios=[registra(2, "dev-bruno", 9)],
    )
    m = medir(tmp_path, m3b_c)
    assert (m.id, m.valor) == ("M3b.c", valor)


def test_sin_refinement_no_aplica(tmp_path):
    s.sin_refinement(tmp_path)
    for metrica in (m3b_a, m3b_b, m3b_c):
        m = medir(tmp_path, metrica)
        assert m.valor is None and m.no_aplica
