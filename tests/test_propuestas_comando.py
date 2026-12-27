"""`equipo propuestas ver | aprobar | descartar` (spec 010, contracts/comandos.md)."""

import json

import pytest
from conftest import escribir_yaml

import equipo.__main__ as comando
from ceremonia.acta_cadena import escribir_acta_cadena
from ceremonia.cadena import ConfigCadena, Eslabon, crear_estado
from ceremonia.compuerta import Parametros
from ceremonia.huellas import calcular_huellas
from tablero import admin
from tablero.almacen_sqlite import AlmacenSqlite

ID = "2026-12-26_10-00-00_cadena"
CORRIDA = "2026-12-26_10-30-00_retrospectiva"
INSTRUCCIONES = "roles/po/instrucciones.md"


def propuesta(id, **cambios):
    return {
        "id": id,
        "problema": f"Problema de prueba {id}.",
        "evidencia": ["E0"],
        "cambio": f"Cambio de prueba {id}.",
        "archivo": INSTRUCCIONES,
        "seccion": "Rol",
        "duenio": "po",
        "sin_evidencia": False,
        "no_valida": None,
    } | cambios


PROPUESTAS = [
    propuesta("P1"),
    propuesta("P2", evidencia=[], sin_evidencia=True),
    propuesta("P3", duenio="nadie", no_valida="dueño no admitido: nadie"),
]


@pytest.fixture
def raiz(tmp_path):
    (tmp_path / "config").mkdir()
    escribir_yaml(
        tmp_path / "config" / "sistema.yaml",
        {
            "tablero": {
                "host": "127.0.0.1",
                "puerto": 8100,
                "base_datos": "tablero.db",
                "copias": "copias",
            }
        },
    )
    for ruta in (INSTRUCCIONES, "ceremonias/refinement.yaml"):
        (tmp_path / ruta).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / ruta).write_text("# Rol\n", encoding="utf-8")
    return tmp_path


def escribir_cadena(raiz, propuestas=PROPUESTAS, estado="terminado", con_retrospectiva=True):
    """Una cadena cerrada con huellas, con su retrospectiva y las propuestas en el acta."""
    carpeta = raiz / "actas" / ID
    (carpeta / CORRIDA).mkdir(parents=True, exist_ok=True)
    acta = {
        "id": CORRIDA,
        "ceremonia": "retrospectiva",
        "propuestas": propuestas,
        "propuestas_fuera": 2,
        "faltantes_revision": ["métricas (x)"],
    }
    (carpeta / CORRIDA / "acta.json").write_text(json.dumps(acta), encoding="utf-8")
    eslabones = [Eslabon(0, "fundamentos")]
    if con_retrospectiva:
        eslabones.append(Eslabon(1, "retrospectiva"))
    config = ConfigCadena("Objetivo.", Parametros(), tuple(eslabones), {})
    cadena = crear_estado(ID, config, "req.md", [], "falso", "guion.yaml")
    cadena.estado = "terminada"
    if con_retrospectiva:
        cadena.eslabones[1].estado = estado
        cadena.eslabones[1].corridas = [CORRIDA]
    cadena.huellas = calcular_huellas(carpeta)
    escribir_acta_cadena(carpeta, cadena, lambda texto: texto)
    return carpeta


def correr(raiz, capsys, *argumentos):
    codigo = comando.main(["propuestas", *argumentos], raiz=raiz)
    salida = capsys.readouterr()
    return codigo, salida.out, salida.err


def decisiones(raiz):
    ruta = raiz / "actas" / ID / "decisiones.json"
    if not ruta.is_file():
        return []
    return json.loads(ruta.read_text(encoding="utf-8"))["decisiones"]


def historial(raiz):
    if not (raiz / "tablero.db").is_file():
        return []
    return AlmacenSqlite(raiz / "tablero.db").listar_historial()


def archivos_del_equipo(raiz):
    return {
        r.relative_to(raiz).as_posix(): r.read_bytes()
        for carpeta in ("roles", "ceremonias")
        for r in (raiz / carpeta).rglob("*")
        if r.is_file()
    }


def test_ver_lista_cada_propuesta(raiz, capsys):
    escribir_cadena(raiz)
    codigo, salida, _ = correr(raiz, capsys, "ver", ID)
    assert codigo == 0
    assert f"Propuestas de la cadena {ID} (retrospectiva {CORRIDA}):" in salida
    for esperado in (
        "P1 — pendiente",
        "  Dueño: po",
        f"  Archivo: {INSTRUCCIONES}, sección «Rol»",
        "  Problema: Problema de prueba P1.",
        "  Evidencia: E0",
        "  Cambio: Cambio de prueba P1.",
        "  Marcas: sin evidencia",
        "  Marcas: no válida (dueño no admitido: nadie)",
        "Quedaron fuera por el máximo: 2.",
        "Faltó al armar la revisión: métricas (x).",
    ):
        assert esperado in salida
    assert historial(raiz) == [] and decisiones(raiz) == []


def test_ver_sin_propuestas(raiz, capsys):
    escribir_cadena(raiz, [])
    codigo, salida, _ = correr(raiz, capsys, "ver", ID)
    assert codigo == 0 and "El equipo no propuso cambios." in salida


def test_aprobar_registra_a_nombre_del_usuario_y_no_edita_nada(raiz, capsys):
    escribir_cadena(raiz)
    antes = archivos_del_equipo(raiz)
    codigo, salida, _ = correr(raiz, capsys, "aprobar", ID, "p1")
    assert codigo == 0
    assert "Decisión registrada: aprobar la propuesta P1" in salida
    assert f"editá {INSTRUCCIONES}, sección «Rol»" in salida
    assert "docs/cambios-validacion.md" in salida
    [entrada] = historial(raiz)
    assert (entrada["agente"], entrada["intervencion_humana"]) == ("usuario", True)
    assert (entrada["accion"], entrada["elemento"]) == ("aprobar_propuesta", ID)
    assert entrada["pedido"] == {
        "cadena": ID,
        "corrida": CORRIDA,
        "propuesta": "P1",
        "motivo": None,
    }
    [decision] = decisiones(raiz)
    assert decision["momento"] == entrada["momento"]
    assert {c: decision[c] for c in ("corrida", "propuesta", "decision", "motivo", "quien")} == {
        "corrida": CORRIDA,
        "propuesta": "P1",
        "decision": "aprobada",
        "motivo": None,
        "quien": "usuario",
    }
    assert archivos_del_equipo(raiz) == antes
    _, salida, _ = correr(raiz, capsys, "ver", ID)
    assert f"P1 — aprobada el {decision['momento']}" in salida


def test_descartar_guarda_el_motivo(raiz, capsys):
    escribir_cadena(raiz)
    codigo, _, _ = correr(raiz, capsys, "descartar", ID, "P2", "Ya está cubierto")
    assert codigo == 0
    [entrada] = historial(raiz)
    assert entrada["accion"] == "descartar_propuesta"
    assert entrada["pedido"]["motivo"] == "Ya está cubierto"
    assert decisiones(raiz)[0]["motivo"] == "Ya está cubierto"
    _, salida, _ = correr(raiz, capsys, "ver", ID)
    assert "P2 — descartada el " in salida and "Motivo: Ya está cubierto" in salida


@pytest.mark.parametrize(
    ("argumentos", "esperado"),
    [
        (["descartar", ID, "P1"], 'Indicá el motivo: propuestas descartar <id> P-n "<motivo>".'),
        (["descartar", ID, "P1", "  "], "Indicá el motivo"),
        (["aprobar", ID, "P1", "porque sí"], "El motivo va solo con descartar."),
        (["aprobar", ID], "Indicá la propuesta"),
        (["ver", ID, "P1"], "ver no lleva propuesta"),
        (["aprobar", ID, "P9"], "No existe la propuesta P9."),
        (["aprobar", ID, "P3"], "P3 no es válida (dueño no admitido: nadie)"),
        (["aprobar", "2026-01-01_00-00-00_cadena", "P1"], "No existe la cadena"),
        (["ver", "../fuera"], "no es un id"),
    ],
)
def test_lo_que_no_se_puede_hacer_no_cambia_nada(raiz, capsys, argumentos, esperado):
    escribir_cadena(raiz)
    codigo, _, error = correr(raiz, capsys, *argumentos)
    assert codigo == 1
    assert esperado in error
    assert historial(raiz) == [] and decisiones(raiz) == []


def test_una_propuesta_no_valida_se_puede_descartar(raiz, capsys):
    escribir_cadena(raiz)
    assert correr(raiz, capsys, "descartar", ID, "P3", "No sirve")[0] == 0


@pytest.mark.parametrize(
    ("cambios", "esperado"),
    [
        ({"estado": "interrumpido"}, "La retrospectiva de la cadena"),
        ({"con_retrospectiva": False}, "no tiene retrospectiva"),
    ],
)
def test_sin_retrospectiva_terminada(raiz, capsys, cambios, esperado):
    escribir_cadena(raiz, **cambios)
    codigo, _, error = correr(raiz, capsys, "aprobar", ID, "P1")
    assert codigo == 1 and esperado in error
    assert historial(raiz) == []


def test_repetir_la_decision_no_escribe_otra(raiz, capsys):
    escribir_cadena(raiz)
    correr(raiz, capsys, "aprobar", ID, "P1")
    codigo, salida, _ = correr(raiz, capsys, "aprobar", ID, "P1")
    assert codigo == 0 and "ya estaba" in salida.lower()
    assert len(historial(raiz)) == 1 and len(decisiones(raiz)) == 1


def test_la_decision_contraria_se_rechaza(raiz, capsys):
    escribir_cadena(raiz)
    correr(raiz, capsys, "aprobar", ID, "P1")
    codigo, _, error = correr(raiz, capsys, "descartar", ID, "P1", "Me arrepentí")
    assert codigo == 1 and "ya está aprobada" in error
    assert len(historial(raiz)) == 1 and decisiones(raiz)[0]["decision"] == "aprobada"


def test_si_falta_el_archivo_repetir_lo_repone_con_los_datos_del_historial(raiz, capsys):
    carpeta = escribir_cadena(raiz)
    correr(raiz, capsys, "descartar", ID, "P1", "El primero")
    original = decisiones(raiz)
    (carpeta / "decisiones.json").unlink()
    codigo, _, error = correr(raiz, capsys, "aprobar", ID, "P1")
    assert codigo == 1 and "ya tiene un descarte" in error and decisiones(raiz) == []
    codigo, _, _ = correr(raiz, capsys, "descartar", ID, "P1", "Otro motivo")
    assert codigo == 0
    assert decisiones(raiz) == original and len(historial(raiz)) == 1


def test_con_el_tablero_vaciado_la_decision_del_archivo_sigue_siendo_final(raiz, capsys):
    escribir_cadena(raiz)
    correr(raiz, capsys, "aprobar", ID, "P1")
    AlmacenSqlite(raiz / "tablero.db").vaciar()
    codigo, _, error = correr(raiz, capsys, "descartar", ID, "P1", "No")
    assert codigo == 1 and "ya está aprobada" in error
    assert historial(raiz) == []


def test_un_archivo_de_decisiones_ilegible_no_se_pisa(raiz, capsys):
    carpeta = escribir_cadena(raiz)
    (carpeta / "decisiones.json").write_text("{roto", encoding="utf-8")
    codigo, _, error = correr(raiz, capsys, "aprobar", ID, "P1")
    assert codigo == 1 and "decisiones.json" in error
    assert (carpeta / "decisiones.json").read_text(encoding="utf-8") == "{roto"
    assert historial(raiz) == []


def test_verificar_sigue_integra_despues_de_decidir(raiz, capsys, monkeypatch):
    escribir_cadena(raiz)
    correr(raiz, capsys, "aprobar", ID, "P1")
    monkeypatch.chdir(raiz)
    assert comando.main(["verificar", ID], raiz=raiz) == 0
    salida = capsys.readouterr().out
    assert f"Cadena {ID} íntegra: 2 archivos verificados." in salida
    assert (
        "Ignorado (decisiones del usuario, sin huella; la copia está en el historial): "
        "decisiones.json." in salida
    )


def test_el_resumen_de_la_cadena_dice_cuantas_quedan_pendientes(raiz, capsys):
    carpeta = escribir_cadena(raiz)
    estado = json.loads((carpeta / "cadena.json").read_text(encoding="utf-8"))
    aviso = f"uv run python -m equipo propuestas ver {ID}"
    comando._mostrar_resumen_cadena(raiz, estado)
    assert f"3 propuestas pendientes: {aviso}" in capsys.readouterr().out
    correr(raiz, capsys, "aprobar", ID, "P1")
    correr(raiz, capsys, "descartar", ID, "P2", "No")
    comando._mostrar_resumen_cadena(raiz, estado)
    assert f"1 propuesta pendiente: {aviso}" in capsys.readouterr().out


def test_sin_propuestas_el_resumen_no_dice_nada(raiz, capsys):
    carpeta = escribir_cadena(raiz, [])
    estado = json.loads((carpeta / "cadena.json").read_text(encoding="utf-8"))
    comando._mostrar_resumen_cadena(raiz, estado)
    assert "pendiente" not in capsys.readouterr().out


# --- tablero.admin decision-propuesta ---


def test_admin_tiene_los_mismos_codigos_que_decision_cadena(raiz, capsys, monkeypatch):
    monkeypatch.chdir(raiz)
    base = ["decision-propuesta", "aprobar", ID, "--corrida", CORRIDA, "--propuesta", "P1"]
    assert admin.main(base) == 0
    assert admin.main(base) == admin.CODIGO_YA_REGISTRADA
    base[1] = "descartar"
    assert admin.main(base) == 1  # sin motivo
    assert admin.main([*base, "--motivo", "No"]) == 1  # contraria
    assert len(historial(raiz)) == 1


def test_ver_dice_a_que_se_refiere_cada_codigo(raiz, capsys):
    detalles = {"E0": "eslabón 0 de la cadena, Fundamentos", "M2": "métrica «Casos»: 3"}
    escribir_cadena(raiz, [propuesta("P1", evidencia=["E0", "M2"], detalles=detalles)])
    _, salida, _ = correr(raiz, capsys, "ver", ID)
    assert (
        "  Evidencia: E0 (eslabón 0 de la cadena, Fundamentos)\n      M2 (métrica «Casos»: 3)\n"
    ) in salida


def test_el_resumen_de_la_cadena_muestra_las_propuestas_sin_el_texto_del_agente(raiz):
    detalles = {"E0": "eslabón 0 de la cadena, Fundamentos"}
    carpeta = escribir_cadena(
        raiz,
        [
            propuesta("P1", detalles=detalles),
            propuesta("P2", evidencia=[], sin_evidencia=True),
        ],
    )
    resumen = (carpeta / "resumen.md").read_text(encoding="utf-8")
    assert "## Propuestas de la retrospectiva" in resumen
    assert f"propuestas ver {ID}" in resumen and f"{CORRIDA}/acta.md" in resumen
    fila = f"| P1 | po | {INSTRUCCIONES} | E0 (eslabón 0 de la cadena, Fundamentos) | — |"
    assert fila in resumen
    assert f"| P2 | po | {INSTRUCCIONES} | — | sin evidencia |" in resumen
    assert "Problema de prueba" not in resumen and "Cambio de prueba" not in resumen


@pytest.mark.parametrize(
    ("cambios", "esperado"),
    [({"propuestas": []}, "No quedó ninguna propuesta."), ({"estado": "interrumpido"}, None)],
)
def test_el_resumen_sin_propuestas(raiz, cambios, esperado):
    resumen = (escribir_cadena(raiz, **cambios) / "resumen.md").read_text(encoding="utf-8")
    if esperado is None:
        assert "Propuestas de la retrospectiva" not in resumen
    else:
        assert esperado in resumen


# --- spec 011: la línea de la retrospectiva de backlog.md sigue las decisiones ---


def linea_del_backlog(carpeta):
    texto = (carpeta / "backlog.md").read_text(encoding="utf-8")
    return next(x for x in texto.splitlines() if x.startswith("- **Retrospectiva**:"))


def con_backlog(raiz, en_las_huellas):
    """La cadena cerrada con un `backlog.md`, y con él entre las huellas si `en_las_huellas`."""
    carpeta = escribir_cadena(raiz)
    assert comando.main(["backlog", ID], raiz=raiz) == 0
    datos = json.loads((carpeta / "cadena.json").read_text(encoding="utf-8"))
    if en_las_huellas:
        datos["huellas"]["backlog.md"] = calcular_huellas(carpeta)["backlog.md"]
    (carpeta / "cadena.json").write_text(json.dumps(datos), encoding="utf-8")
    return carpeta


def test_aprobar_y_descartar_ponen_al_dia_la_linea_del_backlog_sellado(raiz, capsys, monkeypatch):
    carpeta = con_backlog(raiz, en_las_huellas=True)
    assert "backlog.md" in json.loads((carpeta / "cadena.json").read_text("utf-8"))["huellas"]
    assert "propuestas: 3 pendientes" in linea_del_backlog(carpeta)
    capsys.readouterr()
    assert correr(raiz, capsys, "aprobar", ID, "P1")[0] == 0
    assert "1 aprobada, 2 pendientes · [decisiones.json](decisiones.json)" in linea_del_backlog(
        carpeta
    )
    assert correr(raiz, capsys, "descartar", ID, "P2", "no aplica")[0] == 0
    assert (
        "3 propuestas: 1 aprobada, 1 descartada, 1 pendiente · [decisiones.json]"
        in linea_del_backlog(carpeta)
    )
    monkeypatch.chdir(raiz)
    assert comando.main(["verificar", ID], raiz=raiz) == 0  # la cadena sigue íntegra
    assert f"Cadena {ID} íntegra" in capsys.readouterr().out
    assert comando.main(["backlog", ID], raiz=raiz) == 0
    assert "ya está al día" in capsys.readouterr().out


def test_si_el_backlog_no_estaba_sellado_tambien_se_pone_al_dia(raiz, capsys):
    carpeta = con_backlog(raiz, en_las_huellas=False)
    correr(raiz, capsys, "descartar", ID, "P1", "no aplica")
    assert "1 descartada, 2 pendientes" in linea_del_backlog(carpeta)


def test_sin_backlog_decidir_no_lo_crea(raiz, capsys):
    carpeta = escribir_cadena(raiz)
    assert correr(raiz, capsys, "aprobar", ID, "P1")[0] == 0
    assert not (carpeta / "backlog.md").exists()


def test_un_backlog_alterado_no_se_toca_y_la_decision_queda_registrada(raiz, capsys):
    carpeta = con_backlog(raiz, en_las_huellas=True)
    ruta = carpeta / "backlog.md"
    alterado = ruta.read_text(encoding="utf-8").replace("# Backlog", "# Otro")
    ruta.write_text(alterado, encoding="utf-8")
    codigo, _, error = correr(raiz, capsys, "aprobar", ID, "P1")
    assert codigo == 0
    assert "no coincide con las actas: no se tocó" in error
    assert ruta.read_text(encoding="utf-8") == alterado
    assert [d["propuesta"] for d in decisiones(raiz)] == ["P1"]


def test_repetir_una_decision_no_vuelve_a_escribir_el_backlog(raiz, capsys):
    carpeta = con_backlog(raiz, en_las_huellas=True)
    correr(raiz, capsys, "aprobar", ID, "P1")
    antes = (carpeta / "backlog.md").stat().st_mtime_ns
    correr(raiz, capsys, "aprobar", ID, "P1")
    assert (carpeta / "backlog.md").stat().st_mtime_ns == antes
