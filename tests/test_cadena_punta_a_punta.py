"""La cadena de punta a punta: tablero real y los seis agentes con el modelo falso.

Guion: tests/guiones/cadena.yaml, en dos tramos (como dos días con la cuota diaria): el primero se
corta en el Refinement #1 por turnos fallidos seguidos y el segundo continúa hasta el final.
Cubre US1, US2, US3 a US7, FR-018, FR-021, FR-031, FR-032 y SC-001 a SC-006.
"""

import json
from pathlib import Path

import pytest
import yaml
from conftest import EQUIPO, editar_yaml, escribir_env, sembrar_feature

import equipo.__main__ as comando
from ceremonia.backlog import reconstruir_backlog
from ceremonia.huellas import INTEGRA, verificar_huellas

GUION = Path(__file__).parent / "guiones" / "cadena.yaml"
CLAVE = "AIza-clave-de-prueba-que-no-se-muestra"
CORTE = "el modelo dejó de responder (posible límite de uso del proveedor)"
TODAS = [
    "refinement",
    "fundamentos",
    "story-writing",
    "prioritization",
    "planning",
    "retrospectiva",
    "cadena",
]
HERRAMIENTAS_NUEVAS = {
    "sm": ["registrar_dor", "editar_sprint"],
    "po": ["editar_story"],
    "ta": ["asignar_sprint", "cambiar_estado"],
    "qe": ["asignar_sprint", "cambiar_estado"],
    "dev": ["registrar_dor", "asignar_sprint", "crear_registro"],
}


def preparar(proyecto):
    """Las herramientas que usa el guion y las ceremonias que facilita el SM."""
    roles = proyecto / "roles"
    editar_yaml(roles / "sm" / "agente.yaml", lambda d: d.update(facilita=["prueba", *TODAS]))
    for rol, nuevas in HERRAMIENTAS_NUEVAS.items():
        editar_yaml(
            roles / rol / "agente.yaml",
            lambda d, nuevas=nuevas: d["herramientas"].extend(
                h for h in nuevas if h not in d["herramientas"]
            ),
        )
    escribir_env(
        proyecto, MODELO_PROVEEDOR="falso", MODELO_GUION="guion.yaml", COMPATIBLE_API_KEY=CLAVE
    )


def levantar_todos(levantar_agente, guion):
    return {id: levantar_agente(id, guion[id]) for id in EQUIPO}


def leer_json(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def actas_de(carpeta, estado, ceremonia=None):
    """Las actas de los eslabones de la cadena, en orden de eslabón."""
    return [
        (e["ceremonia"], leer_json(carpeta / corrida / "acta.json"))
        for e in estado["eslabones"]
        for corrida in e["corridas"]
        if ceremonia in (None, e["ceremonia"])
    ]


@pytest.fixture
def requerimientos(tmp_path):
    ruta = tmp_path / "requerimientos-tecnicos.md"
    ruta.write_text("Python y SQLite. Pruebas con pytest.\n", encoding="utf-8")
    return ruta


def test_cadena_cortada_y_continuada(
    proyecto, levantar_agente, servidor, requerimientos, monkeypatch, capsys
):
    preparar(proyecto)
    _, almacen = servidor
    sembrar_feature(almacen)
    guion = yaml.safe_load(GUION.read_text(encoding="utf-8"))
    guion["tramo-2"]["sm"][-1]["texto"] += f"\nNo se ve la clave {CLAVE}."
    monkeypatch.setattr(comando, "ESPERA_AVANCE", 0.05)
    ruta = str(requerimientos)

    # --- primer tramo: se corta en el Refinement #1 (SC-002, US2 escenario 1) ---
    primeros = levantar_todos(levantar_agente, guion["tramo-1"])
    assert (
        comando.main(
            ["cadena", "iniciar", "--requerimientos", ruta, "--stories", "2"], raiz=proyecto
        )
        == 1
    )
    salida = capsys.readouterr().out
    id = salida.splitlines()[0].removeprefix("Cadena iniciada: ")
    carpeta = proyecto / "actas" / id
    estado = leer_json(carpeta / "cadena.json")
    assert estado["estado"] == "cortada"
    assert [e["estado"] for e in estado["eslabones"]] == ["terminado"] * 3 + ["interrumpido"] + [
        "pendiente"
    ] * 5
    assert estado["eslabones"][3]["motivo"] == CORTE
    assert estado["tramos"][0]["motivo_fin"] == CORTE
    assert f"[3/8] Backlog Refinement #1 — interrumpida ({CORTE})" in salida
    assert f"Cadena {id} cortada en el eslabón 3." in salida
    corte = leer_json(carpeta / estado["eslabones"][3]["corridas"][0] / "acta.json")
    assert (
        corte["como_termino"] == "interrumpida" and corte["limites"]["max_fallidos_seguidos"] == 6
    )
    assert (carpeta / "resumen.md").is_file()
    assert not (carpeta / "backlog.md").exists()  # una cadena cortada no lo escribe sola

    # --- segundo tramo: otro día, con los agentes de nuevo (US2 escenarios 2 y 3) ---
    for agente in primeros.values():
        agente.detener()
    levantar_todos(levantar_agente, guion["tramo-2"])
    # La aprobación viene activada (spec 009): antes del Sprint Planning la cadena espera y
    # sale con 3; después de aprobar con el comando termina como siempre.
    assert comando.main(["cadena", "continuar"], raiz=proyecto) == 3
    salida = capsys.readouterr().out
    assert f"Cadena continuada: {id} (desde el eslabón 3: Backlog Refinement #1)" in salida
    assert f"Cadena {id} espera tu aprobación antes del eslabón 7: Sprint Planning." in salida
    assert "[7/8] Sprint Planning" not in salida
    espera = leer_json(carpeta / "cadena.json")
    assert espera["estado"] == "esperando_aprobacion"
    assert [e["estado"] for e in espera["eslabones"]] == ["terminado"] * 7 + ["pendiente"] * 2
    assert comando.main(["cadena", "aprobar"], raiz=proyecto) == 0
    salida = capsys.readouterr().out
    assert f"Cadena aprobada: {id} (sigue desde el eslabón 7: Sprint Planning)" in salida
    assert f"Cadena {id} terminada." in salida
    assert "[7/8] Sprint Planning — completa" in salida

    estado = leer_json(carpeta / "cadena.json")
    assert estado["estado"] == "terminada"
    assert [e["estado"] for e in estado["eslabones"]] == ["terminado"] * 9
    corridas = [len(e["corridas"]) for e in estado["eslabones"]]
    assert corridas == [1, 1, 1, 2, 1, 1, 1, 1, 1]  # SC-003
    assert [len(t["eslabones"]) for t in estado["tramos"]] == [4, 4, 2]
    assert [t["motivo_fin"] for t in estado["tramos"]] == [
        CORTE,
        "esperando aprobación",
        "terminada",
    ]
    assert estado["eslabones"][7]["aprobacion"]["estado"] == "aprobada"
    decisiones = [e for e in almacen.listar_historial() if e["accion"] == "aprobar_cadena"]
    assert [(d["agente"], d["intervencion_humana"], d["elemento"]) for d in decisiones] == [
        ("usuario", True, id)
    ]
    assert [e["como_termino"] for e in estado["eslabones"]] == [
        "completa",
        "completa",
        "completa",
        "completa",
        "completa",
        "sin_candidatas",
        "completa",
        "completa",
        "completa",
    ]

    # --- Retrospectiva (spec 010): con su acta, a la vista la cadena y sin cambiar nada ---
    [(_, retro)] = actas_de(carpeta, estado, "retrospectiva")
    assert retro["cambios_tablero"] == [] and retro["resultados"] == []
    assert [p["nombre"] for p in retro["pasos"]] == [
        "Qué salió bien",
        "Qué no salió bien",
        "Qué cambiaríamos",
        "Acciones",
        "Cierre",
    ]
    assert retro["turnos_usados"] == 20
    assert retro["cierre"]["disponible"]
    valida, sin_evidencia = retro["propuestas"]
    assert not valida["sin_evidencia"] and sin_evidencia["sin_evidencia"]
    assert "Backlog Refinement #1: acta " in valida["detalles"]["E3"]
    resumen = (carpeta / "resumen.md").read_text(encoding="utf-8")
    assert "## Propuestas de la retrospectiva" in resumen
    assert f"E3 ({valida['detalles']['E3']})" in resumen

    # --- el acta de cada eslabón, dentro de la carpeta de la cadena (principio V) ---
    for eslabon in estado["eslabones"]:
        for corrida in eslabon["corridas"]:
            assert (carpeta / corrida / "acta.json").is_file()
            assert (carpeta / corrida / "acta.md").is_file()
    assert (carpeta / "requerimientos.md").read_text(encoding="utf-8").startswith("Python")

    # --- Fundamentos: documento guardado y tablero sin cambios (US3, FR-018) ---
    [(_, fundamentos)] = actas_de(carpeta, estado, "fundamentos")
    assert fundamentos["documento"] == "fundamentos.md"
    assert fundamentos["cambios_tablero"] == []
    guardado = (carpeta / "fundamentos.md").read_text(encoding="utf-8")
    # la copia final es la del último eslabón que produjo el documento: el Refinement #2
    de_refinement = carpeta / estado["eslabones"][6]["corridas"][0] / "fundamentos.md"
    assert guardado == de_refinement.read_text(encoding="utf-8")
    de_fundamentos = carpeta / estado["eslabones"][0]["corridas"][0] / "fundamentos.md"
    assert guardado != de_fundamentos.read_text(encoding="utf-8")
    assert "## Principios técnicos" in guardado

    # --- Story Writing: dos stories y la tercera rechazada por el máximo (US4, FR-021) ---
    escritura = actas_de(carpeta, estado, "story-writing")[0][1]
    assert almacen.obtener_story("US-3") is None
    texto_po = escritura["pasos"][0]["turnos"][0]["texto"]
    assert (
        "(Sistema: se rechazaron 1 pedidos de crear_story por el máximo de stories nuevas.)"
        in texto_po
    )
    assert [
        c["elemento"] for c in escritura["cambios_tablero"] if c["accion"] == "crear_story"
    ] == [
        "US-1",
        "US-2",
    ]

    # --- Prioritization: estado y prioridad del tablero (US5) ---
    [(_, priorizacion), (_, vacia)] = actas_de(carpeta, estado, "prioritization")
    assert [
        (r["story"], r["estado_final"], r["prioridad"]) for r in priorizacion["resultados"]
    ] == [
        ("US-1", "Prioritized", 1),
        ("US-2", "Prioritized", 2),
    ]
    assert vacia["como_termino"] == "sin_candidatas"

    # --- Planning: compuerta, sprint con goal y comprometido ≤ capacity (US6, SC-001) ---
    [(_, planning)] = actas_de(carpeta, estado, "planning")
    compuerta = planning["compuerta"]
    assert (compuerta["candidatas"], compuerta["listas"], compuerta["cumplida"]) == (2, 2, True)
    sprint = planning["sprint"]
    assert (sprint["id"], sprint["capacity"], sprint["comprometido"]) == ("S-1", 24, 10)
    assert sprint["sprint_goal"] == "Usar la lista de tareas de punta a punta."
    assert sprint["comprometido"] <= sprint["capacity"] and sprint["incumplimientos"] == []
    assert [t["story"] for t in sprint["tomas"] if t["aceptada"]] == ["US-1", "US-2"]
    assert [(r["agente"], r["pedido"], r["motivo"]) for r in planning["rechazos_motor"]] == [
        ("dev-ana", "Tomo: US-9", "no existe")
    ]
    story_1, story_2 = almacen.obtener_story("US-1"), almacen.obtener_story("US-2")
    assert (story_1["estado"], story_1["sprint"]) == ("Committed", "S-1")
    assert (story_2["estado"], story_2["sprint"]) == ("Committed", "S-1")
    assert almacen.obtener_sprint("S-1")["sprint_goal"] == sprint["sprint_goal"]
    # el riesgo y la dependencia quedaron en el tablero (FR-032)
    tipos = {r["tipo"] for story in ("US-1", "US-2") for r in almacen.listar_registros(story)}
    assert {"riesgo", "dependencia"} <= tipos

    # --- el resumen coincide con el tablero (US7, SC-006) ---
    resumen = (carpeta / "resumen.md").read_text(encoding="utf-8")
    assert "- **Estado**: terminada" in resumen
    assert "2 de 2 candidatas en Ready (100 %): se cumplió" in resumen
    assert (
        'S-1 "Sprint 1"' in resumen and "Goal: Usar la lista de tareas de punta a punta." in resumen
    )
    assert "Capacity 24, comprometido 10." in resumen
    assert "interrumpida → completa al continuar" in resumen
    assert "Nada pendiente." in resumen
    assert (estado["sprint"]["capacity"], estado["sprint"]["comprometido"]) == (24, 10)
    assert estado["pendiente"] == []
    conteos = [e["conteo"] for e in estado["eslabones"]]
    assert conteos[-1]["Committed"] == 2 and sum(conteos[-1].values()) == 2

    # --- el historial del tablero, filtrado por cada ceremonia ---
    for eslabon in estado["eslabones"]:
        for corrida in eslabon["corridas"]:
            acta = leer_json(carpeta / corrida / "acta.json")
            historial = json.loads(json.dumps(almacen.listar_historial(ceremonia=corrida)))
            assert acta["cambios_tablero"] == historial

    # --- backlog.md se escribe al cerrar y entra en las huellas (spec 011, FR-010) ---
    assert (carpeta / "backlog.md").is_file() and "backlog.md" in estado["huellas"]
    assert verificar_huellas(carpeta, estado).estado == INTEGRA

    # --- el backlog reconstruido desde las actas coincide con el tablero (spec 011, SC-001) ---
    backlog = reconstruir_backlog(carpeta)
    assert (backlog.faltan, backlog.sin_creacion, backlog.no_mostrados) == ([], [], 0)
    assert sorted(backlog.stories) == ["US-1", "US-2"]
    for id_story, reconstruida in backlog.stories.items():
        real = almacen.obtener_story(id_story)
        for campo in (
            "feature",
            "titulo",
            "descripcion",
            "criterios_aceptacion",
            "tipo",
            "prioridad",
            "story_points",
            "riesgo",
            "estado",
            "sprint",
            "motivo_excepcion_dor",
        ):
            assert getattr(reconstruida, campo) == real[campo], (id_story, campo)
        assert bool(reconstruida.informacion_sensible) == bool(real["informacion_sensible"])
        assert bool(reconstruida.excepcion_dor) == bool(real["excepcion_dor"])
        dor_real = {
            d["criterio"]: (bool(d["cumplido"]), d["motivo"]) for d in almacen.obtener_dor(id_story)
        }
        dor_reconstruido = {
            n: (bool(d["cumplido"]), d["motivo"]) for n, d in reconstruida.dor.items()
        }
        assert dor_reconstruido == dor_real, id_story
        registros_reales = {
            r["id"]: (r["tipo"], r["descripcion"], r["estado"])
            for r in almacen.listar_registros(id_story)
        }
        registros = {
            n: (r["tipo"], r["descripcion"], r["estado"]) for n, r in reconstruida.registros.items()
        }
        assert registros == registros_reales, id_story
    sprint_real = almacen.obtener_sprint("S-1")
    sprint_reconstruido = backlog.sprints["S-1"]
    for campo in ("nombre", "inicio", "fin", "capacity", "sprint_goal"):
        assert getattr(sprint_reconstruido, campo) == sprint_real[campo], campo
    assert backlog.comprometido("S-1") == 10

    # --- sin secretos en ningún archivo de la cadena ---
    archivos = [a for a in carpeta.rglob("*") if a.is_file()]
    assert len(archivos) > 20
    for archivo in archivos:
        assert CLAVE not in archivo.read_text(encoding="utf-8"), archivo
    ultimo = leer_json(carpeta / estado["eslabones"][8]["corridas"][0] / "acta.json")
    assert "No se ve la clave ***." in ultimo["cierre"]["resumen"]


def test_con_la_retrospectiva_desactivada_la_cadena_tiene_ocho_eslabones(
    proyecto, levantar_agente, servidor, requerimientos, monkeypatch, capsys
):
    """Spec 010 US4 (SC-001): comentada la línea de `cadena.yaml`, todo termina como antes."""
    preparar(proyecto)
    ruta_cadena = proyecto / "ceremonias" / "cadena.yaml"
    texto = ruta_cadena.read_text(encoding="utf-8")
    linea = "  - {ceremonia: retrospectiva, vuelta: 1}"
    assert linea in texto
    ruta_cadena.write_text(texto.replace(linea, "  # " + linea.strip()), encoding="utf-8")
    _, almacen = servidor
    sembrar_feature(almacen)
    guion = yaml.safe_load(GUION.read_text(encoding="utf-8"))
    monkeypatch.setattr(comando, "ESPERA_AVANCE", 0.05)
    iniciar = ["cadena", "iniciar", "--requerimientos", str(requerimientos), "--stories", "2"]

    primeros = levantar_todos(levantar_agente, guion["tramo-1"])
    assert comando.main(iniciar, raiz=proyecto) == 1
    for agente in primeros.values():
        agente.detener()
    levantar_todos(levantar_agente, guion["tramo-2"])
    assert comando.main(["cadena", "continuar"], raiz=proyecto) == 3
    capsys.readouterr()
    assert comando.main(["cadena", "aprobar"], raiz=proyecto) == 0
    salida = capsys.readouterr().out
    id = next((proyecto / "actas").glob("*_cadena")).name
    assert f"Cadena {id} terminada." in salida and "Retrospectiva" not in salida

    carpeta = proyecto / "actas" / id
    estado = leer_json(carpeta / "cadena.json")
    assert estado["estado"] == "terminada"
    assert [e["estado"] for e in estado["eslabones"]] == ["terminado"] * 8
    assert estado["eslabones"][-1]["ceremonia"] == "planning"
    # ni propuestas, ni acta, ni contexto de la retrospectiva
    assert not list(carpeta.glob("*_retrospectiva"))
    assert all(not acta.get("propuestas") for _, acta in actas_de(carpeta, estado))
    resumen = (carpeta / "resumen.md").read_text(encoding="utf-8")
    assert "Propuestas de la retrospectiva" not in resumen
    assert comando.main(["verificar", id], raiz=proyecto) == 0
