"""Huellas de las actas de una cadena (spec 009): se guardan al cerrar y se verifican."""

import hashlib
import json

import pytest
from actas_sinteticas import acta

from ceremonia import acta_cadena
from ceremonia.acta_cadena import a_dict, armar_resumen, escribir_acta_cadena
from ceremonia.cadena import ConfigCadena, Eslabon, crear_estado
from ceremonia.compuerta import Parametros
from ceremonia.huellas import (
    ALTERADA,
    ANTERIOR,
    INTEGRA,
    NO_CERRADA,
    calcular_huellas,
    verificar_huellas,
)

ID = "2026-12-24_10-00-00_cadena"
CORRIDA = "2026-12-24_10-05-00_fundamentos"


def sha(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def estado_de(estado="terminada"):
    config = ConfigCadena(
        objetivo="Objetivo.",
        parametros=Parametros(),
        eslabones=(Eslabon(0, "fundamentos"),),
        titulos={"fundamentos": "Fundamentos técnicos"},
    )
    cadena = crear_estado(ID, config, "req.md", [], "falso", "guion.yaml")
    cadena.estado = estado
    return cadena


@pytest.fixture
def carpeta(tmp_path):
    carpeta = tmp_path / ID
    (carpeta / CORRIDA).mkdir(parents=True)
    (carpeta / "requerimientos.md").write_text("Requerimientos ñ", encoding="utf-8")
    (carpeta / "fundamentos.md").write_text("Fundamentos", encoding="utf-8")
    (carpeta / CORRIDA / "acta.json").write_text('{"a": 1}', encoding="utf-8")
    (carpeta / CORRIDA / "acta.md").write_text("# Acta", encoding="utf-8")
    return carpeta


def cerrar(carpeta, estado="terminada"):
    cadena = estado_de(estado)
    cadena.huellas = calcular_huellas(carpeta)
    escribir_acta_cadena(carpeta, cadena, lambda texto: texto)
    return json.loads((carpeta / "cadena.json").read_text(encoding="utf-8"))


def test_calcular_huellas_deja_afuera_cadena_json_y_el_resumen_de_disco(carpeta):
    (carpeta / "cadena.json").write_text("{}", encoding="utf-8")
    (carpeta / "resumen.md").write_text("viejo", encoding="utf-8")
    (carpeta / "acta.json.tmp").write_text("temporal", encoding="utf-8")
    assert calcular_huellas(carpeta) == {
        "fundamentos.md": sha("Fundamentos"),
        "requerimientos.md": sha("Requerimientos ñ"),
        f"{CORRIDA}/acta.json": sha('{"a": 1}'),
        f"{CORRIDA}/acta.md": sha("# Acta"),
    }


def test_al_cerrar_la_cadena_el_resumen_entra_con_la_huella_del_texto_escrito(carpeta):
    datos = cerrar(carpeta)
    texto = (carpeta / "resumen.md").read_bytes()
    assert datos["huellas"]["resumen.md"] == hashlib.sha256(texto).hexdigest()
    assert "cadena.json" not in datos["huellas"]
    assert len(datos["huellas"]) == 5


def test_una_cadena_cortada_no_guarda_huellas(carpeta):
    cadena = estado_de("cortada")
    escribir_acta_cadena(carpeta, cadena, lambda texto: texto)
    assert json.loads((carpeta / "cadena.json").read_text(encoding="utf-8"))["huellas"] is None


def test_sin_alteraciones_esta_integra(carpeta):
    datos = cerrar(carpeta)
    resultado = verificar_huellas(carpeta, datos)
    assert (resultado.estado, resultado.problemas, resultado.verificados) == (INTEGRA, [], 5)


@pytest.mark.parametrize("archivo", ["fundamentos.md", f"{CORRIDA}/acta.json", "resumen.md"])
def test_un_archivo_modificado_se_senala(carpeta, archivo):
    datos = cerrar(carpeta)
    (carpeta / archivo).write_text("alterado", encoding="utf-8")
    resultado = verificar_huellas(carpeta, datos)
    assert (resultado.estado, resultado.problemas) == (ALTERADA, [("modificado", archivo)])


def test_un_archivo_borrado_se_senala(carpeta):
    datos = cerrar(carpeta)
    (carpeta / f"{CORRIDA}/acta.md").unlink()
    resultado = verificar_huellas(carpeta, datos)
    assert resultado.problemas == [("falta", f"{CORRIDA}/acta.md")]


def test_un_archivo_agregado_se_senala(carpeta):
    datos = cerrar(carpeta)
    (carpeta / "intruso.md").write_text("nuevo", encoding="utf-8")
    resultado = verificar_huellas(carpeta, datos)
    assert resultado.problemas == [("agregado", "intruso.md")]


def test_no_regenera_el_resumen_asi_que_no_depende_de_la_version_del_codigo(carpeta, monkeypatch):
    """Una cadena cerrada con otra versión de `armar_resumen` sigue dando íntegra."""
    datos = cerrar(carpeta)
    monkeypatch.setattr(acta_cadena, "armar_resumen", lambda *_: "otro formato\n")
    assert verificar_huellas(carpeta, datos).estado == INTEGRA


def test_una_cadena_en_curso_o_cortada_no_esta_cerrada(carpeta):
    for estado in ("en_curso", "cortada", "esperando_aprobacion"):
        datos = a_dict(estado_de(estado))
        assert verificar_huellas(carpeta, datos).estado == NO_CERRADA


def test_una_cadena_anterior_a_las_huellas(carpeta):
    datos = a_dict(estado_de("terminada")) | {"huellas": None}
    assert verificar_huellas(carpeta, datos).estado == ANTERIOR
    sin_campo = {k: v for k, v in datos.items() if k != "huellas"}
    assert verificar_huellas(carpeta, sin_campo).estado == ANTERIOR


def test_verificar_no_escribe_nada(carpeta):
    datos = cerrar(carpeta)
    antes = {p: (p.stat().st_mtime_ns, p.read_bytes()) for p in carpeta.rglob("*") if p.is_file()}
    verificar_huellas(carpeta, datos)
    despues = {p: (p.stat().st_mtime_ns, p.read_bytes()) for p in carpeta.rglob("*") if p.is_file()}
    assert antes == despues


# --- las huellas no dependen del sistema operativo ---


def _bytes_de(carpeta):
    return {p: p.read_bytes() for p in carpeta.rglob("*") if p.is_file()}


def test_los_archivos_con_huella_se_escriben_con_salto_de_linea_lf(carpeta, monkeypatch):
    """Ni `\\r\\n` ni la traducción de Windows: ni siquiera si el sistema usa `\\r\\n`."""
    monkeypatch.setattr("os.linesep", "\r\n")
    from ceremonia.acta import escribir_datos, escribir_documento

    escribir_documento(carpeta, "documento.md", "uno\ndos\ntres\n", lambda t: t)
    escribir_datos(carpeta / CORRIDA, acta("fundamentos", CORRIDA), lambda t: t)
    cerrar(carpeta)
    for ruta, contenido in _bytes_de(carpeta).items():
        assert b"\r" not in contenido, ruta
    assert (carpeta / "documento.md").read_bytes() == b"uno\ndos\ntres\n"


def test_la_huella_es_la_de_los_bytes_con_lf_y_da_lo_mismo_en_cualquier_sistema(carpeta):
    datos = cerrar(carpeta)
    texto_lf = (carpeta / "resumen.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    esperado = hashlib.sha256(texto_lf.encode("utf-8")).hexdigest()
    # La huella del resumen coincide con la del texto con \n: es una función del texto, no del SO.
    assert datos["huellas"]["resumen.md"] == esperado
    assert datos["huellas"]["fundamentos.md"] == sha("Fundamentos")
    texto = armar_resumen(datos)
    assert (carpeta / "resumen.md").read_bytes() == texto.encode("utf-8")


def test_un_archivo_convertido_a_crlf_se_senala_como_modificado(carpeta):
    """Un clon con `autocrlf` cambia los bytes: la verificación lo dice en vez de ocultarlo."""
    (carpeta / "fundamentos.md").write_bytes(b"Linea 1\nLinea 2\n")
    datos = cerrar(carpeta)
    assert verificar_huellas(carpeta, datos).estado == INTEGRA
    (carpeta / "fundamentos.md").write_bytes(b"Linea 1\r\nLinea 2\r\n")
    resultado = verificar_huellas(carpeta, datos)
    assert resultado.problemas == [("modificado", "fundamentos.md")]


# --- spec 011: backlog.md es un derivado solo si no figura en las huellas ---


def test_un_backlog_que_no_figura_en_las_huellas_se_ignora_como_derivado(carpeta):
    datos = cerrar(carpeta)
    (carpeta / "backlog.md").write_text("generado despues", encoding="utf-8")
    resultado = verificar_huellas(carpeta, datos)
    assert (resultado.estado, resultado.problemas) == (INTEGRA, [])
    assert "backlog.md" in resultado.ignorados
    assert resultado.verificados == 5


def test_un_backlog_que_figura_en_las_huellas_se_compara(carpeta):
    (carpeta / "backlog.md").write_text("del cierre", encoding="utf-8")
    datos = cerrar(carpeta)
    assert datos["huellas"]["backlog.md"] == sha("del cierre")
    resultado = verificar_huellas(carpeta, datos)
    assert (resultado.estado, resultado.verificados) == (INTEGRA, 6)
    assert "backlog.md" not in resultado.ignorados
    (carpeta / "backlog.md").write_text("alterado", encoding="utf-8")
    assert verificar_huellas(carpeta, datos).problemas == [("modificado", "backlog.md")]
    (carpeta / "backlog.md").unlink()
    assert verificar_huellas(carpeta, datos).problemas == [("falta", "backlog.md")]


# --- spec 010: decisiones.json queda fuera ---


def test_las_decisiones_no_tienen_huella_ni_alteran_la_cadena(carpeta):
    (carpeta / "decisiones.json").write_text("{}", encoding="utf-8")
    datos = cerrar(carpeta)
    assert "decisiones.json" not in datos["huellas"]
    (carpeta / "decisiones.json").write_text("cambiado", encoding="utf-8")
    resultado = verificar_huellas(carpeta, datos)
    assert resultado.estado == INTEGRA and resultado.decisiones


def test_sin_decisiones_la_verificacion_no_las_nombra(carpeta):
    assert verificar_huellas(carpeta, cerrar(carpeta)).decisiones is False


def test_un_decisiones_json_fuera_de_la_raiz_si_se_informa(carpeta):
    datos = cerrar(carpeta)
    (carpeta / CORRIDA / "decisiones.json").write_text("{}", encoding="utf-8")
    assert verificar_huellas(carpeta, datos).estado == ALTERADA
