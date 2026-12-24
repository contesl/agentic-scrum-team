"""Salida en terminal y log de cada agente (FR-031 a FR-034)."""

import io
import re
from types import SimpleNamespace

import pytest

from agente.registro import Registro

CLAVE = "sk-ant-clave-de-prueba"
PEDIDO = SimpleNamespace(conversacion="conv-1", ceremonia="2026-01-02_10-00-00_refinement")


def crear(raiz, id="po", nombre="Product Owner", rol="PO"):
    return Registro(id, nombre, rol, raiz, secretos=[CLAVE, None, ""], salida=io.StringIO())


def lineas(raiz, id="po"):
    return (raiz / "logs" / f"{id}.log").read_text(encoding="utf-8").splitlines()


def test_evento_en_el_log(tmp_path):
    registro = crear(tmp_path)
    registro.evento("recibido", "usuario: ¿Qué hay?", PEDIDO)
    registro.evento("aviso", "Sin pedido")
    primera, segunda = (linea.split(" | ") for linea in lineas(tmp_path))
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d", primera[0])
    assert primera[1:] == [PEDIDO.ceremonia, "conv-1", "recibido", "usuario: ¿Qué hay?"]
    assert segunda[1:] == ["-", "-", "aviso", "Sin pedido"]


def test_el_log_se_agrega_al_final(tmp_path):
    crear(tmp_path).evento("aviso", "uno")
    crear(tmp_path).evento("aviso", "dos")
    assert [linea.split(" | ")[-1] for linea in lineas(tmp_path)] == ["uno", "dos"]


def test_el_detalle_va_solo_al_log(tmp_path):
    registro = crear(tmp_path)
    registro.evento("error", "Falló", PEDIDO, detalle="Traza\nde dos líneas")
    assert "Traza" not in registro.salida.getvalue()
    assert "Falló" in registro.salida.getvalue()
    assert lineas(tmp_path)[0].endswith("| error | Falló")
    assert [linea.strip() for linea in lineas(tmp_path)[1:]] == ["Traza", "de dos líneas"]
    assert all(linea.startswith(" ") for linea in lineas(tmp_path)[1:])


def test_dos_registros_no_se_mezclan(tmp_path):
    po = crear(tmp_path)
    qe = crear(tmp_path, "qe", "Quality Engineer", "QE")
    po.evento("respuesta", "Soy PO")
    qe.evento("respuesta", "Soy QE")
    assert len(lineas(tmp_path, "po")) == len(lineas(tmp_path, "qe")) == 1
    assert "Product Owner" in po.salida.getvalue() and "Soy QE" not in po.salida.getvalue()
    assert "Quality Engineer" in qe.salida.getvalue() and "Soy PO" not in qe.salida.getvalue()


def test_la_api_key_se_enmascara(tmp_path):
    registro = crear(tmp_path)
    assert registro.ocultar(f"antes {CLAVE} después") == "antes *** después"
    registro.evento("recibido", f"Mi clave es {CLAVE}", PEDIDO, detalle=f"detalle {CLAVE}")
    todo = registro.salida.getvalue() + "\n".join(lineas(tmp_path))
    assert CLAVE not in todo
    assert "***" in registro.salida.getvalue()


def test_la_clave_del_tablero_se_enmascara(tmp_path):
    """Spec 008: la clave de un agente ante el tablero, si aparece en un texto, no se escribe."""
    clave = "clave-de-prueba-po-0123"
    registro = Registro(
        "po", "Product Owner", "PO", tmp_path, secretos=[clave], salida=io.StringIO()
    )
    registro.evento("error", f"Falló con {clave}", PEDIDO, detalle=f"Bearer {clave}")
    todo = registro.salida.getvalue() + "\n".join(lineas(tmp_path))
    assert clave not in todo and "***" in todo


# --- terminal (US7, contracts/comandos-y-log.md) ---


class Terminal(io.StringIO):
    """Salida que dice ser una terminal y anota cada escritura."""

    def __init__(self):
        super().__init__()
        self.escrituras = []

    def isatty(self):
        return True

    def write(self, texto):
        self.escrituras.append(texto)
        return super().write(texto)


@pytest.mark.parametrize(
    ("tipo", "simbolo", "esperado"),
    [
        ("recibido", None, "◄ algo"),
        ("herramienta", None, "⚙ algo"),
        ("resultado", "  ✔", "  ✔ algo"),
        ("resultado", "  ✘", "  ✘ algo"),
        ("resultado", None, "  ◄ algo"),
        ("consulta", None, "► algo"),
        ("respuesta", None, "■ algo"),
        ("aviso", None, "! algo"),
        ("error", None, "✖ algo"),
    ],
)
def test_simbolo_de_cada_evento(tmp_path, tipo, simbolo, esperado):
    registro = crear(tmp_path)
    registro.evento(tipo, "algo", PEDIDO, simbolo=simbolo)
    assert registro.salida.getvalue() == f"Product Owner | {esperado}\n"


def test_nombre_alineado_y_repetido_en_cada_linea(tmp_path):
    salida = io.StringIO()
    registro = Registro("po", "Product Owner", "PO", tmp_path, salida=salida, ancho=16)
    registro.evento("respuesta", "Primera ñ\nSegunda «ok»", PEDIDO)
    assert salida.getvalue() == (
        "Product Owner    | ■ Primera ñ\nProduct Owner    |   Segunda «ok»\n"
    )
    primera, segunda = lineas(tmp_path)
    assert primera.endswith("| respuesta | Primera ñ")
    assert segunda == "    Segunda «ok»"


@pytest.mark.parametrize(
    ("rol", "codigo"), [("SM", 36), ("PO", 33), ("TA", 35), ("QE", 32), ("Dev", 94)]
)
def test_color_por_rol_en_una_terminal(tmp_path, monkeypatch, rol, codigo):
    monkeypatch.delenv("NO_COLOR", raising=False)
    salida = Terminal()
    Registro("x", "Nombre", rol, tmp_path, salida=salida).evento("respuesta", "uno\ndos")
    # una sola escritura por evento: varios procesos comparten la terminal
    assert salida.escrituras == [f"\033[{codigo}mNombre | ■ uno\nNombre |   dos\033[0m\n"]
    assert "\033" not in "".join(lineas(tmp_path, "x"))


def test_ana_y_bruno_se_distinguen_por_el_nombre(tmp_path, monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)
    salida = Terminal()
    for id, nombre in (("dev-ana", "Dev Ana"), ("dev-bruno", "Dev Bruno")):
        Registro(id, nombre, "Dev", tmp_path, salida=salida).evento("respuesta", "Hola")
    ana, bruno = salida.escrituras
    assert ana.replace("Dev Ana", "Dev Bruno") == bruno


def test_sin_color_si_se_pide_con_no_color(tmp_path, monkeypatch):
    monkeypatch.setenv("NO_COLOR", "1")
    salida = Terminal()
    Registro("po", "Product Owner", "PO", tmp_path, salida=salida).evento("respuesta", "Hola")
    assert salida.escrituras == ["Product Owner | ■ Hola\n"]
