"""Comandos del usuario: levantar y detener el equipo, y mandar mensajes (US8 y US9)."""

import json
import os
import signal
import socket
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import anyio
import httpx2
import pytest
import yaml
from conftest import (
    EQUIPO,
    editar_yaml,
    escribir_env,
    escribir_yaml,
    sembrar_feature,
)

from agente.configuracion import cargar_agente, puerto_libre
from equipo import lanzador
from equipo.__main__ import main
from tablero.claves import leer_clave_a2a

RAIZ_REPO = Path(__file__).resolve().parent.parent
CEREMONIA = "2026-01-02_10-00-00_refinement"
LISTO = "Ctrl+C para detener todo."
NADA = "No hay nada que detener."


def puertos(raiz):
    """Puerto de cada componente: tablero, lanzador y los seis agentes."""
    sistema = yaml.safe_load((raiz / "config" / "sistema.yaml").read_text(encoding="utf-8"))
    return {
        "tablero": sistema["tablero"]["puerto"],
        "lanzador": sistema["lanzador"]["puerto"],
        **sistema["agentes"]["puertos"],
    }


def esperar(condicion, tiempo, que):
    limite = time.monotonic() + tiempo
    while not condicion():
        assert time.monotonic() < limite, f"No pasó a tiempo: {que}"
        time.sleep(0.1)


def todo_libre(raiz):
    return all(puerto_libre("127.0.0.1", puerto) for puerto in puertos(raiz).values())


# --- procesos reales ---


class Proceso:
    """Un `python -m equipo ...` real, con el proyecto temporal como directorio de trabajo."""

    def __init__(self, raiz, *argumentos):
        grupo = (
            {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
            if os.name == "nt"
            else {"start_new_session": True}
        )
        self.popen = subprocess.Popen(
            [sys.executable, "-m", "equipo", *argumentos],
            cwd=raiz,
            env=os.environ | {"PYTHONPATH": str(RAIZ_REPO)},
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            **grupo,
        )
        self.lineas = []
        self.lector = threading.Thread(target=self._leer, daemon=True)
        self.lector.start()

    def _leer(self):
        for linea in self.popen.stdout:
            self.lineas.append(linea.decode("utf-8").rstrip())

    @property
    def salida(self):
        return "\n".join(self.lineas)

    def esperar_texto(self, texto, tiempo=90):
        esperar(
            lambda: texto in self.salida or self.popen.poll() is not None,
            tiempo,
            f"{texto!r} en:\n{self.salida}",
        )
        assert texto in self.salida, self.salida

    def terminar(self, tiempo=60):
        """Código de salida, cuando terminaron también los procesos que comparten su salida."""
        codigo = self.popen.wait(tiempo)
        self.lector.join(tiempo)
        assert not self.lector.is_alive(), "Quedó un proceso hijo levantado."
        return codigo

    def interrumpir(self):
        self.popen.send_signal(signal.CTRL_BREAK_EVENT if os.name == "nt" else signal.SIGINT)


@contextmanager
def equipo_levantado(raiz, *ids):
    proceso = Proceso(raiz, "levantar", *ids)
    try:
        proceso.esperar_texto(LISTO)
        yield proceso
    finally:
        if proceso.popen.poll() is None:
            proceso.popen.kill()


def test_levantar_un_subconjunto_y_detener_desde_otra_terminal(proyecto):
    """FR-035, FR-037"""
    with equipo_levantado(proyecto, "sm", "po") as proceso:
        usados = puertos(proyecto)
        assert f"http://127.0.0.1:{usados['tablero']}/mcp" in proceso.salida
        for id in ("sm", "po"):
            url = cargar_agente(proyecto, id).url
            assert url in proceso.salida
            tarjeta = httpx2.get(f"{url}.well-known/agent-card.json").json()
            assert tarjeta["name"] == EQUIPO[id].nombre
        assert puerto_libre("127.0.0.1", usados["qe"])

        repetido = Proceso(proyecto, "levantar", "qe")
        assert repetido.terminar() == 1
        assert "ya está levantado" in repetido.salida

        mensaje = Proceso(proyecto, "mensaje", "po", "¿Quién sos?")
        assert mensaje.terminar() == 0
        assert "Respuesta de po." in mensaje.salida
        proceso.esperar_texto("Product Owner    | ■ Respuesta de po.", 10)

        detener = Proceso(proyecto, "detener")
        assert detener.terminar() == 0
        assert "Equipo detenido." in detener.salida
        assert proceso.terminar() == 0
    assert todo_libre(proyecto)
    assert "Traceback" not in proceso.salida
    assert (proyecto / "logs" / "tablero.log").read_text(encoding="utf-8")


def test_interrumpir_el_lanzador(proyecto):
    """FR-037: como Ctrl+C. En Windows, un test solo puede mandar Ctrl+Break."""
    with equipo_levantado(proyecto, "po") as proceso:
        proceso.interrumpir()
        assert proceso.terminar() == 0
    assert todo_libre(proyecto)
    assert "Equipo detenido." in proceso.salida
    assert "Traceback" not in proceso.salida


def test_interrumpir_durante_el_arranque(proyecto):
    proceso = Proceso(proyecto, "levantar", "po")
    try:
        proceso.esperar_texto("Levantando el tablero")
        proceso.interrumpir()
        assert proceso.terminar() == 1
    finally:
        if proceso.popen.poll() is None:
            proceso.popen.kill()
    assert "interrumpió" in proceso.salida
    assert "Traceback" not in proceso.salida
    assert todo_libre(proyecto)


def test_matar_el_lanzador_no_deja_procesos(proyecto):
    with equipo_levantado(proyecto, "po") as proceso:
        proceso.popen.kill()
        esperar(lambda: todo_libre(proyecto), 30, "que terminen los procesos hijos")
        proceso.terminar()


def test_un_agente_que_no_arranca_detiene_todo(proyecto):
    """FR-036: dice cuál y por qué."""
    editar_yaml(
        proyecto / "roles" / "po" / "agente.yaml", lambda d: d["herramientas"].append("volar")
    )
    proceso = Proceso(proyecto, "levantar", "sm", "po")
    assert proceso.terminar(120) == 1
    assert "Product Owner no arrancó" in proceso.salida
    assert "volar" in proceso.salida
    assert LISTO not in proceso.salida
    assert todo_libre(proyecto)


# --- sin levantar procesos ---


@pytest.fixture
def sin_lanzar(monkeypatch):
    def lanzar(*_):
        raise AssertionError("No tenía que lanzar nada.")

    monkeypatch.setattr(lanzador, "lanzar", lanzar)


@contextmanager
def puerto_ocupado(puerto):
    with socket.socket() as ocupado:
        ocupado.bind(("127.0.0.1", puerto))
        ocupado.listen()
        yield ocupado


def test_levantar_con_id_desconocido(proyecto, sin_lanzar, capsys):
    assert main(["levantar", "po", "nadie"], raiz=proyecto) == 1
    error = capsys.readouterr().err
    assert "nadie" in error and all(id in error for id in EQUIPO)


def test_levantar_junta_los_problemas_sin_repetirlos(proyecto, sin_lanzar, capsys):
    (proyecto / "roles" / "qe" / "instrucciones.md").unlink()
    editar_yaml(proyecto / "roles" / "sm" / "agente.yaml", lambda d: d.pop("descripcion"))
    assert main(["levantar"], raiz=proyecto) == 1
    error = capsys.readouterr().err
    assert error.count("roles/qe/instrucciones.md") == 1
    assert error.count("roles/sm/agente.yaml") == 1


@pytest.mark.parametrize("componente", ["tablero", "po", "lanzador"])
def test_levantar_con_un_puerto_ocupado(proyecto, sin_lanzar, capsys, componente):
    puerto = puertos(proyecto)[componente]
    with puerto_ocupado(puerto):
        assert main(["levantar", "po"], raiz=proyecto) == 1
    error = capsys.readouterr().err
    assert str(puerto) in error and componente in error and "ocupado" in error


def test_el_puerto_de_un_agente_no_pedido_no_importa(proyecto, monkeypatch, capsys):
    monkeypatch.setattr(lanzador, "lanzar", lambda *_: ProcesoFalso(codigo=3))
    with puerto_ocupado(puertos(proyecto)["qe"]):
        assert main(["levantar", "po"], raiz=proyecto) == 1
    assert "El tablero no arrancó" in capsys.readouterr().err


class ProcesoFalso:
    """Lo que usa el lanzador de un Popen. Termina cuando le cierran la entrada."""

    def __init__(self, codigo=None, al_cerrar=None):
        self.codigo = codigo
        self.al_cerrar = al_cerrar
        self.stdin = self

    def close(self):
        if self.codigo is None:
            self.codigo = 0
        if self.al_cerrar:
            self.al_cerrar()

    def poll(self):
        return self.codigo

    def wait(self, timeout=None):
        return self.codigo

    def kill(self):
        raise AssertionError("No hacía falta forzarlo.")


def test_vence_el_tiempo_de_arranque(proyecto, monkeypatch, capsys):
    """FR-036. El tablero nunca está listo, así que vence siempre él y no el agente."""
    escribir_env(
        proyecto,
        MODELO_PROVEEDOR="falso",
        MODELO_GUION="guion.yaml",
        TIEMPO_MAXIMO_ARRANQUE=1,
    )
    cerrados = []

    def lanzar(raiz, nombre, *_):
        return ProcesoFalso(al_cerrar=lambda: cerrados.append(nombre))

    monkeypatch.setattr(lanzador, "lanzar", lanzar)
    monkeypatch.setattr(lanzador, "tablero_listo", lambda *_: False)
    assert main(["levantar", "po"], raiz=proyecto) == 1
    error = capsys.readouterr().err
    assert "El tablero no estuvo listo en 1 segundos" in error
    assert "No se pudo levantar el equipo: se detiene todo." in error
    assert cerrados == ["tablero"]  # el agente ni se lanzó, y el tablero se cerró
    assert todo_libre(proyecto)


@pytest.fixture
def equipo_falso(monkeypatch):
    """Reemplaza los procesos por otros que están listos enseguida. Anota qué se lanzó y cerró.

    `al_estar_listo(funcion)` la ejecuta en otro hilo cuando el equipo terminó de arrancar.
    """
    lanzados, cerrados, procesos = [], [], {}
    listo = threading.Event()
    hilos = []

    def lanzar(raiz, nombre, argumentos, entorno_extra=None):
        lanzados.append(argumentos)
        procesos[nombre] = ProcesoFalso(al_cerrar=lambda: cerrados.append(nombre))
        return procesos[nombre]

    acompanar = lanzador.acompanar

    def acompanar_y_anotar(*argumentos):
        listo.set()
        acompanar(*argumentos)

    def al_estar_listo(funcion):
        def esperar_y_ejecutar():
            assert listo.wait(20)
            funcion()

        hilos.append(threading.Thread(target=esperar_y_ejecutar))
        hilos[-1].start()

    monkeypatch.setattr(lanzador, "lanzar", lanzar)
    monkeypatch.setattr(lanzador, "tablero_listo", lambda *_: True)
    monkeypatch.setattr(lanzador, "agente_listo", lambda *_: True)
    monkeypatch.setattr(lanzador, "acompanar", acompanar_y_anotar)
    yield SimpleNamespace(
        lanzados=lanzados, cerrados=cerrados, procesos=procesos, al_estar_listo=al_estar_listo
    )
    for hilo in hilos:
        hilo.join(20)


def test_sin_ids_levanta_el_tablero_y_los_seis(proyecto, equipo_falso, capsys):
    """FR-035. Cierra en orden: primero los agentes, después el tablero."""
    equipo_falso.al_estar_listo(lambda: lanzador.detener(proyecto))
    assert main(["levantar"], raiz=proyecto) == 0
    assert equipo_falso.lanzados == [
        ["tablero.servidor_mcp"],
        *(["agente", "--agente", id] for id in EQUIPO),
    ]
    assert len(equipo_falso.cerrados) == 7 and equipo_falso.cerrados[-1] == "tablero"
    salida = capsys.readouterr().out
    for id in EQUIPO:
        assert cargar_agente(proyecto, id).url in salida


def test_avisa_si_un_agente_termina_solo_y_sigue(proyecto, equipo_falso, monkeypatch):
    avisos = []
    monkeypatch.setattr(lanzador, "avisar", avisos.append)

    def caer_y_detener():
        equipo_falso.procesos["po"].codigo = 1
        esperar(lambda: avisos, 10, "el aviso")
        time.sleep(3 * lanzador.ESPERA)  # para ver que no se repite
        lanzador.detener(proyecto)

    equipo_falso.al_estar_listo(caer_y_detener)
    assert main(["levantar", "sm", "po"], raiz=proyecto) == 0
    assert avisos == ["Product Owner terminó solo, con código 1. El resto sigue."]


def test_el_puerto_de_control_ignora_lo_que_no_es_detener(proyecto, equipo_falso):
    respuestas = []

    def probar():
        puerto = puertos(proyecto)["lanzador"]
        for pedido in (b"GET / HTTP/1.1\r\n\r\n", b"detener todo\n", b"\n"):
            with socket.create_connection(("127.0.0.1", puerto), timeout=5) as conexion:
                conexion.sendall(pedido)
                try:
                    respuestas.append(conexion.makefile("rb").read())
                except ConnectionError:  # se cerró sin leer todo el pedido
                    respuestas.append(b"")
        respuestas.append(list(equipo_falso.cerrados))
        lanzador.detener(proyecto)

    equipo_falso.al_estar_listo(probar)
    assert main(["levantar", "po"], raiz=proyecto) == 0
    assert len(respuestas) == 4
    assert respuestas[-1] == []  # nada se cerró hasta el pedido válido
    assert all(b"listo" not in respuesta for respuesta in respuestas[:-1])


def test_detener_sin_nada_levantado(proyecto, capsys):
    assert main(["detener"], raiz=proyecto) == 0
    assert NADA in capsys.readouterr().out


def test_detener_con_el_puerto_usado_por_otro_programa(proyecto, monkeypatch, capsys):
    """No se le manda nada."""
    monkeypatch.setattr(lanzador, "TIEMPO_SALUDO", 0.5)
    recibido = []
    with puerto_ocupado(puertos(proyecto)["lanzador"]) as otro:

        def atender():
            conexion, _ = otro.accept()
            with conexion:
                recibido.append(conexion.recv(100))

        hilo = threading.Thread(target=atender)
        hilo.start()
        assert main(["detener"], raiz=proyecto) == 1
        hilo.join(10)
    assert recibido == [b""]
    assert "otro programa" in capsys.readouterr().err


def test_sin_subcomando(proyecto):
    with pytest.raises(SystemExit) as salida:
        main([], raiz=proyecto)
    assert salida.value.code == 2


# --- mensaje (US9, FR-038) ---


def conversacion_de(salida):
    ultima = salida.strip().splitlines()[-1]
    assert ultima.startswith("(conversación: ")
    return ultima.removeprefix("(conversación: ").removesuffix(")")


def test_mensaje_y_conversacion(proyecto, levantar_agente, capsys):
    po = levantar_agente("po", [{"texto": "Uno ñ."}, {"texto": "Dos."}, {"texto": "Tres."}])
    assert main(["mensaje", "po", "Primero"], raiz=proyecto) == 0
    salida = capsys.readouterr().out
    assert salida.startswith("Uno ñ.\n")
    conversacion = conversacion_de(salida)
    assert main(["mensaje", "po", "Segundo", "--conversacion", conversacion], raiz=proyecto) == 0
    assert conversacion_de(capsys.readouterr().out) == conversacion
    assert main(["mensaje", "po", "Aparte"], raiz=proyecto) == 0
    assert conversacion_de(capsys.readouterr().out) != conversacion
    assert [len(pedido["mensajes"]) for pedido in po.pedidos] == [1, 3, 1]


def test_mensaje_con_ceremonia(proyecto, levantar_agente, servidor):
    _, almacen = servidor
    sembrar_feature(almacen)
    argumentos = {
        "feature": "F-1",
        "titulo": "Story de prueba",
        "descripcion": "Como usuario quiero probar para ver.",
        "criterios_aceptacion": "Dado algo, cuando pasa, entonces se ve.",
    }
    crear = {"llamadas": [{"herramienta": "crear_story", "argumentos": argumentos}]}
    levantar_agente("po", [crear, {"texto": "Listo."}])
    assert main(["mensaje", "po", "Creá", "--ceremonia", CEREMONIA], raiz=proyecto) == 0
    [entrada] = almacen.listar_historial()
    assert entrada["ceremonia"] == CEREMONIA


@pytest.mark.parametrize(
    ("argumentos", "esperados"),
    [
        (["nadie", "Hola"], ["nadie", *EQUIPO]),
        (["po", "  "], ["no tiene texto"]),
        (["po", "Hola", "--ceremonia", "refinement"], ["AAAA-MM-DD_HH-MM-SS_<ceremonia>"]),
    ],
)
def test_mensaje_invalido_no_se_envia(proyecto, monkeypatch, capsys, argumentos, esperados):
    def enviar(*_, **__):
        raise AssertionError("No tenía que enviar nada.")

    monkeypatch.setattr("equipo.__main__.enviar", enviar)
    assert main(["mensaje", *argumentos], raiz=proyecto) == 1
    error = capsys.readouterr().err
    assert all(esperado in error for esperado in esperados)


def test_mensaje_a_un_agente_no_levantado(proyecto, capsys):
    assert main(["mensaje", "po", "Hola"], raiz=proyecto) == 1
    error = capsys.readouterr().err
    assert "Product Owner" in error and "uv run python -m equipo levantar po" in error


def test_mensaje_que_no_se_responde_a_tiempo(proyecto, levantar_agente, capsys):
    def demorar(responder):
        async def responder_lento(*argumentos):

            await anyio.sleep(3)
            return await responder(*argumentos)

        return responder_lento

    levantar_agente("po", [{"texto": "Tarde."}], envolver=demorar)
    escribir_env(
        proyecto, MODELO_PROVEEDOR="falso", MODELO_GUION="guion.yaml", TIEMPO_MAXIMO_MENSAJE=1.5
    )
    assert main(["mensaje", "po", "Hola"], raiz=proyecto) == 1
    assert "1.5 segundos" in capsys.readouterr().err


def test_mensaje_con_error_del_agente(proyecto, levantar_agente, capsys):
    levantar_agente("po", [])
    assert main(["mensaje", "po", "Hola"], raiz=proyecto) == 1
    assert "No pude responder" in capsys.readouterr().err


def test_mensaje_con_configuracion_invalida(proyecto, capsys):
    escribir_yaml(proyecto / "config" / "equipo.yaml", {"agentes": []})
    assert main(["mensaje", "po", "Hola"], raiz=proyecto) == 1
    assert "config/equipo.yaml" in capsys.readouterr().err


# --- claves por agente (spec 008, Historia 1) ---


def levantar_sin_procesos(proyecto, monkeypatch, *ids):
    """Corre `arrancar` con procesos falsos. Devuelve lo que recibió cada proceso en su entorno."""
    entornos = {}

    def lanzar(raiz, nombre, argumentos, entorno_extra=None):
        entornos[nombre] = dict(entorno_extra or {})
        return ProcesoFalso()

    monkeypatch.setattr(lanzador, "lanzar", lanzar)
    monkeypatch.setattr(lanzador, "tablero_listo", lambda *_: True)
    monkeypatch.setattr(lanzador, "agente_listo", lambda *_: True)
    configs, entorno, modelo, _ = lanzador.validar(proyecto, list(ids))
    assert lanzador.arrancar(proyecto, configs, entorno, modelo, {}, threading.Event()) is None
    return entornos


def claves_del_tablero(entornos):
    return json.loads(entornos["tablero"]["TABLERO_CLAVES"])


def test_cada_agente_recibe_solo_su_clave_y_el_tablero_las_de_todos(proyecto, monkeypatch, capsys):
    entornos = levantar_sin_procesos(proyecto, monkeypatch)
    claves = claves_del_tablero(entornos)
    assert set(claves) == set(EQUIPO)
    assert len(set(claves.values())) == len(EQUIPO)  # una distinta por agente
    assert set(entornos["tablero"]) == {"TABLERO_CLAVES"}
    a2a = leer_clave_a2a(proyecto)
    for id in EQUIPO:
        # la suya ante el tablero y la de A2A de la levantada, igual para todos (spec 012)
        assert entornos[id] == {"AGENTE_CLAVE": claves[id], "A2A_CLAVE": a2a}
    salida = capsys.readouterr()
    assert not any(clave in salida.out + salida.err for clave in [*claves.values(), a2a])


# --- clave de A2A de la levantada (spec 012) ---


def test_la_clave_de_a2a_va_a_los_agentes_y_a_un_archivo_para_los_comandos(proyecto, monkeypatch):
    entornos = levantar_sin_procesos(proyecto, monkeypatch)
    a2a = leer_clave_a2a(proyecto)
    assert a2a and len(a2a) >= 32
    assert {entornos[id]["A2A_CLAVE"] for id in EQUIPO} == {a2a}
    assert "A2A_CLAVE" not in entornos["tablero"]  # el tablero no la necesita


def test_cada_levantada_genera_una_clave_de_a2a_nueva(proyecto, monkeypatch):
    levantar_sin_procesos(proyecto, monkeypatch)
    primera = leer_clave_a2a(proyecto)
    levantar_sin_procesos(proyecto, monkeypatch)
    assert leer_clave_a2a(proyecto) not in (None, primera)


def test_el_lanzador_no_hereda_una_clave_de_a2a_ajena(proyecto, monkeypatch):
    monkeypatch.setenv("A2A_CLAVE", "heredada-del-lanzador")
    lanzados = []
    monkeypatch.setattr(
        lanzador.subprocess, "Popen", lambda **o: lanzados.append(o) or ProcesoFalso()
    )
    lanzador.lanzar(proyecto, "tablero", ["tablero.servidor_mcp"], {})
    propia = {"A2A_CLAVE": "la-de-la-levantada"}
    lanzador.lanzar(proyecto, "po", ["agente", "--agente", "po"], propia)
    tablero, agente = lanzados
    assert "A2A_CLAVE" not in tablero["env"]
    assert agente["env"]["A2A_CLAVE"] == "la-de-la-levantada"


def test_levantar_un_subconjunto_solo_da_clave_a_los_que_se_levantan(proyecto, monkeypatch):
    entornos = levantar_sin_procesos(proyecto, monkeypatch, "sm", "po")
    assert set(claves_del_tablero(entornos)) == {"sm", "po"}
    assert set(entornos) == {"tablero", "sm", "po"}


def test_dos_levantadas_seguidas_generan_claves_distintas(proyecto, monkeypatch):
    primera = claves_del_tablero(levantar_sin_procesos(proyecto, monkeypatch))
    segunda = claves_del_tablero(levantar_sin_procesos(proyecto, monkeypatch))
    assert not set(primera.values()) & set(segunda.values())


def test_el_tablero_listo_se_comprueba_con_la_clave_de_un_agente(proyecto, monkeypatch):
    recibidas = []
    monkeypatch.setattr(lanzador, "tablero_listo", lambda config: recibidas.append(config) or True)
    monkeypatch.setattr(lanzador, "agente_listo", lambda *_: True)
    monkeypatch.setattr(lanzador, "lanzar", lambda *_: ProcesoFalso())
    configs, entorno, modelo, _ = lanzador.validar(proyecto, ["po"])
    lanzador.arrancar(proyecto, configs, entorno, modelo, {}, threading.Event())
    assert recibidas[0].clave_tablero and recibidas[0].identidad.agente == "po"


def test_el_lanzador_no_pasa_claves_heredadas_ni_por_la_linea_de_comandos(proyecto, monkeypatch):
    """Cada hijo recibe solo lo suyo; una clave que el lanzador tuviera en su entorno no pasa."""
    monkeypatch.setenv("AGENTE_CLAVE", "heredada-del-lanzador")
    monkeypatch.setenv("TABLERO_CLAVES", '{"po": "heredada"}')
    lanzados = []

    def popen(**opciones):
        lanzados.append(opciones)
        return ProcesoFalso()

    monkeypatch.setattr(lanzador.subprocess, "Popen", popen)
    lanzador.lanzar(proyecto, "po", ["agente", "--agente", "po"], {"AGENTE_CLAVE": "la-de-po"})
    lanzador.lanzar(proyecto, "tablero", ["tablero.servidor_mcp"], {"TABLERO_CLAVES": "{}"})
    agente, tablero = lanzados
    assert agente["env"]["AGENTE_CLAVE"] == "la-de-po"
    assert "TABLERO_CLAVES" not in agente["env"]
    assert tablero["env"]["TABLERO_CLAVES"] == "{}"
    assert "AGENTE_CLAVE" not in tablero["env"]
    for opciones in lanzados:
        assert "heredada" not in " ".join(opciones["args"])
        assert "la-de-po" not in " ".join(opciones["args"])
