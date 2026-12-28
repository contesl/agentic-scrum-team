"""Toda corrida tiene un tope de turnos, y el de la cadena se puede calcular (spec 012, H2).

OWASP LLM06 (Unbounded Consumption): no hay un contador de pedidos al modelo por cadena ni por día
(el tope diario es el del proveedor). Lo que sí hay son topes de turnos en cada agenda y en cada
eslabón de la cadena, y estos garantizan que la cadena termina. La prueba los comprueba y calcula
el techo de turnos, que `docs/seguridad-owasp.md` cita.
"""

from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
CEREMONIAS = RAIZ / "ceremonias"
# Techo de turnos de una cadena completa, con los topes de hoy. Si cambia un tope, cambia este
# número y el que cita `docs/seguridad-owasp.md`.
TECHO_DE_TURNOS = 504


def leer(nombre: str) -> dict:
    return yaml.safe_load((CEREMONIAS / f"{nombre}.yaml").read_text(encoding="utf-8"))


def agendas() -> list[str]:
    return sorted(p.stem for p in CEREMONIAS.glob("*.yaml") if p.stem != "cadena")


def test_toda_agenda_declara_un_tope_de_turnos():
    assert agendas()
    for nombre in agendas():
        tope = leer(nombre).get("max_turnos")
        assert isinstance(tope, int) and not isinstance(tope, bool) and tope >= 2, nombre


def test_la_cadena_tiene_topes_de_stories_y_de_fallos_seguidos():
    parametros = leer("cadena")["parametros"]
    for nombre in ("max_stories_nuevas", "max_fallidos_seguidos"):
        assert isinstance(parametros[nombre], int) and parametros[nombre] > 0, nombre


def test_el_tope_de_cada_eslabon_vale_y_el_techo_de_la_cadena_es_el_documentado():
    techo = 0
    for eslabon in leer("cadena")["eslabones"]:
        assert eslabon["ceremonia"] in agendas(), eslabon
        tope = eslabon.get("max_turnos", leer(eslabon["ceremonia"])["max_turnos"])
        assert isinstance(tope, int) and tope >= 2, eslabon
        techo += tope
    assert techo == TECHO_DE_TURNOS
