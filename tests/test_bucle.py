"""Bucle del agente: memoria, herramientas y límites (US2, US3 y US6)."""

import asyncio
import io
from dataclasses import replace

import pytest

from agente.bucle import Pedido, crear_agente, estimar
from agente.configuracion import cargar_agente
from agente.entorno import cargar_entorno
from agente.herramientas import Herramienta, Resultado
from agente.proveedores import ErrorModelo, Proveedor, Respuesta, crear_falso
from agente.registro import Registro

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def armar(proyecto):
    """Función que arma el agente PO con un proveedor y herramientas; devuelve `procesar`."""
    config = cargar_agente(proyecto, "po")
    registro = Registro("po", "Product Owner", "PO", proyecto, salida=io.StringIO())

    def crear(proveedor, herramientas=(), **cambios_entorno):
        entorno = replace(cargar_entorno(proyecto), **cambios_entorno)
        return crear_agente(
            config, config.sistema, proveedor, list(herramientas), entorno, registro
        )

    crear.config = config
    crear.registro = registro
    return crear


def pedido(texto, conversacion="c1", remitente="usuario"):
    return Pedido(
        texto=texto, conversacion=conversacion, remitente=remitente, ceremonia=None, profundidad=0
    )


def textos(mensajes):
    return [mensaje["texto"] for mensaje in mensajes]


# --- un mensaje ---


async def test_responde_con_el_texto_del_modelo(armar):
    proveedor = crear_falso("po", [{"texto": "Hola, soy PO."}])
    assert await armar(proveedor)(pedido("¿Quién sos?")) == "Hola, soy PO."
    [recibido] = proveedor.pedidos
    assert recibido["sistema"] == armar.config.sistema
    assert recibido["mensajes"] == [
        {"rol": "usuario", "texto": "[Mensaje del usuario]\n¿Quién sos?"}
    ]


async def test_el_modelo_sabe_que_agente_le_habla(armar):
    proveedor = crear_falso("po", [{"texto": "Hola."}])
    await armar(proveedor)(pedido("¿Qué pasa si falla?", remitente="qe"))
    [mensaje] = proveedor.pedidos[0]["mensajes"]
    assert mensaje["texto"] == "[Mensaje de Quality Engineer (qe)]\n¿Qué pasa si falla?"


@pytest.mark.parametrize("texto", ["", "  \n"])
async def test_respuesta_vacia_es_un_error(armar, texto):
    with pytest.raises(ErrorModelo) as error:
        await armar(crear_falso("po", [{"texto": texto}]))(pedido("Hola"))
    assert str(error.value) == "el modelo devolvió una respuesta vacía."


async def test_registra_lo_recibido_y_la_respuesta(armar):
    await armar(crear_falso("po", [{"texto": "Chau."}]))(pedido("Hola", remitente="qe"))
    recibido, respuesta = armar.registro.ruta.read_text(encoding="utf-8").splitlines()
    assert recibido.endswith("| c1 | recibido | Quality Engineer: Hola")
    assert respuesta.endswith("| c1 | respuesta | Chau.")


# --- memoria ---


async def test_recuerda_la_conversacion_y_no_mezcla_otras(armar):
    proveedor = crear_falso("po", [{"texto": "Uno."}, {"texto": "Dos."}, {"texto": "Tres."}])
    procesar = armar(proveedor)
    await procesar(pedido("Primero"))
    await procesar(pedido("Segundo"))
    await procesar(pedido("Aparte", conversacion="c2"))
    segundo, aparte = (recibido["mensajes"] for recibido in proveedor.pedidos[1:])
    assert textos(segundo) == [
        "[Mensaje del usuario]\nPrimero",
        "Uno.",
        "[Mensaje del usuario]\nSegundo",
    ]
    assert [mensaje["rol"] for mensaje in segundo] == ["usuario", "asistente", "usuario"]
    assert textos(aparte) == ["[Mensaje del usuario]\nAparte"]


async def test_si_el_modelo_falla_la_conversacion_queda_como_estaba(armar):
    falso = crear_falso("po", [{"texto": "Uno."}, {"texto": "Tres."}])

    async def responder(sistema, mensajes, herramientas, permitir):
        if "Falla" in mensajes[-1]["texto"]:
            raise ErrorModelo("no hay modelo.")
        return await falso.responder(sistema, mensajes, herramientas, permitir)

    procesar = armar(replace(falso, responder=responder))
    await procesar(pedido("Primero"))
    with pytest.raises(ErrorModelo):
        await procesar(pedido("Falla"))
    assert await procesar(pedido("Tercero")) == "Tres."
    assert textos(falso.pedidos[-1]["mensajes"]) == [
        "[Mensaje del usuario]\nPrimero",
        "Uno.",
        "[Mensaje del usuario]\nTercero",
    ]


# --- concurrencia ---


def proveedor_controlado():
    """Modelo que anota cuándo empieza cada mensaje y no responde hasta que se lo permitan."""
    empezados, permisos = [], {}

    async def responder(sistema, mensajes, herramientas, permitir):
        texto = mensajes[-1]["texto"].splitlines()[-1]
        empezados.append(texto)
        await permisos.setdefault(texto, asyncio.Event()).wait()
        return Respuesta(f"Respuesta a {texto}")

    def permitir(texto):
        permisos.setdefault(texto, asyncio.Event()).set()

    return Proveedor("prueba", "prueba", 100_000, responder), empezados, permitir


async def esperar(condicion):
    async with asyncio.timeout(5):
        while not condicion():
            await asyncio.sleep(0)


async def test_una_conversacion_se_procesa_de_a_un_mensaje_y_en_orden(armar):
    proveedor, empezados, permitir = proveedor_controlado()
    procesar = armar(proveedor)
    tareas = [asyncio.create_task(procesar(pedido(texto))) for texto in ("uno", "dos", "tres")]
    await esperar(lambda: empezados)
    for _ in range(20):
        await asyncio.sleep(0)
    assert empezados == ["uno"]
    for texto in ("tres", "dos", "uno"):
        permitir(texto)
    assert await asyncio.gather(*tareas) == [
        "Respuesta a uno",
        "Respuesta a dos",
        "Respuesta a tres",
    ]
    assert empezados == ["uno", "dos", "tres"]


async def test_conversaciones_distintas_se_procesan_a_la_vez(armar):
    proveedor, empezados, permitir = proveedor_controlado()
    procesar = armar(proveedor)
    lenta = asyncio.create_task(procesar(pedido("lenta", conversacion="c1")))
    await esperar(lambda: empezados == ["lenta"])
    permitir("rápida")
    assert await procesar(pedido("rápida", conversacion="c2")) == "Respuesta a rápida"
    assert not lenta.done()
    permitir("lenta")
    assert await lenta == "Respuesta a lenta"


# --- contexto (research R5) ---


async def test_recorta_los_intercambios_mas_antiguos(armar):
    """El historial previo ocupa como mucho la mitad del contexto."""
    recibidos = []

    async def responder(sistema, mensajes, herramientas, permitir):
        recibidos.append([dict(mensaje) for mensaje in mensajes])
        numero = len(recibidos)
        return Respuesta(f"Respuesta {numero} " + "x" * 600, crudo={"numero": numero})

    contexto = estimar(armar.config.sistema, [], []) + 1000
    procesar = armar(Proveedor("prueba", "prueba", contexto, responder))
    for numero in range(1, 6):
        await procesar(pedido(f"Mensaje {numero} " + "y" * 600))

    for enviados in recibidos:
        assert enviados[0]["rol"] == "usuario"
        assert estimar("", [], enviados[:-1]) <= contexto // 2
    ultimo = recibidos[-1]
    assert "Mensaje 5" in ultimo[-1]["texto"]
    assert "Mensaje 4" in ultimo[-3]["texto"]
    assert not any("Mensaje 1" in mensaje["texto"] for mensaje in ultimo)
    assert [m["rol"] for m in ultimo] == ["usuario", "asistente"] * (len(ultimo) // 2) + ["usuario"]
    # el historial cambió, así que lo que queda va sin la respuesta original del proveedor
    assert all(m.get("crudo") is None for m in ultimo)
    assert "| aviso |" in armar.registro.ruta.read_text(encoding="utf-8")


async def test_sin_recorte_se_conserva_crudo(armar):
    recibidos = []

    async def responder(sistema, mensajes, herramientas, permitir):
        recibidos.append(list(mensajes))
        return Respuesta("Hola", crudo={"original": True})

    procesar = armar(Proveedor("prueba", "prueba", 100_000, responder))
    await procesar(pedido("Uno"))
    await procesar(pedido("Dos"))
    assert recibidos[1][1]["crudo"] == {"original": True}
    assert "| aviso |" not in armar.registro.ruta.read_text(encoding="utf-8")


async def test_un_mensaje_que_no_entra_no_llega_al_modelo(armar):
    falso = crear_falso("po", [{"texto": "Hola."}])
    contexto = estimar(armar.config.sistema, [], []) + 200
    procesar = armar(replace(falso, contexto=contexto))
    with pytest.raises(ErrorModelo) as error:
        await procesar(pedido("z" * 3000))
    assert str(error.value) == "el mensaje es demasiado largo para el contexto del modelo."
    assert falso.pedidos == []
    assert await procesar(pedido("Corto")) == "Hola."


# --- herramientas (US3) ---


def herramienta(nombre, respuestas=None, consultado=None):
    """Herramienta simulada que anota sus argumentos en `herramienta.usos`."""
    usos = []
    pendientes = list(respuestas or [])

    async def ejecutar(argumentos, pedido):
        usos.append(argumentos)
        respuesta = pendientes.pop(0) if pendientes else Resultado(f"{nombre} hecho", False)
        if isinstance(respuesta, Exception):
            raise respuesta
        return respuesta

    simulada = Herramienta(nombre, f"Descripción de {nombre}", {"type": "object"}, ejecutar)
    return replace(simulada, consultado=consultado), usos


def llamar(*nombres, **argumentos):
    return {"llamadas": [{"herramienta": nombre, "argumentos": argumentos} for nombre in nombres]}


def resultados(pedido_al_modelo):
    """(nombre, texto, error) de los últimos resultados que recibió el modelo."""
    ultimo = pedido_al_modelo["mensajes"][-1]
    assert ultimo["rol"] == "herramientas"
    return [(r["nombre"], r["texto"], r["error"]) for r in ultimo["resultados"]]


async def test_una_llamada_y_despues_texto(armar):
    ver, usos = herramienta("ver", [Resultado("Hay una.", False)])
    proveedor = crear_falso("po", [llamar("ver", story="US-1"), {"texto": "Vi una."}])
    assert await armar(proveedor, [ver])(pedido("Mirá")) == "Vi una."
    assert usos == [{"story": "US-1"}]
    assert proveedor.pedidos[0]["herramientas"] == [ver]
    usuario, asistente, _ = proveedor.pedidos[1]["mensajes"]
    assert usuario["rol"] == "usuario" and asistente["llamadas"][0].nombre == "ver"
    assert resultados(proveedor.pedidos[1]) == [("ver", "Hay una.", False)]


async def test_varias_llamadas_y_varias_vueltas(armar):
    orden = []

    def anotar(nombre):
        async def ejecutar(argumentos, pedido):
            orden.append(nombre)
            return Resultado(f"de {nombre}", False)

        return Herramienta(nombre, "", {}, ejecutar)

    proveedor = crear_falso("po", [llamar("a", "b", "a"), llamar("b"), {"texto": "Fin."}])
    assert await armar(proveedor, [anotar("a"), anotar("b")])(pedido("Dale")) == "Fin."
    assert orden == ["a", "b", "a", "b"]
    primera, segunda = proveedor.pedidos[1:]
    assert [nombre for nombre, *_ in resultados(primera)] == ["a", "b", "a"]
    ids = [llamada.id for llamada in primera["mensajes"][1]["llamadas"]]
    assert [r["id"] for r in primera["mensajes"][2]["resultados"]] == ids
    assert resultados(segunda) == [("b", "de b", False)]


async def test_herramienta_no_ofrecida(armar):
    """FR-015"""
    ver, usos = herramienta("ver")
    proveedor = crear_falso("po", [llamar("borrar"), {"texto": "No puedo."}])
    assert await armar(proveedor, [ver])(pedido("Borrá")) == "No puedo."
    assert resultados(proveedor.pedidos[1]) == [
        ("borrar", "La herramienta borrar no está disponible para vos.", True)
    ]
    assert usos == []


async def test_argumentos_que_no_son_un_objeto(armar):
    ver, usos = herramienta("ver")
    guion = [{"llamadas": [{"herramienta": "ver", "argumentos": "US-1"}]}, {"texto": "Perdón."}]
    proveedor = crear_falso("po", guion)
    assert await armar(proveedor, [ver])(pedido("Mirá")) == "Perdón."
    assert resultados(proveedor.pedidos[1]) == [
        ("ver", "Los argumentos de ver no son válidos.", True)
    ]
    assert usos == []


async def test_herramienta_que_falla_sin_detalle_interno(armar):
    ver, _ = herramienta("ver", [RuntimeError("detalle reconocible")])
    proveedor = crear_falso("po", [llamar("ver"), {"texto": "Falló."}, {"texto": "Sigo."}])
    procesar = armar(proveedor, [ver])
    assert await procesar(pedido("Mirá")) == "Falló."
    [(_, texto, error)] = resultados(proveedor.pedidos[1])
    assert error and "detalle reconocible" not in texto
    assert "detalle reconocible" in armar.registro.ruta.read_text(encoding="utf-8")
    assert await procesar(pedido("¿Seguís?")) == "Sigo."


async def test_la_memoria_guarda_llamadas_y_resultados(armar):
    ver, _ = herramienta("ver")
    proveedor = crear_falso("po", [llamar("ver"), {"texto": "Uno."}, {"texto": "Dos."}])
    procesar = armar(proveedor, [ver])
    await procesar(pedido("Primero"))
    await procesar(pedido("Segundo"))
    roles = [mensaje["rol"] for mensaje in proveedor.pedidos[2]["mensajes"]]
    assert roles == ["usuario", "asistente", "herramientas", "asistente", "usuario"]


# --- límites (US6, FR-029) ---

AVISO_LLAMADAS = (
    "[Respuesta cortada: se alcanzó el máximo de 2 llamadas a herramientas por mensaje.]"
)
AVISO_TOKENS = "[Respuesta cortada: se alcanzó el máximo de 4096 tokens por respuesta.]"
AVISO_CONTEXTO = "[Respuesta cortada: los datos consultados no entran en el contexto del modelo.]"
NO_EJECUTADA = "No se ejecutó: se alcanzó el máximo de 2 llamadas a herramientas por mensaje."


def permisos(proveedor):
    return [pedido["permitir_herramientas"] for pedido in proveedor.pedidos]


async def memoria(procesar, proveedor):
    """Lo que quedó guardado, visto en el pedido del mensaje siguiente."""
    assert await procesar(pedido("Siguiente")) == "Sigo."
    return proveedor.pedidos[-1]["mensajes"][:-1]


async def test_justo_el_maximo_no_corta(armar):
    ver, usos = herramienta("ver")
    proveedor = crear_falso("po", [llamar("ver", "ver"), {"texto": "Listo."}])
    procesar = armar(proveedor, [ver], max_llamadas_herramientas=2)
    assert await procesar(pedido("Mirá")) == "Listo."
    assert len(usos) == 2 and permisos(proveedor) == [True, True]


async def test_una_llamada_de_mas_corta(armar):
    ver, usos = herramienta("ver")
    guion = [llamar("ver"), llamar("ver"), llamar("ver"), {"texto": "Hasta acá."}]
    proveedor = crear_falso("po", [*guion, {"texto": "Sigo."}])
    procesar = armar(proveedor, [ver], max_llamadas_herramientas=2)
    assert await procesar(pedido("Mirá")) == f"Hasta acá.\n\n{AVISO_LLAMADAS}"
    assert len(usos) == 2
    assert permisos(proveedor) == [True, True, True, False]  # máximo + 2 pedidos al modelo
    assert resultados(proveedor.pedidos[3]) == [("ver", NO_EJECUTADA, True)]
    assert "| aviso |" in armar.registro.ruta.read_text(encoding="utf-8")
    final = (await memoria(procesar, proveedor))[-1]
    assert final["texto"] == f"Hasta acá.\n\n{AVISO_LLAMADAS}"
    assert not final["llamadas"] and final["crudo"] is None


async def test_de_tres_juntas_se_ejecutan_las_que_entran(armar):
    ver, usos = herramienta("ver")
    proveedor = crear_falso("po", [llamar("ver", "ver", "ver"), {"texto": "Vi dos."}])
    procesar = armar(proveedor, [ver], max_llamadas_herramientas=2)
    assert await procesar(pedido("Mirá")) == f"Vi dos.\n\n{AVISO_LLAMADAS}"
    assert len(usos) == 2
    assert [error for *_, error in resultados(proveedor.pedidos[1])] == [False, False, True]


async def test_cuentan_las_rechazadas_las_invalidas_y_las_consultas(armar):
    ver, _ = herramienta("ver", [Resultado("Rechazado.", True)])
    consultar, usos = herramienta("consultar_qe", consultado="Quality Engineer")
    for primera in (llamar("ver"), llamar("inventada"), llamar("consultar_qe")):
        guion = [primera, llamar("consultar_qe"), {"texto": "Corto."}]
        proveedor = crear_falso("po", guion)
        procesar = armar(proveedor, [ver, consultar], max_llamadas_herramientas=1)
        assert "[Respuesta cortada" in await procesar(pedido("Dale"))
    assert len(usos) == 1


@pytest.mark.parametrize("ultima", [{"texto": ""}, llamar("ver")])
async def test_corte_por_llamadas_sin_texto_final(armar, ultima):
    """También si el modelo insiste con una herramienta en la última llamada."""
    ver, usos = herramienta("ver")
    proveedor = crear_falso("po", [llamar("ver", "ver", "ver"), ultima, {"texto": "Sigo."}])
    procesar = armar(proveedor, [ver], max_llamadas_herramientas=2)
    assert await procesar(pedido("Mirá")) == AVISO_LLAMADAS
    assert len(usos) == 2
    assert (await memoria(procesar, proveedor))[-1]["texto"] == AVISO_LLAMADAS


@pytest.mark.parametrize(
    ("texto", "esperado"), [("A med", f"A med\n\n{AVISO_TOKENS}"), ("", AVISO_TOKENS)]
)
async def test_respuesta_cortada_por_tokens(armar, texto, esperado):
    """Una llamada que quedó incompleta no se ejecuta."""
    ver, usos = herramienta("ver")
    cortada = {"texto": texto, "cortada": True} | llamar("ver")
    proveedor = crear_falso("po", [cortada, {"texto": "Sigo."}])
    procesar = armar(proveedor, [ver])
    assert await procesar(pedido("Contame")) == esperado
    assert usos == []
    final = (await memoria(procesar, proveedor))[-1]
    assert final["texto"] == esperado
    assert not final["llamadas"] and final["crudo"] is None


async def test_un_resultado_que_no_entra_en_el_contexto(armar):
    """Se reemplaza solo lo que el modelo todavía no vio, y se cierra con aviso (R5)."""
    ver, _ = herramienta("ver", [Resultado("corto", False), Resultado("x" * 9000, False)])
    guion = [llamar("ver"), llamar("ver"), {"texto": "Con lo que tengo."}, {"texto": "Sigo."}]
    proveedor = crear_falso("po", guion)
    chico = replace(proveedor, contexto=estimar(armar.config.sistema, [ver], []) + 1000)
    procesar = armar(chico, [ver])
    assert await procesar(pedido("Mirá")) == f"Con lo que tengo.\n\n{AVISO_CONTEXTO}"
    assert permisos(proveedor) == [True, True, False]
    assert resultados(proveedor.pedidos[2]) == [
        (
            "ver",
            "El resultado de ver no entra en el contexto del modelo. Respondé con lo que tenés.",
            True,
        )
    ]
    vistos = proveedor.pedidos[1]["mensajes"]
    assert proveedor.pedidos[2]["mensajes"][: len(vistos)] == vistos
    assert (await memoria(procesar, proveedor))[-1]["texto"].endswith(AVISO_CONTEXTO)


async def test_de_varios_resultados_se_reemplaza_el_que_no_entra(armar):
    ver, _ = herramienta("ver", [Resultado("corto", False), Resultado("x" * 9000, False)])
    proveedor = crear_falso("po", [llamar("ver", "ver"), {"texto": "Algo vi."}])
    chico = replace(proveedor, contexto=estimar(armar.config.sistema, [ver], []) + 1000)
    assert AVISO_CONTEXTO in await armar(chico, [ver])(pedido("Mirá"))
    assert [error for *_, error in resultados(proveedor.pedidos[1])] == [False, True]


async def test_si_ni_asi_entra_responde_solo_el_aviso(armar):
    """El modelo pidió tantas cosas que ni los errores cortos entran."""
    ver, _ = herramienta("ver")
    proveedor = crear_falso("po", [llamar(*["ver"] * 60), {"texto": "Sigo."}])
    chico = replace(proveedor, contexto=estimar(armar.config.sistema, [ver], []) + 300)
    procesar = armar(chico, [ver], max_llamadas_herramientas=60)
    assert await procesar(pedido("Mirá")) == AVISO_CONTEXTO
    assert len(proveedor.pedidos) == 1
    assert await procesar(pedido("Siguiente")) == "Sigo."


# --- máximo de stories nuevas (spec 004, contracts/a2a-cadena.md §4) ---

MAXIMO = "Se alcanzó el máximo de stories nuevas de esta ceremonia ({})."
SISTEMA = "(Sistema: se rechazaron {} pedidos de crear_story por el máximo de stories nuevas.)"


def con_maximo(texto, maximo):
    return replace(pedido(texto), max_stories_nuevas=maximo)


async def test_las_crear_story_de_mas_no_llegan_al_tablero(armar):
    crear, usos = herramienta("crear_story")
    proveedor = crear_falso(
        "po", [llamar("crear_story", "crear_story", "crear_story", titulo="x"), {"texto": "Creé."}]
    )
    respuesta = await armar(proveedor, [crear])(con_maximo("Escribí", 1))
    assert len(usos) == 1
    assert resultados(proveedor.pedidos[1]) == [
        ("crear_story", "crear_story hecho", False),
        ("crear_story", MAXIMO.format(1), True),
        ("crear_story", MAXIMO.format(1), True),
    ]
    assert respuesta == f"Creé.\n\n{SISTEMA.format(2)}"


async def test_el_maximo_cuenta_las_que_se_crearon_en_todo_el_mensaje(armar):
    crear, usos = herramienta("crear_story")
    proveedor = crear_falso(
        "po",
        [llamar("crear_story"), llamar("crear_story", "crear_story"), {"texto": "Listo."}],
    )
    respuesta = await armar(proveedor, [crear])(con_maximo("Escribí", 2))
    assert len(usos) == 2
    assert resultados(proveedor.pedidos[2])[-1] == ("crear_story", MAXIMO.format(2), True)
    assert respuesta.endswith(SISTEMA.format(1))


async def test_una_crear_story_rechazada_por_el_tablero_no_gasta_el_maximo(armar):
    crear, usos = herramienta("crear_story", [Resultado("Falta el título.", True)])
    proveedor = crear_falso("po", [llamar("crear_story", "crear_story"), {"texto": "Listo."}])
    respuesta = await armar(proveedor, [crear])(con_maximo("Escribí", 1))
    assert len(usos) == 2
    assert SISTEMA.format(0) not in respuesta and "Sistema" not in respuesta


async def test_maximo_cero_no_deja_crear_ninguna(armar):
    crear, usos = herramienta("crear_story")
    proveedor = crear_falso("po", [llamar("crear_story"), {"texto": "No pude."}])
    respuesta = await armar(proveedor, [crear])(con_maximo("Escribí", 0))
    assert usos == []
    assert respuesta == f"No pude.\n\n{SISTEMA.format(1)}"


async def test_sin_el_maximo_nada_cambia(armar):
    crear, usos = herramienta("crear_story")
    proveedor = crear_falso(
        "po", [llamar("crear_story", "crear_story", "crear_story"), {"texto": "Listo."}]
    )
    respuesta = await armar(proveedor, [crear])(pedido("Escribí"))
    assert len(usos) == 3
    assert respuesta == "Listo."


async def test_el_maximo_no_afecta_a_otras_herramientas(armar):
    ver, usos = herramienta("ver")
    proveedor = crear_falso("po", [llamar("ver", "ver"), {"texto": "Listo."}])
    respuesta = await armar(proveedor, [ver])(con_maximo("Mirá", 0))
    assert len(usos) == 2 and respuesta == "Listo."
