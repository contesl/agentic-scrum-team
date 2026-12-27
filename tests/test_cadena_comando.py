"""Comando `equipo cadena` y la cadena en el SM (spec 004, comando-cadena.md, a2a-cadena.md)."""

import asyncio
import json
import threading
import time

import pytest
from conftest import editar_yaml, escribir_env, sembrar_feature, sembrar_story

import equipo.__main__ as comando
from agente.cliente_a2a import ErrorConsulta, enviar
from agente.entorno import ErrorConfiguracion
from ceremonia.acta import Corrida, RegistroPaso, Turno, a_dict, ahora
from ceremonia.acta_cadena import escribir_acta_cadena
from ceremonia.cadena import cargar_cadena, crear_estado
from tablero.almacen_sqlite import AlmacenSqlite
from tablero.configuracion import cargar_equipo

TODAS = [
    "refinement",
    "fundamentos",
    "story-writing",
    "prioritization",
    "planning",
    "retrospectiva",
    "cadena",
]
ID = "2026-12-07_10-00-00_cadena"
NO_ES_CEREMONIA = (
    "'cadena' no es una ceremonia. Para la cadena: "
    "uv run python -m equipo cadena iniciar --requerimientos <archivo>"
)
PARTICIPANTES = ("sm", "po", "ta", "qe", "dev-ana", "dev-bruno")


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def raiz(proyecto):
    """El proyecto de prueba con las ceremonias y la cadena que facilita el SM."""
    editar_yaml(
        proyecto / "roles" / "sm" / "agente.yaml", lambda d: d.update(facilita=["prueba", *TODAS])
    )
    return proyecto


@pytest.fixture
def requerimientos(tmp_path):
    ruta = tmp_path / "requerimientos-tecnicos.md"
    ruta.write_text("Python y SQLite. Pruebas con pytest.", encoding="utf-8")
    return ruta


def cadena_json(raiz, id=ID):
    return json.loads((raiz / "actas" / id / "cadena.json").read_text(encoding="utf-8"))


def levantar_todos(levantar_agente, guiones=None):
    guiones = guiones or {}
    return {id: levantar_agente(id, guiones.get(id, [])) for id in PARTICIPANTES}


def id_de(respuesta):
    primera, segunda = respuesta.splitlines()
    id = primera.removeprefix("Cadena iniciada: ")
    assert segunda == f"Acta: actas/{id}/"
    return id


async def esperar_estado(raiz, id, estados, tiempo=30):
    limite = time.monotonic() + tiempo
    while time.monotonic() < limite:
        try:
            datos = cadena_json(raiz, id)
        except (OSError, ValueError):
            datos = None
        if datos is not None and datos["estado"] in estados:
            return datos
        await asyncio.sleep(0.05)
    raise AssertionError(f"La cadena no llegó a {estados} a tiempo.")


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


def iniciar(sm, requerimientos="Python y SQLite.", **metadata):
    base = {"cadena": "iniciar", "requerimientos": requerimientos}
    return enviar(sm.url, "Iniciá la cadena.", metadata=base | metadata, tiempo=30)


# --- validaciones locales: no se habla con el SM (contracts/comando-cadena.md) ---


@pytest.mark.parametrize(
    ("argumentos", "esperado"),
    [
        (
            ["cadena"],
            "Indicá qué hacer: iniciar --requerimientos <archivo>, continuar, descartar, "
            "aprobar, rechazar o --detener.",
        ),
        (
            ["cadena", "iniciar", "--detener"],
            "--detener no va con iniciar, continuar, descartar, aprobar ni rechazar.",
        ),
        (
            ["cadena", "iniciar"],
            "Indicá el archivo de requerimientos técnicos: --requerimientos <archivo>.",
        ),
        (
            ["cadena", "continuar", "--requerimientos", "x.md"],
            "--requerimientos y --stories van solo con iniciar.",
        ),
        (
            ["cadena", "descartar", "--stories", "2"],
            "--requerimientos y --stories van solo con iniciar.",
        ),
        (
            ["cadena", "--detener", "--stories", "2"],
            "--requerimientos y --stories van solo con iniciar.",
        ),
        (["ceremonia", "cadena"], NO_ES_CEREMONIA),
    ],
)
def test_validaciones_sin_hablar_con_el_sm(raiz, capsys, argumentos, esperado):
    assert comando.main(argumentos, raiz=raiz) == 1
    assert esperado in capsys.readouterr().err  # el SM no está levantado: no se lo consultó


def test_stories_menor_que_uno(raiz, requerimientos, capsys):
    argumentos = ["cadena", "iniciar", "--requerimientos", str(requerimientos), "--stories", "0"]
    assert comando.main(argumentos, raiz=raiz) == 1
    assert "--stories tiene que ser un número entero, 1 o más." in capsys.readouterr().err


def test_archivo_de_requerimientos_inexistente(raiz, tmp_path, capsys):
    ruta = tmp_path / "no-existe.md"
    assert comando.main(["cadena", "iniciar", "--requerimientos", str(ruta)], raiz=raiz) == 1
    assert f"No existe el archivo de requerimientos técnicos: {ruta}." in capsys.readouterr().err


def test_archivo_que_no_es_utf8(raiz, tmp_path, capsys):
    ruta = tmp_path / "raro.md"
    ruta.write_bytes(b"\xff\xfe\x00\xd8 no es utf-8 \x80\x81")
    assert comando.main(["cadena", "iniciar", "--requerimientos", str(ruta)], raiz=raiz) == 1
    esperado = f"No se pudo leer {ruta}: tiene que ser un archivo de texto en UTF-8."
    assert esperado in capsys.readouterr().err


def test_archivo_vacio(raiz, tmp_path, capsys):
    ruta = tmp_path / "vacio.md"
    ruta.write_text("  \n", encoding="utf-8")
    assert comando.main(["cadena", "iniciar", "--requerimientos", str(ruta)], raiz=raiz) == 1
    assert "El archivo de requerimientos técnicos está vacío." in capsys.readouterr().err


def test_archivo_demasiado_largo(raiz, tmp_path, capsys):
    escribir_env(
        raiz, MODELO_PROVEEDOR="falso", MODELO_GUION="guion.yaml", MAX_CARACTERES_CONTEXTO=10
    )
    ruta = tmp_path / "largo.md"
    ruta.write_text("x" * 11, encoding="utf-8")
    assert comando.main(["cadena", "iniciar", "--requerimientos", str(ruta)], raiz=raiz) == 1
    esperado = (
        "El archivo de requerimientos técnicos tiene 11 caracteres; el máximo es 10 "
        "(MAX_CARACTERES_CONTEXTO)."
    )
    assert esperado in capsys.readouterr().err


def test_cadena_yaml_invalida(raiz, requerimientos, capsys):
    editar_yaml(raiz / "ceremonias" / "cadena.yaml", lambda d: d.pop("eslabones"))
    argumentos = ["cadena", "iniciar", "--requerimientos", str(requerimientos)]
    assert comando.main(argumentos, raiz=raiz) == 1
    assert "ceremonias/cadena.yaml: falta 'eslabones'." in capsys.readouterr().err


# --- el comando con un SM simulado: avance y códigos de salida ---


class _Pedidos(list):
    """Las metadata que le llegaron al SM simulado; `respuestas` es lo que contesta."""

    respuestas: dict


@pytest.fixture
def sm_simulado(monkeypatch):
    """El SM responde lo que se le diga a `respuestas` y el comando no espera de más."""
    pedidos = _Pedidos()
    respuestas = {"texto": f"Cadena iniciada: {ID}\nActa: actas/{ID}/"}

    async def enviar_simulado(url, texto, **opciones):
        pedidos.append(opciones["metadata"])
        return respuestas["texto"], "c"

    monkeypatch.setattr(comando, "enviar", enviar_simulado)
    monkeypatch.setattr(comando, "ESPERA_AVANCE", 0.01)
    pedidos.respuestas = respuestas
    return pedidos


def escribir_cadena(raiz, estado_final="terminada", corte=None, **cambios):
    """Una `cadena.json` con los ocho eslabones, hasta `corte` terminados."""
    config = cargar_cadena(raiz, cargar_equipo(raiz / "config" / "equipo.yaml"))
    estado = crear_estado(ID, config, "requerimientos.md", [], "falso", "guion.yaml")
    for eslabon in estado.eslabones:
        if corte is not None and eslabon.numero >= corte:
            break
        eslabon.estado, eslabon.como_termino = "terminado", "completa"
        eslabon.corridas = [f"2026-12-07_10-0{eslabon.numero}-00_{eslabon.ceremonia}"]
    if corte is not None:
        interrumpido = estado.eslabones[corte]
        interrumpido.estado, interrumpido.como_termino = "interrumpido", "interrumpida"
        interrumpido.motivo = "el modelo dejó de responder (posible límite de uso del proveedor)"
        interrumpido.corridas = [f"2026-12-07_10-0{corte}-00_{interrumpido.ceremonia}"]
    estado.estado = estado_final
    if estado_final != "en_curso":
        estado.tramos[0].fin = ahora()
    for campo, valor in cambios.items():
        setattr(estado, campo, valor)
    escribir_acta_cadena(raiz / "actas" / ID, estado, lambda t: t)
    for eslabon in estado.eslabones:
        for corrida in eslabon.corridas:
            carpeta = raiz / "actas" / ID / corrida
            carpeta.mkdir(parents=True, exist_ok=True)
            acta = a_dict(
                Corrida(
                    id=corrida,
                    ceremonia=eslabon.ceremonia,
                    objetivo="Objetivo de prueba.",
                    participantes={"sm": "Scrum Master"},
                    inicio=ahora(),
                    fin=ahora(),
                    proveedor="falso",
                    modelo="guion.yaml",
                    limites={"max_turnos": 20},
                    como_termino=eslabon.como_termino,
                    motivo=eslabon.motivo,
                    turnos_usados=1,
                    pasos=[
                        RegistroPaso(
                            numero="1",
                            nombre="Paso de prueba",
                            tipo="exposicion",
                            turnos=[Turno(numero=1, agente="sm", resultado="hablo", texto="Hola.")],
                        )
                    ],
                )
            )
            (carpeta / "acta.json").write_text(json.dumps(acta), encoding="utf-8")
    return estado


def test_iniciar_muestra_el_avance_y_termina_con_cero(raiz, requerimientos, sm_simulado, capsys):
    escribir_cadena(
        raiz,
        compuerta={
            "candidatas": 5,
            "listas": 4,
            "porcentaje": 80.0,
            "umbral": 90,
            "cumplida": False,
            "faltan": [],
        },
        sprint={
            "id": "S-1",
            "a_crear": {"nombre": "Sprint 1"},
            "sprint_goal": "Goal de prueba.",
            "comprometido": 21,
            "capacity": 24,
        },
    )
    argumentos = ["cadena", "iniciar", "--requerimientos", str(requerimientos)]
    assert comando.main(argumentos, raiz=raiz) == 0
    [metadata] = sm_simulado
    assert metadata == {
        "cadena": "iniciar",
        "requerimientos": "Python y SQLite. Pruebas con pytest.",
        "requerimientos_archivo": "requerimientos-tecnicos.md",
    }
    salida = capsys.readouterr().out
    assert f"Cadena iniciada: {ID}" in salida
    assert "[0/8] Fundamentos técnicos — empieza (2026-12-07_10-00-00_fundamentos)" in salida
    assert "[Paso 1 Paso de prueba]" in salida and "#1 Scrum Master: Hola." in salida
    assert "[0/8] Fundamentos técnicos — completa" in salida
    assert "[7/8] Sprint Planning — completa" in salida
    assert f"Cadena {ID} terminada." in salida
    assert "  Compuerta: 4 de 5 candidatas en Ready (80 %): no se cumplió." in salida
    assert '  Sprint S-1 "Sprint 1": goal "Goal de prueba.", comprometido 21 de 24.' in salida
    assert f"Resumen: actas/{ID}/resumen.md" in salida
    orden = [salida.index(f"[{n}/8]") for n in range(9)]
    assert orden == sorted(orden)


def test_una_cadena_cortada_sale_con_uno(raiz, requerimientos, sm_simulado, capsys):
    escribir_cadena(raiz, "cortada", corte=3)
    argumentos = ["cadena", "iniciar", "--requerimientos", str(requerimientos), "--stories", "2"]
    assert comando.main(argumentos, raiz=raiz) == 1
    assert sm_simulado[0]["stories"] == 2
    salida = capsys.readouterr().out
    assert (
        "[3/8] Backlog Refinement #1 — interrumpida (el modelo dejó de responder "
        "(posible límite de uso del proveedor))" in salida
    )
    assert (
        f"Cadena {ID} cortada en el eslabón 3. Para seguir: "
        "uv run python -m equipo cadena continuar" in salida
    )
    assert f"Resumen: actas/{ID}/resumen.md" in salida


def test_una_cadena_con_observaciones_sale_con_uno_y_las_muestra(
    raiz, requerimientos, sm_simulado, capsys
):
    escribir_cadena(
        raiz,
        "terminada_con_observaciones",
        observaciones=[
            "el sprint S-1 no lo creó esta cadena",
            "el sprint S-1 no tiene ninguna story comprometida",
        ],
    )
    argumentos = ["cadena", "iniciar", "--requerimientos", str(requerimientos)]
    assert comando.main(argumentos, raiz=raiz) == 1
    salida = capsys.readouterr().out
    assert f"Cadena {ID} terminada con observaciones: el resultado no cuadra." in salida
    assert "  - el sprint S-1 no lo creó esta cadena." in salida
    assert "  - el sprint S-1 no tiene ninguna story comprometida." in salida
    assert f"Cadena {ID} terminada." not in salida
    assert f"Resumen: actas/{ID}/resumen.md" in salida


def test_continuar_y_descartar_viajan_al_sm(raiz, sm_simulado, capsys):
    sm_simulado.respuestas["texto"] = "Cadena descartada."
    assert comando.main(["cadena", "descartar"], raiz=raiz) == 0
    assert comando.main(["cadena", "--detener"], raiz=raiz) == 0
    assert [m["cadena"] for m in sm_simulado] == ["descartar", "detener"]
    assert "Cadena descartada." in capsys.readouterr().out
    escribir_cadena(raiz, "terminada")
    sm_simulado.respuestas["texto"] = (
        f"Cadena continuada: {ID} (desde el eslabón 3: Backlog Refinement #1)\nActa: actas/{ID}/"
    )
    assert comando.main(["cadena", "continuar"], raiz=raiz) == 0
    assert sm_simulado[-1] == {"cadena": "continuar"}
    assert "Cadena continuada:" in capsys.readouterr().out


def test_ctrl_c_solo_deja_de_mostrar(raiz, requerimientos, sm_simulado, monkeypatch, capsys):
    escribir_cadena(raiz, "en_curso", corte=None)

    def interrumpir():
        raise KeyboardInterrupt

    monkeypatch.setattr(comando, "_esperar", interrumpir)
    argumentos = ["cadena", "iniciar", "--requerimientos", str(requerimientos)]
    assert comando.main(argumentos, raiz=raiz) == 1
    assert (
        "La cadena sigue. Para detenerla: uv run python -m equipo cadena --detener. "
        f"Acta: actas/{ID}/" in capsys.readouterr().err
    )


def test_el_sm_deja_de_responder(raiz, requerimientos, sm_simulado, monkeypatch, capsys):
    escribir_cadena(raiz, "en_curso")

    async def caido(url):
        return False

    monkeypatch.setattr(comando, "levantado", caido)
    monkeypatch.setattr(comando, "cargar_entorno", lambda raiz: _EntornoCorto())
    argumentos = ["cadena", "iniciar", "--requerimientos", str(requerimientos)]
    assert comando.main(argumentos, raiz=raiz) == 1
    assert f"El Scrum Master dejó de responder. El acta quedó en actas/{ID}/" in (
        capsys.readouterr().err
    )


class _EntornoCorto:
    tiempo_maximo_turno = 0.05
    max_caracteres_contexto = 8000


def test_sm_no_levantado(raiz, requerimientos, capsys):
    argumentos = ["cadena", "iniciar", "--requerimientos", str(requerimientos)]
    assert comando.main(argumentos, raiz=raiz) == 1
    assert "Scrum Master no está levantado" in capsys.readouterr().err


# --- la cadena en el SM, con los seis agentes (a2a-cadena.md §1) ---


@pytest.mark.anyio
async def test_un_agente_que_no_es_el_sm_rechaza_la_cadena(levantar_agente):
    po = levantar_agente("po", [])
    with pytest.raises(ErrorConsulta) as error:
        await iniciar(po)
    assert "Solo el Scrum Master facilita ceremonias." in str(error.value)


@pytest.mark.anyio
async def test_participantes_caidos(levantar_agente, raiz, servidor):
    sembrar_feature(servidor[1])
    sm = levantar_agente("sm", [])
    levantar_agente("po", [])
    with pytest.raises(ErrorConsulta) as error:
        await iniciar(sm)
    assert (
        "No están levantados: Tech Architect (ta), Quality Engineer (qe), Dev Ana (dev-ana), "
        "Dev Bruno (dev-bruno). Levantá el equipo con: uv run python -m equipo levantar"
    ) in str(error.value)
    assert not (raiz / "actas").exists()


@pytest.mark.anyio
async def test_sin_feature_en_el_tablero(levantar_agente, raiz, servidor):
    agentes = levantar_todos(levantar_agente)
    with pytest.raises(ErrorConsulta) as error:
        await iniciar(agentes["sm"])
    assert (
        "El tablero no tiene ninguna Feature. Cargala con: "
        "uv run python -m tablero.admin cargar-feature <archivo>" in str(error.value)
    )
    assert not (raiz / "actas").exists()


@pytest.mark.anyio
@pytest.mark.parametrize("estados", [["Committed"], ["Draft", "Committed", "Dropped", "Dropped"]])
async def test_tablero_con_stories_se_niega_con_el_conteo(
    levantar_agente, raiz, servidor, estados
):
    feature = sembrar_feature(servidor[1])
    for estado in estados:
        sembrar_story(servidor[1], feature, estado)
    agentes = levantar_todos(levantar_agente)
    with pytest.raises(ErrorConsulta) as error:
        await iniciar(agentes["sm"])
    mensaje = str(error.value)
    esperado = ", ".join(f"{e} {estados.count(e)}" for e in dict.fromkeys(estados))
    assert f"El tablero ya tiene stories ({esperado})" in mensaje
    assert "uv run python -m tablero.admin reiniciar --si" in mensaje
    assert "uv run python -m tablero.admin cargar-feature <archivo>" in mensaje
    assert "uv run python -m equipo cadena continuar" in mensaje
    assert not (raiz / "actas").exists()


@pytest.mark.anyio
async def test_requerimientos_vacios_o_cadena_invalida(levantar_agente, raiz, servidor):
    sembrar_feature(servidor[1])
    agentes = levantar_todos(levantar_agente)
    with pytest.raises(ErrorConfiguracionDeUso) as error:
        await iniciar(agentes["sm"], requerimientos="  ")
    assert "El archivo de requerimientos técnicos está vacío." in str(error.value)
    editar_yaml(raiz / "ceremonias" / "cadena.yaml", lambda d: d.pop("eslabones"))
    with pytest.raises(ErrorConfiguracionDeUso) as error:
        await iniciar(agentes["sm"])
    assert "ceremonias/cadena.yaml: falta 'eslabones'." in str(error.value)
    assert not (raiz / "actas").exists()


ErrorConfiguracionDeUso = ErrorConsulta


@pytest.mark.anyio
async def test_iniciar_responde_enseguida_y_la_cadena_se_corta_si_el_modelo_no_responde(
    levantar_agente, raiz, servidor
):
    sembrar_feature(servidor[1])
    editar_yaml(
        raiz / "ceremonias" / "cadena.yaml",
        lambda d: d["parametros"].update(max_fallidos_seguidos=3),
    )
    agentes = levantar_todos(levantar_agente)  # sin guion: todos los turnos fallan
    inicio = time.monotonic()
    respuesta, _ = await iniciar(agentes["sm"])
    assert time.monotonic() - inicio < 5
    id = id_de(respuesta)
    assert id.endswith("_cadena")
    carpeta = raiz / "actas" / id
    assert (carpeta / "requerimientos.md").read_text(encoding="utf-8") == "Python y SQLite."
    estado = await esperar_estado(raiz, id, ("cortada",))
    corte = "el modelo dejó de responder (posible límite de uso del proveedor)"
    assert estado["eslabones"][0]["estado"] == "interrumpido"
    assert estado["eslabones"][0]["motivo"] == corte
    assert [e["estado"] for e in estado["eslabones"][1:]] == ["pendiente"] * 8
    assert estado["tramos"][0]["motivo_fin"] == corte
    [corrida] = estado["eslabones"][0]["corridas"]
    acta = json.loads((carpeta / corrida / "acta.json").read_text(encoding="utf-8"))
    assert acta["cadena"] == id and acta["como_termino"] == "interrumpida"
    assert acta["limites"]["max_fallidos_seguidos"] == 3
    # con una cadena cortada, otra no se puede iniciar
    with pytest.raises(ErrorConsulta) as error:
        await iniciar(agentes["sm"])
    assert (
        f"Hay una cadena sin terminar: {id} (cortada en el eslabón 0: Fundamentos técnicos). "
        "Continuala con: uv run python -m equipo cadena continuar, o descartala con: "
        "uv run python -m equipo cadena descartar" in str(error.value)
    )


@pytest.mark.anyio
async def test_una_cadena_en_curso_bloquea_lo_demas_y_se_detiene(
    levantar_agente, raiz, servidor, monkeypatch
):
    sembrar_feature(servidor[1])
    envolver, llego, liberar = bloquear()
    sm = levantar_agente("sm", [])
    levantar_agente("ta", [{"texto": "Propuesta."}], envolver=envolver)
    for id in ("po", "qe", "dev-ana", "dev-bruno"):
        levantar_agente(id, [])
    codigo = {"commit": "abc", "cambios_sin_commitear": False}
    monkeypatch.setattr("ceremonia.facilitador.leer_codigo", lambda raiz: codigo)
    respuesta, _ = await iniciar(sm)
    id = id_de(respuesta)
    await asyncio.to_thread(llego.wait, 20)
    en_curso = (
        f"Ya hay una cadena en curso: {id}. Esperá a que termine o "
        "detenela con: uv run python -m equipo cadena --detener"
    )
    with pytest.raises(ErrorConsulta) as error:
        await iniciar(sm)
    assert en_curso in str(error.value)
    with pytest.raises(ErrorConsulta) as error:
        await enviar(sm.url, "Facilitá.", metadata={"facilitar": "prueba"}, tiempo=30)
    assert en_curso in str(error.value)
    detenida, _ = await enviar(sm.url, "Detené.", metadata={"cadena": "detener"}, tiempo=60)
    liberar.set()
    assert detenida == f"Cadena {id} detenida. Acta: actas/{id}/"
    estado = cadena_json(raiz, id)
    assert estado["estado"] == "cortada"
    assert estado["tramos"][0]["motivo_fin"] == "detenida por el usuario"
    assert estado["codigo"] == codigo
    sin_cadena, _ = await enviar(sm.url, "Detené.", metadata={"cadena": "detener"}, tiempo=30)
    assert sin_cadena == "No hay ninguna cadena en curso."


@pytest.mark.anyio
async def test_detener_la_ceremonia_durante_una_cadena_la_deja_cortada(
    levantar_agente, raiz, servidor
):
    sembrar_feature(servidor[1])
    envolver, llego, liberar = bloquear()
    sm = levantar_agente("sm", [])
    levantar_agente("ta", [{"texto": "Propuesta."}], envolver=envolver)
    for id in ("po", "qe", "dev-ana", "dev-bruno"):
        levantar_agente(id, [])
    respuesta, _ = await iniciar(sm)
    id = id_de(respuesta)
    await asyncio.to_thread(llego.wait, 20)
    detenida, _ = await enviar(sm.url, "Detené.", metadata={"detener_ceremonia": True}, tiempo=60)
    liberar.set()
    assert detenida == f"Cadena {id} detenida. Acta: actas/{id}/"
    assert cadena_json(raiz, id)["estado"] == "cortada"


@pytest.mark.anyio
async def test_facilitar_cadena_como_ceremonia_se_rechaza(levantar_agente, raiz):
    sm = levantar_agente("sm", [])
    with pytest.raises(ErrorConsulta) as error:
        await enviar(sm.url, "Facilitá.", metadata={"facilitar": "cadena"}, tiempo=30)
    assert NO_ES_CEREMONIA in str(error.value)


@pytest.mark.anyio
async def test_una_ceremonia_en_curso_bloquea_la_cadena(levantar_agente, raiz, servidor):
    almacen = servidor[1]
    sembrar_feature(almacen)
    envolver, llego, liberar = bloquear()
    sm = levantar_agente("sm", [])
    levantar_agente("po", [{"texto": "Hola."}], envolver=envolver)
    levantar_agente("qe", [])
    for id in ("ta", "dev-ana", "dev-bruno"):
        levantar_agente(id, [])
    editar_yaml(
        raiz / "ceremonias" / "prueba.yaml", lambda d: d.update(criterio_entrada={"features": True})
    )
    respuesta, _ = await enviar(sm.url, "Facilitá.", metadata={"facilitar": "prueba"}, tiempo=30)
    id = respuesta.splitlines()[0].removeprefix("Ceremonia iniciada: ")
    await asyncio.to_thread(llego.wait, 20)
    with pytest.raises(ErrorConsulta) as error:
        await iniciar(sm)
    assert (
        f"Ya hay una ceremonia en curso: {id}. Esperá a que termine o "
        "detenela con: uv run python -m equipo ceremonia --detener" in str(error.value)
    )
    liberar.set()
    await enviar(sm.url, "Detené.", metadata={"detener_ceremonia": True}, tiempo=60)


# --- continuar, descartar y el SM que se cerró (US2, T052) ---

SIN_PENDIENTE = "No hay ninguna cadena sin terminar."


def cadena_con_corte_rapido(raiz):
    """Con 3 fallidos seguidos, una cadena con agentes sin guion se corta en Fundamentos."""
    editar_yaml(
        raiz / "ceremonias" / "cadena.yaml",
        lambda d: d["parametros"].update(max_fallidos_seguidos=3),
    )


@pytest.mark.anyio
@pytest.mark.parametrize("accion", ["continuar", "descartar"])
async def test_sin_cadena_pendiente(levantar_agente, raiz, accion):
    sm = levantar_agente("sm", [])
    with pytest.raises(ErrorConsulta) as error:
        await enviar(sm.url, "Hacelo.", metadata={"cadena": accion}, tiempo=30)
    assert SIN_PENDIENTE in str(error.value)


@pytest.mark.anyio
async def test_continuar_una_cadena_cortada(levantar_agente, raiz, servidor):
    sembrar_feature(servidor[1])
    cadena_con_corte_rapido(raiz)
    agentes = levantar_todos(levantar_agente)
    id = id_de((await iniciar(agentes["sm"]))[0])
    primero = await esperar_estado(raiz, id, ("cortada",))
    assert len(primero["tramos"]) == 1

    respuesta, _ = await enviar(
        agentes["sm"].url, "Seguí.", metadata={"cadena": "continuar"}, tiempo=30
    )
    assert respuesta == (
        f"Cadena continuada: {id} (desde el eslabón 0: Fundamentos técnicos)\nActa: actas/{id}/"
    )
    # los agentes siguen sin guion: se vuelve a cortar en el mismo eslabón, con un tramo más
    await asyncio.sleep(0.2)
    segundo = await esperar_estado(raiz, id, ("cortada",))
    while len(segundo["tramos"]) < 2 or segundo["tramos"][-1]["fin"] is None:
        await asyncio.sleep(0.05)
        segundo = await esperar_estado(raiz, id, ("cortada",))
    assert len(segundo["eslabones"][0]["corridas"]) == 2
    assert segundo["eslabones"][0]["corridas"][0] == primero["eslabones"][0]["corridas"][0]
    assert [t["numero"] for t in segundo["tramos"]] == [1, 2]
    assert (raiz / "actas" / id / "resumen.md").is_file()


@pytest.mark.anyio
async def test_descartar_deja_iniciar_otra(levantar_agente, raiz, servidor):
    sembrar_feature(servidor[1])
    cadena_con_corte_rapido(raiz)
    agentes = levantar_todos(levantar_agente)
    sm = agentes["sm"]
    primera = id_de((await iniciar(sm))[0])
    await esperar_estado(raiz, primera, ("cortada",))
    descartada, _ = await enviar(sm.url, "Descartá.", metadata={"cadena": "descartar"}, tiempo=30)
    assert descartada == f"Cadena {primera} descartada."
    assert cadena_json(raiz, primera)["estado"] == "descartada"
    with pytest.raises(ErrorConsulta) as error:
        await enviar(sm.url, "Seguí.", metadata={"cadena": "continuar"}, tiempo=30)
    assert SIN_PENDIENTE in str(error.value)
    segunda = id_de((await iniciar(sm))[0])
    assert segunda != primera
    await esperar_estado(raiz, segunda, ("cortada",))


@pytest.mark.anyio
async def test_una_cadena_terminada_no_se_continua(levantar_agente, raiz, requerimientos):
    escribir_cadena(raiz, "terminada")
    sm = levantar_agente("sm", [])
    with pytest.raises(ErrorConsulta) as error:
        await enviar(sm.url, "Seguí.", metadata={"cadena": "continuar"}, tiempo=30)
    assert SIN_PENDIENTE in str(error.value)


@pytest.mark.anyio
async def test_al_arrancar_el_sm_cierra_la_cadena_que_quedo_en_curso(levantar_agente, raiz):
    escribir_cadena(raiz, "en_curso", corte=2)
    ruta = raiz / "actas" / ID / "cadena.json"
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    datos["eslabones"][2].update(estado="en_curso", como_termino=None, motivo=None)
    ruta.write_text(json.dumps(datos), encoding="utf-8")
    corrida = datos["eslabones"][2]["corridas"][0]
    acta_ruta = raiz / "actas" / ID / corrida / "acta.json"
    acta = json.loads(acta_ruta.read_text(encoding="utf-8"))
    acta.update(como_termino="en_curso", motivo=None, inicio="2026-12-07T10:02:00-03:00")
    acta_ruta.write_text(json.dumps(acta), encoding="utf-8")

    sm = levantar_agente("sm", [])
    estado = cadena_json(raiz, ID)
    assert estado["estado"] == "cortada"
    assert estado["eslabones"][2]["estado"] == "interrumpido"
    assert estado["eslabones"][2]["motivo"] == "el SM se cerró sin terminar"
    assert estado["tramos"][-1]["motivo_fin"] == "el SM se cerró sin terminar"
    assert estado["tramos"][-1]["fin"] is not None
    cerrada = json.loads(acta_ruta.read_text(encoding="utf-8"))
    assert cerrada["como_termino"] == "interrumpida"
    assert f"La cadena {ID} había quedado en curso: se marcó como cortada." in sm.salida.getvalue()
    # y se puede iniciar otra solo después de continuar o descartar esta
    with pytest.raises(ErrorConsulta) as error:
        await iniciar(sm)
    assert f"Hay una cadena sin terminar: {ID} (cortada en el eslabón 2:" in str(error.value)


# --- spec 009: aprobar y rechazar la cadena que espera (contracts/comandos.md) ---


def escribir_espera(raiz, espera=1):
    """Una cadena que espera aprobación antes del Sprint Planning (eslabón 7)."""
    estado = escribir_cadena(raiz, "esperando_aprobacion")
    planning = estado.eslabones[7]
    planning.estado, planning.como_termino, planning.corridas = "pendiente", None, []
    planning.aprobacion = {"estado": "pendiente", "espera": espera, "momento": None, "motivo": None}
    estado.aprobacion_pendiente = {
        "eslabon": 7,
        "espera": espera,
        "candidatas": [{"story": "US-1", "titulo": "Una", "estado": "Ready"}],
        "compuerta": {
            "candidatas": 5,
            "listas": 4,
            "porcentaje": 80.0,
            "umbral": 90,
            "cumplida": False,
            "faltan": [],
        },
    }
    escribir_acta_cadena(raiz / "actas" / ID, estado, lambda t: t)
    return estado


def decisiones_de(raiz):
    almacen = AlmacenSqlite(raiz / "tablero.db")
    return [e for e in almacen.listar_historial() if e["accion"].endswith("_cadena")]


@pytest.fixture
def sm_que_termina(raiz, monkeypatch):
    """Un SM simulado que retoma la cadena y la termina; anota lo que le pidieron."""
    pedidos = []

    async def enviar_simulado(url, texto, **opciones):
        pedidos.append(opciones["metadata"])
        if opciones["metadata"]["cadena"] == "aprobar":
            escribir_cadena(raiz, "terminada")
            return (
                f"Cadena aprobada: {ID} (sigue desde el eslabón 7: Sprint Planning)\nActa: x",
                "c",
            )
        return f"Cadena rechazada: {ID} ({opciones['metadata']['motivo']}).", "c"

    monkeypatch.setattr(comando, "enviar", enviar_simulado)
    monkeypatch.setattr(comando, "ESPERA_AVANCE", 0.01)
    return pedidos


def test_aprobar_sin_cadena_esperando_no_toca_nada(raiz, sm_simulado, capsys):
    assert comando.main(["cadena", "aprobar"], raiz=raiz) == 1
    assert "No hay ninguna cadena esperando aprobación." in capsys.readouterr().err
    assert sm_simulado == [] and not (raiz / "tablero.db").exists()


def test_una_cadena_cortada_no_espera_aprobacion(raiz, sm_simulado, capsys):
    escribir_cadena(raiz, "cortada", corte=3)
    assert comando.main(["cadena", "rechazar", "No"], raiz=raiz) == 1
    assert "No hay ninguna cadena esperando aprobación." in capsys.readouterr().err
    assert sm_simulado == []


@pytest.mark.parametrize(
    ("argumentos", "esperado"),
    [
        (["cadena", "rechazar"], 'Indicá el motivo: cadena rechazar "<motivo>".'),
        (["cadena", "rechazar", "  "], 'Indicá el motivo: cadena rechazar "<motivo>".'),
        (["cadena", "aprobar", "porque sí"], "El motivo va solo con rechazar."),
        (["cadena", "continuar", "porque sí"], "El motivo va solo con rechazar."),
        (["cadena", "aprobar", "--stories", "2"], "van solo con iniciar."),
        (["cadena", "aprobar", "--detener"], "--detener no va con iniciar"),
    ],
)  # fmt: skip
def test_validaciones_de_aprobar_y_rechazar(raiz, sm_simulado, capsys, argumentos, esperado):
    escribir_espera(raiz)
    assert comando.main(argumentos, raiz=raiz) == 1
    assert esperado in capsys.readouterr().err
    assert sm_simulado == []
    assert not (raiz / "tablero.db").exists()  # no se escribió ninguna decisión


def test_la_espera_sale_con_tres_y_dice_como_decidir(raiz, requerimientos, sm_simulado, capsys):
    escribir_espera(raiz)
    argumentos = ["cadena", "iniciar", "--requerimientos", str(requerimientos)]
    assert comando.main(argumentos, raiz=raiz) == 3
    salida = capsys.readouterr().out
    assert f"Cadena {ID} espera tu aprobación antes del eslabón 7: Sprint Planning." in salida
    assert "  Candidatas: 1." in salida
    assert "  Compuerta: 4 de 5 candidatas en Ready (80 %): no se cumple." in salida
    assert "  Para aprobar: uv run python -m equipo cadena aprobar" in salida
    assert '  Para rechazar: uv run python -m equipo cadena rechazar "<motivo>"' in salida
    assert f"Resumen: actas/{ID}/resumen.md" in salida


def test_aprobar_registra_la_decision_a_nombre_del_usuario_y_sigue(raiz, sm_que_termina, capsys):
    escribir_espera(raiz)
    assert comando.main(["cadena", "aprobar"], raiz=raiz) == 0
    assert sm_que_termina == [{"cadena": "aprobar"}]
    [decision] = decisiones_de(raiz)
    assert (decision["agente"], decision["intervencion_humana"]) == ("usuario", True)
    assert (decision["accion"], decision["elemento"]) == ("aprobar_cadena", ID)
    assert decision["pedido"] == {"cadena": ID, "eslabon": 7, "espera": 1, "motivo": None}
    salida = capsys.readouterr().out
    assert "Decisión registrada: aprobar la cadena" in salida
    assert f"Cadena aprobada: {ID}" in salida and f"Cadena {ID} terminada." in salida


def test_rechazar_registra_el_motivo_y_sale_con_uno(raiz, sm_que_termina, capsys):
    escribir_espera(raiz)
    assert comando.main(["cadena", "rechazar", "Faltan criterios"], raiz=raiz) == 1
    assert sm_que_termina == [{"cadena": "rechazar", "motivo": "Faltan criterios"}]
    [decision] = decisiones_de(raiz)
    assert (decision["accion"], decision["pedido"]["motivo"]) == (
        "rechazar_cadena",
        "Faltan criterios",
    )
    assert f"Cadena rechazada: {ID} (Faltan criterios)." in capsys.readouterr().out


def test_el_reintento_tras_un_fallo_del_sm_no_duplica_la_decision(raiz, monkeypatch, capsys):
    escribir_espera(raiz)

    def sm_caido(*_):
        raise ErrorConfiguracion(["El Scrum Master no está levantado."])

    monkeypatch.setattr(comando, "_pedir", sm_caido)
    assert comando.main(["cadena", "aprobar"], raiz=raiz) == 1
    assert len(decisiones_de(raiz)) == 1  # la decisión quedó registrada aunque el SM falló
    capsys.readouterr()

    pedidos = []

    async def enviar_simulado(url, texto, **opciones):
        pedidos.append(opciones["metadata"])
        escribir_cadena(raiz, "terminada")
        return f"Cadena aprobada: {ID} (sigue desde el eslabón 7: Sprint Planning)\nActa: x", "c"

    monkeypatch.undo()
    monkeypatch.setattr(comando, "enviar", enviar_simulado)
    monkeypatch.setattr(comando, "ESPERA_AVANCE", 0.01)
    assert comando.main(["cadena", "aprobar"], raiz=raiz) == 0
    salida = capsys.readouterr().out
    assert "La decisión ya estaba registrada para esta espera: no se escribió otra." in salida
    assert len(decisiones_de(raiz)) == 1
    assert pedidos == [{"cadena": "aprobar"}]  # y terminó de retomar la cadena


def test_la_decision_contraria_a_la_registrada_no_se_escribe(raiz, sm_que_termina, capsys):
    escribir_espera(raiz)
    comando.main(["cadena", "aprobar"], raiz=raiz)
    escribir_espera(raiz)  # el SM falló y la cadena sigue esperando
    capsys.readouterr()
    sm_que_termina.clear()
    assert comando.main(["cadena", "rechazar", "Ahora no"], raiz=raiz) == 1
    assert "Esta espera ya tiene una aprobación registrada: no se puede cambiar." in (
        capsys.readouterr().err
    )
    assert sm_que_termina == []  # ni siquiera se le pidió al SM
    assert [d["accion"] for d in decisiones_de(raiz)] == ["aprobar_cadena"]


# --- con el SM de verdad ---


@pytest.mark.anyio
async def test_el_sm_no_sigue_una_cadena_en_espera_ni_deja_iniciar_otra(levantar_agente, raiz):
    escribir_espera(raiz)
    sm = levantar_agente("sm", [])
    with pytest.raises(ErrorConsulta) as error:
        await enviar(sm.url, "Seguí.", metadata={"cadena": "continuar"}, tiempo=30)
    assert f"La cadena {ID} espera tu aprobación" in str(error.value)
    assert cadena_json(raiz)["estado"] == "esperando_aprobacion"  # no se saltó la aprobación
    with pytest.raises(ErrorConsulta) as error:
        await iniciar(sm)
    assert f"Hay una cadena sin terminar: {ID} (espera aprobación en el eslabón 7:" in str(
        error.value
    )


@pytest.mark.anyio
async def test_el_sm_rechaza_aprobar_o_rechazar_sin_espera_y_rechazar_sin_motivo(
    levantar_agente, raiz
):
    sm = levantar_agente("sm", [])
    for metadata in ({"cadena": "aprobar"}, {"cadena": "rechazar", "motivo": "No"}):
        with pytest.raises(ErrorConsulta) as error:
            await enviar(sm.url, "Hacelo.", metadata=metadata, tiempo=30)
        assert "No hay ninguna cadena esperando aprobación." in str(error.value)
    escribir_espera(raiz)
    with pytest.raises(ErrorConsulta) as error:
        await enviar(sm.url, "Hacelo.", metadata={"cadena": "rechazar"}, tiempo=30)
    assert "Indicá el motivo" in str(error.value)
    assert cadena_json(raiz)["estado"] == "esperando_aprobacion"


@pytest.mark.anyio
async def test_descartar_funciona_estando_en_espera(levantar_agente, raiz):
    escribir_espera(raiz)
    sm = levantar_agente("sm", [])
    respuesta, _ = await enviar(sm.url, "Descartá.", metadata={"cadena": "descartar"}, tiempo=30)
    assert respuesta == f"Cadena {ID} descartada."
    datos = cadena_json(raiz)
    assert datos["estado"] == "descartada" and datos["huellas"]  # una cadena descartada se cierra


@pytest.mark.anyio
async def test_rechazar_continuar_y_aprobar_con_el_sm(levantar_agente, raiz, servidor):
    sembrar_feature(servidor[1])
    cadena_con_corte_rapido(raiz)
    escribir_espera(raiz)
    agentes = levantar_todos(levantar_agente)
    sm = agentes["sm"]

    respuesta, _ = await enviar(
        sm.url, "No.", metadata={"cadena": "rechazar", "motivo": "Faltan criterios"}, tiempo=30
    )
    assert respuesta.startswith(f"Cadena rechazada: {ID} (Faltan criterios).")
    rechazada = cadena_json(raiz)
    assert rechazada["estado"] == "cortada"
    assert rechazada["eslabones"][7]["aprobacion"]["estado"] == "rechazada"
    assert rechazada["eslabones"][7]["aprobacion"]["motivo"] == "Faltan criterios"
    assert rechazada["tramos"][-1]["motivo_fin"] == "aprobación rechazada: Faltan criterios"
    assert rechazada["aprobacion_pendiente"] is None

    respuesta, _ = await enviar(sm.url, "Seguí.", metadata={"cadena": "continuar"}, tiempo=30)
    assert respuesta.startswith(f"Cadena continuada: {ID} (desde el eslabón 7:")
    segunda = await esperar_estado(raiz, ID, ("esperando_aprobacion",))
    assert segunda["aprobacion_pendiente"]["espera"] == 2  # rechazar y continuar abre otra espera
    assert len(segunda["tramos"]) == 2 and segunda["eslabones"][7]["corridas"] == []

    respuesta, _ = await enviar(sm.url, "Sí.", metadata={"cadena": "aprobar"}, tiempo=30)
    assert respuesta.startswith(f"Cadena aprobada: {ID} (sigue desde el eslabón 7: ")
    # los agentes no tienen guion: el Planning empieza (se aprobó) y se corta enseguida
    final = await esperar_estado(raiz, ID, ("cortada", "terminada"))
    assert final["eslabones"][7]["aprobacion"]["estado"] == "aprobada"
    assert len(final["eslabones"][7]["corridas"]) == 1  # el Planning corrió después de aprobar
