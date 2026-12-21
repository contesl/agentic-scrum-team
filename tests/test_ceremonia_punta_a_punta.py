"""Backlog Refinement de punta a punta: tablero real y los seis agentes con el modelo falso.

Guion: tests/guiones/refinement.yaml (US6, T036; SC-004, SC-005).
"""

import json
from pathlib import Path

import yaml
from conftest import EQUIPO, editar_yaml, escribir_env, sembrar_feature, sembrar_story

import equipo.__main__ as comando

GUION = Path(__file__).parent / "guiones" / "refinement.yaml"
CLAVE = "AIza-clave-de-prueba-que-no-se-muestra"
PASOS = ["1", "2", "3", "4", "5.1", "5.2", "5.3", "5.4", "5.5", "5.6", "5.7", "6", "7"]


def preparar(proyecto):
    """Herramientas que usa el guion y el Refinement entre las ceremonias del SM."""
    roles = proyecto / "roles"
    editar_yaml(roles / "sm" / "agente.yaml", lambda d: d.update(facilita=["prueba", "refinement"]))
    for rol in ("sm", "dev"):
        editar_yaml(
            roles / rol / "agente.yaml", lambda d: d["herramientas"].append("registrar_dor")
        )
    escribir_env(
        proyecto, MODELO_PROVEEDOR="falso", MODELO_GUION="guion.yaml", COMPATIBLE_API_KEY=CLAVE
    )


def test_refinement_de_una_story(proyecto, levantar_agente, servidor, monkeypatch, capsys):
    preparar(proyecto)
    _, almacen = servidor
    feature = sembrar_feature(almacen)
    sembrar_story(almacen, feature, estado="Prioritized")
    sembrar_story(almacen, feature, estado="Prioritized")
    guion = yaml.safe_load(GUION.read_text(encoding="utf-8"))
    guion["sm"][-1]["texto"] += f"\nNo se ve la clave {CLAVE}."
    for id in EQUIPO:
        levantar_agente(id, guion[id])
    monkeypatch.setattr(comando, "ESPERA_AVANCE", 0.05)

    assert comando.main(["ceremonia", "refinement", "--stories", "1"], raiz=proyecto) == 0
    salida = capsys.readouterr().out
    id = salida.splitlines()[0].removeprefix("Ceremonia iniciada: ")
    carpeta = proyecto / "actas" / id
    datos = json.loads((carpeta / "acta.json").read_text(encoding="utf-8"))

    assert datos["como_termino"] == "completa"
    assert datos["turnos_usados"] <= 60
    assert [p["numero"] for p in datos["pasos"]] == PASOS
    assert all(p["termino_por"] != "no_ejecutado" for p in datos["pasos"])
    assert all(t["resultado"] in ("hablo", "paso") for p in datos["pasos"] for t in p["turnos"])

    # La estimación divergió, se discutió y se re-estimó una vez (FR-027).
    [estimacion] = [p["estimacion"] for p in datos["pasos"] if p["estimacion"]]
    assert len(estimacion["rondas"]) == 2
    assert (estimacion["final"], estimacion["registrado_por"]) == (8, "dev-ana")

    # El resultado coincide con el tablero (SC-005).
    story = almacen.obtener_story("US-1")
    [resultado] = datos["resultados"]
    assert (resultado["story"], resultado["estado_final"], resultado["story_points"]) == (
        "US-1",
        story["estado"],
        story["story_points"],
    )
    assert (story["estado"], story["story_points"]) == ("Ready", 8)
    assert resultado["criterios_faltantes"] == []
    assert sorted(map(int, resultado["dor"])) == list(range(1, 11))
    assert datos["no_tratadas"] == ["US-2"]

    # Los cambios del acta son el historial de la ceremonia, con el rechazo (SC-004).
    historial = json.loads(json.dumps(almacen.listar_historial(ceremonia=id)))
    assert datos["cambios_tablero"] == historial
    rechazos = [c for c in historial if c["resultado"] == "rechazado"]
    assert [(c["agente"], c["accion"]) for c in rechazos] == [("dev-bruno", "cambiar_estado")]
    assert {c["agente"] for c in historial} == {"po", "dev-ana", "dev-bruno", "qe", "ta", "sm"}

    # Sin secretos en el acta.
    for nombre in ("acta.json", "acta.md"):
        texto = (carpeta / nombre).read_text(encoding="utf-8")
        assert CLAVE not in texto
    assert "No se ve la clave ***." in datos["cierre"]["resumen"]
    assert f"Ceremonia {id} terminada: completa" in salida
    assert "  US-1: Ready (8 story points)" in salida
    assert "Estimación de US-1: 8 story points (registrada por Dev Ana)." in salida
