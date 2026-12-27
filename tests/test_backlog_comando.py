"""`equipo backlog <id>`: el backlog de cadenas existentes (spec 011, comando-backlog.md)."""

import json

import actas_sinteticas as s

import equipo.__main__ as comando
from ceremonia.huellas import INTEGRA, calcular_huellas, verificar_huellas

OTRA = "2026-12-07_11-00-00_cadena"
DE_NADIE = "2026-12-08_12-00-00_cadena"


def entradas(corrida):
    campos = {"titulo": (None, "Una story"), "estado": (None, "Draft")}
    return [s.cambio("crear_story", "US-1", "po", campos, id=1, ceremonia=corrida)]


def cadena(raiz, id=s.ID, estado="terminada"):
    corrida = s.id_de_corrida(0, "story-writing")
    s.escribir_cadena(
        raiz, [s.eslabon("story-writing", cambios=entradas(corrida))], id=id, estado=estado
    )
    return raiz / "actas" / id


def con_huellas(carpeta, incluir_backlog=False):
    """Cierra la cadena como la spec 009: huellas de todo lo que hay en la carpeta."""
    if incluir_backlog:
        comando_backlog(carpeta.parent.parent, carpeta.name)
    datos = json.loads((carpeta / "cadena.json").read_text(encoding="utf-8"))
    datos["huellas"] = calcular_huellas(carpeta)
    (carpeta / "cadena.json").write_text(json.dumps(datos), encoding="utf-8")
    return datos


def comando_backlog(raiz, *ids):
    return comando.main(["backlog", *ids], raiz=raiz)


def salida(capsys):
    visto = capsys.readouterr()
    return visto.out.splitlines(), visto.err.splitlines()


# --- validaciones: antes de leer o escribir nada ---


def test_sin_ids_pide_la_cadena(tmp_path, capsys):
    assert comando_backlog(tmp_path) == 1
    _, err = salida(capsys)
    assert "Indicá la cadena: uv run python -m equipo backlog <id_cadena>." in err


def test_un_id_con_forma_invalida(tmp_path, capsys):
    assert comando_backlog(tmp_path, "hola") == 1
    _, err = salida(capsys)
    assert "'hola' no es un id de cadena (AAAA-MM-DD_HH-MM-SS_cadena)." in err


def test_un_id_repetido(tmp_path, capsys):
    cadena(tmp_path)
    assert comando_backlog(tmp_path, s.ID, s.ID) == 1
    _, err = salida(capsys)
    assert f"El id '{s.ID}' está repetido." in err
    assert not (tmp_path / "actas" / s.ID / "backlog.md").exists()


def test_un_id_que_no_existe_dice_cuales_hay_y_no_escribe_nada_de_las_demas(tmp_path, capsys):
    cadena(tmp_path)
    assert comando_backlog(tmp_path, s.ID, DE_NADIE) == 1
    _, err = salida(capsys)
    assert f"No existe actas/{DE_NADIE}/. Cadenas disponibles: {s.ID}." in err
    assert not (tmp_path / "actas" / s.ID / "backlog.md").exists()


# --- por cadena ---


def test_una_cadena_sin_huellas_recibe_su_backlog(tmp_path, capsys):
    carpeta = cadena(tmp_path)
    assert comando_backlog(tmp_path, s.ID) == 0
    out, _ = salida(capsys)
    assert out == [f"Backlog de {s.ID}: actas/{s.ID}/backlog.md (1 story)."]
    texto = (carpeta / "backlog.md").read_text(encoding="utf-8")
    assert f"# Backlog: {s.ID}" in texto and "## US-1" in texto
    assert b"\r" not in (carpeta / "backlog.md").read_bytes()


def test_pedirlo_otra_vez_en_una_cadena_sin_huellas_lo_regenera_igual(tmp_path):
    carpeta = cadena(tmp_path)
    comando_backlog(tmp_path, s.ID)
    primero = (carpeta / "backlog.md").read_bytes()
    comando_backlog(tmp_path, s.ID)
    assert (carpeta / "backlog.md").read_bytes() == primero


def test_con_huellas_y_el_backlog_en_ellas_igual_a_lo_regenerado_esta_al_dia(tmp_path, capsys):
    carpeta = cadena(tmp_path)
    con_huellas(carpeta, incluir_backlog=True)
    capsys.readouterr()
    antes = (carpeta / "backlog.md").stat().st_mtime_ns
    assert comando_backlog(tmp_path, s.ID) == 0
    out, _ = salida(capsys)
    assert out == [f"Backlog de {s.ID}: ya está al día."]
    assert (carpeta / "backlog.md").stat().st_mtime_ns == antes


def test_con_huellas_y_el_backlog_en_ellas_distinto_no_se_pisa(tmp_path, capsys):
    carpeta = cadena(tmp_path)
    con_huellas(carpeta, incluir_backlog=True)
    (carpeta / "backlog.md").write_text("alterado", encoding="utf-8")
    capsys.readouterr()
    assert comando_backlog(tmp_path, s.ID) == 1
    _, err = salida(capsys)
    assert err == [
        f"El backlog de {s.ID} no coincide con las actas. "
        f"Revisá: uv run python -m equipo verificar {s.ID}."
    ]
    assert (carpeta / "backlog.md").read_text(encoding="utf-8") == "alterado"


def test_con_huellas_y_sin_el_backlog_en_ellas_se_escribe_y_la_cadena_sigue_integra(tmp_path):
    carpeta = cadena(tmp_path)
    datos = con_huellas(carpeta)
    assert "backlog.md" not in datos["huellas"]
    assert comando_backlog(tmp_path, s.ID) == 0
    assert (carpeta / "backlog.md").is_file()
    resultado = verificar_huellas(carpeta, datos)
    assert (resultado.estado, resultado.problemas) == (INTEGRA, [])
    assert "backlog.md" in resultado.ignorados


def test_con_huellas_y_sin_el_backlog_en_ellas_no_toca_nada_mas(tmp_path):
    carpeta = cadena(tmp_path)
    con_huellas(carpeta)
    antes = {p: p.read_bytes() for p in carpeta.rglob("*") if p.is_file()}
    comando_backlog(tmp_path, s.ID)
    despues = {p: p.read_bytes() for p in carpeta.rglob("*") if p.is_file()}
    assert set(despues) - set(antes) == {carpeta / "backlog.md"}
    assert {p: b for p, b in despues.items() if p in antes} == antes


# --- varias cadenas, y cadenas que no se terminaron ---


def test_varias_cadenas_en_una_pasada(tmp_path, capsys):
    cadena(tmp_path)
    cadena(tmp_path, id=OTRA)
    assert comando_backlog(tmp_path, s.ID, OTRA) == 0
    out, _ = salida(capsys)
    assert [linea.split(":")[0] for linea in out] == [f"Backlog de {s.ID}", f"Backlog de {OTRA}"]


def test_si_una_falla_las_demas_se_procesan_y_el_codigo_es_1(tmp_path, capsys):
    ya = cadena(tmp_path)
    con_huellas(ya, incluir_backlog=True)
    (ya / "backlog.md").write_text("alterado", encoding="utf-8")
    cadena(tmp_path, id=OTRA)
    capsys.readouterr()
    assert comando_backlog(tmp_path, s.ID, OTRA) == 1
    out, err = salida(capsys)
    assert out == [f"Backlog de {OTRA}: actas/{OTRA}/backlog.md (1 story)."]
    assert len(err) == 1
    assert (tmp_path / "actas" / OTRA / "backlog.md").is_file()


def test_una_cadena_descartada_o_cortada_tambien_se_puede_pedir(tmp_path):
    for estado, id in (("descartada", s.ID), ("cortada", OTRA)):
        carpeta = cadena(tmp_path, id=id, estado=estado)
        assert comando_backlog(tmp_path, id) == 0
        assert f"({estado})" in (carpeta / "backlog.md").read_text(encoding="utf-8")


def test_no_hace_falta_ni_el_tablero_ni_el_modelo(tmp_path, monkeypatch):
    """Todo son archivos: si algo intentara abrir un socket, la prueba falla."""
    import socket

    def sin_red(*_, **__):
        raise AssertionError("El comando no tenía que usar la red.")

    monkeypatch.setattr(socket.socket, "connect", sin_red)
    monkeypatch.setattr(socket, "create_connection", sin_red)
    cadena(tmp_path)
    assert comando_backlog(tmp_path, s.ID) == 0


# --- la línea de la retrospectiva (Datos) ---


def linea_de_retrospectiva(carpeta):
    texto = (carpeta / "backlog.md").read_text(encoding="utf-8")
    return next(x for x in texto.splitlines() if x.startswith("- **Retrospectiva**:"))


def con_retrospectiva(raiz, decisiones=None):
    s.cadena_con_retrospectiva(raiz)
    carpeta = raiz / "actas" / s.ID
    corrida = s.id_de_corrida(5, "retrospectiva")
    assert (carpeta / corrida / "acta.json").is_file()
    if decisiones is not None:
        lista = [
            {"corrida": corrida, "propuesta": p, "decision": d, "motivo": None}
            for p, d in decisiones
        ]
        texto = json.dumps({"version": 1, "decisiones": lista})
        (carpeta / "decisiones.json").write_text(texto, encoding="utf-8")
    return carpeta


def test_sin_retrospectiva_lo_dice(tmp_path):
    carpeta = cadena(tmp_path)
    comando_backlog(tmp_path, s.ID)
    assert linea_de_retrospectiva(carpeta) == "- **Retrospectiva**: sin retrospectiva"


def test_con_propuestas_y_sin_decisiones_quedan_pendientes_y_no_hay_enlace(tmp_path):
    carpeta = con_retrospectiva(tmp_path)
    comando_backlog(tmp_path, s.ID)
    assert linea_de_retrospectiva(carpeta) == "- **Retrospectiva**: 4 propuestas: 4 pendientes"


def test_cuenta_lo_aprobado_lo_descartado_y_lo_pendiente_con_enlace(tmp_path):
    carpeta = con_retrospectiva(
        tmp_path, [("P1", "aprobada"), ("P2", "descartada"), ("P3", "descartada")]
    )
    comando_backlog(tmp_path, s.ID)
    assert linea_de_retrospectiva(carpeta) == (
        "- **Retrospectiva**: 4 propuestas: 1 aprobada, 2 descartadas, 1 pendiente"
        " · [decisiones.json](decisiones.json)"
    )


def test_una_decision_de_otra_corrida_o_de_una_propuesta_que_no_hay_no_cuenta(tmp_path):
    carpeta = con_retrospectiva(tmp_path, [("P9", "aprobada")])
    datos = json.loads((carpeta / "decisiones.json").read_text(encoding="utf-8"))
    datos["decisiones"].append({"corrida": "otra", "propuesta": "P1", "decision": "aprobada"})
    (carpeta / "decisiones.json").write_text(json.dumps(datos), encoding="utf-8")
    comando_backlog(tmp_path, s.ID)
    assert "4 propuestas: 4 pendientes" in linea_de_retrospectiva(carpeta)


def test_un_decisiones_json_que_no_se_entiende_no_rompe_el_backlog(tmp_path):
    carpeta = con_retrospectiva(tmp_path)
    (carpeta / "decisiones.json").write_text("{roto", encoding="utf-8")
    assert comando_backlog(tmp_path, s.ID) == 0
    assert "4 propuestas: 4 pendientes · [decisiones.json]" in linea_de_retrospectiva(carpeta)


def test_la_decision_posterior_al_cierre_no_rompe_las_huellas_y_equipo_backlog_la_pone_al_dia(
    tmp_path, capsys
):
    carpeta = con_retrospectiva(tmp_path)
    datos = con_huellas(carpeta, incluir_backlog=True)
    assert "backlog.md" in datos["huellas"]
    (carpeta / "decisiones.json").write_text(
        json.dumps(
            {
                "version": 1,
                "decisiones": [
                    {
                        "corrida": s.id_de_corrida(5, "retrospectiva"),
                        "propuesta": "P1",
                        "decision": "descartada",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    assert verificar_huellas(carpeta, datos).estado == INTEGRA  # decisiones.json queda fuera
    capsys.readouterr()
    assert comando_backlog(tmp_path, s.ID) == 0
    out, _ = salida(capsys)
    assert out == [f"Backlog de {s.ID}: puesta al día la línea de la retrospectiva."]
    assert "1 descartada, 3 pendientes" in linea_de_retrospectiva(carpeta)
    assert verificar_huellas(carpeta, datos).estado == INTEGRA  # la línea no cuenta en la huella
    assert comando_backlog(tmp_path, s.ID) == 0
    assert salida(capsys)[0] == [f"Backlog de {s.ID}: ya está al día."]


def test_alterar_cualquier_otra_linea_del_backlog_con_huellas_se_detecta(tmp_path):
    carpeta = con_retrospectiva(tmp_path)
    datos = con_huellas(carpeta, incluir_backlog=True)
    ruta = carpeta / "backlog.md"
    texto = ruta.read_text(encoding="utf-8")
    assert "Lista de tareas" in texto
    ruta.write_text(texto.replace("Lista de tareas", "Otra lista"), "utf-8")
    assert verificar_huellas(carpeta, datos).problemas == [("modificado", "backlog.md")]
