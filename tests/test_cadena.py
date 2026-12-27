"""Runner de la cadena con ceremonias simuladas, sin motor ni red (spec 004, US1, US2)."""

import asyncio
import subprocess
from dataclasses import replace

import pytest
from conftest import (
    ceremonia_simulada,
    feature_simulada,
    sprint_simulado,
    story_simulada,
    tablero_simulado,
)

from ceremonia.acta import leer_acta
from ceremonia.acta_cadena import armar_resumen, desde_dict, escribir_acta_cadena
from ceremonia.backlog import armar_backlog, reconstruir_backlog
from ceremonia.cadena import (
    ConfigCadena,
    Eslabon,
    correr_cadena,
    crear_estado,
    leer_codigo,
)
from ceremonia.compuerta import Parametros
from ceremonia.contexto import crear_lector
from ceremonia.huellas import INTEGRA, verificar_huellas

pytestmark = pytest.mark.anyio

ID = "2026-12-07_10-00-00_cadena"
TITULOS = {
    "fundamentos": "Fundamentos técnicos",
    "story-writing": "Story Writing",
    "prioritization": "Prioritization",
    "refinement": "Backlog Refinement",
    "planning": "Sprint Planning",
}


@pytest.fixture
def anyio_backend():
    return "asyncio"


def config_de_prueba():
    nombres = [
        ("fundamentos", 1, None, None),
        ("story-writing", 1, None, None),
        ("prioritization", 1, None, None),
        ("refinement", 1, 140, 4),
        ("story-writing", 2, None, None),
        ("prioritization", 2, None, None),
        ("refinement", 2, 140, 4),
        ("planning", 1, None, None),
    ]
    return ConfigCadena(
        objetivo="Objetivo de prueba.",
        parametros=Parametros(),
        eslabones=tuple(Eslabon(i, c, v, t, s) for i, (c, v, t, s) in enumerate(nombres)),
        titulos=TITULOS,
    )


class Cadena:
    """Una cadena con su estado, su carpeta y los cambios que le avisó el runner."""

    def __init__(self, tmp_path, tablero=None):
        self.carpeta = tmp_path / ID
        self.config = config_de_prueba()
        self.tablero = tablero or tablero_simulado(features=[feature_simulada()])
        self.estado = crear_estado(
            ID, self.config, "requerimientos.md", [feature_simulada()], "falso", "guion.yaml"
        )
        self.cambios = []

    def al_cambiar(self, estado):
        self.cambios.append([(e.numero, e.estado) for e in estado.eslabones])
        escribir_acta_cadena(self.carpeta, estado, lambda texto: texto)

    async def correr(self, correr_eslabon):
        try:
            await correr_cadena(
                self.estado,
                self.config,
                correr_eslabon,
                self.tablero,
                self.al_cambiar,
                self.carpeta,
            )
        except asyncio.CancelledError:
            pass

    def estados(self):
        return [e.estado for e in self.estado.eslabones]

    def json(self):
        return leer_acta(self.carpeta / "cadena.json")


@pytest.fixture
def cadena(tmp_path):
    return Cadena(tmp_path)


# --- orden, límites y cortes (T041) ---


async def test_corre_los_ocho_eslabones_en_orden(cadena):
    correr = ceremonia_simulada()
    await cadena.correr(correr)
    assert [e.ceremonia for e, _ in correr.llamadas] == [
        "fundamentos",
        "story-writing",
        "prioritization",
        "refinement",
        "story-writing",
        "prioritization",
        "refinement",
        "planning",
    ]
    assert [e.vuelta for e, _ in correr.llamadas] == [1, 1, 1, 1, 2, 2, 2, 1]
    assert [(e.max_turnos, e.max_stories) for e, _ in correr.llamadas][3] == (140, 4)
    assert {entrada.id_cadena for _, entrada in correr.llamadas} == {ID}
    assert {entrada.carpeta for _, entrada in correr.llamadas} == {cadena.carpeta}
    assert cadena.estado.estado == "terminada"
    assert cadena.estados() == ["terminado"] * 8
    tramo = cadena.estado.tramos[0]
    assert tramo.motivo_fin == "terminada" and tramo.fin is not None
    assert tramo.eslabones == list(range(8))


async def test_los_limites_de_la_cadena_llegan_a_cada_eslabon(cadena):
    correr = ceremonia_simulada()
    await cadena.correr(correr)
    for _, entrada in correr.llamadas:
        assert entrada.config.parametros.max_fallidos_seguidos == 6
        assert entrada.config is cadena.config


@pytest.mark.parametrize("como", ["completa", "timebox", "sin_candidatas"])
async def test_un_eslabon_que_termina_de_cualquier_modo_no_corta(cadena, como):
    correr = ceremonia_simulada(["completa", "completa", "completa", como])
    await cadena.correr(correr)
    assert len(correr.llamadas) == 8
    assert cadena.estado.estado == "terminada"
    assert cadena.estado.eslabones[3].como_termino == como
    assert cadena.estado.eslabones[3].estado == "terminado"


async def test_un_eslabon_interrumpido_corta_la_cadena(cadena):
    interrumpida = {"como_termino": "interrumpida", "motivo": "el modelo dejó de responder"}
    correr = ceremonia_simulada(["completa", "completa", interrumpida])
    await cadena.correr(correr)
    assert len(correr.llamadas) == 3
    assert cadena.estado.estado == "cortada"
    assert cadena.estados() == ["terminado"] * 2 + ["interrumpido"] + ["pendiente"] * 5
    assert cadena.estado.eslabones[2].motivo == "el modelo dejó de responder"
    tramo = cadena.estado.tramos[0]
    assert tramo.motivo_fin == "el modelo dejó de responder" and tramo.fin is not None
    assert tramo.eslabones == [0, 1, 2]


async def test_un_error_del_eslabon_lo_deja_cortado_con_la_falla(cadena):
    correr = ceremonia_simulada(["completa", RuntimeError("se rompió algo")])
    await cadena.correr(correr)
    assert cadena.estado.estado == "cortada"
    assert cadena.estado.eslabones[1].estado == "interrumpido"
    assert cadena.estado.tramos[0].motivo_fin == "falla: se rompió algo"


async def test_una_corrida_interrumpida_por_error_cuenta_como_falla(cadena):
    correr = ceremonia_simulada(
        [{"como_termino": "interrumpida", "motivo": "error inesperado: sin tablero"}]
    )
    await cadena.correr(correr)
    assert cadena.estado.tramos[0].motivo_fin == "falla: sin tablero"


async def test_cada_eslabon_guarda_el_conteo_del_tablero(cadena):
    cadena.tablero.stories["US-1"] = story_simulada("US-1", "Draft")
    cadena.tablero.stories["US-2"] = story_simulada("US-2", "Prioritized")

    def aprueba(eslabon, entrada):
        cadena.tablero.stories["US-1"]["estado"] = "Prioritized"
        return "completa"

    correr = ceremonia_simulada(["completa", aprueba])
    await cadena.correr(correr)
    primero, segundo = cadena.estado.eslabones[:2]
    assert (primero.conteo["Draft"], primero.conteo["Prioritized"]) == (1, 1)
    assert (segundo.conteo["Draft"], segundo.conteo["Prioritized"]) == (0, 2)
    assert list(primero.conteo)[:3] == ["Draft", "Prioritized", "Refining"]


async def test_el_documento_de_fundamentos_se_copia_a_la_cadena(cadena):
    fundamentos = {
        "documento": "fundamentos.md",
        "documento_texto": "# Fundamentos\n\nPrincipio: simple.",
    }
    correr = ceremonia_simulada([fundamentos])
    await cadena.correr(correr)
    copia = cadena.carpeta / "fundamentos.md"
    assert copia.read_text(encoding="utf-8") == "# Fundamentos\n\nPrincipio: simple."
    corrida = cadena.estado.eslabones[0].corridas[0]
    assert (cadena.carpeta / corrida / "fundamentos.md").is_file()


async def test_sin_documento_no_hay_copia(cadena):
    await cadena.correr(ceremonia_simulada())
    assert not (cadena.carpeta / "fundamentos.md").exists()


def con_fundamentos(texto):
    return {"documento": "fundamentos.md", "documento_texto": texto}


async def test_cualquier_eslabon_con_documento_reemplaza_la_copia(cadena):
    leidos = []

    def lee(resultado):
        async def correr_eslabon(eslabon, entrada):
            lector = crear_lector(("fundamentos",), cadena.tablero, carpeta_cadena=entrada.carpeta)
            leidos.append((await lector()).fundamentos)
            return resultado

        return correr_eslabon

    await cadena.correr(
        ceremonia_simulada(
            [con_fundamentos("Uno."), con_fundamentos("Dos."), lee("completa"), lee("completa")]
        )
    )
    assert leidos == ["Dos.", "Dos."]  # sin documento, la copia anterior queda
    assert (cadena.carpeta / "fundamentos.md").read_text(encoding="utf-8") == "Dos."


async def test_cadena_json_se_escribe_al_empezar_y_al_terminar_cada_eslabon(cadena):
    await cadena.correr(ceremonia_simulada())
    cambios = cadena.cambios
    assert cambios[0][0] == (0, "en_curso")  # al empezar el primero
    assert (0, "terminado") in cambios[2] or any(c[0] == (0, "terminado") for c in cambios)
    for numero in range(8):
        assert any(c[numero] == (numero, "terminado") for c in cambios)
    datos = cadena.json()
    assert datos["estado"] == "terminada" and datos["version"] == 1
    assert [e["estado"] for e in datos["eslabones"]] == ["terminado"] * 8
    assert datos["eslabones"][0]["corridas"] == ["2026-12-07_10-01-00_fundamentos"]
    assert datos["config"]["stories"] is None
    assert datos["tramos"][0]["proveedor"] == "falso"


async def test_la_corrida_de_cada_eslabon_queda_en_la_carpeta_de_la_cadena(cadena):
    await cadena.correr(ceremonia_simulada())
    for eslabon in cadena.estado.eslabones:
        [corrida] = eslabon.corridas
        acta = leer_acta(cadena.carpeta / corrida / "acta.json")
        assert acta["cadena"] == ID and acta["ceremonia"] == eslabon.ceremonia
        assert acta["vuelta"] == eslabon.vuelta


async def test_story_writing_2_recibe_el_pendiente_del_ultimo_refinement(cadena):
    pendientes_1 = {
        "story": "US-2",
        "titulo": "Dos",
        "estado_final": "Refining",
        "story_points": None,
        "pendiente": "Falta estimar.",
    }
    sin_pendiente = {**pendientes_1, "story": "US-1", "pendiente": None}
    refinement = {"resultados": [sin_pendiente, pendientes_1]}
    correr = ceremonia_simulada(["completa"] * 3 + [refinement])
    await cadena.correr(correr)
    por_llamada = [dict(entrada.pendientes) for _, entrada in correr.llamadas]
    assert por_llamada[:4] == [{}, {}, {}, {}]  # antes del primer Refinement no hay nada
    assert por_llamada[4] == {"US-2": "Falta estimar."}  # Story Writing #2
    assert por_llamada[5] == {"US-2": "Falta estimar."}


# --- cortar y continuar (US2, T051, research R9) ---

from ceremonia.acta_cadena import a_dict  # noqa: E402
from ceremonia.cadena import (  # noqa: E402
    buscar_pendiente,
    cerrar_cadenas_en_curso,
    config_desde_dict,
    leer_estado,
    reanudar,
)

INTERRUMPIDA = {"como_termino": "interrumpida", "motivo": "el modelo dejó de responder"}


def agrega(cadena, estado_final="Prioritized"):
    """Un eslabón que completa y deja una story en el tablero: así se compara el resultado."""

    def eslabon(eslabon, entrada):
        id = f"US-{eslabon.numero}"
        cadena.tablero.stories[id] = story_simulada(id, estado_final)
        return "completa"

    return eslabon


def resultados(cadena, corte=None):
    """La lista de resultados de una cadena: cada eslabón agrega su story; `corte` falla antes."""
    items = [agrega(cadena) for _ in range(8)]
    if corte is not None:
        items.insert(corte, INTERRUMPIDA)
    return items


def tablero_final(cadena):
    return {id: dict(story) for id, story in sorted(cadena.tablero.stories.items())}


async def correr_con_cortes(tmp_path, corte):
    cadena = Cadena(tmp_path)
    primera = ceremonia_simulada(resultados(cadena, corte))
    await cadena.correr(primera)
    reanudar(cadena.estado, "falso", "guion.yaml")
    segunda = ceremonia_simulada(resultados(cadena)[corte:])
    await cadena.correr(segunda)
    return cadena, primera, segunda


@pytest.mark.parametrize("corte", [0, 3, 7])
async def test_cortar_y_continuar_no_repite_los_terminados(tmp_path, corte):
    cadena, primera, segunda = await correr_con_cortes(tmp_path, corte)
    assert [e.numero for e, _ in primera.llamadas] == list(range(corte + 1))
    assert [e.numero for e, _ in segunda.llamadas] == list(range(corte, 8))  # SC-003
    assert cadena.estado.estado == "terminada"
    assert cadena.estados() == ["terminado"] * 8
    interrumpido = cadena.estado.eslabones[corte]
    assert len(interrumpido.corridas) == 2  # la interrumpida queda; la vigente es la última
    assert interrumpido.como_termino == "completa"
    primera_corrida, vigente = interrumpido.corridas
    for corrida in (primera_corrida, vigente):
        assert (cadena.carpeta / corrida / "acta.json").is_file()
    assert [len(e.corridas) for e in cadena.estado.eslabones if e.numero != corte] == [1] * 7


@pytest.mark.parametrize("corte", [0, 3, 7])
async def test_los_tramos_quedan_en_el_estado(tmp_path, corte):
    cadena, _, _ = await correr_con_cortes(tmp_path, corte)
    primero, segundo = cadena.estado.tramos
    assert (primero.numero, segundo.numero) == (1, 2)
    assert primero.motivo_fin == "el modelo dejó de responder" and primero.fin is not None
    assert segundo.motivo_fin == "terminada" and segundo.fin is not None
    assert primero.inicio <= primero.fin <= segundo.inicio <= segundo.fin
    assert primero.eslabones == list(range(corte + 1))
    assert segundo.eslabones == list(range(corte, 8))


@pytest.mark.parametrize("corte", [0, 3, 7])
async def test_el_tablero_final_es_el_de_una_cadena_sin_cortes(tmp_path, corte):
    con_cortes, _, _ = await correr_con_cortes(tmp_path / "con-cortes", corte)
    sin_cortes = Cadena(tmp_path / "sin-cortes")
    await sin_cortes.correr(ceremonia_simulada(resultados(sin_cortes)))
    assert tablero_final(con_cortes) == tablero_final(sin_cortes)  # SC-002
    assert len(tablero_final(con_cortes)) == 8


async def test_continuar_usa_la_configuracion_y_los_requerimientos_guardados(tmp_path):
    cadena = Cadena(tmp_path)
    await cadena.correr(ceremonia_simulada([INTERRUMPIDA]))
    guardada = leer_estado(cadena.carpeta)
    assert config_desde_dict(guardada.config) == cadena.config
    assert guardada.requerimientos == "requerimientos.md"
    assert a_dict(guardada) == a_dict(cadena.estado)


async def test_buscar_pendiente_encuentra_la_unica_cortada(tmp_path):
    assert buscar_pendiente(tmp_path) is None
    cadena = Cadena(tmp_path)
    await cadena.correr(ceremonia_simulada([INTERRUMPIDA]))
    carpeta, estado = buscar_pendiente(tmp_path)
    assert carpeta == cadena.carpeta and estado.id == ID and estado.estado == "cortada"
    # una terminada o descartada no es pendiente
    otra = Cadena(tmp_path / "otras")
    await otra.correr(ceremonia_simulada())
    assert buscar_pendiente(tmp_path / "otras") is None
    cadena.estado.estado = "descartada"
    cadena.al_cambiar(cadena.estado)
    assert buscar_pendiente(tmp_path) is None


async def test_cerrar_cadenas_en_curso_las_pasa_a_cortadas(tmp_path):
    cadena = Cadena(tmp_path)

    async def se_corta_el_sm(eslabon, entrada):
        entrada.empezo("2026-12-07_10-09-00_prioritization")
        raise _SeCerro()

    class _SeCerro(BaseException):
        pass

    correr = ceremonia_simulada(["completa", "completa", se_corta_el_sm])
    with pytest.raises(_SeCerro):
        await correr_cadena(
            cadena.estado, cadena.config, correr, cadena.tablero, cadena.al_cambiar, cadena.carpeta
        )
    # la cadena quedó en curso con el eslabón 2 a medias, como si el SM hubiera muerto
    assert cadena.json()["estado"] == "en_curso"
    marcadas = cerrar_cadenas_en_curso(tmp_path, lambda texto: texto)
    assert marcadas == [ID]
    estado = leer_estado(cadena.carpeta)
    assert estado.estado == "cortada"
    assert estado.eslabones[2].estado == "interrumpido"
    assert estado.eslabones[2].motivo == "el SM se cerró sin terminar"
    assert estado.tramos[0].motivo_fin == "el SM se cerró sin terminar"
    assert estado.tramos[0].fin is not None
    assert (cadena.carpeta / "resumen.md").is_file()
    assert cerrar_cadenas_en_curso(tmp_path, lambda texto: texto) == []


async def test_una_detencion_entre_dos_eslabones_no_deja_ninguno_interrumpido(tmp_path):
    cadena = Cadena(tmp_path)
    conteo_pedido = asyncio.Event()

    async def ver_resumen():
        conteo_pedido.set()
        await asyncio.Event().wait()  # el SM se detiene justo después de terminar el eslabón

    cadena.tablero.ver_resumen = ver_resumen
    tarea = asyncio.create_task(cadena.correr(ceremonia_simulada()))
    async with asyncio.timeout(10):
        await conteo_pedido.wait()
    tarea.cancel("detenida por el usuario")
    await tarea
    assert cadena.estado.estado == "cortada"
    assert cadena.estados() == ["terminado"] + ["pendiente"] * 7
    assert cadena.estado.tramos[0].motivo_fin == "detenida por el usuario"
    assert "interrumpido" not in cadena.estados()
    # al continuar arranca en el eslabón siguiente
    cadena.tablero = tablero_simulado(features=[feature_simulada()])
    reanudar(cadena.estado, "falso", "guion.yaml")
    correr = ceremonia_simulada()
    await cadena.correr(correr)
    assert [e.numero for e, _ in correr.llamadas] == list(range(1, 8))
    assert cadena.estado.estado == "terminada"


async def test_una_detencion_durante_un_eslabon_lo_deja_interrumpido(tmp_path):
    cadena = Cadena(tmp_path)
    adentro = asyncio.Event()

    async def colgado(eslabon, entrada):
        entrada.empezo("2026-12-07_10-01-00_story-writing")
        adentro.set()
        await asyncio.Event().wait()

    tarea = asyncio.create_task(cadena.correr(ceremonia_simulada(["completa", colgado])))
    async with asyncio.timeout(10):
        await adentro.wait()
    tarea.cancel("detenida por el usuario")
    await tarea
    assert cadena.estado.estado == "cortada"
    assert cadena.estados() == ["terminado", "interrumpido"] + ["pendiente"] * 6
    assert cadena.estado.eslabones[1].motivo == "detenida por el usuario"
    assert cadena.estado.tramos[0].motivo_fin == "detenida por el usuario"


# --- version del codigo (spec 005, T049) ---


def git_simulado(estado="", codigo_salida=0):
    def ejecutar(comando, **opciones):
        salida = "0123456789abcdef\n" if comando[1] == "rev-parse" else estado
        return subprocess.CompletedProcess(comando, codigo_salida, salida, "")

    return ejecutar


@pytest.mark.parametrize(("estado", "hay_cambios"), [("", False), (" M a.py\n", True)])
def test_leer_codigo_devuelve_commit_y_cambios(tmp_path, estado, hay_cambios):
    assert leer_codigo(tmp_path, git_simulado(estado)) == {
        "commit": "0123456789abcdef",
        "cambios_sin_commitear": hay_cambios,
    }


def test_leer_codigo_es_none_si_git_falla_o_no_esta(tmp_path):
    def sin_git(comando, **opciones):
        raise FileNotFoundError("git")

    assert leer_codigo(tmp_path, git_simulado(codigo_salida=128)) is None
    assert leer_codigo(tmp_path, sin_git) is None


CODIGO = {"commit": "0123456789abcdef", "cambios_sin_commitear": True}


def estado_con_codigo(codigo):
    return crear_estado(
        ID, config_de_prueba(), "r.md", [feature_simulada()], "falso", "g.yaml", codigo=codigo
    )


def test_el_codigo_se_guarda_y_se_conserva():
    datos = a_dict(estado_con_codigo(CODIGO))
    assert datos["codigo"] == CODIGO
    assert desde_dict(datos).codigo == CODIGO
    del datos["codigo"]  # cadena.json de la spec 004
    assert desde_dict(datos).codigo is None


def test_continuar_no_cambia_el_codigo():
    estado = estado_con_codigo(CODIGO)
    reanudar(estado, "falso", "otro.yaml")
    assert estado.codigo == CODIGO


def test_el_resumen_muestra_el_codigo_solo_si_existe():
    con = armar_resumen(a_dict(estado_con_codigo(CODIGO)))
    assert "- **Código**: 0123456 (con cambios sin commitear)\n" in con
    limpio = armar_resumen(a_dict(estado_con_codigo(CODIGO | {"cambios_sin_commitear": False})))
    assert "- **Código**: 0123456\n" in limpio
    assert "**Código**" not in armar_resumen(a_dict(estado_con_codigo(None)))


# --- spec 009: el resultado de la cadena se comprueba al terminar ---


def tablero_del_resultado(historial_por_corrida=None, stories=None, con_historial_de=True):
    """Un tablero con el sprint S-1 y, por defecto, una story comprometida de la Feature F-1."""
    tablero = tablero_simulado(
        stories=stories
        if stories is not None
        else [story_simulada("US-1", "Committed", story_points=5, sprint="S-1", feature="F-1")],
        features=[feature_simulada()],
        sprints=[sprint_simulado(capacity=24)],
    )

    async def ver_historial_de(id):
        return list((historial_por_corrida or {}).get(id, []))

    if con_historial_de:
        tablero.ver_historial_de = ver_historial_de
    return tablero


PLANNING_ID = "2026-12-07_10-08-00_planning"  # el octavo eslabón de `ceremonia_simulada`
SPRINT_CREADO = {
    "accion": "crear_sprint",
    "resultado": "aceptado",
    "elemento": "S-1",
    "agente": "sm",
}
PLANNING_CON_SPRINT = {"sprint": {"id": "S-1", "capacity": 24, "comprometido": 5}}


def planning_con_sprint():
    resultados = ["completa"] * 7 + [PLANNING_CON_SPRINT]
    return ceremonia_simulada(resultados)


async def test_una_cadena_correcta_queda_terminada_sin_observaciones(tmp_path):
    cadena = Cadena(tmp_path, tablero_del_resultado({PLANNING_ID: [SPRINT_CREADO]}))
    await cadena.correr(planning_con_sprint())
    assert cadena.estado.estado == "terminada"
    assert cadena.estado.observaciones == []
    assert cadena.json()["estado"] == "terminada"
    assert "## Observaciones" not in (cadena.carpeta / "resumen.md").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("tablero", "observacion"),
    [
        (  # el sprint lo creó otro: no figura en el historial del Planning
            tablero_del_resultado({PLANNING_ID: []}),
            "el sprint S-1 no lo creó esta cadena",
        ),
        (  # sin ninguna story comprometida
            tablero_del_resultado(
                {PLANNING_ID: [SPRINT_CREADO]},
                [story_simulada("US-1", "Ready", story_points=5, sprint="S-1", feature="F-1")],
            ),
            "el sprint S-1 no tiene ninguna story comprometida",
        ),
        (  # una story de otra Feature
            tablero_del_resultado(
                {PLANNING_ID: [SPRINT_CREADO]},
                [story_simulada("US-1", "Committed", story_points=5, sprint="S-1", feature="F-9")],
            ),
            "stories del sprint de Features que no son de esta cadena: US-1 (F-9)",
        ),
        (  # pasa la capacity
            tablero_del_resultado(
                {PLANNING_ID: [SPRINT_CREADO]},
                [story_simulada("US-1", "Committed", story_points=40, sprint="S-1", feature="F-1")],
            ),
            "se superó la capacity del sprint S-1: comprometido 40 de 24",
        ),
        (  # una acción de la cadena rechazada por identidad
            tablero_del_resultado(
                {PLANNING_ID: [SPRINT_CREADO], "2026-12-07_10-01-00_fundamentos": [
                    {"agente": "no autenticado", "accion": "crear_story", "resultado": "rechazado"}
                ]},
            ),
            "1 acción de la cadena fue rechazada por identidad (no autenticado)",
        ),
    ],
)  # fmt: skip
async def test_un_resultado_que_no_cuadra_deja_la_cadena_con_observaciones(
    tmp_path, tablero, observacion
):
    cadena = Cadena(tmp_path, tablero)
    await cadena.correr(planning_con_sprint())

    assert cadena.estado.estado == "terminada_con_observaciones"
    assert cadena.estado.observaciones == [observacion]
    assert cadena.estados() == ["terminado"] * 8  # los eslabones terminaron bien
    assert cadena.estado.tramos[0].motivo_fin == "terminada"
    datos = cadena.json()
    assert (datos["estado"], datos["observaciones"]) == (
        "terminada_con_observaciones",
        [observacion],
    )
    resumen = (cadena.carpeta / "resumen.md").read_text(encoding="utf-8")
    assert "- **Estado**: terminada con observaciones" in resumen
    assert f"## Observaciones\n\n- {observacion}." in resumen


async def test_cada_observacion_figura_no_solo_la_primera(tmp_path):
    tablero = tablero_del_resultado(
        {PLANNING_ID: []},
        [story_simulada("US-1", "Ready", story_points=40, sprint="S-1", feature="F-9")],
    )
    cadena = Cadena(tmp_path, tablero)
    await cadena.correr(planning_con_sprint())
    assert len(cadena.estado.observaciones) == 4
    resumen = (cadena.carpeta / "resumen.md").read_text(encoding="utf-8")
    assert resumen.count("\n- ") >= 4


async def test_sin_ningun_sprint_la_cadena_queda_con_una_observacion(tmp_path):
    cadena = Cadena(tmp_path, tablero_del_resultado({}))
    await cadena.correr(ceremonia_simulada())  # el Planning no creó ningún sprint
    assert cadena.estado.estado == "terminada_con_observaciones"
    assert cadena.estado.observaciones == ["la cadena no creó ningún sprint"]


async def test_una_cadena_cortada_no_se_comprueba(tmp_path):
    cadena = Cadena(tmp_path, tablero_del_resultado({PLANNING_ID: []}))
    await cadena.correr(ceremonia_simulada([lambda e, entrada: "interrumpida"] + []))
    assert cadena.estado.estado == "cortada"
    assert cadena.estado.observaciones == []


async def test_si_el_tablero_no_responde_no_se_inventan_observaciones(tmp_path):
    cadena = Cadena(tmp_path, tablero_del_resultado(con_historial_de=False))
    await cadena.correr(ceremonia_simulada())
    assert cadena.estado.estado == "terminada"
    assert cadena.estado.observaciones == []


# --- spec 011: backlog.md al cerrar la cadena ---


async def test_al_terminar_se_escribe_el_backlog_y_entra_en_las_huellas(tmp_path):
    cadena = Cadena(tmp_path, tablero_del_resultado({PLANNING_ID: [SPRINT_CREADO]}))
    await cadena.correr(planning_con_sprint())
    assert cadena.estado.estado == "terminada"
    backlog = cadena.carpeta / "backlog.md"
    assert backlog.is_file() and b"\r" not in backlog.read_bytes()
    assert f"# Backlog: {ID}" in backlog.read_text(encoding="utf-8")
    assert "backlog.md" in cadena.json()["huellas"]
    assert verificar_huellas(cadena.carpeta, cadena.json()).estado == INTEGRA
    assert armar_backlog(reconstruir_backlog(cadena.carpeta)) == backlog.read_text(encoding="utf-8")


async def test_con_observaciones_tambien_se_escribe_el_backlog(tmp_path):
    cadena = Cadena(tmp_path, tablero_del_resultado({PLANNING_ID: []}))
    await cadena.correr(planning_con_sprint())
    assert cadena.estado.estado == "terminada_con_observaciones"
    assert "(terminada con observaciones)" in (cadena.carpeta / "backlog.md").read_text("utf-8")
    assert "backlog.md" in cadena.json()["huellas"]


async def test_una_cadena_cortada_no_escribe_el_backlog_sola(tmp_path):
    cadena = Cadena(tmp_path, tablero_del_resultado({PLANNING_ID: []}))
    await cadena.correr(ceremonia_simulada([lambda e, entrada: "interrumpida"]))
    assert cadena.estado.estado == "cortada"
    assert not (cadena.carpeta / "backlog.md").exists()


async def test_si_no_se_puede_escribir_el_backlog_el_cierre_sigue_y_avisa(tmp_path, monkeypatch):
    def falla(*_):
        raise OSError("disco lleno")

    monkeypatch.setattr("ceremonia.cadena.escribir_backlog", falla)
    cadena = Cadena(tmp_path, tablero_del_resultado({PLANNING_ID: [SPRINT_CREADO]}))
    await cadena.correr(planning_con_sprint())
    assert cadena.estado.estado == "terminada"
    assert "backlog.md" not in cadena.json()["huellas"]
    assert cadena.estado.avisos == ["no se pudo escribir backlog.md: disco lleno"]
    assert cadena.json()["avisos"] == ["no se pudo escribir backlog.md: disco lleno"]
    resumen = (cadena.carpeta / "resumen.md").read_text(encoding="utf-8")
    assert "## Avisos\n\n- no se pudo escribir backlog.md: disco lleno.\n" in resumen


# --- spec 010: la retrospectiva después del Sprint Planning (T009) ---


def con_retrospectiva(tmp_path, planning_con_aprobacion=False):
    cadena = Cadena(tmp_path)
    eslabones = list(cadena.config.eslabones)
    if planning_con_aprobacion:
        eslabones[7] = replace(eslabones[7], requiere_aprobacion=True)
    eslabones.append(Eslabon(8, "retrospectiva"))
    cadena.config = replace(
        cadena.config,
        eslabones=tuple(eslabones),
        titulos={**TITULOS, "retrospectiva": "Retrospectiva"},
    )
    cadena.estado = crear_estado(
        ID, cadena.config, "requerimientos.md", [feature_simulada()], "falso", "guion.yaml"
    )

    async def ver_historial_de(corrida):
        return []

    cadena.tablero.ver_historial_de = ver_historial_de
    return cadena


async def test_la_retrospectiva_recibe_las_observaciones_sin_cambiar_el_estado(tmp_path):
    cadena = con_retrospectiva(tmp_path)
    estados = []

    def mirar(eslabon, entrada):
        estados.append((cadena.estado.estado, list(cadena.estado.observaciones)))
        return "completa"

    correr = ceremonia_simulada(["completa"] * 8 + [mirar])
    await cadena.correr(correr)
    assert [e.ceremonia for e, _ in correr.llamadas][-2:] == ["planning", "retrospectiva"]
    assert [entrada.observaciones for _, entrada in correr.llamadas][:8] == [None] * 8
    observaciones = correr.llamadas[-1][1].observaciones
    assert observaciones == ["la cadena no creó ningún sprint"]
    assert estados == [("en_curso", [])]
    # el cierre da el mismo resultado que sin la retrospectiva
    assert cadena.estado.estado == "terminada_con_observaciones"
    assert cadena.estado.observaciones == observaciones


async def test_las_observaciones_previas_toman_el_sprint_del_historial_del_planning(tmp_path):
    cadena = con_retrospectiva(tmp_path)
    cadena.tablero.sprints["S-1"] = sprint_simulado()
    cadena.tablero.stories["US-1"] = story_simulada(
        "US-1", estado="Committed", story_points=3, sprint="S-1"
    )

    async def ver_historial_de(corrida):
        if not corrida.endswith("_planning"):
            return []
        return [{"accion": "crear_sprint", "resultado": "aceptado", "elemento": "S-1"}]

    cadena.tablero.ver_historial_de = ver_historial_de
    correr = ceremonia_simulada()
    await cadena.correr(correr)
    assert correr.llamadas[-1][1].observaciones == []


async def test_si_el_tablero_falla_la_retrospectiva_corre_sin_observaciones(tmp_path):
    cadena = con_retrospectiva(tmp_path)

    async def ver_historial_de(corrida):
        raise RuntimeError("sin tablero")

    cadena.tablero.ver_historial_de = ver_historial_de
    correr = ceremonia_simulada()
    await cadena.correr(correr)
    assert correr.llamadas[-1][1].observaciones is None
    assert cadena.estados() == ["terminado"] * 9


async def test_la_retrospectiva_no_corre_mientras_se_espera_la_aprobacion(tmp_path):
    cadena = con_retrospectiva(tmp_path, planning_con_aprobacion=True)
    correr = ceremonia_simulada()
    await cadena.correr(correr)
    assert cadena.estado.estado == "esperando_aprobacion"
    assert "retrospectiva" not in [e.ceremonia for e, _ in correr.llamadas]


async def test_una_retrospectiva_interrumpida_se_continua_sola(tmp_path):
    cadena = con_retrospectiva(tmp_path)
    corte = {"como_termino": "interrumpida", "motivo": "el modelo dejó de responder"}
    await cadena.correr(ceremonia_simulada(["completa"] * 8 + [corte]))
    assert cadena.estado.estado == "cortada"
    assert cadena.estados() == ["terminado"] * 8 + ["interrumpido"]

    reanudar(cadena.estado, "falso", "guion.yaml")
    segunda = ceremonia_simulada()
    await cadena.correr(segunda)
    assert [e.ceremonia for e, _ in segunda.llamadas] == ["retrospectiva"]
    assert cadena.estados() == ["terminado"] * 9
