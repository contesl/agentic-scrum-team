"""Disparar una ceremonia: el facilitador en el SM y el comando (US1, FR-001 a FR-005)."""

import asyncio
import json
import threading
import time

import pytest
from conftest import (
    editar_yaml,
    enviar,
    escribir_agenda,
    escribir_env,
    sembrar_feature,
    sembrar_story,
)

import equipo.__main__ as comando
from agente.cliente_a2a import ErrorConsulta
from tablero.configuracion import validar_ceremonia

FACILITAR = {"facilitar": "prueba"}
TEXTO_FACILITAR = "Facilitá la ceremonia prueba."

GUION_PO = [
    {
        "cuando": "Paso: Presentación",
        "llamadas": [
            {
                "herramienta": "cambiar_estado",
                "argumentos": {"story": "US-1", "estado": "Refining"},
            }
        ],
    },
    {"cuando": "Paso: Presentación", "texto": "Presento US-1 y la paso a Refining."},
    {"cuando": "Paso: Opiniones", "texto": "Paso."},
]
GUION_QE = [{"cuando": "Paso: Opiniones", "texto": "Paso."}]
GUION_SM = [{"cuando": "Paso: Cierre", "texto": "Decisiones: ninguna. Pendiente: nada."}]


def sembrar(servidor):
    _, almacen = servidor
    feature = sembrar_feature(almacen)
    sembrar_story(almacen, feature, estado="Prioritized")
    return almacen


def leer_acta(proyecto, id):
    return json.loads((proyecto / "actas" / id / "acta.json").read_text(encoding="utf-8"))


def id_de(respuesta):
    primera, segunda = respuesta.splitlines()
    id = primera.removeprefix("Ceremonia iniciada: ")
    assert segunda == f"Acta: actas/{id}/"
    return id


async def esperar_fin(proyecto, id, tiempo=30):
    limite = time.monotonic() + tiempo
    while time.monotonic() < limite:
        datos = leer_acta(proyecto, id)
        if datos["como_termino"] != "en_curso":
            return datos
        await asyncio.sleep(0.05)
    raise AssertionError("La ceremonia no terminó a tiempo.")


def esperar_evento(evento, tiempo=20):
    assert evento.wait(tiempo), "No llegó el pedido esperado."


def bloquear():
    """`envolver` para el modelo falso: avisa que llegó y espera hasta que se libere."""
    llego, liberar = threading.Event(), threading.Event()

    def envolver(responder):
        async def demorado(*argumentos):
            llego.set()
            while not liberar.is_set():
                await asyncio.sleep(0.05)
            return await responder(*argumentos)

        return demorado

    return envolver, llego, liberar


@pytest.fixture
def anyio_backend():
    return "asyncio"


# --- facilitador en el SM (T024) ---


@pytest.mark.anyio
async def test_no_facilita_esa_ceremonia(levantar_agente):
    sm = levantar_agente("sm", [])
    with pytest.raises(ErrorConsulta) as error:
        await enviar(sm.url, TEXTO_FACILITAR, metadata={"facilitar": "retro"}, tiempo=20)
    assert "No facilito la ceremonia 'retro'. Ceremonias que facilito: prueba." in str(error.value)


@pytest.mark.anyio
async def test_un_participante_caido(levantar_agente, proyecto):
    sm = levantar_agente("sm", [])
    levantar_agente("po", [])
    with pytest.raises(ErrorConsulta) as error:
        await enviar(sm.url, TEXTO_FACILITAR, metadata=FACILITAR, tiempo=30)
    assert (
        "No están levantados: Quality Engineer (qe). Levantá el equipo con: "
        "uv run python -m equipo levantar" in str(error.value)
    )
    assert not (proyecto / "actas").exists()


@pytest.mark.anyio
async def test_ceremonia_completa(levantar_agente, proyecto, servidor):
    almacen = sembrar(servidor)
    sm = levantar_agente("sm", GUION_SM)
    po = levantar_agente("po", GUION_PO)
    levantar_agente("qe", GUION_QE)

    respuesta, _ = await enviar(sm.url, TEXTO_FACILITAR, metadata=FACILITAR, tiempo=30)
    id = id_de(respuesta)
    assert validar_ceremonia(id) is None and id.endswith("_prueba")
    assert (proyecto / "actas" / id).is_dir()

    datos = await esperar_fin(proyecto, id)
    assert datos["como_termino"] == "completa"
    assert [(p["numero"], [t["agente"] for t in p["turnos"]]) for p in datos["pasos"]] == [
        ("1", ["po"]),
        ("2", ["po", "qe"]),
        ("3", ["sm"]),
    ]
    assert datos["cierre"] == {
        "disponible": True,
        "resumen": "Decisiones: ninguna. Pendiente: nada.",
    }
    assert datos["participantes"]["po"] == "Product Owner"
    assert (datos["proveedor"], datos["modelo"]) == ("falso", "guion")

    # El cambio del PO queda en el historial con la ceremonia y en el acta (US1-2).
    [cambio] = almacen.listar_historial(ceremonia=id)
    assert (cambio["accion"], cambio["agente"], cambio["resultado"]) == (
        "cambiar_estado",
        "po",
        "aceptado",
    )
    assert [c["accion"] for c in datos["cambios_tablero"]] == ["cambiar_estado"]

    # Cada turno va con la ceremonia y en una conversación por agente.
    assert po.pedidos[0]["mensajes"][0]["texto"].startswith("[Mensaje de Scrum Master (sm)]")
    assert f"| {id} | {id}/po |" in po.log.read_text(encoding="utf-8")
    assert f"| {id} | {id}/sm |" in sm.log.read_text(encoding="utf-8")
    assert (proyecto / "actas" / id / "acta.md").is_file()


@pytest.mark.anyio
async def test_en_curso_y_detener(levantar_agente, proyecto, servidor):
    sembrar(servidor)
    envolver, llego, liberar = bloquear()
    sm = levantar_agente("sm", GUION_SM)
    levantar_agente("po", GUION_PO, envolver=envolver)
    levantar_agente("qe", GUION_QE)
    try:
        respuesta, _ = await enviar(sm.url, TEXTO_FACILITAR, metadata=FACILITAR, tiempo=30)
        id = id_de(respuesta)
        await asyncio.to_thread(esperar_evento, llego)

        with pytest.raises(ErrorConsulta) as error:
            await enviar(sm.url, TEXTO_FACILITAR, metadata=FACILITAR, tiempo=30)
        assert f"Ya hay una ceremonia en curso: {id}." in str(error.value)

        detener = {"detener_ceremonia": True}
        respuesta, _ = await enviar(sm.url, "Detené.", metadata=detener, tiempo=30)
        assert respuesta == f"Ceremonia {id} detenida. Acta: actas/{id}/"
        datos = leer_acta(proyecto, id)
        assert (datos["como_termino"], datos["motivo"]) == (
            "interrumpida",
            "detenida por el usuario",
        )
        assert datos["fin"] is not None

        respuesta, _ = await enviar(sm.url, "Detené.", metadata=detener, tiempo=30)
        assert respuesta == "No hay ninguna ceremonia en curso."
    finally:
        liberar.set()


@pytest.mark.anyio
async def test_apagar_el_sm_completa_el_acta(levantar_agente, proyecto, servidor):
    sembrar(servidor)
    envolver, llego, liberar = bloquear()
    sm = levantar_agente("sm", GUION_SM)
    levantar_agente("po", GUION_PO, envolver=envolver)
    levantar_agente("qe", GUION_QE)
    try:
        respuesta, _ = await enviar(sm.url, TEXTO_FACILITAR, metadata=FACILITAR, tiempo=30)
        id = id_de(respuesta)
        await asyncio.to_thread(esperar_evento, llego)
        await asyncio.to_thread(sm.detener)
        datos = leer_acta(proyecto, id)
        assert (datos["como_termino"], datos["motivo"]) == ("interrumpida", "se detuvo el SM")
    finally:
        liberar.set()


@pytest.mark.anyio
async def test_un_turno_que_no_llega_a_tiempo(levantar_agente, proyecto, servidor):
    """FR-015: el turno queda sin respuesta y la ceremonia sigue."""
    sembrar(servidor)

    def demorar(responder):
        async def demorado(*argumentos):
            await asyncio.sleep(3)
            return await responder(*argumentos)

        return demorado

    sm = levantar_agente("sm", GUION_SM, tiempo_maximo_turno=1)
    levantar_agente("po", GUION_PO)
    levantar_agente("qe", GUION_QE, envolver=demorar)
    respuesta, _ = await enviar(sm.url, TEXTO_FACILITAR, metadata=FACILITAR, tiempo=30)
    datos = await esperar_fin(proyecto, id_de(respuesta))
    assert datos["como_termino"] == "completa"
    [opiniones] = [p for p in datos["pasos"] if p["nombre"] == "Opiniones"]
    assert [(t["agente"], t["resultado"]) for t in opiniones["turnos"]] == [
        ("po", "paso"),
        ("qe", "sin_respuesta"),
    ]


@pytest.mark.anyio
async def test_al_arrancar_cierra_las_actas_en_curso(levantar_agente, proyecto):
    """FR-024 / research R4: el SM se cerró de golpe y quedó un acta en curso."""
    colgada = proyecto / "actas" / "2026-12-05_10-00-00_prueba"
    terminada = proyecto / "actas" / "2026-12-05_09-00-00_prueba"
    base = {
        "version": 1,
        "ceremonia": "prueba",
        "objetivo": "Objetivo.",
        "participantes": {"po": "Product Owner"},
        "inicio": "2026-12-05T10:00:00-03:00",
        "fin": None,
        "proveedor": "falso",
        "modelo": "guion",
        "limites": {"max_turnos": 20},
        "como_termino": "en_curso",
        "motivo": None,
        "turnos_usados": 1,
        "candidatas": [],
        "no_tratadas": [],
        "pasos": [
            {
                "numero": "1",
                "nombre": "Presentación",
                "tipo": "exposicion",
                "story": None,
                "termino_por": "completo",
                "turnos": [
                    {
                        "numero": 1,
                        "agente": "po",
                        "tipo": "turno",
                        "resultado": "hablo",
                        "texto": "Presento.",
                        "momento": "2026-12-05T10:01:00-03:00",
                    }
                ],
                "estimacion": None,
            }
        ],
        "resultados": [],
        "cierre": {"disponible": False, "resumen": None},
        "cambios_tablero": [],
    }
    for carpeta, como in ((colgada, "en_curso"), (terminada, "completa")):
        carpeta.mkdir(parents=True)
        datos = base | {"id": carpeta.name, "como_termino": como}
        (carpeta / "acta.json").write_text(json.dumps(datos), encoding="utf-8")
    antes = (terminada / "acta.json").read_text(encoding="utf-8")

    levantar_agente("sm", [])

    datos = leer_acta(proyecto, colgada.name)
    assert (datos["como_termino"], datos["motivo"]) == (
        "interrumpida",
        "el SM se cerró sin terminar",
    )
    assert datos["fin"] == "2026-12-05T10:01:00-03:00"
    assert "interrumpida" in (colgada / "acta.md").read_text(encoding="utf-8")
    assert (terminada / "acta.json").read_text(encoding="utf-8") == antes
    assert not (terminada / "acta.md").exists()


@pytest.mark.anyio
async def test_en_la_ronda_independiente_no_se_puede_consultar(levantar_agente, proyecto, servidor):
    """Nadie puede preguntarle a otro su estimación: el turno va con sin_consultas."""
    sembrar(servidor)
    escribir_agenda(
        proyecto,
        "ronda",
        {
            "nombre": "ronda",
            "objetivo": "Ronda de prueba.",
            "facilitador": "sm",
            "participantes": ["po", "sm", "qe"],
            "criterio_entrada": {"estados": ["Prioritized"]},
            "criterio_salida": "Salida.",
            "max_turnos": 10,
            "pasos": [
                {
                    "nombre": "Ronda",
                    "tipo": "ronda_independiente",
                    "responsable": "sm",
                    "participantes": ["po", "qe"],
                    "se_espera": "Opinar sin ver a los demás.",
                },
                {"nombre": "Cierre", "tipo": "cierre", "responsable": "sm", "se_espera": "Resumí."},
            ],
        },
    )
    editar_yaml(
        proyecto / "roles" / "sm" / "agente.yaml", lambda d: d.update(facilita=["prueba", "ronda"])
    )
    sm = levantar_agente("sm", [{"cuando": "Paso: Cierre", "texto": "Resumen."}])
    po = levantar_agente("po", [{"texto": "Mi opinión."}])
    qe = levantar_agente("qe", [{"texto": "La mía."}])
    respuesta, _ = await enviar(sm.url, "Facilitá.", metadata={"facilitar": "ronda"}, tiempo=30)
    datos = await esperar_fin(proyecto, id_de(respuesta))
    assert datos["como_termino"] == "completa"
    for agente in (po, qe):
        [pedido] = agente.pedidos
        assert not any(h.nombre.startswith("consultar_") for h in pedido["herramientas"])
        assert "consultar" not in pedido["mensajes"][-1]["texto"]
    [cierre] = sm.pedidos
    assert any(h.nombre.startswith("consultar_") for h in cierre["herramientas"])


# --- comando (T025) ---

ID = "2026-12-05_10-30-00_prueba"


def acta_simulada(proyecto, como_termino, **extra):
    carpeta = proyecto / "actas" / ID
    carpeta.mkdir(parents=True)
    datos = {
        "id": ID,
        "participantes": {"po": "Product Owner"},
        "limites": {"max_turnos": 20},
        "como_termino": como_termino,
        "motivo": None,
        "turnos_usados": 0,
        "pasos": [],
        "resultados": [],
        "no_tratadas": [],
    } | extra
    (carpeta / "acta.json").write_text(json.dumps(datos), encoding="utf-8")


@pytest.fixture
def facilitador_simulado(monkeypatch):
    """El SM responde que inició la ceremonia ID, sin levantar nada."""
    pedidos = []

    async def enviar_simulado(url, texto, **opciones):
        pedidos.append(opciones["metadata"])
        return f"Ceremonia iniciada: {ID}\nActa: actas/{ID}/", "c"

    monkeypatch.setattr(comando, "enviar", enviar_simulado)
    monkeypatch.setattr(comando, "ESPERA_AVANCE", 0.01)
    return pedidos


def test_ceremonia_inexistente(proyecto, capsys):
    assert comando.main(["ceremonia", "retro"], raiz=proyecto) == 1
    error = capsys.readouterr().err
    assert error.startswith("La ceremonia 'retro' no existe. Ceremonias disponibles: ")
    assert "prueba" in error


def test_agenda_invalida(proyecto, capsys):
    editar_yaml(proyecto / "ceremonias" / "prueba.yaml", lambda d: d.pop("objetivo"))
    assert comando.main(["ceremonia", "prueba"], raiz=proyecto) == 1
    assert "ceremonias/prueba.yaml: falta 'objetivo'." in capsys.readouterr().err


@pytest.mark.parametrize(
    ("argumentos", "esperado"),
    [
        (["ceremonia"], "Indicá la ceremonia"),
        (["ceremonia", "prueba", "--detener"], "--detener no va con"),
        (["ceremonia", "--detener", "--stories", "1"], "--detener no va con"),
        (["ceremonia", "prueba", "--stories", "0"], "--stories tiene que ser un número entero"),
    ],
)
def test_argumentos_invalidos(proyecto, capsys, argumentos, esperado):
    assert comando.main(argumentos, raiz=proyecto) == 1
    assert esperado in capsys.readouterr().err


@pytest.mark.parametrize("argumentos", [["ceremonia", "prueba"], ["ceremonia", "--detener"]])
def test_sm_no_levantado(proyecto, capsys, argumentos):
    assert comando.main(argumentos, raiz=proyecto) == 1
    error = capsys.readouterr().err
    assert "Scrum Master no está levantado en" in error
    assert "uv run python -m equipo levantar" in error


def test_comando_de_punta_a_punta(proyecto, levantar_agente, servidor, monkeypatch, capsys):
    sembrar(servidor)
    monkeypatch.setattr(comando, "ESPERA_AVANCE", 0.05)
    levantar_agente("sm", GUION_SM)
    levantar_agente("po", GUION_PO)
    levantar_agente("qe", GUION_QE)
    assert comando.main(["ceremonia", "prueba", "--stories", "1"], raiz=proyecto) == 0
    salida = capsys.readouterr().out
    [id] = [linea.removeprefix("Ceremonia iniciada: ") for linea in salida.splitlines()[:1]]
    for esperado in (
        "[Paso 1 Presentación]",
        "  #1 Product Owner: Presento US-1 y la paso a Refining.",
        "[Paso 2 Opiniones]",
        "  #3 Quality Engineer: (pasó)",
        f"Ceremonia {id} terminada: completa (4 de 20 turnos).",
        f"Acta: actas/{id}/acta.md",
    ):
        assert esperado in salida


def test_detener_por_comando(proyecto, levantar_agente, servidor, capsys):
    sembrar(servidor)
    envolver, llego, liberar = bloquear()
    sm = levantar_agente("sm", GUION_SM)
    levantar_agente("po", GUION_PO, envolver=envolver)
    levantar_agente("qe", GUION_QE)
    try:
        respuesta, _ = asyncio.run(enviar(sm.url, TEXTO_FACILITAR, metadata=FACILITAR, tiempo=30))
        id = id_de(respuesta)
        esperar_evento(llego)
        assert comando.main(["ceremonia", "--detener"], raiz=proyecto) == 0
        assert f"Ceremonia {id} detenida." in capsys.readouterr().out
    finally:
        liberar.set()


def test_stories_viaja_al_facilitador(proyecto, facilitador_simulado):
    acta_simulada(proyecto, "completa")
    assert comando.main(["ceremonia", "prueba", "--stories", "2"], raiz=proyecto) == 0
    assert facilitador_simulado == [{"facilitar": "prueba", "stories": 2}]


def test_interrumpida_sale_con_1(proyecto, facilitador_simulado, capsys):
    acta_simulada(proyecto, "interrumpida", motivo="detenida por el usuario")
    assert comando.main(["ceremonia", "prueba"], raiz=proyecto) == 1
    assert "terminada: interrumpida: detenida por el usuario" in capsys.readouterr().out


def test_ctrl_c_no_detiene_la_ceremonia(proyecto, facilitador_simulado, monkeypatch, capsys):
    acta_simulada(proyecto, "en_curso")

    def interrumpir():
        raise KeyboardInterrupt

    monkeypatch.setattr(comando, "_esperar", interrumpir)
    assert comando.main(["ceremonia", "prueba"], raiz=proyecto) == 1
    error = capsys.readouterr().err
    assert (
        "La ceremonia sigue. Para detenerla: uv run python -m equipo ceremonia --detener." in error
    )
    assert f"Acta: actas/{ID}/" in error


def test_el_sm_deja_de_responder(proyecto, facilitador_simulado, capsys):
    acta_simulada(proyecto, "en_curso")
    escribir_env(
        proyecto, MODELO_PROVEEDOR="falso", MODELO_GUION="guion.yaml", TIEMPO_MAXIMO_TURNO="0.2"
    )
    assert comando.main(["ceremonia", "prueba"], raiz=proyecto) == 1
    assert (
        f"El Scrum Master dejó de responder. El acta quedó en actas/{ID}/"
        in capsys.readouterr().err
    )


@pytest.mark.anyio
async def test_la_retrospectiva_no_se_facilita_suelta(proyecto, levantar_agente, servidor):
    sm = levantar_agente("sm", [{"texto": "No se usa."}])
    with pytest.raises(ErrorConsulta) as error:
        await enviar(sm.url, "Facilitá.", metadata={"facilitar": "retrospectiva"}, tiempo=20)
    assert "La retrospectiva solo corre dentro de la cadena." in str(error.value)
    assert sm.pedidos == []
